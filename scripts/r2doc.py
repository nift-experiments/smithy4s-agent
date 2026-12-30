#!/usr/bin/env python3
"""Lightweight source-native documentation conversion for Round 2.

RST is parsed with standalone docutils (not Sphinx); Markdown/MyST is handled by
Python-Markdown with a small MyST preprocessor. Sphinx cross-reference roles and
labels are resolved from source files; the result is clean HTML for Nift.
"""
from __future__ import annotations
import html, io, os, posixpath, re, sys, urllib.parse
from pathlib import Path

# Allow lightweight local testing without installing into the system interpreter.
try:
    import docutils
except Exception:
    if Path('/tmp/r2deps').exists():
        sys.path.insert(0, '/tmp/r2deps')
from docutils import nodes
from docutils.core import publish_parts
from docutils.parsers.rst import Directive, directives, roles
from docutils.utils import new_document
from bs4 import BeautifulSoup
import markdown as mdlib

class ConvertContext:
    def __init__(self, source_root: Path, source_file: Path, route_for, labels, api_for=None, image_root='_images'):
        self.source_root = Path(source_root)
        self.source_file = Path(source_file)
        self.route_for = route_for
        self.labels = labels or {}
        self.api_for = api_for or {}
        self.image_root = image_root
        self.images = []  # (source_path, dest_rel)
        self.math_placeholders = {}
        self.code_placeholders = {}
    def route_href(self, target: str) -> str:
        label = target.strip()
        if label in self.labels:
            route = self.labels[label]
            return '/' + route + '.html'
        base = label.lstrip('/')
        cands = []
        if base.endswith(('.rst','.md','.ipynb')): cands = [base]
        else: cands = [base+'.rst', base+'.md', base+'.ipynb', base+'/index.rst', base+'/index.md']
        for c in cands:
            p = (self.source_file.parent / c)
            if not p.exists() and label.startswith('/'):
                p = (self.source_root / c)
            if p.exists():
                try: rel = p.resolve().relative_to(self.source_root.resolve())
                except Exception: rel = p
                return '/' + self.route_for(rel) + '.html'
        return ''
    def add_image(self, src: str):
        src = src.strip()
        if src.startswith(('http://','https://','data:','//')):
            return src
        if src.startswith('/_images/'):
            return src
        base = self.source_file.parent if not src.startswith('/') else self.source_root
        p = (base / src.lstrip('/')).resolve()
        try:
            rel = p.relative_to(self.source_root.resolve()).as_posix()
        except Exception:
            rel = posixpath.basename(src)
        self.images.append((p, rel))
        return '/' + self.image_root + '/' + rel

# ---------- RST directives / roles ----------
def _code_node(text, lang=''):
    cls = f' class="language-{html.escape(lang, quote=True)}"' if lang else ''
    return nodes.raw('', f'<div class="highlight"><pre{cls}>{html.escape(text)}</pre></div>', format='html')

class CodeBlockDirective(Directive):
    has_content = True; required_arguments = 0; optional_arguments = 1; final_argument_whitespace = True
    option_spec = {k: directives.unchanged for k in ('linenos','caption','name','emphasize-lines','dedent','force','class','number-lines','skipif','options','language')}
    def run(self):
        lang = self.arguments[0].strip() if self.arguments else ''
        text = '\n'.join(self.content)
        if 'dedent' in self.options:
            try: n = int(self.options['dedent'])
            except Exception: n = 0
            if n: text = '\n'.join(l[n:] if l[:n].strip()=='' else l for l in text.splitlines())
        return [_code_node(text, lang)]

class LiteralIncludeDirective(Directive):
    has_content = False; required_arguments = 1; optional_arguments = 0; final_argument_whitespace = False
    option_spec = {k: directives.unchanged for k in ('language','linenos','lines','start-after','end-before','dedent','tab-width','encoding','class','name','caption','emphasize-lines','number-lines','prepend','append')}
    def run(self):
        src = self.arguments[0].strip()
        base = self.state.document.current_source or ''
        p = (Path(base).parent / src)
        try: txt = p.read_text(encoding=self.options.get('encoding','utf-8'))
        except Exception: return []
        if 'start-after' in self.options:
            key = self.options['start-after']; i = txt.find(key)
            if i >= 0: txt = txt[i+len(key):]
        if 'end-before' in self.options:
            key = self.options['end-before']; i = txt.find(key)
            if i >= 0: txt = txt[:i]
        if 'lines' in self.options:
            m = re.match(r'\s*(\d*)\s*-\s*(\d*)\s*', self.options['lines'])
            if m:
                a = int(m.group(1) or 1); b = int(m.group(2) or len(txt.splitlines()))
                txt = '\n'.join(txt.splitlines()[a-1:b])
        lang = self.options.get('language','')
        if not lang:
            ext = p.suffix.lstrip('.').lower(); lang = {'py':'python','cc':'cpp','cpp':'cpp','h':'cpp','hpp':'cpp','txt':'text','cmake':'cmake'}.get(ext, ext)
        if 'dedent' in self.options:
            try: n = int(self.options['dedent'])
            except Exception: n = 0
            if n: txt = '\n'.join(l[n:] if l[:n].strip()=='' else l for l in txt.splitlines())
        return [_code_node(txt.rstrip('\n'), lang)]

class AdmonitionDirective(Directive):
    has_content = True; required_arguments = 0; optional_arguments = 1; final_argument_whitespace = True
    option_spec = {k: directives.unchanged for k in ('class','name')}
    kind = 'note'
    def run(self):
        title = self.arguments[0] if self.arguments else self.kind.title()
        wrap = nodes.container(classes=['admonition', self.kind])
        if title:
            wrap += nodes.paragraph(text=title, classes=['admonition-title'])
        self.state.nested_parse(self.content, self.content_offset, wrap)
        return [wrap]

def make_admonition(name):
    return type('Adm_'+name, (AdmonitionDirective,), {'kind': name})

class GenericBlockDirective(Directive):
    has_content = True; required_arguments = 0; optional_arguments = 1; final_argument_whitespace = True
    option_spec = {k: directives.unchanged for k in ('name','class','width','height','alt','align','target','url','button-type','outline','columns','margin','padding','gutter','card-style','link','link-type','title','header','footer','body','img-top','img-bottom','img-background','text-align','shadow','sync','sync-group','label','icon','color','expand','open','selected','hidden','config','caption','host','filters','reverse','enum','natural','style','types','keys','doc','func','meth','mod','ref','math','github','attr','code','option','program','python','sdfpath','usdcpp','usda','filename','mono','guilabel','menuselection','fa','bi','class-body','class-card','class-container','class-header','depth','titlesonly','maxdepth','outline','gutter')}
    tag = 'div'; cls = 'sphinx-generic'
    def run(self):
        attrs = {}
        if self.arguments: attrs['title'] = self.arguments[0]
        out = nodes.container(classes=[self.cls])
        if attrs.get('title'):
            out += nodes.paragraph(text=attrs['title'], classes=['generic-title'])
        self.state.nested_parse(self.content, self.content_offset, out)
        return [out]

class RoleDefineDirective(Directive):
    has_content = False; required_arguments = 2; optional_arguments = 0; final_argument_whitespace = False
    def run(self): return []

class NoopDirective(Directive):
    has_content = True; required_arguments = 0; optional_arguments = 10; final_argument_whitespace = True
    option_spec = {}
    def run(self): return []

class ImageDirective(Directive):
    has_content = False; required_arguments = 1; optional_arguments = 0; final_argument_whitespace = True
    option_spec = {k: directives.unchanged for k in ('alt','height','width','scale','align','target','class','name','loading','figwidth','figclass')}
    def run(self):
        src = self.arguments[0].strip()
        base = Path(self.state.document.current_source or '.').parent
        p = (base/src).resolve()
        alt = self.options.get('alt','')
        # source_root is attached by convert_rst via environment? fallback relative path
        ctx = _CURRENT_CTX.get('ctx')
        if ctx:
            url = ctx.add_image(src)
        else:
            url = src
        return [nodes.raw('', f'<img src="{html.escape(url, quote=True)}" alt="{html.escape(alt, quote=True)}">', format='html')]

class FigureDirective(Directive):
    has_content = True; required_arguments = 1; optional_arguments = 0; final_argument_whitespace = True
    option_spec = dict(ImageDirective.option_spec)
    def run(self):
        src = self.arguments[0].strip(); ctx = _CURRENT_CTX.get('ctx')
        url = ctx.add_image(src) if ctx else src
        alt = self.options.get('alt','')
        out = nodes.container(classes=['figure'])
        out += nodes.raw('', f'<img src="{html.escape(url, quote=True)}" alt="{html.escape(alt, quote=True)}">', format='html')
        if self.content:
            cap = nodes.container(classes=['figcaption'])
            self.state.nested_parse(self.content, self.content_offset, cap)
            out += cap
        return [out]

class MermaidDirective(Directive):
    has_content = True; required_arguments = 0; optional_arguments = 0
    option_spec = {'name': directives.unchanged, 'class': directives.unchanged, 'align': directives.unchanged, 'config': directives.unchanged, 'caption': directives.unchanged}
    def run(self):
        text = '\n'.join(self.content)
        cfg = self.options.get('config')
        if cfg:
            try:
                import json as _json, yaml as _yaml
                data = _json.loads(cfg)
                text = '---\nconfig:\n' + _yaml.safe_dump(data, sort_keys=False, default_flow_style=False).rstrip('\n') + '\n---\n' + text
            except Exception:
                pass
        return [nodes.raw('', f'<pre class="mermaid">{html.escape(text)}</pre>', format='html')]

class MathDirective(Directive):
    has_content = True; required_arguments = 0; optional_arguments = 1; final_argument_whitespace = True
    option_spec = {'class': directives.unchanged, 'name': directives.unchanged}
    def run(self):
        text = '\n'.join(self.content).strip()
        if '\\begin{' in text or '\\\\' in text:
            text = '\\begin{split}' + text + '\\end{split}'
        return [nodes.raw('', f'<div class="math">\\[{html.escape(text)}\\]</div>', format='html')]

_CURRENT_CTX = {}

def register_rst_directives():
    for n in ['code-block','sourcecode','testcode','testoutput']:
        directives.register_directive(n, CodeBlockDirective)
    directives.register_directive('literalinclude', LiteralIncludeDirective)
    for n in ['note','warning','tip','important','caution','danger','attention','error','hint','seealso','experimental','deprecated','versionadded','versionchanged','admonition']:
        directives.register_directive(n, make_admonition(n))
    for n in ['grid','grid-item','grid-item-card','dropdown','div','button-link','tab-set','tab-item','card','cards']:
        cls = type('Gen_'+n, (GenericBlockDirective,), {'cls': n})
        directives.register_directive(n, cls)
    for n in ['role','default-role','currentmodule','py:module','module','automodule','autoclass','autofunction','autoexception','autodata','autowarpfunc','autosummary','rubric','contents','toctree','mermaid','raw']:
        if n in ('raw',): continue
        directives.register_directive(n, NoopDirective)
    directives.register_directive('mermaid', MermaidDirective)
    directives.register_directive('image', ImageDirective)
    directives.register_directive('figure', FigureDirective)
    directives.register_directive('math', MathDirective)

def _generic_role(name):
    CODE_ROLES = {'code','usda','usdcpp','filename','mono','program','sdfpath','python','option','envvar','file','makevar','cpp','func','class','attr','meth','mod','obj','data','kbd','command','samp','literal','guilabel','menuselection','download','doc'}
    def role(role_name, rawtext, text, lineno, inliner, options=None, content=None):
        ctx = _CURRENT_CTX.get('ctx')
        txt = text.strip()
        if name in ('ref','doc'):
            disp = txt; target = txt
            m = re.match(r'^(.*?)\s*<([^>]+)>$', txt, re.S)
            if m: disp, target = m.group(1).strip(), m.group(2).strip()
            href = ''
            if ctx:
                if name == 'doc':
                    href = ctx.route_href(target)
                else:
                    href = ctx.route_href(target)
            if href:
                return [nodes.reference(rawtext, disp or target, refuri=href)], []
            return [nodes.inline(rawtext, disp or target)], []
        if name == 'math':
            mt = rawtext.split('`',1)[1].rsplit('`',1)[0] if '`' in rawtext else txt
            return [nodes.raw('', f'<span class="math">\\({html.escape(mt)}\\)</span>', format='html')], []
        if name in ('sup','sub'):
            return [nodes.raw('', f'<{name}>{html.escape(txt)}</{name}>', format='html')], []
        if name in ('bu','bi','iu','underline'):
            style = {'bu':'font-weight:bold;text-decoration:underline','bi':'font-weight:bold;font-style:italic','iu':'font-style:italic;text-decoration:underline','underline':'text-decoration:underline'}[name]
            return [nodes.raw('', f'<span style="{style}">{html.escape(txt)}</span>', format='html')], []
        if name == 'github':
            return [nodes.reference(rawtext, txt, refuri='https://github.com/newton-physics/newton')], []
        if name == 'fa':
            return [nodes.raw('', '<span class="fa-icon"></span>', format='html')], []
        if name in CODE_ROLES:
            return [nodes.raw('', f'<code>{html.escape(txt)}</code>', format='html')], []
        return [nodes.raw('', html.escape(txt), format='html')], []
    return role

def register_rst_roles():
    for n in ['ref','doc','code','usda','usdcpp','filename','mono','program','sdfpath','python','option','envvar','file','makevar','cpp','func','class','attr','meth','mod','obj','data','kbd','command','samp','literal','guilabel','menuselection','download','math','sup','sub','bu','bi','iu','underline','github','fa','usdtitletext','role']:
        roles.register_local_role(n, _generic_role(n))

def expand_includes(text: str, source_file: Path, source_root: Path, seen=None):
    if seen is None: seen = set()
    out = []
    lines = text.splitlines(keepends=True)
    i = 0
    while i < len(lines):
        line = lines[i]
        m = re.match(r'^(\s*)\.\.\s+include::\s+(.+?)\s*$', line)
        if m:
            indent = m.group(1); target = m.group(2).strip()
            opts = {}
            j = i + 1
            while j < len(lines) and (lines[j].strip() == '' or len(lines[j]) - len(lines[j].lstrip()) > len(indent)):
                if lines[j].strip().startswith(':'):
                    k, _, v = lines[j].strip().lstrip(':').partition(':'); opts[k.strip()] = v.strip()
                j += 1
            if target.startswith('<') and target.endswith('>'):
                # docutils special include like <isonum.txt>: ignore/replace common symbols
                target_name = target[1:-1]
                p = source_file.parent / target_name
                if not p.exists(): p = source_root / target_name
            else:
                p = (source_file.parent / target).resolve()
            try: relkey = str(p.resolve())
            except Exception: relkey = str(p)
            if p.exists() and relkey not in seen and p.is_file():
                seen.add(relkey)
                inc = p.read_text(encoding='utf-8', errors='replace')
                if 'literal' in opts or 'code' in opts:
                    lang = opts.get('code','').strip()
                    out.append(f'{indent}.. code-block:: {lang}\n\n')
                    for l in inc.splitlines(): out.append(f'{indent}   {l}\n')
                else:
                    sub = expand_includes(inc, p, source_root, seen)
                    for l in sub.splitlines(keepends=True): out.append((indent + l) if l.strip() else l)
            elif target_name if target.startswith('<') else False:
                # Unknown Sphinx symbol include: inject nothing.
                pass
            i = j; continue
        out.append(line); i += 1
    return ''.join(out)

def strip_directive_blocks(text: str, names):
    lines = text.splitlines(keepends=True); out=[]; i=0
    pat = re.compile(r'^(\s*)\.\.\s+(' + '|'.join(map(re.escape,names)) + r')::')
    while i < len(lines):
        m = pat.match(lines[i])
        if m:
            indent = len(m.group(1)); i += 1
            # consume options and indented body
            while i < len(lines):
                ln = lines[i]
                if ln.strip() == '': i += 1; continue
                ind = len(ln) - len(ln.lstrip())
                if ind > indent: i += 1; continue
                break
            continue
        out.append(lines[i]); i += 1
    return ''.join(out)

def rst_to_html(text: str, ctx: ConvertContext):
    text = expand_includes(text, ctx.source_file, ctx.source_root)
    text = strip_directive_blocks(text, ['toctree','contents','raw'])
    # Sphinx tolerates directive content immediately after the marker; docutils wants a blank line.
    text = re.sub(r'(?m)^([ \t]*\.\. math::[ \t]*)\n(?=[ \t]+[^:\n])', r'\1\n\n', text)
    # Remove RST hyperlink targets but keep labels as ids via raw html
    labels_here = []
    def label_sub(m):
        labels_here.append(m.group(1).strip())
        return ''
    text = re.sub(r'(?m)^\s*\.\.\s+_([^:\n]+):\s*$', label_sub, text)
    _CURRENT_CTX['ctx'] = ctx
    register_rst_directives(); register_rst_roles()
    parts = publish_parts(source=text, source_path=str(ctx.source_file), writer_name='html5',
        settings_overrides={'initial_header_level': 1, 'doctitle_xform': False, 'sectsubtitle_xform': False,
                            'report_level': 5, 'halt_level': 5, 'warning_stream': io.StringIO(),
                            'file_insertion_enabled': False, 'raw_enabled': True, 'syntax_highlight': 'none',
                            'math_output': 'MathJax', 'embed_stylesheet': False, 'traceback': True, 'smart_quotes': True})
    body = parts.get('body','')
    if labels_here:
        anchors = ''.join(f'<span id="{html.escape(l)}"></span>' for l in labels_here)
        body = anchors + body
    return body

def _code_node_html(text, lang=''):
    cls = f' class="language-{html.escape(lang, quote=True)}"' if lang else ''
    return f'<div class="highlight"><pre{cls}>{html.escape(text)}</pre></div>'

# plain fenced blocks (inside or outside lists) -> placeholders, preserving code exactly
PLAIN_FENCE_RE = re.compile(r'(?ms)^(?P<ind>[ \t]*)(?P<f>`{3,}|~{3,})[ \t]*(?P<lang>[^\n`]*)\n(?P<body>.*?)^(?P=ind)?[ \t]*(?P=f)[ \t]*$', re.M)

def extract_plain_fences(text, ctx):
    def repl(m):
        lang = (m.group('lang') or '').strip().split()[0] if (m.group('lang') or '').strip() else ''
        key = f'@@CODEBLOCK{len(ctx.code_placeholders)}@@'
        ctx.code_placeholders[key] = _code_node_html(m.group('body').rstrip('\n'), lang)
        return (m.group('ind') or '') + key
    return PLAIN_FENCE_RE.sub(repl, text)

# ---------- MyST / Markdown ----------
def preprocess_myst(text: str, ctx: ConvertContext):
    # MyST labels
    labels = []
    def lab(m):
        labels.append(m.group(1)); return ''
    text = re.sub(r'(?m)^\s*\(([^()\n]+)\)=\s*$', lab, text)
    # fenced MyST directives ```{role} arg
    def fence_directive(m):
        fence, kind, arg, body = m.group(1), m.group(2).strip(), m.group(3).strip(), m.group(4)
        if kind in ('code-block','sourcecode','code'):
            lang = arg.split()[0] if arg else ''
            key = f'@@CODEBLOCK{len(ctx.code_placeholders)}@@'
            ctx.code_placeholders[key] = (_code_node_html(body.rstrip('\n'), lang))
            return f'\n{key}\n'
        if kind == 'math':
            ph = ctx.math_placeholders
            key = f'@@MATHBLOCK{len(ph)}@@'
            mb = body.strip('\n')
            if '\n' in mb:
                mb = '\\begin{split}' + mb + '\\end{split}'
            ph[key] = '<div class="math">\\[' + html.escape(mb) + '\\]</div>'
            return f'\n{key}\n'
        if kind == 'image':
            src = arg.split()[0] if arg else ''
            url = ctx.add_image(src)
            alt = ''
            return f'\n<img src="{html.escape(url, quote=True)}" alt="{alt}">\n'
        if kind == 'figure':
            src = arg.split()[0] if arg else ''
            url = ctx.add_image(src)
            cap = re.sub(r'^\s*:', '', body, flags=re.M).strip()
            return f'\n<figure><img src="{html.escape(url, quote=True)}" alt=""><figcaption>{html.escape(cap)}</figcaption></figure>\n'
        if kind in ('contents','toctree'):
            return ''
        if kind == 'note':
            inner = md_convert(preprocess_myst(body, ctx), ctx, headers=False)
            return f'\n<div class="admonition note"><p class="admonition-title">Note</p>{inner}</div>\n'
        if kind in ('admonition','warning','tip','important'):
            title = arg or kind.title()
            inner = md_convert(preprocess_myst(body, ctx), ctx, headers=False)
            return f'\n<div class="admonition {kind}"><p class="admonition-title">{html.escape(title)}</p>{inner}</div>\n'
        # generic container/grid etc: flatten wrapper and keep processed nested content
        return '\n' + md_convert(preprocess_myst(body, ctx), ctx, headers=False) + '\n'
    # ```{directive} optional-arg ... ```
    fence_re = re.compile(r'(?ms)^(?P<f>`{3,}|~{3,})\{(?P<kind>[a-zA-Z0-9_-]+)\}[ \t]*(?P<arg>[^\n]*)\n(?P<body>.*?)^[ \t]*(?P=f)[ \t]*$', re.M)
    text = fence_re.sub(fence_directive, text)
    # colon fences :::{kind} ... :::
    colon_re = re.compile(r'(?ms)^:{3,}\s*\{(?P<kind>[a-zA-Z0-9_-]+)\}(?P<arg>[^\n]*)\n(?P<body>.*?)^:{3,}\s*$', re.M)
    def colon(m):
        kind = m.group('kind'); body = m.group('body')
        if kind in ('contents','toctree'): return ''
        return '\n' + md_convert(preprocess_myst(body, ctx), ctx, headers=False) + '\n'
    text = colon_re.sub(colon, text)
    # MyST roles:
    def role(m):
        name = m.group(1); txt = m.group(2).strip()
        if name == 'ref':
            disp, target = txt, txt
            mm = re.match(r'^(.*?)\s*<([^>]+)>$', txt, re.S)
            if mm: disp, target = mm.group(1).strip(), mm.group(2).strip()
            href = ctx.route_href(target)
            return f'[{disp or target}]({href})' if href else html.escape(disp or target)
        if name == 'doc':
            href = ctx.route_href(txt); return f'[{txt}]({href})' if href else html.escape(txt)
        if name == 'math':
            ph = ctx.math_placeholders; key = f'@@MATHINLINE{len(ph)}@@'
            ph[key] = '<span class="math">\\(' + html.escape(txt) + '\\)</span>'
            return key
        if name in ('code','usdcpp','usda','mono'):
            return f'`{txt}`'
        if name in ('image',): return ''
        return html.escape(txt)
    text = re.sub(r'\{([a-zA-Z0-9_-]+)\}`([^`]+)`', role, text)
    text = extract_plain_fences(text, ctx)
    labels_prefix = ''.join(f'<span id="{html.escape(l)}"></span>\n' for l in labels)
    return (labels_prefix + '\n' + text) if labels_prefix else text

def md_convert(text: str, ctx: ConvertContext, headers=True):
    md = mdlib.Markdown(extensions=['extra','toc','sane_lists','fenced_code','tables','md_in_html','smarty'], extension_configs={'toc':{'permalink': ''}})
    html_out = md.convert(text)
    soup = BeautifulSoup(html_out, 'html.parser')
    # links
    for a in soup.find_all('a', href=True):
        href = a['href']
        if href.startswith(('http:','https:','mailto:','#','javascript:')): continue
        base = ctx.source_file.parent
        p = (base / href.split('#')[0]).resolve() if not href.startswith('/') else (ctx.source_root / href.lstrip('/')).resolve()
        try: rel = p.relative_to(ctx.source_root.resolve()).as_posix()
        except Exception: rel = None
        if rel and rel.endswith(('.md','.mdx','.rst')):
            frag = ('#' + href.split('#',1)[1]) if '#' in href else ''
            a['href'] = '/' + ctx.route_for(rel) + '.html' + frag
        elif rel and (ctx.source_root/rel).is_file():
            # local file asset -> copy under assets
            ctx.images.append((ctx.source_root/rel, rel))
            a['href'] = '/' + ctx.image_root + '/' + rel
    for img in soup.find_all('img', src=True):
        img['src'] = ctx.add_image(img['src'])
    out = str(soup)
    for key, block in {**ctx.math_placeholders, **ctx.code_placeholders}.items():
        out = out.replace(f'<p>{key}</p>', block).replace(key, block)
    return out

def _postprocess(body: str, ctx: ConvertContext, icon: str):
    soup = BeautifulSoup(body, 'html.parser')
    # Heading ids and headerlink glyphs
    used = set()
    def slugify(t):
        t = t.strip().lower()
        t = re.sub(r'[^\w\s-]', '', t)
        t = re.sub(r'[\s]+', '-', t)
        t = re.sub(r'-+', '-', t).strip('-') or 'section'
        return t
    for h in soup.find_all(['h1','h2','h3','h4','h5','h6']):
        for sn in list(h.find_all(string=True)):
            if '...' in sn:
                sn.replace_with(sn.replace('...', '\u2026'))
        text = h.get_text(' ', strip=True)
        if not text: continue
        if not h.get('id'):
            base = slugify(text); hid = base; n = 1
            while hid in used: n += 1; hid = f'{base}-{n}'
            used.add(hid); h['id'] = hid
        # remove existing headerlinks/permalinks then append ours
        for a in h.find_all('a', class_=lambda c: c and ('headerlink' in c or 'hash-link' in c)): a.decompose()
        a = soup.new_tag('a', href='#' + h['id'], **{'class':'headerlink', 'title':'Link to this heading'})
        a.string = icon
        h.append(a)
    # Sphinx-style code blocks use pre (without nested code) so semantic selectors count one node.
    for pre in soup.find_all('pre'):
        for code in list(pre.find_all('code')):
            parent = code.parent
            idx = list(parent.children).index(code)
            for child in list(code.children):
                code.insert_before(child)
            code.decompose()
    # clean empty paragraphs resulting from directives
    for p in soup.find_all('p'):
        if not p.get_text(strip=True) and not p.find(['img','iframe','video']): p.decompose()
    # ensure all relative/internal links do not point at unresolved source files; copy images
    return str(soup)

def convert_file(source_root: Path, source_file: Path, route_for, labels, api_for=None, icon='\uf0c1', image_root='_images'):
    ctx = ConvertContext(source_root, source_file, route_for, labels, api_for, image_root)
    raw = source_file.read_text(encoding='utf-8', errors='replace')
    if source_file.suffix.lower() == '.rst':
        try:
            body = rst_to_html(raw, ctx)
        except Exception as e:
            body = f'<p>{html.escape(str(e))}</p>'
    else:
        pre = preprocess_myst(raw, ctx)
        body = md_convert(pre, ctx)
    body = _postprocess(body, ctx, icon)
    soup = BeautifulSoup(body, 'html.parser')
    h1 = soup.find('h1')
    headings = [re.sub(r'\s+', ' ', h.get_text(' ', strip=True)).strip() for h in soup.find_all(['h2','h3','h4'])]
    h1_text = re.sub(r'\s+', ' ', h1.get_text(' ', strip=True)).strip() if h1 else ''
    # page title without headerlink glyph
    title = h1_text.replace(' ' + icon, '').replace(icon, '').strip()
    if not title:
        title = '<no title>' if not h1 else Path(source_file).stem
    images = ctx.images
    return {'body': body, 'title': title, 'h1': h1_text, 'headings': headings, 'images': images}
