"""AFA-Omega ST02-C POSIX crash-recoverable bounded 1080p batch renderer.

Render at most 8 frames per call using unchanged ST02-B renderer. Each frame is
fsync'd, verified and atomically renamed before an fsync'd manifest update.
Unsigned manifests are *local checkpoints*, not independent trust certificates.
"""
from __future__ import annotations
import argparse
import fcntl
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import tempfile
from contextlib import contextmanager
from io import BytesIO
from PIL import Image, __version__ as PILLOW_VERSION
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'st02b'))
from render_hd import COUNT, H, W, render

VERSION = 'AFA-OMEGA-ST02C-1'
MAX_BATCH = 8
MAX_MANIFEST = 128 * 1024
MAX_PNG = 8 * 1024 * 1024

class Rejected(ValueError): pass

def require(ok, message):
    if not ok: raise Rejected(message)

def sha(data): return hashlib.sha256(data).hexdigest()

def source_digest():
    return sha(Path(render.__code__.co_filename).read_bytes())

def expected_header():
    return {'format': VERSION, 'resolution': [W,H], 'fps': 12,
            'source_sha256': source_digest(), 'pillow_version': PILLOW_VERSION,
            'color_mode': 'RGB', 'renderer': 'st02b-native-1080p'}

def regular_file(path):
    try: mode = path.lstat().st_mode
    except FileNotFoundError: return False
    require(stat.S_ISREG(mode), f'not regular file: {path.name}')
    return True

def read_file(path, limit):
    require(regular_file(path), f'missing file: {path.name}')
    require(path.stat().st_size <= limit, f'oversized file: {path.name}')
    with path.open('rb') as f: data = f.read(limit + 1)
    require(len(data) <= limit, f'oversized file: {path.name}')
    return data

def validate_png(data):
    require(len(data) <= MAX_PNG, 'oversized PNG')
    with Image.open(BytesIO(data)) as image:
        require(image.format == 'PNG' and image.size == (W,H) and image.mode == 'RGB', 'invalid PNG format or size')
        image.verify()
    with Image.open(BytesIO(data)) as image: image.load()

def sync_directory(folder):
    fd = os.open(str(folder), os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0))
    try: os.fsync(fd)
    finally: os.close(fd)

def atomic_write(folder, name, data):
    fd, temp_name = tempfile.mkstemp(prefix='.st02c-', suffix='.part', dir=folder)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data)
            f.flush(); os.fsync(f.fileno())
        os.replace(temp_name, folder / name)
        sync_directory(folder)
    finally:
        if os.path.exists(temp_name): os.unlink(temp_name)

@contextmanager
def acquire_lock(folder):
    lock_path = folder / '.st02c.lock'
    flags = os.O_CREAT | os.O_RDWR | getattr(os, 'O_NOFOLLOW', 0)
    fd = os.open(str(lock_path), flags, 0o600)
    try:
        require(stat.S_ISREG(os.fstat(fd).st_mode), 'invalid lock')
        try: fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc: raise Rejected('render lock busy') from exc
        yield
    finally:
        os.close(fd)

def read_manifest(folder):
    p=folder/'manifest.json'
    if not p.exists() and not p.is_symlink(): return {**expected_header(), 'frames': {}}
    try: m=json.loads(read_file(p, MAX_MANIFEST))
    except (json.JSONDecodeError, UnicodeDecodeError) as exc: raise Rejected('malformed manifest') from exc
    require(type(m) is dict, 'manifest must be an object')
    header=expected_header()
    for key,val in header.items(): require(m.get(key)==val, f'incompatible manifest: {key}')
    entries=m.get('frames')
    require(type(entries) is dict and len(entries)<=COUNT, 'invalid frame inventory')
    for key,digest in entries.items():
        require(type(key) is str and len(key)==4 and key.isascii() and key.isdigit() and int(key)<COUNT, 'invalid frame key')
        require(type(digest) is str and len(digest)==64 and all(c in '0123456789abcdef' for c in digest), 'invalid SHA-256 entry')
    return m

def frame_path(folder, frame): return folder / f'frame_{frame:04d}_1080p.png'

def render_batch(folder, start=0, count=4, repair=False, crash_after_image=None):
    require(type(start) is int and type(count) is int and 0<=start<COUNT and 1<=count<=MAX_BATCH and start+count<=COUNT, 'out of bounded range')
    require(type(repair) is bool, 'repair must be boolean')
    folder=Path(folder)
    require(not folder.is_symlink(), 'output directory is a symlink')
    folder.mkdir(parents=True,exist_ok=True)
    require(folder.is_dir(), 'output is not directory')
    with acquire_lock(folder):
        manifest=read_manifest(folder)
        stats={'rendered':0,'resumed':0,'repaired':0, 'start':start,'count':count}
        for i in range(start,start+count):
            key=f'{i:04d}'; p=frame_path(folder,i)
            old=manifest['frames'].get(key)
            exists=regular_file(p)
            if old is not None:
                if not exists:
                    require(repair, f'checkpoint file missing: {key}')
                else:
                    data=read_file(p,MAX_PNG)
                    if sha(data)==old:
                        try:validate_png(data)
                        except (OSError, ValueError):
                            require(repair, f'PNG invalid: {key}')
                        else:
                            stats['resumed']+=1
                            continue
                    else:require(repair, f'checkpoint SHA-256 mismatch: {key}')
                stats['repaired']+=1
            # An untracked image (possible crash after atomic rename but before
            # checkpoint commit) is deliberately REGENERATED, never auto-trusted.
            image=render(i)
            require(image.mode=='RGB' and image.size==(W,H), 'renderer returned unexpected raster')
            output=BytesIO(); image.save(output,format='PNG')
            data=output.getvalue();validate_png(data)
            atomic_write(folder,p.name,data)
            if crash_after_image==i: raise RuntimeError('injected crash after committed image, before manifest')
            manifest['frames'][key]=sha(data)
            atomic_write(folder,'manifest.json',(json.dumps(manifest,sort_keys=True,indent=2)+'\n').encode())
            stats['rendered']+=1
        stats['total_committed']=len(manifest['frames'])
        stats['manifest_sha256']=sha(read_file(folder/'manifest.json',MAX_MANIFEST)) if (folder/'manifest.json').exists() else None
        return stats

def audit(folder):
    folder=Path(folder); require(folder.is_dir() and not folder.is_symlink(),'invalid folder')
    with acquire_lock(folder):
        m=read_manifest(folder)
        for key,digest in m['frames'].items():
            data=read_file(frame_path(folder,int(key)),MAX_PNG)
            require(sha(data)==digest, f'SHA-256 mismatch: {key}')
            validate_png(data)
        return {'verified':len(m['frames']), 'source_sha256':m['source_sha256']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--start',type=int,default=0);p.add_argument('--count',type=int,default=4)
    p.add_argument('--repair',action='store_true');p.add_argument('--audit',action='store_true')
    a=p.parse_args()
    try: result=audit(a.out) if a.audit else render_batch(a.out,a.start,a.count,a.repair)
    except (Rejected,OSError,ValueError) as ex:
        print(json.dumps({'ok':False,'error':str(ex)}));return 2
    print(json.dumps({'ok':True,**result},sort_keys=True));return 0

if __name__=='__main__':sys.exit(main())
