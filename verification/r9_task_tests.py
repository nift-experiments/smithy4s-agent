#!/usr/bin/env python3
import hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
W=Path('/data/work'); NIFT='/root/nift425/nift'; BASE=Path('/tmp/r9tasks')
R={}
def sh(cmd, cwd=None, timeout=1800):
    t=time.perf_counter(); p=subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout)
    return p, round((time.perf_counter()-t)*1000,1)
def runtask(root, timeout=1800):
    p, ms = sh([NIFT,'run','publish','--json'], root, timeout)
    try: data=json.loads(p.stdout)
    except Exception: data={'raw_stdout':p.stdout[-1500:],'raw_stderr':p.stderr[-1500:]}
    return p.returncode, data, ms
def clean_outputs(root, public_rel='public'):
    shutil.rmtree(root/'generated', ignore_errors=True)
    shutil.rmtree(root/'.nift'/'public', ignore_errors=True)
    for n in ['tasks','task-cache']:
        q=root/'.nift'/n
        if q.exists(): shutil.rmtree(q, ignore_errors=True)
    pub=root/public_rel
    if pub.exists():
        for p in (root/'public').rglob('*.html'): p.unlink()
    for f in ['search-index.json','searchindex.js']:
        q=pub/f
        if q.exists(): q.unlink()
def clean_cache(root):
    for n in ['tasks','task-cache']:
        q=root/'.nift'/n
        if q.exists(): shutil.rmtree(q, ignore_errors=True)
def clean_state(root):
    q=root/'.nift'/'tasks'
    if q.exists(): shutil.rmtree(q, ignore_errors=True)
def snap(root):
    pub=root/'public'
    return {p.relative_to(pub).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in pub.rglob('*') if p.is_file() and p.suffix in ('.html','.json','.js','.css')}
def entry(d):
    if isinstance(d,dict):
        tasks=d.get('tasks') or []
        for t in reversed(tasks):
            if t.get('task')=='publish': return t
        if tasks: return tasks[-1]
    return d if isinstance(d,dict) else {}
def status(d):
    return entry(d).get('status')
def reasons(d):
    if not isinstance(d,dict): return []
    if 'reasons' in d: return d.get('reasons')
    return entry(d).get('reasons',[])
def cache_objects(root):
    c=root/'.nift'/'task-cache'
    if not c.exists(): return []
    return sorted([p for p in c.rglob('*') if p.is_file()])

projects={
 'disney-agent': {'public':'public','external':None,'cmd':['/data/venvs/usd/bin/python','scripts/publish.py','--nift',NIFT]},
 'disney-faithful': {'public':'public','external':None,'cmd':['node','scripts/publish.mjs','--nift',NIFT]},
 'smithy4s-agent': {'public':'public/smithy4s','external':None,'cmd':['/data/venvs/usd/bin/python','scripts/publish.py','--source-dir','source/raw','--compiled-dir','source/mdoc','--nift',NIFT]},
 'materialx-agent': {'public':'public','external':None,'cmd':['/data/venvs/usd/bin/python','scripts/publish.py','--website-src','source/website','--docs-root','source/MaterialX/documents','--api-json','source/api','--assets-src','source/website','--nift',NIFT]},
 'newton-agent': {'public':'public','external':('/data/upstream/newton/docs/guide/installation.rst', b'\n\nRound9 task cache input edit.\n'),'cmd':None},
 'openusd-agent': {'public':'public','external':('/data/upstream/OpenUSD/docs/intro.rst', b'\n\nRound9 task cache input edit.\n'),'cmd':None},
}
base=W
existing={}
try: existing=json.loads(Path('/data/work/round9-task-tests.json').read_text())
except Exception: pass
sel=sys.argv[1:] or list(projects)
R=existing
try:
    for name in sel:
        cfg=projects[name]
        print('TASK',name,flush=True)
        dest=BASE/name
        if dest.exists(): shutil.rmtree(dest)
        BASE.mkdir(parents=True, exist_ok=True)
        shutil.copytree(base/name, dest, symlinks=True)
        clean_outputs(dest, cfg['public']); clean_cache(dest)
        res={}
        rc1,d1,ms1=runtask(dest); out1=snap(dest)
        res['first_run']={'rc':rc1,'status':status(d1),'wall_ms':ms1,'artifacts':entry(d1).get('artifacts_restored')}
        rc2,d2,ms2=runtask(dest); out2=snap(dest)
        res['unchanged']={'rc':rc2,'status':status(d2),'wall_ms':ms2,'output_equal':out2==out1}
        # output restored
        victim=next(iter(sorted((dest/'public').rglob('*.html'))), None)
        if victim:
            victim.unlink(); rc3,d3,ms3=runtask(dest); out3=snap(dest)
            res['deleted_output_restore']={'rc':rc3,'status':status(d3),'wall_ms':ms3,'restored':victim.exists(),'output_equal':out3==out1,'artifacts_restored':entry(d3).get('artifacts_restored')}
        # local state removed + outputs html removed -> cache restoration from content store
        clean_state(dest)
        for p in (dest/'public').rglob('*.html'): p.unlink()
        if cfg['public'].endswith('smithy4s'):
            for p in (dest/'public'/'smithy4s').rglob('*.html'): p.unlink()
        rc4,d4,ms4=runtask(dest); out4=snap(dest)
        res['cache_restore_after_state_loss']={'rc':rc4,'status':status(d4),'wall_ms':ms4,'output_equal':out4==out1,'artifacts_restored':entry(d4).get('artifacts_restored')}
        # local authored input edit and revert (or external staged input)
        if cfg['external']:
            ep=Path(cfg['external'][0]); b=ep.read_bytes(); st=ep.stat()
            ep.write_bytes(b+cfg['external'][1]); os.utime(ep, ns=(st.st_atime_ns, st.st_mtime_ns))
            rc5,d5,ms5=runtask(dest)
            ep.write_bytes(b); os.utime(ep, ns=(st.st_atime_ns, st.st_mtime_ns))
            rc6,d6,ms6=runtask(dest)
            res['external_input_change_revert']={'changed_status':status(d5),'changed_ms':ms5,'revert_status':status(d6),'revert_ms':ms6,'output_equal_after_revert':snap(dest)==out1,'external_kind':'staged-external-manifest'}
        else:
            ep=None
            if name.startswith('smithy4s'): ep=dest/'source/raw/05-design/01-design.md'
            elif name.startswith('materialx'): ep=dest/'source/MaterialX/documents/DeveloperGuide/Versioning.md'
            elif name.startswith('disney'):
                ep=(dest/'src/Policies.tsx') if name.endswith('faithful') else (dest/'content/policies.html')
            b=ep.read_bytes(); st=ep.stat()
            marker=(b'\n// round9 task edit\n' if name=='disney-faithful' else (b'\n<!-- round9 task edit -->\n' if name.startswith('disney') else b'\n\nRound9 task edit.\n'))
            ep.write_bytes(b+marker)
            os.utime(ep, ns=(st.st_atime_ns, st.st_mtime_ns))
            rc5,d5,ms5=runtask(dest)
            ep.write_bytes(b); os.utime(ep, ns=(st.st_atime_ns, st.st_mtime_ns))
            rc6,d6,ms6=runtask(dest)
            res['local_input_change_revert']={'changed_status':status(d5),'changed_ms':ms5,'revert_status':status(d6),'revert_ms':ms6,'output_equal_after_revert':snap(dest)==out1,'preserved_mtime':True}
        # cache corruption: corrupt one object file, verify detection and fallback execution
        objs=[p for p in cache_objects(dest) if 'objects' in p.parts]
        if objs:
            v=objs[0]; orig=v.read_bytes(); v.write_bytes(b'CORRUPTED'+orig[9:])
            pv, msv = sh([NIFT,'cache','verify','--json'], dest)
            try: vj=json.loads(pv.stdout)
            except Exception: vj={'raw':pv.stdout[-1000:]}
            # force restore attempt by deleting local state/output html
            clean_state(dest)
            for p in (dest/'public').rglob('*.html'): p.unlink()
            for p in (dest/'public'/'smithy4s').rglob('*.html') if (dest/'public'/'smithy4s').exists() else []: p.unlink()
            rc7,d7,ms7=runtask(dest)
            res['cache_corruption']={'verify_rc':pv.returncode,'verify_problem':bool(vj.get('problems') or vj.get('corrupt') or vj.get('invalid') or 'corrupt' in json.dumps(vj).lower()),'restore_rc':rc7,'status':status(d7),'reasons':reasons(d7),'recovered_output_equal':snap(dest)==out1,'verify_sample':str(vj)[:800]}
            # restore object bytes? cache likely quarantined; not needed
        # relocatable worktree with shared cache
        shared=BASE/(name+'-shared-cache'); shutil.rmtree(shared,ignore_errors=True)
        if (dest/'.nift/task-cache').exists():
            shutil.copytree(dest/'.nift/task-cache', shared, symlinks=True)
            cfgp=dest/'.nift/config.json'; cfgdata=json.loads(cfgp.read_text())
            cfgdata.setdefault('config',{})['task-cache-dir']=str(shared); cfgdata['config']['task-cache-namespace']='r9-'+name
            # need populate namespace under shared; easiest rerun clean once with configured shared cache
            cfgp.write_text(json.dumps(cfgdata,indent=2)+'\n')
            clean_cache(dest)
            shutil.rmtree(shared,ignore_errors=True)
            for p in (dest/'public').rglob('*.html'): p.unlink()
            rca,da,msa=runtask(dest)
            # second worktree relocated path sharing cache, no .nift state
            alt=BASE/(name+'-relocated')
            if alt.exists(): shutil.rmtree(alt)
            shutil.copytree(dest, alt, symlinks=True)
            shutil.rmtree(alt/'.nift/tasks', ignore_errors=True)
            shutil.rmtree(alt/'.nift/task-cache', ignore_errors=True)
            for p in (alt/'public').rglob('*.html'): p.unlink()
            rcb,db,msb=runtask(alt)
            res['shared_relocated_worktree']={'first_rc':rca,'first_status':status(da),'second_rc':rcb,'second_status':status(db),'second_ms':msb,'artifact_restored':entry(db).get('artifacts_restored'),'output_equal':snap(alt)==out1}
        R[name]=res
        print(json.dumps(res,indent=1)[:2500],flush=True)
finally:
    Path('/data/work/round9-task-tests.json').write_text(json.dumps(R,indent=2))
print('DONE')
