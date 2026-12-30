#!/usr/bin/env python3
"""Shared, dependency-free helpers for Operation Imagineering Round 2 pipelines."""
from __future__ import annotations
import hashlib, json, os, tempfile
from pathlib import Path

def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()

def sha256_file(path) -> str:
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()

def digest(obj) -> str:
    return sha256_bytes(json.dumps(obj, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode())

def read_json(path, default=None):
    p = Path(path)
    if not p.exists(): return default
    try: return json.loads(p.read_text(encoding='utf-8'))
    except Exception: return default

def write_bytes_if_changed(path, data: bytes) -> bool:
    p = Path(path)
    if p.exists():
        try:
            if p.stat().st_size == len(data) and p.read_bytes() == data: return False
        except OSError:
            pass
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(f'.{p.name}.tmp{os.getpid()}')
    tmp.write_bytes(data); os.replace(tmp, p)
    return True

def write_text_if_changed(path, text: str) -> bool:
    return write_bytes_if_changed(path, text.encode('utf-8'))

def write_json_if_changed(path, obj, compact=False) -> bool:
    if compact:
        text = json.dumps(obj, ensure_ascii=False, separators=(',', ':'))
    else:
        text = json.dumps(obj, ensure_ascii=False, indent=2) + '\n'
    return write_text_if_changed(path, text)

def load_manifest(root) -> dict:
    return read_json(Path(root) / 'generated' / 'r2-manifest.json', {}) or {}

def save_manifest(root, manifest: dict) -> None:
    write_json_if_changed(Path(root) / 'generated' / 'r2-manifest.json', manifest)

def prune_empty_dirs(path) -> None:
    p = Path(path)
    if not p.exists(): return
    for d in sorted([x for x in p.rglob('*') if x.is_dir()], key=lambda x: len(x.parts), reverse=True):
        try: d.rmdir()
        except OSError: pass
