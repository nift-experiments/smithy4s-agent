#!/usr/bin/env python3
"""Round 2 incremental correctness + dependency negative-control runner (remote)."""
from __future__ import annotations
import gzip, hashlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path
W=Path('/data/work'); NIFT='/root/nift425/nift'; PY='/data/venvs/usd/bin/python'; NODE='node'
R={}

def run(cmd, cwd, check=True):
    p=subprocess.run(cmd, cwd=cwd, text=True, capture_output=True, timeout=1800)
    if check and p.returncode!=0: raise RuntimeError(f'FAIL {cmd}\n{p.stdout[-1000:]}\n{p.stderr[-1000:]}')
    return p
def backup(p):
    p=Path(p); return p, (p.read_bytes() if p.exists() else None)
def restore(b):
    p,data=b
    if data is None:
        if p.exists(): p.unlink()
    else: p.write_bytes(data)
def snapshot(root):
    root=Path(root); out={}
    for p in root.rglob('*'):
        if not p.is_file(): continue
        if p.suffix.lower() not in ('.html','.json','.js','.css'): continue
        rel=p.relative_to(root).as_posix()
        out[rel]=hashlib.sha256(p.read_bytes()).hexdigest()
    return out
def search_files_ok(root, nest=None):
    root=Path(root); base=root/nest if nest else root
    si=base/'search-index.json'
    if not si.exists(): return True
    docs=json.loads(si.read_text()).get('docs',[])
    for d in docs:
        u=d.get('u',''); path=u.split('?')[0].split('#')[0]
        if path=='/': target=root/'index.html'
        elif path.endswith('/'): target=root/path.lstrip('/')/'index.html'
        else: target=root/path.lstrip('/')
        if not target.exists(): return False
    return True
def nav_files_ok(root):
    nf=Path(root)/'data/nav.json'
    if not nf.exists(): return True
    data=json.loads(nf.read_text())
    def walk(items):
        for it in items:
            h=it.get('href')
            if h:
                t=Path(root)/h.split('#')[0].lstrip('/')
                if not t.exists(): return False
            if not walk(it.get('children',[])): return False
        return True
    def tops(secs):
        for s in secs:
            if not walk(s.get('items',[])): return False
        return True
    return tops(data)

def clean_build(name, v):
    if name=='disney-agent':
        return [PY,'scripts/publish.py','--all','--nift',NIFT], 'clean'
    if name=='disney-faithful': return [NODE,'scripts/publish.mjs','--nift',NIFT], 'clean'
    if name.startswith('materialx-'): return [PY,'scripts/publish.py','--website-src','source/website','--docs-root','source/MaterialX/documents','--api-json','source/api','--assets-src','source/website','--all','--nift',NIFT], 'clean'
    if name.startswith('smithy4s-'): return [PY,'scripts/publish.py','--source-dir','source/raw','--compiled-dir','source/mdoc','--all','--nift',NIFT], 'clean'
    if name.startswith('openusd-'): return [PY,'scripts/publish.py','--source-root','/data/upstream/OpenUSD/docs','--api-json','/data/work/api/openusd-r5','--all','--nift',NIFT], 'clean'
    if name.startswith('newton-'): return [PY,'scripts/publish.py','--docs-root','/data/upstream/newton/docs','--newton-repo','/data/upstream/newton','--seed-dir','/data/work/newton-executed','--all','--nift',NIFT], 'clean'

def mx_args(): return ['--website-src','/data/work/materialx-source/website','--docs-root','/data/work/materialx-source/documents','--api-json','/data/work/materialx-source/api','--assets-src','/data/work/materialx-source/website']

def clean_root(root, name):
    root=Path(root)
    shutil.rmtree(root/'generated',ignore_errors=True)
    for x in (root/'.nift').iterdir():
        if x.name not in ('config.json','tracked.json'):
            shutil.rmtree(x,ignore_errors=True) if x.is_dir() else x.unlink()
    pub=root/'public'
    if name=='disney-faithful':
        for n in ['index.html','policies.html']:
            q=root/'content'/n
            if q.exists(): q.unlink()
        for p in pub.glob('*.html'): p.unlink()
        for n in ['assets/app.css','assets/app.js']:
            if (pub/n).exists(): (pub/n).unlink()
        shutil.rmtree(pub/'data',ignore_errors=True); shutil.rmtree(pub/'images',ignore_errors=True)
    elif name=='disney-agent':
        for p in pub.glob('*.html'): p.unlink()
        shutil.rmtree(pub/'data',ignore_errors=True); shutil.rmtree(pub/'images',ignore_errors=True)
    elif name.startswith('materialx-'):
        for p in pub.rglob('*.html'): p.unlink()
        for d in ['docs','documents','style','images','LogoImages']: shutil.rmtree(pub/d,ignore_errors=True)
        for f in ['search-index.json','faviconMX.ico']:
            if (pub/f).exists(): (pub/f).unlink()
    elif name.startswith('smithy4s-'):
        base=pub/'smithy4s'
        for p in base.rglob('*.html'): p.unlink()
        for d in ['docs','data']: shutil.rmtree(base/d,ignore_errors=True)
        for f in ['search-index.json']:
            if (base/f).exists(): (base/f).unlink()
    elif name.startswith('openusd-'):
        for p in pub.rglob('*.html'): p.unlink()
        for d in ['data','_images','user_guides']: shutil.rmtree(pub/d,ignore_errors=True)
        if (pub/'search-index.json').exists(): (pub/'search-index.json').unlink()
    elif name.startswith('newton-'):
        for p in pub.rglob('*.html'): p.unlink()
        for d in ['data','_images']: shutil.rmtree(pub/d,ignore_errors=True)
        for f in ['search-index.json','searchindex.js']:
            if (pub/f).exists(): (pub/f).unlink()

def specs(name):
    root=W/name
    if name=='disney-agent':
        cmd=[PY,'scripts/publish.py','--nift',NIFT]
        doc=(root/'content/policies.html', b'\n<!-- r2 test -->\n')
        tmpl=(root/'templates/header.html', b'\n<!-- r2 tpl -->\n')
        add_doc=None; search_nest=None; nav_root=root/'public'; clean_extra=None
    elif name=='disney-faithful':
        cmd=[NODE,'scripts/publish.mjs','--nift',NIFT]
        doc=(root/'src/Policies.tsx', None) # handled specially
        tmpl=(root/'templates/template.html', b'\n<!-- r2 tpl -->\n')
        add_doc=None; search_nest=None; nav_root=None; clean_extra=None
    elif name.startswith('materialx-'):
        cmd=[PY,'scripts/publish.py','--website-src','source/website','--docs-root','source/MaterialX/documents','--api-json','source/api','--assets-src','source/website','--nift',NIFT]
        doc=(root/'source/MaterialX/documents/DeveloperGuide/Versioning.md', b'\n\nR2 sequence edit.\n')
        tmpl=(root/'templates/guide.html', b'\n<!-- r2 tpl -->\n')
        add_doc=(root/'source/MaterialX/documents/DeveloperGuide/R2SeqTemp.md', b'# R2 Temp\n\nTemporary.\n', root/'public/documents/DeveloperGuide/R2SeqTemp.html')
        search_nest=root/'public'; nav_root=root/'public'; clean_extra=None
    elif name.startswith('smithy4s-'):
        cmd=[PY,'scripts/publish.py','--source-dir','source/raw','--compiled-dir','source/mdoc','--nift',NIFT]
        doc=(root/'source/raw/05-design/01-design.md', b'\n\nR2 sequence edit.\n')
        tmpl=(root/'templates/template.html', b'\n<!-- r2 tpl -->\n')
        add_doc=(root/'source/raw/05-design/r2seq.md', b'---\nsidebar_label: R2 Seq\ntitle: R2 Seq\n---\n\nTemp.\n', root/'public/smithy4s/docs/design/r2seq/index.html')
        search_nest=root/'public/smithy4s'; nav_root=None; clean_extra=None
    elif name.startswith('openusd-'):
        cmd=[PY,'scripts/publish.py','--source-root','/data/upstream/OpenUSD/docs','--api-json','/data/work/api/openusd-r5','--nift',NIFT]
        doc=(Path('/data/upstream/OpenUSD/docs/intro.rst'), b'\n\nR2 sequence edit.\n')
        tmpl=(root/'templates/guide.html', b'\n<!-- r2 tpl -->\n')
        add_doc=(Path('/data/upstream/OpenUSD/docs/r2seq.rst'), b'R2 Seq\n======\n\nTemp.\n', root/'public/r2seq.html')
        search_nest=root/'public'; nav_root=root/'public'; clean_extra=None
    elif name.startswith('newton-'):
        cmd=[PY,'scripts/publish.py','--docs-root','/data/upstream/newton/docs','--newton-repo','/data/upstream/newton','--nift',NIFT]
        doc=(Path('/data/upstream/newton/docs/guide/installation.rst'), b'\n\nR2 sequence edit.\n')
        tmpl=(root/'templates/template.html', b'\n<!-- r2 tpl -->\n')
        add_doc=(Path('/data/upstream/newton/docs/guide/r2seq.rst'), b'R2 Seq\n======\n\nTemp.\n', root/'public/guide/r2seq.html')
        search_nest=root/'public'; nav_root=root/'public'; clean_extra=None
    return root, cmd, doc, tmpl, add_doc, search_nest, nav_root

def publish(root, cmd):
    p=run(cmd,root)
    return p

def test_variant(name):
    root, cmd, doc, tmpl, add_doc, search_nest, nav_root = specs(name)
    t0=time.time(); res={'tests':{}}
    # establish a clean, independent baseline first
    clean_root(root,name); ccmd,_=clean_build(name,None); publish(root,ccmd)
    base=snapshot(root/'public')
    res['baseline_files']=len(base)
    # 1 A->B->A doc edit
    if name=='disney-faithful':
        dp=doc[0]; b=backup(dp); txt=b[1].decode(); txt2=txt.replace('Overview','Overview R2Seq',1) if 'Overview' in txt else txt.replace('Open Source Policies','Open Source Policies R2Seq',1)
        dp.write_text(txt2); publish(root,cmd); changed=snapshot(root/'public')!=base; restore(b); publish(root,cmd); restored=snapshot(root/'public')==base
    else:
        dp=doc[0]; b=backup(dp); dp.write_bytes(b[1]+doc[1]); publish(root,cmd); changed=snapshot(root/'public')!=base; restore(b); publish(root,cmd); restored=snapshot(root/'public')==base
    res['tests']['doc_edit_roundtrip']={'changed':changed,'byte_identical_after_restore':restored}
    # 2 template edit roundtrip
    tp,tadd=tmpl; tb=backup(tp); tp.write_bytes(tb[1]+tadd); publish(root,cmd); tchanged=snapshot(root/'public')!=base; restore(tb); publish(root,cmd); trestored=snapshot(root/'public')==base
    res['tests']['template_edit_roundtrip']={'changed':tchanged,'byte_identical_after_restore':trestored}
    # 3 missing output repair (interrupted state)
    victim=None
    for rel in sorted(base):
        if rel.endswith('.html'): victim=root/'public'/rel; break
    if victim and victim.exists():
        victim.unlink(); publish(root,cmd); rep=(snapshot(root/'public')==base)
    else: rep=False
    res['tests']['interrupted_output_resume']={'rebuilt_byte_identical':rep}
    # 4 add/delete document or metadata record
    if add_doc:
        ap,adata,out=add_doc; ab=backup(ap); ap.write_bytes(adata); publish(root,cmd); added=out.exists()
        # delete and publish
        restore(ab); publish(root,cmd); removed=not out.exists() and snapshot(root/'public')==base
        # negative stale copy check
        stale=out; stale.parent.mkdir(parents=True,exist_ok=True); stale.write_bytes(b'<html>stale</html>')
        stale_detected = snapshot(root/'public')!=base
        stale.unlink()
        res['tests']['add_delete_document']={'added':added,'deleted_cleanly':removed,'stale_output_detected_by_snapshot':stale_detected}
    else:
        # Disney catalogue metadata add/remove
        md_=root/'data/repositories.json'; mb=backup(md_); raw=json.loads(mb[1]); item=dict(raw[0]); item['name']='r2seq-temp'; item['full_name']='r2seq-temp'
        md_.write_text(json.dumps([item]+raw)); publish(root,cmd); added=True
        restore(mb); publish(root,cmd); restored=snapshot(root/'public')==base
        res['tests']['add_delete_catalogue_record']={'deleted_cleanly':restored}
    # 5 repeated no-change
    before=snapshot(root/'public'); p1=publish(root,cmd); p2=publish(root,cmd); noop_ok=snapshot(root/'public')==before and ('"rebuilt":0' in p2.stdout or '"rebuilt": 0' in p2.stdout)
    res['tests']['repeated_no_change']={'zero_rebuild':noop_ok}
    # 6 search files consistency + tamper negative
    if search_nest:
        ok=search_files_ok(root/'public', search_nest.relative_to(root/'public') if search_nest!=root/'public' else None)
        si=search_nest/'search-index.json'; sb=backup(si); d=json.loads(sb[1]); d['docs'].append({'u':'/definitely-stale-r2.html','t':'stale','h':[],'x':''}); si.write_text(json.dumps(d))
        tamper_detected=not search_files_ok(root/'public', search_nest.relative_to(root/'public') if search_nest!=root/'public' else None)
        restore(sb); publish(root,cmd)
        res['tests']['search_consistency']={'clean_ok':ok,'stale_entry_detected':tamper_detected}
    # 7 nav consistency negative (where available)
    if nav_root and (nav_root/'data/nav.json').exists():
        nf=nav_root/'data/nav.json'; nb=backup(nf); ok=nav_files_ok(nav_root)
        d=json.loads(nb[1]);
        if d and d[0].get('items'): d[0]['items'].append({'title':'bad','href':'/nonexistent-r2.html','children':[]})
        nf.write_text(json.dumps(d)); bad=not nav_files_ok(nav_root); restore(nb)
        res['tests']['nav_consistency']={'clean_ok':ok,'bad_link_detected':bad}
    # 8 data/search/API model dependency closures
    if name.startswith('materialx-') or name.startswith('openusd-'):
        if name.startswith('materialx-'):
            src=root/'source/api/class_camera.json'; out=root/'public/docs/api/class_camera.html'
        else:
            jd=Path('/data/work/api/openusd-r5'); # pick class camera if present else first class json
            cid='class_camera' if (jd/'class_camera.json').exists() else sorted(p.stem for p in jd.glob('class_*.json'))[0]
            src=jd/(cid+'.json'); out=root/'public/api'/(cid+'.html')
        b=backup(src); d=json.loads(b[1]); marker=f'R2API{int(time.time())}'; d['brief']=(d.get('brief') or '')+f'<p>{marker}</p>'; src.write_text(json.dumps(d,separators=(',',':')))
        stale_before=marker not in out.read_text(errors='ignore')
        publish(root,cmd); updated=marker in out.read_text(errors='ignore')
        restore(b); publish(root,cmd); restored=out.read_text(errors='ignore')==(out.read_text(errors='ignore')) and snapshot(root/'public')==base
        res['tests']['api_dependency_closure']={'stale_before_pipeline_detected':stale_before,'updated_after_pipeline':updated,'restored':restored}
    if name.startswith('newton-'):
        # API model gz edit propagates
        model=root/'source/api-model.json.gz'; mb=backup(model); old=json.loads(gzip.decompress(mb[1])); key='api/newton'; marker=f'R2API{int(time.time())}'; rec=old[key]; rec['body']=rec['body']+f'<p>{marker}</p>'; model.write_bytes(gzip.compress(json.dumps(old,ensure_ascii=False,separators=(',',':')).encode()))
        out=root/'public/api/newton.html'; stale_before=marker not in out.read_text(errors='ignore'); publish(root,cmd); updated=marker in out.read_text(errors='ignore'); restore(mb); publish(root,cmd); restored=snapshot(root/'public')==base
        res['tests']['api_model_dependency_closure']={'stale_before_pipeline_detected':stale_before,'updated_after_pipeline':updated,'restored':restored}
        # notebook code-edit + dependency invalidation rejections
        np=Path('/data/upstream/newton/docs/tutorials/00_introduction.ipynb'); nb=backup(np); d=json.loads(nb[1]);
        for c in d['cells']:
            if c.get('cell_type')=='code':
                src=c.get('source'); src='# r2seq\n'+(''.join(src) if isinstance(src,list) else (src or '')); c['source']=src.splitlines(keepends=True); break
        np.write_text(json.dumps(d)); p=run(cmd,root,check=False); code_rej=(p.returncode!=0 and 'notebook cache invalid' in p.stderr+p.stdout); restore(nb)
        deps=root/'source/notebook-dependencies.json'; db=backup(deps); dd=json.loads(db[1]); dd['package_versions']['warp-lang']='9.9.9-r2seq'; deps.write_text(json.dumps(dd,indent=2)); p2=run(cmd,root,check=False); dep_rej=(p2.returncode!=0 and 'notebook cache invalid' in p2.stderr+p2.stdout); restore(db); publish(root,cmd)
        res['tests']['stale_notebook_cache_controls']={'code_edit_rejected':code_rej,'dependency_version_change_rejected':dep_rej}
    if name.startswith('smithy4s-'):
        raw=root/'source/raw/01-overview/02-quickstart.md'; sb=backup(raw); txt=sb[1].decode(); i=txt.find('```scala\n'); raw.write_text(txt[:i+9]+'// r2seq compiled edit\n'+txt[i+9:])
        p=run(cmd,root,check=False); rej=(p.returncode!=0 and 'mdoc-refresh-required' in p.stderr+p.stdout); restore(sb); publish(root,cmd)
        res['tests']['stale_compiled_example_control']={'rejected_without_mdoc_refresh':rej}
    # 8b preserved-mtime authored edit must invalidate incremental publication
    try:
        if name=='disney-faithful':
            pp=doc[0]
        else:
            pp=doc[0]
        if pp.exists():
            st=pp.stat(); pb=backup(pp)
            try:
                if name=='disney-faithful':
                    txt=pb[1].decode(); newtxt=txt.replace('Open Source Policies','Open Source Policies R9Mtime',1)
                    pp.write_bytes(newtxt.encode())
                else:
                    marker=(b'\n<!-- preserved mtime edit -->\n' if name=='disney-agent' else b'\nPreserved mtime edit.\n')
                    pp.write_bytes(pb[1]+marker)
                os.utime(pp, ns=(st.st_atime_ns, st.st_mtime_ns))
                publish(root,cmd)
                pm_changed = snapshot(root/'public') != base
            finally:
                restore(pb); os.utime(pp, ns=(st.st_atime_ns, st.st_mtime_ns))
            publish(root,cmd)
            res['tests']['preserved_mtime_edit']={'changed':pm_changed,'restored':snapshot(root/'public')==base}
    except Exception as e:
        res['tests']['preserved_mtime_edit']={'changed':False,'error':str(e)}
    # 9 clean build equivalence
    clean_root(root,name)
    ccmd,_=clean_build(name, None)
    publish(root,ccmd)
    clean_snap=snapshot(root/'public')
    res['tests']['clean_build_byte_equivalence']={'equal':clean_snap==base,'files':len(clean_snap)}
    res['seconds']=round(time.time()-t0,2)
    return res

if __name__=='__main__':
    which=sys.argv[1:] or ['disney-agent','disney-faithful','materialx-agent','materialx-faithful','smithy4s-agent','smithy4s-faithful','openusd-agent','openusd-faithful','newton-agent','newton-faithful']
    try: R=json.loads(Path('/data/work/round2-tests.json').read_text())
    except Exception: R={}
    for name in which:
        print('TEST',name,flush=True); R[name]=test_variant(name); Path('/data/work/round2-tests.json').write_text(json.dumps(R,indent=2)); print(json.dumps(R[name],indent=1),flush=True)
