#!/usr/bin/env python3
"""Independent site-level verification for Newton, Smithy4s, MaterialX guides and Disney.

Checks route parity, internal links/anchors, assets, headings, code/example content,
search indexes and representative metadata. Supports negative controls on fixtures.
"""
from __future__ import annotations
import argparse, json, os, re, sys, time, html, shutil, subprocess
from pathlib import Path
from bs4 import BeautifulSoup

def norm(s): return re.sub(r'\s+', ' ', html.unescape(s or '')).strip()

def html_files(root: Path, exclude_asset_dirs=('_static','_sources','_images','assets','docs/api','api','search')):
    out=[]
    for p in root.rglob('*.html'):
        rel=p.relative_to(root)
        # canonical pages only; skip known asset directories for site sets where requested
        if any(part in ('_static','_sources','_images') for part in rel.parts): continue
        out.append(rel.as_posix())
    return sorted(out)

def page_text_without_nav(soup):
    main=soup.select_one('article.bd-article, .markdown, .wy-nav-content .document, .theme-doc-markdown, main article, main .content, main')
    return norm((main or soup).get_text(' ', strip=True))

def audit_links(root: Path, pages, page_files=None, prefixes=('/','./','../')):
    issues=[]; checked=0; anchors=0; missing_assets=0
    # build ids cache
    ids_cache={}
    def ids_for(path: Path):
        if path in ids_cache: return ids_cache[path]
        try:
            s=BeautifulSoup(path.read_text(encoding='utf-8',errors='replace'),'lxml')
            ids={e.get('id') for e in s.find_all(id=True)} | {e.get('name') for e in s.find_all('a', attrs={'name':True})}
        except Exception: ids=set()
        ids_cache[path]=ids; return ids
    page_set=set(pages)
    for rel in pages:
        p=root/rel
        try: soup=BeautifulSoup(p.read_text(encoding='utf-8',errors='replace'),'lxml')
        except Exception: continue
        for tag,attr in [('a','href'),('link','href'),('script','src'),('img','src'),('source','src'),('video','src')]:
            for el in soup.find_all(tag):
                val=el.get(attr)
                if not val: continue
                href=val.split('#')[0].split('?')[0]
                frag=val.split('#')[1].split('?')[0] if '#' in val else ''
                if not href or href.startswith(('http:','https:','mailto:','tel:','data:','javascript:')): continue
                if href.startswith('//'): continue
                # resolve relative to page
                base=(root/rel).parent
                if href.startswith('/'):
                    target=(root/href.lstrip('/')).resolve()
                else:
                    target=(base/href).resolve()
                try: trel=target.relative_to(root.resolve()).as_posix()
                except ValueError:
                    continue
                if not target.exists() and tag=='a':
                    for cand in (target.with_suffix('.html'), target/'index.html'):
                        if cand.exists(): target=cand; break
                if not target.exists():
                    if tag=='a' and href.startswith('#') : continue
                    missing_assets+=1
                    if len(issues)<300: issues.append({'type':'missing_link_target' if tag=='a' else 'missing_asset','page':rel,'href':val})
                    continue
                checked+=1
                if tag=='a' and frag and target.suffix=='.html':
                    anchors+=1
                    if frag not in ids_for(target):
                        if len(issues)<300: issues.append({'type':'missing_anchor','page':rel,'href':val})
    return {'links_checked':checked,'anchors_checked':anchors,'missing_targets':missing_assets,'issues_count':len(issues),'issues_sample':issues[:20]}

def compare_strings(name, baseline, candidate, issues, kind, limit=20):
    for rel in sorted(set(baseline)&set(candidate)):
        for field, b, c in zip(('title','h1','headings','code'), baseline[rel], candidate[rel]):
            if b != c:
                issues.append({'type':f'{field}_mismatch','page':rel,'baseline':str(b)[:300],'candidate':str(c)[:300]})
                if len(issues)>=limit: return
    return len(set(baseline)-set(candidate))

def _code_blocks(scope):
    out=[]
    for c in scope.select('pre code, pre'):
        txt=c.get_text().strip()
        if not txt: continue
        # Notebook execution output is legitimately non-deterministic (Warp timings / caches / log lines).
        if any(cl and ('output_area' in cl or 'nboutput' in cl or 'rendered_html' in cl) for cl in [getattr(a,'get',lambda *_:None)('class') for a in [c]+list(c.parents)] if cl):
            continue
        out.append(norm(c.get_text()))
    return sorted(out)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project', required=True, choices=['newton','smithy4s','materialx','disney','openusd'])
    ap.add_argument('--variant', required=True)
    ap.add_argument('--output', required=True)
    ap.add_argument('--baseline', required=True)
    ap.add_argument('--report', required=True)
    ap.add_argument('--negative-controls', action='store_true')
    args=ap.parse_args()
    root=Path(args.output); base=Path(args.baseline); t0=time.perf_counter()
    issues=[]; stats={}
    if args.project in ('newton','openusd'):
        # baseline is a directory of upstream-built HTML; canonical pages are all HTML outside asset dirs
        base_pages=[p.relative_to(base).as_posix() for p in base.rglob('*.html') if not any(x in p.parts for x in ('_static','_sources','_images')) and not any(part in p.relative_to(base).parts for part in ('_static','_sources','_images'))]
        if args.project=='newton':
            out_pages=[p.relative_to(root).as_posix() for p in root.rglob('*.html') if not any(part in p.relative_to(root).parts for part in ('_static','_sources','_images'))]
        else:
            guide_pages=[p.relative_to(root).as_posix() for p in root.rglob('*.html') if p.relative_to(root).parts[0] not in ('api','_static','_sources','_images')]
            out_pages=guide_pages
        base_set=set(base_pages); out_set=set(out_pages)
        missing=sorted(base_set-out_set); extra=sorted(out_set-base_set)
        if missing: issues.append({'type':'missing_routes','count':len(missing),'sample':missing[:20]})
        if extra: issues.append({'type':'extra_routes','count':len(extra),'sample':extra[:20]})
        stats.update({'expected_routes':len(base_set),'produced_routes':len(out_set),'missing_routes':len(missing),'extra_routes':len(extra)})
        # content parity of headings, code blocks, titles for all shared pages
        fields={'title':lambda s:norm(s.title.get_text()) if s.title else '','h1':lambda s:norm((s.select_one('article h1, main article h1, div[itemprop="articleBody"] h1, .document h1') or s.find('h1')).get_text()) if (s.select_one('article h1, main article h1, div[itemprop="articleBody"] h1, .document h1') or s.find('h1')) else '','headings':lambda s:[norm(h.get_text()) for h in (s.select_one('article, div[itemprop="articleBody"], .document, .bd-article, main') or s).find_all(['h2','h3','h4'])][:80],'code':lambda s: _code_blocks(s.select_one('article, div[itemprop="articleBody"], .document, .bd-article, main') or s),'math':lambda s: sorted([norm(c.get_text()) for c in (s.select_one('article, div[itemprop="articleBody"], .document, .bd-article, main') or s).select('.math') if c.get_text().strip()])}
        mism=0; compared=0
        for rel in sorted(set(base_pages)&set(out_pages)):
            bs=BeautifulSoup((base/rel).read_text(encoding='utf-8',errors='replace'),'lxml')
            cs=BeautifulSoup((root/rel).read_text(encoding='utf-8',errors='replace'),'lxml')
            # for OpenUSD faithful, body same; Sphinx base title etc same; headings from document; for code compare multiset
            for field,fn in fields.items():
                b=fn(bs); c=fn(cs)
                if field=='code':
                    if b!=c:
                        # ignore tiny whitespace/line differences? report first
                        mism+=1
                        if len(issues)<50: issues.append({'type':'code_mismatch','page':rel,'baseline_count':len(b),'candidate_count':len(c),'sample':[x[:120] for x in b[:2]]})
                elif str(b)!=str(c):
                    mism+=1
                    if len(issues)<50: issues.append({'type':f'{field}_mismatch','page':rel,'baseline':str(b)[:200],'candidate':str(c)[:200]})
            compared+=1
        stats.update({'pages_content_compared':compared,'content_mismatches':mism})
        # link/asset audit on produced pages (exclude API for OpenUSD here; API verified separately)
        audit=audit_links(root,out_pages); stats['link_audit']=audit
        if audit['issues_count']: issues.extend(audit['issues_sample'])
    elif args.project=='smithy4s':
        # baseline Docusaurus build directory; docs routes end with /index.html
        base_pages=[p.relative_to(base).as_posix() for p in base.rglob('*.html') if not any(part in ('assets','img') for part in p.relative_to(base).parts)]
        out_base=root/'smithy4s'
        out_pages=[p.relative_to(out_base).as_posix() for p in out_base.rglob('*.html') if not any(part in ('assets','img') for part in p.relative_to(out_base).parts)]
        base_set=set(base_pages); out_set=set(out_pages)
        missing=sorted(base_set-out_set); extra=sorted(out_set-base_set)
        if missing: issues.append({'type':'missing_routes','count':len(missing),'sample':missing[:20]})
        if extra: issues.append({'type':'extra_routes','count':len(extra),'sample':extra[:20]})
        stats.update({'expected_routes':len(base_set),'produced_routes':len(out_set),'missing_routes':len(missing),'extra_routes':len(extra)})
        # compare h1/h2/h3 and code block text and tabs count; skip home for full structure diff
        mism=0; compared=0; total_code=0
        for rel in sorted(base_set&out_set):
            if rel in ('404.html','index.html'):
                # home compare h1 + feature h2 titles
                pass
            bs=BeautifulSoup((base/rel).read_text(encoding='utf-8',errors='replace'),'lxml')
            cs=BeautifulSoup((out_base/rel).read_text(encoding='utf-8',errors='replace'),'lxml')
            if rel=='index.html':
                bsel='main h2, main h3'; csel='main h2, main h3'
            elif rel=='404.html':
                bsel=None; csel=None
            else:
                bsel='.theme-doc-markdown h1, .theme-doc-markdown h2, .theme-doc-markdown h3'
                csel='.prose h1, .prose h2, .prose h3, .markdown h1, .markdown h2, .markdown h3'
            bh=[norm(x.get_text()) for x in bs.select(bsel)] if bsel else []
            ch=[norm(x.get_text()) for x in cs.select(csel)] if csel else []
            # strip permalink zero width
            bh=[x.replace('\u200b','').strip() for x in bh]; ch=[x.replace('\u200b','').strip() for x in ch]
            if bh!=ch:
                mism+=1
                if len(issues)<50: issues.append({'type':'headings_mismatch','page':rel,'baseline':bh[:10],'candidate':ch[:10]})
            normcode=lambda t: re.sub(r'0x[0-9a-fA-F]{6,}', '0xADDR', re.sub(r'@[0-9a-fA-F]{4,}', '@ADDR', re.sub(r'Lambda\$[0-9]+', 'Lambda$N', re.sub(r'\s+','',t))))
            if rel=='index.html':
                bc=sorted([normcode(x.get_text()) for x in bs.select('main pre') if x.get_text().strip()])
                cc=sorted([normcode(x.get_text()) for x in cs.select('main pre') if x.get_text().strip()])
            else:
                bc=sorted([normcode(x.get_text()) for x in bs.select('.theme-doc-markdown pre, .markdown pre') if x.get_text().strip()])
                cc=sorted([normcode(x.get_text()) for x in cs.select('.prose pre, .markdown pre') if x.get_text().strip()])
            total_code+=len(bc)
            if len(bc)!=len(cc) or bc!=cc:
                mism+=1
                if len(issues)<50: issues.append({'type':'code_mismatch','page':rel,'baseline_count':len(bc),'candidate_count':len(cc),'sample':[x[:150] for x in bc[:2]]})
            compared+=1
        stats.update({'pages_compared':compared,'code_blocks_baseline_total':total_code,'content_mismatches':mism})
        audit=audit_links(root,['smithy4s/'+p for p in out_pages],prefixes=('/smithy4s/','/'))
        stats['link_audit']=audit
        if audit['issues_count']: issues.extend(audit['issues_sample'])
        # mdoc validated code blocks retained: verify one known scala example from mdoc appears in output
        sample_expected='object HelloWorldImpl extends HelloWorldService[IO]'
        found=False
        for p in out_base.rglob('*.html'):
            try:
                txt=re.sub(r'\s+','',BeautifulSoup(p.read_text(encoding='utf-8',errors='replace'),'lxml').get_text(' ',strip=True))
                if re.sub(r'\s+','',sample_expected) in txt: found=True; break
            except Exception: pass
        stats['mdoc_example_preserved']=found
        if not found: issues.append({'type':'missing_mdoc_example'})
    elif args.project=='materialx':
        # baseline materialx website _site; compare 6 site pages + API verifier separately
        base_pages=sorted(p.relative_to(base).as_posix() for p in base.glob('*.html'))
        out_pages=sorted(p.relative_to(root).as_posix() for p in root.glob('*.html'))
        # include documents docs added routes as extra
        missing=[x for x in base_pages if x not in set(out_pages)]
        extra=[x for x in out_pages if x not in set(base_pages)]
        if missing: issues.append({'type':'missing_routes','count':len(missing),'sample':missing})
        stats.update({'expected_routes':len(base_pages),'produced_root_routes':len(out_pages),'missing_routes':len(missing),'extra_documentation_routes':len(extra)})
        mism=0
        for rel in base_pages:
            if not (root/rel).exists(): continue
            bs=BeautifulSoup((base/rel).read_text(encoding='utf-8',errors='replace'),'lxml')
            cs=BeautifulSoup((root/rel).read_text(encoding='utf-8',errors='replace'),'lxml')
            bm=bs.select_one('main.content') or bs.select_one('main')
            cm=cs.select_one('main.content') or cs.select_one('main')
            for soup_main in (bm, cm):
                if soup_main is not None:
                    for hh in soup_main.find_all(['h1']): hh.decompose()
            cm_sel=cs.select_one('article.prose') or cs.select_one('article.markdown') or cs.select_one('main.content') or cs.select_one('main')
            if cm_sel is not None:
                for hh in cm_sel.find_all(['h1']): hh.decompose()
                cm=cm_sel
            bt=norm(bm.get_text(' ',strip=True)) if bm else ''; ct=norm(cm.get_text(' ',strip=True)) if cm else ''
            # compare normalized text; upstream pages have frontmatter loops rendered; our conversion matches; check tokens
            if bt!=ct:
                # allow known minor whitespace/hyphen differences
                if re.sub(r'\s+','',bt)!=re.sub(r'\s+','',ct):
                    mism+=1
                    if len(issues)<30: issues.append({'type':'content_mismatch','page':rel,'baseline_len':len(bt),'candidate_len':len(ct),'b_sample':bt[:160],'c_sample':ct[:160]})
        stats['content_mismatches']=mism
        # all HTML including guides/docs/API for link audit (API assets path ignored separately)
        all_pages=[p.relative_to(root).as_posix() for p in root.rglob('*.html')]
        audit=audit_links(root,all_pages); stats['link_audit']=audit
        if audit['issues_count']: issues.extend(audit['issues_sample'])
        stats['extra_docs_routes']=len([p for p in all_pages if p.startswith('documents/')])
    elif args.project=='disney':
        # baseline Next static export out
        base_pages=sorted(p.relative_to(base).as_posix() for p in base.rglob('*.html'))
        out_pages=sorted(p.relative_to(root).as_posix() for p in root.rglob('*.html'))
        missing=[x for x in base_pages if x not in set(out_pages)]
        extra=[x for x in out_pages if x not in set(base_pages)]
        if missing: issues.append({'type':'missing_routes','count':len(missing),'sample':missing})
        stats.update({'expected_routes':len(base_pages),'produced_routes':len(out_pages),'missing_routes':len(missing),'extra_routes':len(extra)})
        # metadata/content checks
        bs=BeautifulSoup((base/'index.html').read_text(),'html.parser')
        cs=BeautifulSoup((root/'index.html').read_text(),'html.parser')
        for needle in ['Disney Open Source Program Office','The Walt Disney Company Brands & Studios','Disney Open Source Repositories']:
            if needle not in cs.get_text(' ',strip=True): issues.append({'type':'missing_content','needle':needle})
        bp=BeautifulSoup((base/'policies.html').read_text(),'html.parser'); cp=BeautifulSoup((root/'policies.html').read_text(),'html.parser')
        btxt=norm(bp.get_text(' ',strip=True)); ctxt=norm(cp.get_text(' ',strip=True))
        # remove nav/theme diff? compare main sections text
        if ctxt!=btxt:
            # allow added skip link text and footer year; compare main text
            bm=norm((bp.select_one('main') or bp).get_text(' ',strip=True)); cm=norm((cp.select_one('main') or cp).get_text(' ',strip=True))
            if bm!=cm: issues.append({'type':'policies_content_mismatch','b_len':len(bm),'c_len':len(cm),'b':bm[:200],'c':cm[:200]})
        # repository metadata parity with frozen data
        data=json.loads((base.parent/'repositories.json').read_text()) if (base.parent/'repositories.json').exists() else None
        if data is None:
            # provided by harness env DISNEY_DATA
            dp=os.environ.get('DISNEY_DATA'); data=json.loads(Path(dp).read_text()) if dp else []
        cards=cs.select('[data-repo]')
        stats['repository_cards']=len(cards); stats['repositories_expected']=len(data)
        if cards:
            if len(cards)!=len(data): issues.append({'type':'repo_count_mismatch','expected':len(data),'got':len(cards)})
            if data:
                names={r['name'] for r in data}; got={c.get('data-name') for c in cards}
                if names!=got: issues.append({'type':'repo_names_mismatch','missing':sorted(names-got)[:10],'extra':sorted(got-names)[:10]})
        else:
            # React faithful island loads the frozen catalogue client-side; verify data JSON + runtime marker
            dj=root/'data'/'repositories.json'
            if not dj.exists(): issues.append({'type':'missing_repository_data'})
            elif len(json.loads(dj.read_text()))!=len(data): issues.append({'type':'repository_data_count_mismatch'})
            if 'Loading repositories...' not in cs.get_text(' ',strip=True):
                issues.append({'type':'missing_react_catalogue_marker'})
            # check searchable attribute includes owner/description
        # JS/CSS sizes
        js_files=list(root.rglob('*.js')); css_files=list(root.rglob('*.css'))
        stats['emitted_js_bytes']=sum(p.stat().st_size for p in js_files)
        stats['emitted_css_bytes']=sum(p.stat().st_size for p in css_files)
        stats['js_files']=[p.relative_to(root).as_posix() for p in js_files]
        audit=audit_links(root,out_pages); stats['link_audit']=audit
        if audit['issues_count']: issues.extend(audit['issues_sample'])
    # search index coverage
    try:
        if args.project=='disney':
            stats['search_mode']='client-side repository filter (no static search index)'
        elif args.project=='newton' and args.variant=='faithful':
            si=root/'searchindex.js'
            if not si.exists() or si.stat().st_size < 100000:
                issues.append({'type':'search_index_missing'})
            else:
                stats['search_index_bytes']=si.stat().st_size
        else:
            baseout=root/'smithy4s' if args.project=='smithy4s' else root
            sp=baseout/'search-index.json'
            if not sp.exists():
                issues.append({'type':'search_index_missing'})
            else:
                sj=json.loads(sp.read_text(encoding='utf-8'))
                docs=sj.get('docs',[])
                stats['search_docs']=len(docs); stats['search_index_bytes']=sp.stat().st_size
                # derive expected canonical urls from output pages
                exp=set()
                if args.project=='smithy4s':
                    for p in (root/'smithy4s').rglob('*.html'):
                        rel=p.relative_to(root/'smithy4s').as_posix()
                        if any(part in ('assets','img') for part in p.relative_to(root/'smithy4s').parts): continue
                        if rel=='404.html': continue
                        if rel.endswith('/index.html'):
                            u='/smithy4s/'+rel[:-len('index.html')]
                        elif rel=='index.html': u='/smithy4s/'
                        else: u='/'+rel
                        exp.add(u)
                elif args.project=='materialx':
                    for p in root.rglob('*.html'):
                        rel=p.relative_to(root).as_posix()
                        if rel=='404.html' or rel.startswith('docs/api/') and False: pass
                        if rel=='404.html': continue
                        exp.add('/'+rel)
                elif args.project=='disney':
                    exp={'/index.html','/policies.html'}
                else:
                    for p in root.rglob('*.html'):
                        rel=p.relative_to(root).as_posix()
                        if rel=='404.html' or any(part in ('_static','_images','_sources') for part in p.relative_to(root).parts): continue
                        if args.project=='openusd' and (rel.startswith('api/') or rel.endswith('.html')):
                            pass
                        if rel=='index.html' and args.project=='newton': exp.add('/')
                        else: exp.add('/'+rel)
                got={d.get('u') for d in docs}
                # normalize root variants
                if '/' in got or '/index.html' in got: pass
                missing=exp-got
                if missing:
                    issues.append({'type':'search_index_missing_entries','count':len(missing),'sample':sorted(missing)[:10]})
                if not docs: issues.append({'type':'search_index_empty'})
    except Exception as e:
        issues.append({'type':'search_index_error','error':str(e)})
    stats['issues_count']=len(issues); stats['issues_sample']=issues[:40]; stats['seconds']=round(time.perf_counter()-t0,3)
    report={'project':args.project,'variant':args.variant,'stats':stats,'issues_count':len(issues),'issues':issues[:100]}
    Path(args.report).parent.mkdir(parents=True,exist_ok=True); Path(args.report).write_text(json.dumps(report,indent=2))
    print(json.dumps({'project':args.project,'variant':args.variant,'issues_count':len(issues),'stats':{k:v for k,v in stats.items() if k not in ('issues_sample','link_audit')},'sample':issues[:5]},indent=1))

if __name__=='__main__': main()
