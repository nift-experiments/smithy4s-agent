#!/usr/bin/env python3
import json, os, re, shutil, statistics, subprocess, tempfile, time
from pathlib import Path

def run_timed(cmd, cwd, env=None, timeout=3600, shell=True):
    e=os.environ.copy()
    if env: e.update(env)
    with tempfile.NamedTemporaryFile(delete=False) as tf:
        tpath=tf.name
    full=f"/usr/bin/time -v -o {tpath} {cmd}"
    t0=time.perf_counter()
    p=subprocess.run(full, shell=True, cwd=cwd, env=e, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    dt=time.perf_counter()-t0
    txt=Path(tpath).read_text(errors='replace')
    Path(tpath).unlink(missing_ok=True)
    rss=0
    m=re.search(r'Maximum resident set size \(kbytes\): (\d+)', txt)
    if m: rss=int(m.group(1))
    if p.returncode!=0:
        raise RuntimeError(f'CMD FAILED rc={p.returncode}: {cmd}\nSTDOUT:{p.stdout[-1500:]}\nSTDERR:{p.stderr[-1500:]}\nTIME:{txt[-800:]}')
    return {'seconds':round(dt,4),'max_rss_mib':round(rss/1024,2)}

def summarize(samples):
    xs=sorted(samples)
    return {'n':len(xs),'median':round(statistics.median(xs),4),'min':round(xs[0],4),'max':round(xs[-1],4),'samples':[round(x,4) for x in xs]}

def tree_stats(root: Path, patterns=None):
    files=[]
    for dp,_,fs in os.walk(root):
        for f in fs:
            p=Path(dp)/f
            try: files.append((p.relative_to(root).as_posix(), p.stat().st_size))
            except OSError: pass
    html=[p for p,s in files if p.endswith('.html')]
    js=[(p,s) for p,s in files if p.endswith('.js')]
    css=[(p,s) for p,s in files if p.endswith('.css')]
    return {'files':len(files),'bytes':sum(s for _,s in files),'html_pages':len(html),'js_bytes':sum(s for _,s in js),'js_files':len(js),'css_bytes':sum(s for _,s in css),'top_js':sorted(js,key=lambda x:-x[1])[:10]}

def write_json(path, obj):
    Path(path).parent.mkdir(parents=True,exist_ok=True); Path(path).write_text(json.dumps(obj,indent=2))
