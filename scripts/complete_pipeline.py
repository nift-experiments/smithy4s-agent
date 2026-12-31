#!/usr/bin/env python3
"""Complete Smithy4s validation + publication pipeline.

Runs the real upstream sbt/mdoc compiler against the pinned smithy4s checkout,
syncs the validated Markdown cache into source/mdoc, and publishes the site.
Supports a persistent sbt server for warm dependency-aware runs and selective
mdoc refresh for executable-document edits. Cold runs compile upstream Scala
projects from clean target state; publication with an existing validated cache
can skip sbt entirely (see scripts/publish.py).
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))


def run(cmd, cwd, env=None, timeout=1800):
    t = time.perf_counter()
    p = subprocess.run(cmd, cwd=str(cwd), env=env, capture_output=True, text=True, timeout=timeout)
    return {'seconds': round(time.perf_counter() - t, 3), 'returncode': p.returncode,
            'stdout': p.stdout[-2000:], 'stderr': p.stderr[-2000:]}


def sync_mdoc(src: Path, dst: Path):
    copied = 0; unchanged = 0
    if not src.exists(): raise SystemExit(f'mdoc output missing: {src}')
    files = [p for p in src.rglob('*') if p.is_file() and p.suffix in ('.md', '.mdx')]
    for p in files:
        rel = p.relative_to(src); out = dst / rel
        data = p.read_bytes()
        if out.exists() and out.read_bytes() == data:
            unchanged += 1; continue
        out.parent.mkdir(parents=True, exist_ok=True)
        tmp = out.with_name(out.name + f'.tmp{os.getpid()}')
        tmp.write_bytes(data); os.replace(tmp, out); copied += 1
    return {'copied': copied, 'unchanged': unchanged, 'files': len(files)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--upstream', default='/data/upstream/smithy4s')
    ap.add_argument('--sbt', default='sbt')
    ap.add_argument('--source-dir', default=str(ROOT / 'source' / 'raw'))
    ap.add_argument('--compiled-dir', default=str(ROOT / 'source' / 'mdoc'))
    ap.add_argument('--nift', default='nift')
    ap.add_argument('--mode', choices=['complete', 'warm', 'selective', 'publish-only'], default='complete')
    ap.add_argument('--files', nargs='*', default=[])
    ap.add_argument('--timeout', type=int, default=1800)
    a = ap.parse_args()
    t0 = time.perf_counter(); upstream = Path(a.upstream); comp = Path(a.compiled_dir)
    env = {**os.environ, 'SMITHY4S_VERSION': os.environ.get('SMITHY4S_VERSION', '0.19.0'),
           'SBT_OPTS': os.environ.get('SBT_OPTS', '-Xmx4g -Xss2m')}
    out = {'mode': a.mode}
    if a.mode in ('complete', 'warm'):
        mdoc_in = upstream / 'modules' / 'docs' / 'resources' / 'markdown'
        mdoc_out = upstream / 'modules' / 'docs-rendering' / 'target' / 'jvm-2.13' / 'mdoc'
        setup = ('project docsRendering; '
                 f'set mdocIn := file("{mdoc_in}"); '
                 f'set mdocOut := file("{mdoc_out}"); '
                 'set mdocExtraArguments := Seq("--check-link-hygiene", '
                 '"--markdown-extensions", "md", "--markdown-extensions", "mdx")')
        out['mdoc'] = run([a.sbt, '--client', setup + '; mdoc'], upstream, env, a.timeout)
        if out['mdoc']['returncode'] != 0:
            print(json.dumps(out)); raise SystemExit(out['mdoc']['returncode'])
        out['sync'] = sync_mdoc(mdoc_out, comp)
    elif a.mode == 'selective':
        import selective_mdoc as sm
        out['mdoc_refresh'] = sm.refresh(Path(a.source_dir), comp, upstream, a.files or [], sbt=a.sbt, timeout=a.timeout)
        if not out['mdoc_refresh'].get('ok'):
            print(json.dumps(out)); raise SystemExit(2)
    t = time.perf_counter()
    p = subprocess.run([sys.executable, str(SCRIPTS / 'publish.py'), '--source-dir', a.source_dir,
                        '--compiled-dir', a.compiled_dir, '--nift', a.nift],
                       cwd=str(ROOT), capture_output=True, text=True, timeout=a.timeout)
    out['publish'] = {'seconds': round(time.perf_counter() - t, 3), 'returncode': p.returncode}
    if p.returncode == 0:
        try: out['publish']['result'] = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception: out['publish']['stdout'] = p.stdout[-1000:]
    else:
        out['publish']['stderr'] = p.stderr[-1500:]
    out['wall_seconds'] = round(time.perf_counter() - t0, 3)
    print(json.dumps(out, default=str))
    raise SystemExit(p.returncode)


if __name__ == '__main__':
    main()
