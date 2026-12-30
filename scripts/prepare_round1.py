#!/usr/bin/env python3
"""Prepare the Smithy4s Nift migration from mdoc-validated Markdown/MDX.

sbt/mdoc remains the external example validation and Markdown preparation stage.
This script converts the mdoc output to Nift page content, navigation, structured
metadata and search data; Nift owns publication.
"""
from __future__ import annotations
import argparse, json, os, re, shutil, time
from pathlib import Path
from urllib.parse import urljoin, urlparse
import markdown
import yaml
from bs4 import BeautifulSoup
from pygments.formatters import HtmlFormatter
from pygments import highlight
from pygments.lexers import get_lexer_by_name

ROOT = Path(__file__).resolve().parents[1]
MODE = json.loads((ROOT/'mode.json').read_text()).get('mode','faithful') if (ROOT/'mode.json').exists() else 'faithful'
CONTENT = ROOT/'content'; PUBLIC = ROOT/'public'/'smithy4s'; GEN = ROOT/'generated'
BASE = '/smithy4s'
SITE_TITLE = 'smithy4s'
TAGLINE = 'Smithy tooling for Scala'

def write_if_changed(path: Path, data: bytes) -> bool:
    if path.exists():
        try:
            if path.read_bytes() == data: return False
        except OSError: pass
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f'.{path.name}.tmp{os.getpid()}')
    tmp.write_bytes(data); os.replace(tmp, path); return True

def write_text(path: Path, text: str) -> bool:
    return write_if_changed(path, text.encode('utf-8'))

def clean_text(s): return re.sub(r'\s+', ' ', s or '').strip()
def html_escape_title(s):
    import html as _html
    return _html.escape(str(s))

def strip_num(name: str) -> str:
    return re.sub(r'^\d+-', '', name)

def sort_key(name: str):
    m = re.match(r'^(\d+(?:\.\d+)?)', name)
    if m:
        parts = [int(x) for x in m.group(1).split('.')]
        return (0, tuple(parts), name)
    return (1, (), name)

def slugify_github(value: str, separator: str = '-') -> str:
    value = re.sub(r'<[^>]+>', '', value)
    value = value.lower().strip()
    value = re.sub(r'[^\w\s-]', '', value)
    value = re.sub(r'[\s]+', separator, value)
    value = re.sub(r'-+', separator, value)
    return value.strip(separator) or 'section'

class Converter:
    def __init__(self, mdoc_dir: Path):
        self.mdoc_dir = mdoc_dir
        self.image_copies = {}
        self.slug_counts = {}
        self.pages = {}
        self.source_pages = {}
    def md(self, text: str, source_rel: Path) -> str:
        md = markdown.Markdown(extensions=[
            'extra', 'sane_lists', 'toc', 'codehilite', 'admonition'
        ], extension_configs={
            'toc': {'slugify': lambda v, sep: slugify_github(v, '-'), 'toc_depth': '2-4'},
            'codehilite': {'guess_lang': False, 'css_class': 'highlight'},
        })
        return md.convert(text)
    def render(self, text: str, source_rel: Path) -> tuple[str, list]:
        # Docusaurus strips // highlight-start / highlight-end marker comments
        text = re.sub(r'^\s*//\s*highlight-(?:start|end)\s*\n?', '', text, flags=re.M)
        # handle Docusaurus-style admonitions and MDX tabs before Markdown conversion
        placeholders = {}
        def stash(html):
            key = f'@@NIFTBLOCK{len(placeholders)}@@'
            placeholders[key] = html
            return key
        def admon(m):
            kind = (m.group(1) or 'note').lower()
            inner = self.render(m.group(2), source_rel)[0]
            return '\n\n' + stash(f'<div class="admonition admonition-{kind}"><p class="admonition-heading">{kind.title()}</p><div class="admonition-content">{inner}</div></div>') + '\n\n'
        # :::kind ... ::: (supports adjacent)
        text = re.sub(r'^:::(\w+)\s*\n(.*?)^:::\s*$', admon, text, flags=re.M|re.S)
        def tabs(m):
            attrs = m.group(1) or ''
            gm = re.search(r'groupId="([^"]+)"', attrs)
            group = gm.group(1) if gm else 'tabs'
            body = m.group(2)
            items = []
            for tm in re.finditer(r'<TabItem\s+([^>]*)>(.*?)</TabItem>', body, flags=re.S):
                a = tm.group(1); inner = tm.group(2)
                vm = re.search(r'value="([^"]+)"', a); lm = re.search(r'label="([^"]+)"', a)
                val = vm.group(1) if vm else 'tab'
                label = lm.group(1) if lm else val
                items.append((val, label, self.render(inner, source_rel)[0]))
            if not items:
                return ''
            buttons = ''.join(f'<button type="button" role="tab" class="tab-btn{" active" if i==0 else ""}" aria-selected="{"true" if i==0 else "false"}" data-tab="tab-{i}" id="{group}-tab-{i}">{label}</button>' for i,(v,l,h) in enumerate(items))
            panels = ''.join(f'<div role="tabpanel" class="tab-panel{" active" if i==0 else ""}" id="tab-{i}" aria-labelledby="{group}-tab-{i}"{" hidden" if i>0 else ""}>{h}</div>' for i,(v,l,h) in enumerate(items))
            return '\n\n' + stash(f'<div class="tabs-container" data-tab-group="{group}"><div class="tabs" role="tablist">{buttons}</div>{panels}</div>') + '\n\n'
        text = re.sub(r'<Tabs([^>]*)>(.*?)</Tabs>', tabs, text, flags=re.S)
        # CommonMark closes an unclosed fence at EOF; Python-Markdown requires an explicit fence
        if len(re.findall(r'^\s*(?:```|~~~)', text, flags=re.M)) % 2 == 1:
            text = text.rstrip('\n') + '\n```\n'
        # dedent bare 4-space paragraphs (outside fences) that CommonMark/Docusaurus keeps as paragraphs
        ded=[]; in_f=False
        for ln in text.splitlines(keepends=True):
            st=ln.lstrip()
            if st.startswith(('```','~~~')):
                in_f=not in_f; ded.append(ln); continue
            if not in_f and ln.startswith('    '):
                ded.append(ln[4:])
            else: ded.append(ln)
        text=''.join(ded)
        # strip only MDX theme-component imports, never import lines inside code blocks
        out_lines=[]; in_fence=False
        for line in text.splitlines(keepends=True):
            st=line.lstrip()
            if st.startswith('```') or st.startswith('~~~'):
                in_fence = not in_fence
                out_lines.append(line); continue
            if not in_fence and re.match(r'^\s*import\s+(Tabs|TabItem)\b', line):
                continue
            if not in_fence and re.match(r'^\s*import\s+.*from\s+["\']@theme', line):
                continue
            out_lines.append(line)
        text=''.join(out_lines)
        html = self.md(text, source_rel)
        # restore placeholders (they may be wrapped in <p>)
        for k, v in placeholders.items():
            html = html.replace(f'<p>{k}</p>', v).replace(k, v)
        soup = BeautifulSoup(html, 'html.parser')
        # heading permalinks / anchors and collect toc
        toc = []
        if True:
            for h in soup.find_all(['h1','h2','h3','h4']):
                if not h.get('id'):
                    base = slugify_github(h.get_text(' ', strip=True))
                    n = self.slug_counts.get(base, 0)
                    self.slug_counts[base] = n + 1
                    h['id'] = base if n == 0 else f'{base}-{n}'
                t = clean_text(h.get_text(' ', strip=True))
                if h.name in ('h2','h3') and t:
                    toc.append({'id': h['id'], 'text': t, 'depth': int(h.name[1])})
                a = soup.new_tag('a', href='#' + h['id'], **{'class': 'hash-link', 'aria-label': f'Direct link to {t}', 'title': f'Direct link to {t}'})
                a.string = '\u200b'
                h.append(a)
        # root-relative static image paths must stay under the preserved /smithy4s base path
        for img in soup.find_all('img', src=True):
            if img['src'].startswith('/img/'): img['src'] = BASE + img['src']
        # rewrite markdown links
        def doc_route_for(target: Path) -> str | None:
            try:
                rel = target.resolve().relative_to(self.mdoc_dir.resolve())
            except ValueError:
                return None
            if rel.suffix not in ('.md', '.mdx') or not (self.mdoc_dir/rel).exists():
                return None
            parts = []
            for part in rel.with_suffix('').parts:
                if part == 'index': continue
                parts.append(strip_num(part))
            return BASE + '/docs/' + '/'.join(parts) + '/'
        for a in soup.find_all('a', href=True):
            href = a['href']
            if href.startswith(('#','http:','https:','mailto:','//')): continue
            if href.startswith('/'):
                if not href.startswith(BASE + '/'): a['href'] = BASE + href
                continue
            # split fragment/query
            pu = urlparse(href)
            if pu.path.endswith(('.md','.mdx')):
                target = (self.mdoc_dir / source_rel.parent / pu.path).resolve()
                route = doc_route_for(target)
                if route:
                    a['href'] = route + (('#' + pu.fragment) if pu.fragment else '')
                    continue
            # relative link to a directory index doc, e.g. ../05-design/
            if pu.path.endswith('/') or (self.mdoc_dir/source_rel.parent/pu.path/'index.md').exists():
                target = (self.mdoc_dir / source_rel.parent / pu.path).resolve()
                for cand in ('index.md','index.mdx'):
                    if (target/cand).exists():
                        route = doc_route_for(target/cand)
                        if route:
                            a['href'] = route + (('#' + pu.fragment) if pu.fragment else '')
                            break
                continue
            # asset/file link relative: rewrite to absolute under source docs? copy file if exists
            target = (self.mdoc_dir / source_rel.parent / pu.path).resolve()
            if target.is_file():
                try:
                    relasset = target.relative_to(self.mdoc_dir.resolve()).as_posix()
                except ValueError:
                    relasset = target.name
                # copy under assets/files/<relasset>
                self.image_copies[relasset] = target
                a['href'] = f'{BASE}/assets/files/{relasset}'
        # images
        for img in soup.find_all('img', src=True):
            src = img['src']
            if src.startswith(('http:','https:','data:','//','/img/','/assets/')): continue
            if src.startswith(BASE + '/'): continue
            target = (self.mdoc_dir / source_rel.parent / src).resolve()
            if target.is_file():
                try:
                    relasset = target.relative_to(self.mdoc_dir.resolve()).as_posix()
                except ValueError:
                    relasset = target.name
                # keep simple stable asset path
                safe = 'assets/images/' + re.sub(r'[^A-Za-z0-9._/-]', '_', relasset)
                self.image_copies[safe] = target
                img['src'] = f'{BASE}/{safe}'
        return ''.join(str(x) for x in soup.contents).replace('@', '&#64;'), toc

def parse_frontmatter(text: str):
    m = re.match(r'^---\s*\n(.*?)\n---\s*\n', text, re.S)
    if not m: return {}, text
    try: meta = yaml.safe_load(m.group(1)) or {}
    except Exception: meta = {}
    return meta, text[m.end():]

def doc_route_for_path(rel: Path) -> str:
    parts = []
    for part in rel.with_suffix('').parts:
        parts.append(strip_num(part))
    return BASE + '/docs/' + '/'.join(parts) + '/'

def extract(mdoc_dir: Path):
    t0=time.perf_counter()
    conv = Converter(mdoc_dir)
    docs = []
    for p in sorted(mdoc_dir.rglob('*')):
        if not p.is_file() or p.suffix not in ('.md','.mdx'): continue
        rel = p.relative_to(mdoc_dir)
        raw = p.read_text(encoding='utf-8')
        meta, body = parse_frontmatter(raw)
        conv.slug_counts = {}
        html, toc = conv.render(body, rel)
        _soup = BeautifulSoup(html, 'html.parser')
        if _soup.find('h1') is None:
            _meta_html = str(yaml.safe_load('') or '')
            _title = meta.get('title') or ''
            if _title:
                _h = BeautifulSoup(f'<h1>{html_escape_title(_title)}</h1>', 'html.parser')
                html = str(_h) + html
                toc = toc
        if _soup.select_one('.footnote') is not None and not any(clean_text(h.get_text(' ',strip=True))=='Footnotes' for h in _soup.find_all('h2')):
            html = html + '<h2 id="footnotes">Footnotes</h2>'
        route = doc_route_for_path(rel)
        title = meta.get('title') or clean_text(BeautifulSoup(html,'html.parser').find(['h1','h2']).get_text(' ', strip=True) if BeautifulSoup(html,'html.parser').find(['h1','h2']) else rel.stem)
        label = meta.get('sidebar_label') or title
        desc = ''
        ptag = BeautifulSoup(html,'html.parser').find('p')
        if ptag: desc = clean_text(ptag.get_text(' ', strip=True))[:240]
        docs.append({'rel': rel.as_posix(), 'route': route, 'title': title, 'label': label, 'html': html, 'toc': toc, 'description': desc, 'source': rel.as_posix()})
    conv.pages = {d['route']: d for d in docs}
    # sidebar tree
    def build_dir(dirpath: Path):
        entries = []
        if not dirpath.exists(): return entries
        for child in sorted(dirpath.iterdir(), key=lambda x: sort_key(x.name)):
            if child.is_dir():
                if child.name == 'images': continue
                cat = {}
                catfile = child/'_category_.json'
                if catfile.exists():
                    try: cat = json.loads(catfile.read_text())
                    except Exception: pass
                entries.append({'type':'category','label':cat.get('label',strip_num(child.name)),'key':sort_key(child.name), 'items': build_dir(child)})
            elif child.suffix in ('.md','.mdx'):
                rel = child.relative_to(mdoc_dir)
                # find doc by canonical relative source
                route = doc_route_for_path(rel)
                d = conv.pages.get(route)
                if d:
                    entries.append({'type':'link','title':d['label'],'url':route,'source':rel.as_posix(),'key':sort_key(child.name)})
        entries.sort(key=lambda e: e['key'])
        for e in entries: e.pop('key', None)
        return entries
    sidebar = build_dir(mdoc_dir)
    def flatten(entries):
        out=[]
        for e in entries:
            if e['type']=='link': out.append(e)
            else: out.extend(flatten(e['items']))
        return out
    flat = flatten(sidebar)
    # home page content
    home_samples = ROOT/'upstream'/'home'
    def code_file(name, lang):
        text = (home_samples/name).read_text(encoding='utf-8').rstrip('\n')
        try:
            lexer = get_lexer_by_name(lang)
            return highlight(text, lexer, HtmlFormatter(nowrap=True))
        except Exception:
            return f'<pre>{text}</pre>'
    features = [
        ('1. Define API Contract','smithy','HelloWorld.smithy','Start by defining your API in <b>Smithy</b>, a concise, readable, language-agnostic format.<br><br>Smithy is <b>protocol-agnostic</b>, which means that you can use it to describe operations regardless of serialisation/transport.<br><br>Smithy provides core semantics to define data types, operations and services. It also provides a powerful and extensible annotation mechanism, called <b>traits</b> to tie those definitions to <b>protocols</b> or validation rules.<br><br>Smithy comes with a standard library of protocol-related traits (http/json/xml).'),
        ('2. Implement Generated Interface','scala','HelloWorldImpl.scala','<b>Smithy4s</b> uses the Smithy model you define to generate Scala code, including an interface that represents the service. This interface contains one method per service operation.'),
        ('3. Transform Into HttpRoutes','scala','HelloWorldRoutes.scala','Passing your service implementation to the SimpleRestJsonBuilder gives you an HttpRoutes instance that handles HTTP routing and JSON serialization/deserialization.'),
    ]
    feat_html = ''.join(f'<div class="home-feature"><div class="home-copy"><h2>{t}</h2><p>{d}</p></div><div class="home-code"><div class="highlight"><pre><code class="language-{lang}">{code_file(fn,lang)}</code></pre></div></div></div>' for t,lang,fn,d in features)
    home_html = f'''<section class="home-hero"><div class="container"><div class="home-logo-row"><img src="{BASE}/img/logo.svg" alt="" width="88" height="88"><h1>{SITE_TITLE}</h1></div><p class="home-tagline">{TAGLINE}</p><a class="button button--secondary button--lg" href="{BASE}/docs/overview/intro/">Get Started</a></div></section><section class="home-features"><div class="container">{feat_html}</div></section>'''
    home_meta = {'name':'/','url':BASE+'/','title':SITE_TITLE,'description':'smithy4s is a framework for generating Scala code from Smithy files','toc':[],'canonical':'https://disneystreaming.github.io/smithy4s/','source':'','prev':False,'next':False,'body':home_html.replace('@', '&#64;')}
    # content and route metadata
    write_text(GEN/'routes'/'index.json', json.dumps(home_meta, ensure_ascii=False, separators=(',',':')))
    tracked = [{'name':'/','title':SITE_TITLE,'template':('templates/home.html' if MODE=='faithful' else 'templates/template.html')}]
    for d in docs:
        name = d['route'][len(BASE)+1:]  # docs/.../
        rec = {'name':name,'url':d['route'],'title':d['title'],'label':d['label'],'description':d['description'],'toc':d['toc'],
               'canonical':'https://disneystreaming.github.io' + d['route'], 'source':d['source'], 'body': d['html']}
        write_text(GEN/'routes'/name/'index.json', json.dumps(rec, ensure_ascii=False, separators=(',',':')))
        tracked.append({'name':name,'title':d['title'],'template':'templates/template.html'})
    # 404
    notfound_html = f'<div class="notfound"><h1>Page Not Found</h1><p>The page you are looking for does not exist.</p><p><a href="{BASE}/">Return home</a></p></div>'
    nf_rec = {'name':'404','url':BASE+'/404.html','title':'404','description':'Page not found','toc':[],'canonical':'https://disneystreaming.github.io/smithy4s/404.html','source':'','prev':False,'next':False,'body':notfound_html.replace('@', '&#64;')}
    write_text(GEN/'routes'/'404.json', json.dumps(nf_rec, ensure_ascii=False, separators=(',',':')))
    write_text(GEN/'routes'/'404index.json', json.dumps(nf_rec, ensure_ascii=False, separators=(',',':')))
    tracked.append({'name':'404','title':'404','template':'templates/template.html'})
    # previous/next
    flat_links = [{'title': x.get('title', ''), 'url': x.get('url', '')} for x in flat]
    for i, d in enumerate(flat):
        prev_item = flat_links[i-1] if i > 0 else None
        next_item = flat_links[i+1] if i+1 < len(flat) else None
        recp = GEN/'routes'/(d['url'][len(BASE)+1:])/'index.json'
        rec = json.loads(recp.read_text()); rec['prev'] = prev_item; rec['next'] = next_item; recp.write_text(json.dumps(rec, ensure_ascii=False, separators=(',',':')))
    write_text(ROOT/'data'/'sidebar.json', json.dumps(sidebar, ensure_ascii=False, indent=1))
    if MODE == 'agent': write_text(PUBLIC/'data'/'sidebar.json', json.dumps(sidebar, ensure_ascii=False, indent=1))
    write_text(ROOT/'.nift'/'tracked.json', json.dumps({'tracked':tracked}, indent=2))
    write_text(GEN/'stats.json', json.dumps({'docs':len(docs),'pages':len(tracked),'sidebar_top':len(sidebar)}, indent=1))
    # copy markdown images/files
    for dest_rel, src in conv.image_copies.items():
        write_if_changed(PUBLIC/dest_rel, src.read_bytes())
    return {'docs':len(docs),'pages':len(tracked),'seconds':round(time.perf_counter()-t0,3)}

def assets():
    t0=time.perf_counter(); stats={'copied':0,'unchanged':0,'bytes':0}
    # vendor theme/images
    for src_dir, dest_dir in [(ROOT/'upstream'/'img', PUBLIC/'img')]:
        for p in src_dir.rglob('*'):
            if p.is_file():
                data=p.read_bytes(); dest=dest_dir/p.relative_to(src_dir)
                if write_if_changed(dest, data): stats['copied']+=1; stats['bytes']+=len(data)
                else: stats['unchanged']+=1
    if MODE == 'faithful':
        p=ROOT/'upstream'/'theme'/'theme.css'
        if p.exists() and write_if_changed(PUBLIC/'assets'/'theme'/'theme.css', p.read_bytes()): stats['copied']+=1; stats['bytes']+=p.stat().st_size
    return {**stats,'seconds':round(time.perf_counter()-t0,3)}

def search():
    t0=time.perf_counter(); docs=[]; seen=set()
    for p in sorted((GEN/'routes').rglob('*.json')):
        meta=json.loads(p.read_text(encoding='utf-8'))
        url=meta.get('url')
        if not url or url in seen: continue
        seen.add(url)
        soup=BeautifulSoup(meta.get('body','').replace('&#64;','@'),'html.parser')
        h1=soup.find('h1'); title=meta.get('title') or (clean_text(h1.get_text(' ',strip=True)) if h1 else url)
        heads=[clean_text(x.get_text(' ',strip=True)) for x in soup.find_all(['h2','h3'])]
        text=clean_text(soup.get_text(' ',strip=True))
        docs.append({'u':url,'t':title,'h':heads[:40],'x':text[:15000]})
    docs.sort(key=lambda d: d['u'])
    data=json.dumps({'version':1,'docs':docs}, ensure_ascii=False, separators=(',',':'))
    write_text(PUBLIC/'search-index.json', data)
    return {'docs':len(docs),'index_bytes':len(data.encode()),'seconds':round(time.perf_counter()-t0,3)}

if __name__ == '__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--mdoc-dir', default=str(ROOT/'source'/'mdoc'))
    ap.add_argument('--stage', default='all', choices=['all','extract','assets','search'])
    args=ap.parse_args()
    out={}
    if args.stage in ('all','extract'): out['extract']=extract(Path(args.mdoc_dir))
    if args.stage in ('all','assets'): out['assets']=assets()
    if args.stage in ('all','search'): out['search']=search()
    print(json.dumps({'mode':MODE, **out}, indent=2))
