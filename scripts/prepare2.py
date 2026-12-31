#!/usr/bin/env python3
"""Source-native, incremental Smithy4s preparation (Round 2).

Ordinary authored Markdown/MDX is rendered directly from source/raw. Documents
with executable mdoc blocks reuse the validated compiled cache source/mdoc;
prose-only edits reuse cached compiled fences without invoking mdoc. Changes to
executable blocks make the cache stale and require the selective mdoc adapter.
"""
from __future__ import annotations
import argparse, json, os, re, shutil, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from r2lib import read_json, write_json_if_changed, write_text_if_changed, write_bytes_if_changed, load_manifest, save_manifest, sha256_file, sha256_bytes

ROOT = Path(__file__).resolve().parents[1]
MODE = json.loads((ROOT/'mode.json').read_text()).get('mode','faithful') if (ROOT/'mode.json').exists() else 'faithful'
PUBLIC = ROOT/'public'/'smithy4s'; GEN = ROOT/'generated'; CONTENT = ROOT/'content'
BASE = '/smithy4s'
MDOC_RE = re.compile(r'\bmdoc(?:[: ]|$)|scala mdoc')
FENCE_RE = re.compile(r'(?ms)^[ \t]*(?:```|~~~)[^\n]*\n.*?^[ \t]*(?:```|~~~)[ \t]*$', re.M)

_RENDER_CONV = None

def _smithy_render_init(mdoc_dir):
    global _RENDER_CONV
    import prepare_round1 as r1
    _RENDER_CONV = r1.Converter(Path(mdoc_dir))

def _smithy_render_one(item):
    rel, body, meta = item
    import prepare_round1 as r1
    conv = _RENDER_CONV
    conv.slug_counts = {}
    conv.image_copies = {}
    html, toc = conv.render(body, Path(rel))
    _soup = r1.BeautifulSoup(html, 'html.parser')
    if _soup.find('h1') is None:
        _title = meta.get('title') or ''
        if _title:
            _h = r1.BeautifulSoup(f'<h1>{r1.html_escape_title(_title)}</h1>', 'html.parser')
            html = str(_h) + html
    if _soup.select_one('.footnote') is not None and not any(r1.clean_text(h.get_text(' ',strip=True))=='Footnotes' for h in _soup.find_all('h2')):
        html = html + '<h2 id="footnotes">Footnotes</h2>'
    route = r1.doc_route_for_path(Path(rel))
    h = r1.BeautifulSoup(html, 'html.parser').find(['h1','h2'])
    title = meta.get('title') or (r1.clean_text(h.get_text(' ', strip=True)) if h else Path(rel).stem)
    label = meta.get('sidebar_label') or title
    ptag = r1.BeautifulSoup(html, 'html.parser').find('p')
    desc = r1.clean_text(ptag.get_text(' ', strip=True))[:240] if ptag else ''
    name = route[len(BASE)+1:]
    rec = {'name': name, 'url': route, 'title': title, 'label': label, 'description': desc, 'toc': toc,
           'canonical': 'https://disneystreaming.github.io' + route, 'source': rel, 'body': html}
    return rel, route, rec, dict(conv.image_copies)

def mdoc_variables():
    specs = ROOT/'source'/'specs'
    try:
        service_spec = (specs/'exampleServiceProduct.smithy').read_text(encoding='utf-8').strip()
    except Exception:
        service_spec = ''
    try:
        weather_spec = (specs/'weather-docs.smithy').read_text(encoding='utf-8').strip()
    except Exception:
        weather_spec = ''
    return {
        'VERSION': '0.19.0', 'SCALA_VERSION': '2.13.18', 'HTTP4S_VERSION': '0.23.39',
        'GITHUB_BRANCH_URL': 'https://github.com/disneystreaming/smithy4s/tree/series/0.17/',
        'SERVICE_PRODUCT_SPEC': service_spec, 'WEATHER_SERVICE_SPEC': weather_spec,
    }

def substitute_vars(raw: str) -> str:
    out = raw
    for k, v in mdoc_variables().items():
        out = out.replace('@' + k + '@', v)
    return out


def split_fences(text: str):
    parts = []; pos = 0
    for m in FENCE_RE.finditer(text):
        if m.start() > pos: parts.append(('prose', text[pos:m.start()]))
        parts.append(('fence', m.group(0)))
        pos = m.end()
    if pos < len(text): parts.append(('prose', text[pos:]))
    return parts

def splice_compiled(raw: str, compiled: str):
    rp = split_fences(raw); cp = split_fences(compiled)
    rf = [x[1] for x in rp if x[0] == 'fence']; cf = [x[1] for x in cp if x[0] == 'fence']
    if len(rf) != len(cf): return None
    out = []; ci = 0
    for kind, val in rp:
        if kind == 'fence':
            out.append(cf[ci]); ci += 1
        else:
            out.append(val)
    return ''.join(out)

def fence_hashes(text: str):
    return sorted(sha256_bytes(x[1].encode('utf-8')) for x in split_fences(text) if x[0] == 'fence')

def incremental_extract(r1, mdoc_dir: Path, docs: dict, changed_docs: list, nav_changed: bool, assets_changed: bool):
    t0 = time.perf_counter(); conv = r1.Converter(mdoc_dir)
    routes_root = GEN/'routes'
    def route_for(rel): return r1.doc_route_for_path(Path(rel))
    def route_file(route): return routes_root/(route[len(BASE)+1:])/'index.json'
    all_docs = []
    render_all = assets_changed
    pending_render = []
    parsed_docs = {}
    for rel in sorted(docs):
        raw_text = docs[rel]['text']; meta, body = r1.parse_frontmatter(raw_text)
        parsed_docs[rel] = (meta, body)
        route = route_for(rel); rf = route_file(route)
        existing = None if (render_all or rel in changed_docs) else read_json(rf)
        if existing is None:
            pending_render.append((rel, body, meta))
    rendered = {}
    render_jobs = int(os.environ.get('SMITHY_RENDER_JOBS', str(min(8, os.cpu_count() or 1))))
    use_parallel = len(pending_render) > 8 and render_jobs > 1
    if use_parallel:
        import multiprocessing as mp
        with mp.get_context('fork').Pool(processes=min(render_jobs, len(pending_render)), initializer=_smithy_render_init, initargs=(str(mdoc_dir),)) as pool:
            for rel, route, rec, images in pool.imap(_smithy_render_one, pending_render, chunksize=2):
                rendered[rel] = (route, rec, images)
    merged_images = {}
    for rel in sorted(docs):
        meta, body = parsed_docs[rel]
        route = route_for(rel); rf = route_file(route)
        existing = None if (render_all or rel in changed_docs) else read_json(rf)
        if existing is None:
            if use_parallel:
                _route, rec, images = rendered[rel]
                merged_images.update(images)
                write_json_if_changed(rf, rec, compact=True)
                existing = {'title': rec['title'], 'label': rec['label']}
            else:
                conv.slug_counts = {}; conv.image_copies = {}
                html, toc = conv.render(body, Path(rel))
                merged_images.update(conv.image_copies)
                _soup = r1.BeautifulSoup(html, 'html.parser')
                if _soup.find('h1') is None:
                    _title = meta.get('title') or ''
                    if _title:
                        _h = r1.BeautifulSoup(f'<h1>{r1.html_escape_title(_title)}</h1>', 'html.parser')
                        html = str(_h) + html
                if _soup.select_one('.footnote') is not None and not any(r1.clean_text(h.get_text(' ',strip=True))=='Footnotes' for h in _soup.find_all('h2')):
                    html = html + '<h2 id="footnotes">Footnotes</h2>'
                h = r1.BeautifulSoup(html, 'html.parser').find(['h1','h2'])
                title = meta.get('title') or (r1.clean_text(h.get_text(' ', strip=True)) if h else Path(rel).stem)
                label = meta.get('sidebar_label') or title
                ptag = r1.BeautifulSoup(html, 'html.parser').find('p')
                desc = r1.clean_text(ptag.get_text(' ', strip=True))[:240] if ptag else ''
                name = route[len(BASE)+1:]
                rec = {'name': name, 'url': route, 'title': title, 'label': label, 'description': desc, 'toc': toc,
                       'canonical': 'https://disneystreaming.github.io' + route, 'source': rel, 'body': html}
                write_json_if_changed(rf, rec, compact=True)
                existing = {'title': title, 'label': label}
        all_docs.append((rel, route, existing))
    # Copy images referenced by rendered docs.
    for dest_rel, src in merged_images.items():
        write_bytes_if_changed(PUBLIC/dest_rel, Path(src).read_bytes())
    def build_dir(dirpath: Path):
        entries = []
        if not dirpath.exists(): return entries
        for child in sorted(dirpath.iterdir(), key=lambda x: r1.sort_key(x.name)):
            if child.is_dir():
                if child.name == 'images': continue
                cat = {}
                catfile = child/'_category_.json'
                if catfile.exists():
                    try: cat = json.loads(catfile.read_text())
                    except Exception: pass
                entries.append({'type':'category','label':cat.get('label',r1.strip_num(child.name)),'key':r1.sort_key(child.name),'items':build_dir(child)})
            elif child.suffix in ('.md','.mdx'):
                rel = child.relative_to(mdoc_dir).as_posix(); route = route_for(rel)
                match = next((m for r,_,m in all_docs if r == rel), {})
                title = (match or {}).get('label') or (match or {}).get('title') or Path(rel).stem
                entries.append({'type':'link','title':title,'url':route,'source':rel,'key':r1.sort_key(child.name)})
        entries.sort(key=lambda e: e['key'])
        for e in entries: e.pop('key', None)
        return entries
    sidebar = build_dir(mdoc_dir)
    sidebar_text = json.dumps(sidebar, ensure_ascii=False, indent=1)
    write_text_if_changed(ROOT/'data'/'sidebar.json', sidebar_text)
    if MODE == 'agent': write_text_if_changed(PUBLIC/'data'/'sidebar.json', sidebar_text)
    # home + 404
    home_samples = ROOT/'upstream'/'home'
    def code_file(name, lang):
        text = (home_samples/name).read_text(encoding='utf-8').rstrip('\n')
        try:
            from pygments.formatters import HtmlFormatter
            from pygments import highlight
            from pygments.lexers import get_lexer_by_name
            return highlight(text, get_lexer_by_name(lang), HtmlFormatter(nowrap=True))
        except Exception:
            return f'<pre>{text}</pre>'
    features = [
        ('1. Define API Contract','smithy','HelloWorld.smithy','Start by defining your API in <b>Smithy</b>, a concise, readable, language-agnostic format.<br><br>Smithy is <b>protocol-agnostic</b>, which means that you can use it to describe operations regardless of serialisation/transport.<br><br>Smithy provides core semantics to define data types, operations and services. It also provides a powerful and extensible annotation mechanism, called <b>traits</b> to tie those definitions to <b>protocols</b> or validation rules.<br><br>Smithy comes with a standard library of protocol-related traits (http/json/xml).'),
        ('2. Implement Generated Interface','scala','HelloWorldImpl.scala','<b>Smithy4s</b> uses the Smithy model you define to generate Scala code, including an interface that represents the service. This interface contains one method per service operation.'),
        ('3. Transform Into HttpRoutes','scala','HelloWorldRoutes.scala','Passing your service implementation to the SimpleRestJsonBuilder gives you an HttpRoutes instance that handles HTTP routing and JSON serialization/deserialization.'),
    ]
    feat_html = ''.join(f'<div class="home-feature"><div class="home-copy"><h2>{t}</h2><p>{d}</p></div><div class="home-code"><div class="highlight"><pre><code class="language-{lang}">{code_file(fn,lang)}</code></pre></div></div></div>' for t,lang,fn,d in features)
    home_html = f'<section class="home-hero"><div class="container"><div class="home-logo-row"><img src="{BASE}/img/logo.svg" alt="" width="88" height="88"><h1>{r1.SITE_TITLE}</h1></div><p class="home-tagline">{r1.TAGLINE}</p><a class="button button--secondary button--lg" href="{BASE}/docs/overview/intro/">Get Started</a></div></section><section class="home-features"><div class="container">{feat_html}</div></section>'
    home_meta = {'name':'/','url':BASE+'/','title':r1.SITE_TITLE,'description':'smithy4s is a framework for generating Scala code from Smithy files','toc':[],'canonical':'https://disneystreaming.github.io/smithy4s/','source':'','prev':False,'next':False,'body':home_html.replace('@', '&#64;')}
    write_json_if_changed(routes_root/'index.json', home_meta, compact=True)
    notfound_html = f'<div class="notfound"><h1>Page Not Found</h1><p>The page you are looking for does not exist.</p><p><a href="{BASE}/">Return home</a></p></div>'
    nf_rec = {'name':'404','url':BASE+'/404.html','title':'404','description':'Page not found','toc':[],'canonical':'https://disneystreaming.github.io/smithy4s/404.html','source':'','prev':False,'next':False,'body':notfound_html.replace('@', '&#64;')}
    write_json_if_changed(routes_root/'404.json', nf_rec, compact=True)
    write_json_if_changed(routes_root/'404index.json', nf_rec, compact=True)
    # prev/next: cheap comparison, write only changed
    flat = []
    def flatten(entries):
        for e in entries:
            if e['type'] == 'link': flat.append(e)
            else: flatten(e['items'])
    flatten(sidebar)
    for i, item in enumerate(flat):
        rf = route_file(item['url']); rec = read_json(rf)
        if not rec: continue
        rec['prev'] = {'title': flat[i-1].get('title',''), 'url': flat[i-1].get('url','')} if i > 0 else None
        rec['next'] = {'title': flat[i+1].get('title',''), 'url': flat[i+1].get('url','')} if i+1 < len(flat) else None
        write_json_if_changed(rf, rec, compact=True)
    tracked = [{'name':'/','title':r1.SITE_TITLE,'template':('templates/home.html' if MODE=='faithful' else 'templates/template.html')}]
    for rel in sorted(docs):
        route = route_for(rel); rf = route_file(route); meta = read_json(rf, {})
        name = route[len(BASE)+1:]
        tracked.append({'name': name, 'title': meta.get('title', Path(rel).stem), 'template': 'templates/template.html'})
    tracked.append({'name':'404','title':'404','template':'templates/template.html'})
    write_json_if_changed(ROOT/'.nift'/'tracked.json', {'tracked': tracked})
    write_json_if_changed(GEN/'stats.json', {'docs': len(docs), 'pages': len(tracked), 'sidebar_top': len(sidebar)})
    return {'docs': len(docs), 'rendered': len(docs) if render_all else len(changed_docs), 'seconds': round(time.perf_counter()-t0, 3)}

def prepare(source_dir=None, compiled_dir=None, manifest=None, selective_mdoc=False, mdoc_upstream=None, mdoc_sbt='sbt'):
    raw_root = Path(source_dir or ROOT/'source'/'raw')
    comp_root = Path(compiled_dir or ROOT/'source'/'mdoc')
    manifest = load_manifest(ROOT) if manifest is None else manifest
    t0 = time.perf_counter()
    prev = manifest.get('docs', {})
    docs = {}; needs_mdoc = {}; changed_docs = []
    old_files = list(manifest.get('files', prev.get('files', [])))
    md_files = sorted(p for p in raw_root.rglob('*') if p.is_file() and p.suffix in ('.md', '.mdx'))
    for p in md_files:
        rel = p.relative_to(raw_root).as_posix()
        raw = substitute_vars(p.read_text(encoding='utf-8'))
        comp_path = comp_root/rel
        compiled = comp_path.read_text(encoding='utf-8') if comp_path.exists() else None
        pe = prev.get(rel)
        raw_sha = sha256_bytes(raw.encode()); comp_sha = sha256_bytes(compiled.encode()) if compiled else None
        fh = fence_hashes(raw)
        if not MDOC_RE.search(raw):
            text = raw; kind = 'raw'; needs = False
        elif compiled is None:
            text = None; kind = 'missing-compiled'; needs = True
        else:
            compiled_refreshed = pe is not None and pe.get('comp_sha') not in (None, comp_sha)
            fences_same = pe is not None and pe.get('fence_hashes') == fh
            source_same = pe is not None and pe.get('raw_sha') == raw_sha
            spliced = splice_compiled(raw, compiled)
            if pe is None or compiled_refreshed:
                text = spliced if spliced is not None else compiled
                kind = 'compiled-spliced' if spliced is not None else 'compiled-cache'; needs = False
            elif source_same:
                text = spliced if spliced is not None else compiled
                kind = 'compiled-spliced' if spliced is not None else 'compiled-cache'; needs = False
            elif fences_same and spliced is not None:
                text = spliced; kind = 'compiled-spliced'; needs = False
            else:
                text = None; kind = 'needs-mdoc'; needs = True
        text_sha = sha256_bytes(text.encode()) if text is not None else None
        entry = {'raw_sha': raw_sha, 'comp_sha': comp_sha, 'text_sha': text_sha, 'kind': kind,
                 'needs_mdoc': needs, 'fence_hashes': fh, '_text': text}
        if needs:
            needs_mdoc[rel] = kind
        if text is not None and (not pe or pe.get('raw_sha') != raw_sha or pe.get('comp_sha') != comp_sha or pe.get('kind') != kind or pe.get('text_sha') != text_sha):
            changed_docs.append(rel)
        if text is not None: docs[rel] = entry
    current_files = set(docs.keys()); deleted_rel = sorted(set(old_files) - current_files)
    manifest_out = {}
    for rel, e in docs.items():
        ee = dict(e); ee.pop('_text', None); manifest_out[rel] = ee
    if needs_mdoc:
        if selective_mdoc and mdoc_upstream:
            import selective_mdoc as sm
            refresh = sm.refresh(raw_root, comp_root, Path(mdoc_upstream), sorted(needs_mdoc), sbt=mdoc_sbt)
            if not refresh.get('ok'):
                return {'error': 'mdoc-refresh-failed', 'needs_mdoc': needs_mdoc, 'mdoc_refresh': refresh, 'seconds': round(time.perf_counter()-t0, 3)}
            result = prepare(source_dir, compiled_dir, manifest, selective_mdoc=False)
            result['mdoc_refresh'] = refresh
            return result
        return {'error': 'mdoc-refresh-required', 'needs_mdoc': needs_mdoc, 'seconds': round(time.perf_counter()-t0, 3)}
    sidebar_sig = {p.relative_to(raw_root).as_posix(): (sha256_file(p) if p.name == '_category_.json' else 'page') for p in sorted(raw_root.rglob('*')) if p.is_file() and (p.suffix in ('.md','.mdx') or p.name == '_category_.json')}
    image_sig = {p.relative_to(raw_root).as_posix(): [p.stat().st_size, p.stat().st_mtime_ns] for p in raw_root.rglob('*') if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.svg','.gif','.webp')}
    routes_ok = (GEN/'routes').exists() and any((GEN/'routes').rglob('index.json')) and (ROOT/'data'/'sidebar.json').exists()
    need_extract = bool(changed_docs) or bool(deleted_rel) or not routes_ok or manifest.get('sidebar_sig') != sidebar_sig or manifest.get('image_sig') != image_sig
    out = {'changed_docs': changed_docs}
    if need_extract:
        import prepare_round1 as r1
        tmp = GEN/'prepared-source'
        if tmp.exists(): shutil.rmtree(tmp)
        tmp.mkdir(parents=True)
        texts = {}
        for rel, e in docs.items():
            texts[rel] = e['_text']
            dst = tmp/rel; dst.parent.mkdir(parents=True, exist_ok=True); dst.write_text(e['_text'], encoding='utf-8')
        for rel in sidebar_sig:
            if rel.endswith('_category_.json'):
                dst = tmp/rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(raw_root/rel, dst)
        for p in raw_root.rglob('*'):
            if p.is_file() and p.suffix.lower() in ('.png','.jpg','.jpeg','.svg','.gif','.webp'):
                rel = p.relative_to(raw_root).as_posix()
                if not (tmp/rel).exists():
                    dst = tmp/rel; dst.parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(p, dst)
        for rel, e in docs.items(): e['text'] = e.pop('_text')
        for rel in deleted_rel:
            route = r1.doc_route_for_path(Path(rel)); relroute = route[len(BASE)+1:]
            rf = GEN/'routes'/relroute/'index.json'
            if rf.exists(): rf.unlink()
            pub = PUBLIC/relroute/'index.html'
            if pub.exists(): pub.unlink()
            try:
                if pub.parent.exists() and not any(pub.parent.iterdir()): pub.parent.rmdir()
            except OSError: pass
        out['extract'] = incremental_extract(r1, tmp, docs, changed_docs, manifest.get('sidebar_sig') != sidebar_sig or bool(deleted_rel), manifest.get('image_sig') != image_sig)
        try: shutil.rmtree(tmp)
        except Exception: pass
    out['assets'] = sync_assets(manifest)
    out['search'] = update_search(manifest)
    out['track'] = {'tracked': len(read_json(ROOT/'.nift'/'tracked.json', {}).get('tracked', []))}
    manifest['docs'] = manifest_out; manifest['sidebar_sig'] = sidebar_sig; manifest['image_sig'] = image_sig; manifest['files'] = sorted(current_files)
    manifest.pop('needs_mdoc', None)
    save_manifest(ROOT, manifest)
    out['seconds'] = round(time.perf_counter()-t0, 3)
    return out

def sync_assets(manifest):
    t0=time.perf_counter(); prev=manifest.setdefault('assets', {}); copied=0; unchanged=0
    pairs=[]
    for d in ['img']:
        base=ROOT/'upstream'/d
        if base.exists():
            for p in base.rglob('*'):
                if p.is_file(): pairs.append((p, PUBLIC/d/p.relative_to(base)))
    if MODE=='faithful':
        p=ROOT/'upstream'/'theme'/'theme.css'
        if p.exists(): pairs.append((p, PUBLIC/'assets'/'theme'/'theme.css'))
    for src,dst in pairs:
        key=f'{src}->{dst.relative_to(ROOT).as_posix()}'; st=src.stat(); old=prev.get(key)
        if old and old.get('size')==st.st_size and old.get('mtime')==st.st_mtime_ns and dst.exists():
            unchanged+=1; continue
        data=src.read_bytes()
        if write_bytes_if_changed(dst,data): copied+=1
        else: unchanged+=1
        prev[key]={'size':st.st_size,'mtime':st.st_mtime_ns}
    return {'copied':copied,'unchanged':unchanged,'seconds':round(time.perf_counter()-t0,3)}


def update_search(manifest):
    t0 = time.perf_counter(); prev = manifest.setdefault('search', {})
    files = sorted((GEN/'routes').rglob('*.json'))
    sigs = {}; entries = {}; old_sigs = prev.get('sigs', {}); old_entries = prev.get('entries', {}); parsed = 0
    for p in files:
        rel = p.relative_to(GEN/'routes').as_posix(); st = p.stat(); sig = [st.st_size, st.st_mtime_ns]; sigs[rel] = sig
        if old_sigs.get(rel) == sig and rel in old_entries:
            entries[rel] = old_entries[rel]; continue
        try: meta = json.loads(p.read_text(encoding='utf-8'))
        except Exception: continue
        url = meta.get('url')
        if not url: continue
        parsed += 1
        body = meta.get('body','') or ''
        heads = [re.sub(r'\s+',' ', re.sub(r'<[^>]+>',' ', h)).strip() for h in re.findall(r'<h[23][^>]*>(.*?)</h[23]>', body, flags=re.S)]
        text = re.sub(r'\s+',' ', re.sub(r'<[^>]+>',' ', body)).strip()
        entries[rel] = {'u': url, 't': meta.get('title') or '', 'h': heads[:40], 'x': text[:15000]}
    docs = sorted(entries.values(), key=lambda d: d['u'])
    changed = entries != old_entries or not (PUBLIC/'search-index.json').exists()
    if changed:
        write_text_if_changed(PUBLIC/'search-index.json', json.dumps({'version':1,'docs':docs}, ensure_ascii=False, separators=(',',':')))
    prev['sigs'] = sigs; prev['entries'] = entries
    return {'docs': len(docs), 'parsed': parsed, 'changed': changed, 'seconds': round(time.perf_counter()-t0, 3)}

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--source-dir'); ap.add_argument('--compiled-dir')
    ap.add_argument('--selective-mdoc', action='store_true'); ap.add_argument('--mdoc-upstream'); ap.add_argument('--mdoc-sbt', default='sbt')
    a = ap.parse_args()
    res = prepare(a.source_dir, a.compiled_dir, selective_mdoc=a.selective_mdoc, mdoc_upstream=a.mdoc_upstream, mdoc_sbt=a.mdoc_sbt)
    print(json.dumps(res, indent=2))
    if 'error' in res: raise SystemExit(2)
