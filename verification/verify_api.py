#!/usr/bin/env python3
"""Independent Doxygen XML vs rendered API verification + negative controls."""
from __future__ import annotations
import argparse, json, os, re, shutil, sys, time, html
from pathlib import Path
import xml.etree.ElementTree as ET
from bs4 import BeautifulSoup

def norm(s): return re.sub(r'\s+', ' ', html.unescape(s or '')).strip()

def xml_expected(xml_dir: Path):
    compounds = {}; members = {}
    for p in sorted(xml_dir.glob('*.xml')):
        if p.name in ('index.xml','Doxyfile.xml'): continue
        try: root = ET.parse(p).getroot()
        except Exception: continue
        for cd in root.findall('compounddef'):
            cid = cd.get('id','') or p.stem
            kind = cd.get('kind',''); name = (cd.findtext('compoundname') or '').strip()
            mems = []
            for m in cd.findall('.//memberdef'):
                mid = m.get('id',''); mk = m.get('kind',''); mn = m.findtext('name','') or ''
                defn = (m.findtext('definition') or '').strip(); args = (m.findtext('argsstring') or '').strip()
                typ = (m.findtext('type') or '').strip()
                if defn: sig = defn + (' ' + args if args else '')
                elif args: sig = (typ + ' ' + mn + ' ' + args).strip()
                else: sig = (typ + ' ' + mn).strip()
                brief = norm(''.join(m.find('briefdescription').itertext())) if m.find('briefdescription') is not None else ''
                mems.append({'id':mid,'kind':mk,'name':mn,'signature':norm(sig),'brief':brief})
                members[mid] = cid
            bases = [((b.text or '').strip(), b.get('refid','')) for b in cd.findall('basecompoundref')]
            basenames = [(b.text or '').strip() for b in cd.findall('basecompoundref')]
            compounds[cid] = {'kind':kind,'name':name,'members':mems,'bases':basenames,'base_refs':bases,'page': ('index' if cid=='indexpage' else cid)}
    return compounds, members

def verify_core(xml_dir: Path, out_dir: Path, prefix: str, check_docs=True, max_pages=None, only_compound=None):
    t0=time.perf_counter()
    expected, member_map = xml_expected(xml_dir)
    issues = []; checked_pages=0; checked_members=0; checked_signatures=0; docs_checked=0; docs_matches=0; base_checked=0
    ids_present = set()
    selected = [(cid, expected[cid]) for cid in ([only_compound] if only_compound else expected.keys())]
    for cid, exp in selected:
        route = exp['page']
        page = out_dir / prefix / (route + '.html')
        if not page.exists():
            issues.append({'type':'missing_page','compound':cid,'expected':str(page.relative_to(out_dir))}); continue
        checked_pages += 1
        soup = BeautifulSoup(page.read_text(encoding='utf-8', errors='replace'), 'lxml')
        # collect member articles
        arts = {}
        for art in soup.select('article.member'):
            aid = art.get('id','')
            if aid: arts.setdefault(aid, []).append(art)
        # expected member ids and signature / brief
        for m in exp['members']:
            checked_members += 1
            art_list = arts.get(m['id'])
            if not art_list:
                issues.append({'type':'missing_member','compound':cid,'member':m['id'],'name':m['name']}); continue
            if m['id']:
                sig_ok=False
                for art in art_list:
                    sigel = art.select_one('.member-signature')
                    got_sig = norm(sigel.get_text(' ', strip=True)) if sigel else ''
                    if re.sub(r'\s+','',got_sig) == re.sub(r'\s+','',m['signature']): sig_ok=True; break
                if not sig_ok:
                    art=art_list[0]; sigel=art.select_one('.member-signature'); got_sig=norm(sigel.get_text(' ', strip=True)) if sigel else ''
                    issues.append({'type':'signature_mismatch','compound':cid,'member':m['id'],'name':m['name'],'expected':m['signature'][:200],'got':got_sig[:200]})
                checked_signatures += 1
            if check_docs and m['brief']:
                docs_checked += 1
                probe = re.sub(r'\s+',' ',m['brief'])[:60]
                matched=False; checked_texts=[]
                for art in art_list:
                    txt = norm(art.get_text(' ', strip=True)); checked_texts.append(txt)
                    if probe.lower() in txt.lower() or re.sub(r'\s+','',probe).lower() in re.sub(r'\s+','',txt).lower(): matched=True; break
                if matched: docs_matches += 1
                else: issues.append({'type':'missing_doc_comment','compound':cid,'member':m['id'],'name':m['name'],'brief':probe})
        # inheritance links
        page_html = page.read_text(encoding='utf-8', errors='replace')
        for bname, bref in exp['base_refs']:
            base_checked += 1
            if bref and (f'href="{bref}.html"' not in page_html):
                issues.append({'type':'missing_base_ref','compound':cid,'base':bname,'ref':bref})
        # member names not found as extra unexpected ids are okay (none expected)
        if max_pages and checked_pages >= max_pages: break
    # index pages present
    if not only_compound:
        idx_pages=['annotated','classes','namespaces','files','modules','pages','hierarchy']
        for ip in idx_pages:
            if not (out_dir/prefix/(ip+'.html')).exists():
                issues.append({'type':'missing_index','page':f'{prefix}/{ip}.html'})
    # link integrity across API compound/index pages (internal html links only)
    broken=0; links_checked=0; anchors_checked=0
    # cache ids per target on demand
    idcache={}
    def ids_for(path: Path):
        if path in idcache: return idcache[path]
        try:
            ss=BeautifulSoup(path.read_text(encoding='utf-8',errors='replace'),'lxml')
            ids={e.get('id') for e in ss.find_all(id=True)} | {a.get('name') for a in ss.find_all('a', attrs={'name':True})}
        except Exception: ids=set()
        idcache[path]=ids; return ids
    link_files = [(out_dir/prefix/(expected[only_compound]['page']+'.html'))] if only_compound else list((out_dir/prefix).glob('*.html'))
    for p in link_files:
        try: s=BeautifulSoup(p.read_text(encoding='utf-8',errors='replace'),'lxml')
        except Exception: continue
        for a in s.select('a[href]'):
            href=a.get('href','')
            if not href or href.startswith(('http:','https:','mailto:','#','javascript:')): continue
            if '#' in href:
                pathpart,frag=href.split('#',1)
            else: pathpart,frag=href,''
            if not pathpart or not pathpart.endswith('.html'): continue
            target=(p.parent/pathpart).resolve() if not pathpart.startswith('/') else (out_dir/pathpart.lstrip('/')).resolve()
            if not target.exists():
                # root-relative links /docs/api etc when prefix nested are outside API dir; skip non-api
                if pathpart.startswith('/'): continue
                broken+=1
                if len(issues)<200: issues.append({'type':'broken_api_link','page':p.name,'href':href})
                continue
            links_checked+=1
            if frag:
                anchors_checked+=1
                if frag not in ids_for(target):
                    broken+=1
                    if len(issues)<200: issues.append({'type':'broken_api_anchor','page':p.name,'href':href})
    return {'pages_expected':len(expected) if not only_compound else 1,'pages_verified':checked_pages,'members_expected':(sum(len(v['members']) for v in expected.values()) if not only_compound else len(expected[only_compound]['members'])),'members_verified':checked_members,'signatures_verified':checked_signatures,'base_refs_checked':base_checked,'docs_checked':docs_checked,'docs_matches':docs_matches,'api_links_checked':links_checked,'api_anchors_checked':anchors_checked,'broken_links':broken,'issues_count':len(issues),'issues_sample':issues[:20],'seconds':round(time.perf_counter()-t0,3)}

def hardlink_copy(src: Path, dst: Path):
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(src, dst, copy_function=os.link)

def negative_controls(xml_dir: Path, out_dir: Path, prefix: str, fixture_dir: Path):
    results=[]
    # choose a compact compound with members and a class page
    expected,_=xml_expected(xml_dir)
    # pick a class with moderate members
    cid,exp=sorted([(c,v) for c,v in expected.items() if v['kind'] in ('class','struct') and len(v['members'])>=2], key=lambda x: len(x[1]['members']))[0]
    page_rel=Path(prefix)/(exp['page']+'.html')
    page=(out_dir/page_rel)
    original=page.read_text(encoding='utf-8',errors='replace')
    def run_mutation(name, mutate):
        fx=fixture_dir/name
        hardlink_copy(out_dir,fx)
        target=fx/page_rel
        # break hardlink before mutating the fixture copy
        if target.exists(): target.unlink()
        target.write_text(original,encoding='utf-8')
        mutate(target, fx)
        res=verify_core(xml_dir,fx,prefix,check_docs=False,only_compound=cid)
        hits=[i for i in res['issues_sample'] if i['type'] in ('missing_member','signature_mismatch','missing_page','broken_api_link','broken_api_anchor')]
        results.append({'control':name,'clean_before':True,'detected':bool(hits),'issue_types':sorted({i['type'] for i in res['issues_sample']}),'issues_count':res['issues_count'],'sample':hits[:2]})
        shutil.rmtree(fx)
    mid=exp['members'][0]['id']; mname=exp['members'][0]['name']
    def m_missing(path, fx):
        s=path.read_text(); # remove member article id
        i=s.find(f'id="{mid}"')
        if i<0:
            # find first article
            i=s.find('<article class="member"')
            j=s.find('</article>', i)+len('</article>')
            path.write_text(s[:i]+s[j:])
        else:
            a=s.rfind('<article',0,i); b=s.find('</article>',i)+len('</article>')
            path.write_text(s[:a]+s[b:])
    run_mutation('missing_api_symbol', m_missing)
    def m_sig(path, fx):
        s=path.read_text(); s=s.replace('<pre class="member-signature"><code>', '<pre class="member-signature"><code>TAMPERED ', 1); path.write_text(s)
    run_mutation('incorrect_signature', m_sig)
    def m_missing_page(path, fx):
        path.unlink()
    run_mutation('missing_api_page', m_missing_page)
    def m_bad_anchor(path, fx):
        s=path.read_text(); s=s.replace('</main>', '<a href="index.html#definitely-missing-anchor">fixture bad anchor</a></main>',1); path.write_text(s)
    run_mutation('broken_anchor', m_bad_anchor)
    # clean verification after restoring (original output untouched)
    clean=verify_core(xml_dir,out_dir,prefix,check_docs=False,only_compound=cid)
    return results, clean['issues_count']==0

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--xml', required=True); ap.add_argument('--output', required=True)
    ap.add_argument('--prefix', required=True); ap.add_argument('--report', required=True)
    ap.add_argument('--fixture-dir', default='/tmp/nift-verify-fixtures')
    ap.add_argument('--skip-docs', action='store_true'); ap.add_argument('--skip-negative', action='store_true')
    args=ap.parse_args()
    Path(args.fixture_dir).mkdir(parents=True,exist_ok=True)
    core=verify_core(Path(args.xml), Path(args.output), args.prefix, check_docs=not args.skip_docs)
    rep={'core':core}
    if not args.skip_negative:
        neg,clean_ok=negative_controls(Path(args.xml), Path(args.output), args.prefix, Path(args.fixture_dir))
        rep['negative_controls']=neg; rep['clean_after_negative_controls']=clean_ok
    Path(args.report).parent.mkdir(parents=True,exist_ok=True)
    Path(args.report).write_text(json.dumps(rep, indent=2))
    print(json.dumps({k:(v if k!='negative_controls' else v) for k,v in rep.items() if k!='core'}, indent=2))
    print(json.dumps({k:v for k,v in core.items() if k not in ('issues_sample',)}, indent=2))

if __name__=='__main__': main()
