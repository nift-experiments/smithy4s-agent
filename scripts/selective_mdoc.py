#!/usr/bin/env python3
"""Selective sbt/mdoc refresh adapter for Smithy4s documentation.

Stages only the requested raw Markdown/MDX files into a temporary mdocIn,
overrides docsRendering/mdocIn and mdocOut in the pinned upstream sbt project,
runs the real mdoc compiler, and copies only validated outputs back to the
compiled cache. Fails closed (no cache mutation) on any mdoc error.
"""
from __future__ import annotations
import argparse, json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path



def _slug(text):
    import re as _re, unicodedata
    t = unicodedata.normalize('NFKD', text or '').encode('ascii', 'ignore').decode().lower()
    t = _re.sub(r'[^a-z0-9\s-]', '', t)
    t = _re.sub(r'\s+', '-', t.strip())
    return _re.sub(r'-+', '-', t)


def check_links(raw_root: Path, compiled_root: Path, files: list[str]) -> dict:
    """Independent cross-document link/heading-anchor validation for selective docs."""
    import re as _re
    raw_root = Path(raw_root); compiled_root = Path(compiled_root)
    all_docs = {}
    for p in raw_root.rglob('*'):
        if p.is_file() and p.suffix.lower() in ('.md', '.mdx'):
            all_docs[p.relative_to(raw_root).as_posix()] = p
    anchor_cache = {}
    def anchors(rel):
        if rel in anchor_cache: return anchor_cache[rel]
        try: txt = all_docs[rel].read_text(encoding='utf-8', errors='replace')
        except Exception: txt = ''
        ids = set()
        for line in txt.splitlines():
            m = _re.match(r'^(#{1,6})\s+(.*?)\s*$', line)
            if m:
                h = _re.sub(r'\s*#+\s*$', '', m.group(2)).strip()
                h = _re.sub(r'[*_`~]', '', h)
                ids.add(_slug(h))
                m2 = _re.search(r'\{([^}]*)\}\s*$', h)
                if m2:
                    for x in m2.group(1).split():
                        if x.startswith('#'): ids.add(x[1:].lower())
        anchor_cache[rel] = ids
        return ids
    issues = []
    link_re = _re.compile(r'(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)')
    for rel in files:
        src = compiled_root / rel
        if not src.exists(): src = raw_root / rel
        text = src.read_text(encoding='utf-8', errors='replace')
        # Ignore fenced code blocks and inline code when checking documentation links.
        text = _re.sub(r'(?ms)^[ \t]*(?:```|~~~).*?^[ \t]*(?:```|~~~)[ \t]*$', '', text)
        text = _re.sub(r'`[^`\n]*`', '', text)
        base = raw_root / Path(rel).parent
        for m in link_re.finditer(text):
            target = m.group(1).strip()
            if not target or target.startswith(('http:', 'https:', 'mailto:', 'tel:', 'data:', '//', '#', '/', '@')):
                continue
            path_part, _, frag = target.partition('#')
            if not path_part or Path(path_part).suffix.lower() not in ('.md', '.mdx'):
                continue
            try: norm = (base / path_part).resolve().relative_to(raw_root.resolve()).as_posix()
            except Exception: norm = None
            if norm is None or norm not in all_docs:
                issues.append({'file': rel, 'link': target, 'reason': 'missing_document'})
                continue
            if frag and frag.lower() not in anchors(norm):
                issues.append({'file': rel, 'link': target, 'reason': 'missing_anchor'})
    return {'ok': not issues, 'checked_files': len(files), 'issues': issues[:50], 'issues_count': len(issues)}

def refresh(raw_root: Path, comp_root: Path, upstream: Path, files: list[str],
            sbt: str = 'sbt', timeout: int = 900, version: str = '0.19.0', use_client: bool = True) -> dict:
    t0 = time.perf_counter()
    raw_root = Path(raw_root); comp_root = Path(comp_root); upstream = Path(upstream)
    files = [str(f).replace('\\', '/').lstrip('/') for f in files]
    missing = [f for f in files if not (raw_root / f).exists()]
    if missing:
        return {'ok': False, 'error': 'missing source files', 'missing': missing, 'seconds': round(time.perf_counter()-t0, 3)}
    if not upstream.exists():
        return {'ok': False, 'error': 'upstream sbt project not found', 'upstream': str(upstream)}
    if use_client:
        tmp = Path('/tmp/selective-mdoc-server')
        mdoc_in = tmp / 'in'; mdoc_out = tmp / 'out'
        tmp.mkdir(parents=True, exist_ok=True)
        for d in (mdoc_in, mdoc_out):
            if d.exists(): shutil.rmtree(d, ignore_errors=True)
            d.mkdir(parents=True, exist_ok=True)
    else:
        tmp = Path(tempfile.mkdtemp(prefix='selective-mdoc-'))
        mdoc_in = tmp / 'in'; mdoc_out = tmp / 'out'
    try:
        import re as _re
        for rel in files:
            dst = mdoc_in / rel; dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(raw_root / rel, dst)
            text = (raw_root / rel).read_text(encoding='utf-8', errors='replace')
            # mdoc's link-hygiene option requires relative link targets to exist.
            # Stage empty placeholders for referenced local docs so only the
            # requested real document is compiled/rewritten.
            for m in _re.finditer(r'\[[^\]]*\]\(([^)\s]+)(?:\s+"[^"]*")?\)', text):
                target = m.group(1).split('#')[0].split('?')[0]
                if not target or target.startswith(('http:', 'https:', 'mailto:', 'tel:', 'data:', '/', '#')):
                    continue
                t = (dst.parent / target)
                try: t = t.resolve().relative_to(mdoc_in.resolve())
                except Exception: continue
                if t.suffix.lower() not in ('.md', '.mdx'): continue
                tp = mdoc_in / t
                if not tp.exists():
                    tp.parent.mkdir(parents=True, exist_ok=True); tp.write_text('', encoding='utf-8')
        env = {**os.environ, 'SMITHY4S_VERSION': os.environ.get('SMITHY4S_VERSION', version),
               'SBT_OPTS': os.environ.get('SBT_OPTS', '-Xmx5g -Xss2m')}
        if use_client:
            # Configure the persistent sbt server once for fixed staging paths;
            # repeated invocations skip expensive settings reapplication.
            probe = subprocess.run([sbt, '--client', 'show docsRendering/mdocIn'], cwd=str(upstream), env=env,
                                   capture_output=True, text=True, timeout=min(timeout, 180))
            configured = str(mdoc_in) in ((probe.stdout or '') + (probe.stderr or '')) and probe.returncode == 0
            if not configured:
                setup = ['project docsRendering',
                         f'set mdocIn := file("{mdoc_in}")',
                         f'set mdocOut := file("{mdoc_out}")',
                         'set mdocExtraArguments := Seq("--markdown-extensions", "md", "--markdown-extensions", "mdx")']
                p = subprocess.run([sbt, '--client', '; '.join(setup)], cwd=str(upstream), env=env,
                                   capture_output=True, text=True, timeout=timeout)
                if p.returncode != 0:
                    log = (p.stdout or '') + (p.stderr or '')
                    return {'ok': False, 'error': 'sbt server setup failed', 'returncode': p.returncode,
                            'seconds': round(time.perf_counter()-t0, 3), 'log_tail': log[-3000:]}
            cmd = [sbt, '--client', 'project docsRendering; mdoc']
        else:
            cmds = ['project docsRendering',
                    f'set mdocIn := file("{mdoc_in}")',
                    f'set mdocOut := file("{mdoc_out}")',
                    'set mdocExtraArguments := Seq("--markdown-extensions", "md", "--markdown-extensions", "mdx")',
                    'mdoc']
            cmd = [sbt, '-batch', *cmds]
        try:
            p = subprocess.run(cmd, cwd=str(upstream), env=env, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired as e:
            return {'ok': False, 'error': 'mdoc timeout', 'seconds': round(time.perf_counter()-t0, 3),
                    'log_tail': ((e.stdout or '') + (e.stderr or ''))[-2000:]}
        log = (p.stdout or '') + (p.stderr or '')
        if p.returncode != 0:
            return {'ok': False, 'error': 'mdoc failed', 'returncode': p.returncode,
                    'seconds': round(time.perf_counter()-t0, 3), 'log_tail': log[-3000:]}
        link_check = check_links(raw_root, mdoc_out, files)
        if not link_check['ok']:
            return {'ok': False, 'error': 'selective link hygiene failed', 'link_hygiene': link_check,
                    'seconds': round(time.perf_counter()-t0, 3), 'log_tail': log[-1500:]}
        produced = []
        for rel in files:
            src = mdoc_out / rel
            if not src.exists():
                return {'ok': False, 'error': 'mdoc produced no output', 'file': rel,
                        'seconds': round(time.perf_counter()-t0, 3), 'log_tail': log[-2000:]}
            dst = comp_root / rel; dst.parent.mkdir(parents=True, exist_ok=True)
            tmpf = dst.with_name(dst.name + f'.tmp{os.getpid()}')
            tmpf.write_bytes(src.read_bytes()); os.replace(tmpf, dst)
            produced.append(rel)
        return {'ok': True, 'files': produced, 'seconds': round(time.perf_counter()-t0, 3),
                'link_hygiene': True, 'link_check': link_check, 'log_tail': log[-800:]}
    finally:
        if use_client:
            for d in (mdoc_in, mdoc_out):
                if d.exists(): shutil.rmtree(d, ignore_errors=True)
                d.mkdir(parents=True, exist_ok=True)
        else:
            shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--source-dir', default='source/raw')
    ap.add_argument('--compiled-dir', default='source/mdoc')
    ap.add_argument('--upstream-dir', required=True)
    ap.add_argument('--sbt', default='sbt')
    ap.add_argument('--timeout', type=int, default=900); ap.add_argument('--no-client', action='store_true')
    ap.add_argument('files', nargs='+')
    a = ap.parse_args()
    root = Path(__file__).resolve().parents[1]
    res = refresh(Path(a.source_dir), Path(a.compiled_dir), Path(a.upstream_dir), a.files, a.sbt, a.timeout, use_client=not a.no_client)
    print(json.dumps(res, indent=2))
    raise SystemExit(0 if res.get('ok') else 1)


if __name__ == '__main__': main()
