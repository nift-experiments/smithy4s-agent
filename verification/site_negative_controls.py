#!/usr/bin/env python3
"""Mutate temporary hardlink fixtures and prove site verification detects representative defects."""
from __future__ import annotations
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import verify_sites as vs

def hardlink_copy(src: Path, dst: Path):
    if dst.exists(): shutil.rmtree(dst)
    shutil.copytree(src, dst, copy_function=os.link)

def replace_file(path: Path, fn):
    text = path.read_text(encoding='utf-8', errors='replace')
    new = fn(text)
    path.unlink()
    path.write_text(new, encoding='utf-8')

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--project', required=True); ap.add_argument('--variant', required=True)
    ap.add_argument('--output', required=True); ap.add_argument('--baseline', required=True)
    ap.add_argument('--report', required=True); ap.add_argument('--fixture-root', default='/tmp/nift-site-neg')
    ap.add_argument('--env-data', default='')
    args=ap.parse_args()
    out=Path(args.output); base=Path(args.baseline); fxroot=Path(args.fixture_root)/f'{args.project}-{args.variant}'; fxroot.mkdir(parents=True, exist_ok=True)
    if args.env_data: os.environ['DISNEY_DATA']=args.env_data
    # choose pages/fixtures
    if args.project=='smithy4s':
        public_root=out; base_for_verify=out; page_rel=Path('smithy4s/docs/overview/intro/index.html'); search_rel=Path('smithy4s/search-index.json')
        selector='.markdown pre'
    elif args.project=='disney':
        public_root=out; base_for_verify=out; page_rel=Path('policies.html'); search_rel=None
        selector=None
    elif args.project=='materialx':
        public_root=out; base_for_verify=out; page_rel=Path('Specification.html'); search_rel=Path('search-index.json')
        selector=None
    elif args.project=='newton':
        public_root=out; base_for_verify=out; page_rel=Path('concepts/worlds.html'); search_rel=(None if args.variant=='faithful' else Path('search-index.json'))
        selector=None
    else:
        public_root=out; base_for_verify=out; page_rel=Path('intro.html'); search_rel=Path('search-index.json')
        selector=None
    def run_verify(fx):
        cmd=[sys.executable, str(Path(__file__).parent/'verify_sites.py'), '--project', args.project, '--variant', args.variant, '--output', str(fx), '--baseline', str(base), '--report', str(fxroot/'last-report.json')]
        if args.project=='openusd': cmd+=['--baseline', str(base)]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        return json.loads((fxroot/'last-report.json').read_text())
    base_report=run_verify(out)
    controls=[]
    def apply_control(name, mutate):
        fx=fxroot/name; hardlink_copy(out,fx)
        mutate(fx)
        rep=run_verify(fx)
        types=sorted({i['type'] for i in rep['issues']})
        controls.append({'control':name,'detected':rep['issues_count']>0,'issues_count':rep['issues_count'],'issue_types':types,'sample':rep['issues'][:2]})
        shutil.rmtree(fx)
    def mut_page(fx):
        p=fx/page_rel
        replace_file(p, lambda t: t.replace('</body>', '<p><a href="__definitely_missing_page__.html">fixture broken link</a></p></body>',1))
    apply_control('broken_internal_link', mut_page)
    def mut_anchor(fx):
        p=fx/page_rel
        # find a real page target to break fragment on
        replace_file(p, lambda t: t.replace('</body>', '<p><a href="index.html#__missing_anchor__">fixture bad anchor</a></p></body>',1))
    apply_control('broken_anchor', mut_anchor)
    def mut_missing_page(fx):
        p=fx/page_rel
        if p.exists(): p.unlink()
    apply_control('missing_page', mut_missing_page)
    if args.project=='smithy4s':
        def mut_missing_example(fx):
            target=None
            for q in (fx/'smithy4s'/'docs').rglob('index.html'):
                if '<pre' in q.read_text(encoding='utf-8',errors='replace'):
                    target=q; break
            if target is None: return
            replace_file(target, lambda t: re.sub(r'<pre[^>]*>.*?</pre>', '', t, count=1, flags=re.S))
        apply_control('missing_code_example', mut_missing_example)
    if args.project in ('newton','materialx') and page_rel.exists():
        # changed mathematical expression: find a page containing a math block
        def mut_math(fx):
            target=None
            for p in (fx/'smithy4s' if args.project=='smithy4s' else fx).rglob('*.html'):
                if 'class="math' in p.read_text(encoding='utf-8',errors='replace'):
                    target=p; break
            if target is None:
                return
            rel=target.relative_to(fx)
            def chg(t):
                return re.sub(r'(<span class="math[^>]*>)(.*?)(</span>)', lambda m: m.group(1)+'TAMPERED'+m.group(3), t, count=1, flags=re.S)
            # if math spans nested, use simple replace on math content text
            if not re.search(r'<span class="math[^>]*>[^<]', target.read_text(encoding='utf-8',errors='replace')):
                return
            cand=fx/rel
            replace_file(cand, chg)
            if cand.read_text(encoding='utf-8',errors='replace') == target.read_text(encoding='utf-8',errors='replace'):
                pass
            # force at least one math token change if nested
            txt=cand.read_text(encoding='utf-8',errors='replace')
            if 'TAMPERED' not in txt:
                m=re.search(r'(<span class="math[^>]*>[^<]*)', txt)
                if m:
                    replace_file(cand, lambda t: t[:m.start(1)] + t[m.start(1):m.end(1)] + 'TAMPERED' + t[m.end(1):])
        try:
            apply_control('changed_math_expression', mut_math)
        except Exception as e:
            controls.append({'control':'changed_math_expression','detected':False,'error':str(e)})
    if search_rel and (out/search_rel).exists():
        def mut_search(fx):
            sp=fx/search_rel
            d=json.loads(sp.read_text(encoding='utf-8'))
            if d.get('docs'): d['docs']=d['docs'][1:]
            sp.unlink(); sp.write_text(json.dumps(d,separators=(',',':')))
        apply_control('missing_search_entry', mut_search)
    if args.project=='disney' and args.variant=='agent':
        def mut_repo(fx):
            p=fx/'index.html'
            replace_file(p, lambda t: re.sub(r'<article class="repo-card".*?</article>', '', t, count=1, flags=re.S))
        apply_control('missing_repository_card', mut_repo)
    if args.project=='materialx':
        def mut_missing_doc(fx):
            p=fx/'documents/Specification/MaterialX.Specification.html'
            p.unlink()
        apply_control('missing_documentation_page', mut_missing_doc)
    # clean original output still verifies
    clean=run_verify(out)
    rep={'project':args.project,'variant':args.variant,'clean_issues_before':base_report['issues_count'],'negative_controls':controls,'clean_after':clean['issues_count']==0}
    Path(args.report).parent.mkdir(parents=True,exist_ok=True); Path(args.report).write_text(json.dumps(rep,indent=2))
    print(json.dumps({'project':args.project,'variant':args.variant,'controls':[(c['control'],c['detected']) for c in controls],'clean':clean['issues_count']==0}))

if __name__=='__main__': main()
