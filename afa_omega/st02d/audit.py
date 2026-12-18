"""AFA-Ω ST02-D: read-only, pinned snapshot audit and fail-closed release gate.

The expected manifest SHA-256 must come from independently reviewed data, not
from the mutable manifest being audited. This provides identity comparison, not
signature authenticity, resistance to malicious administrators, or art review.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import stat
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image

COUNT = 360
W, H = 1920, 1080
MAX_PNG = 8 * 1024 * 1024
MAX_JSON = 128 * 1024
SHA = re.compile(r'[0-9a-f]{64}\Z')

class AuditError(ValueError):
    pass

def require(ok, reason):
    if not ok:
        raise AuditError(reason)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def safe_read(path, limit):
    try:
        s = path.lstat()
    except FileNotFoundError as ex:
        raise AuditError('file missing: ' + path.name) from ex
    require(stat.S_ISREG(s.st_mode), 'non-regular file: ' + path.name)
    require(s.st_size <= limit, 'file exceeds size bound: ' + path.name)
    with path.open('rb') as file:
        data = file.read(limit + 1)
    require(len(data) <= limit, 'file exceeds size bound: ' + path.name)
    return data

def audit(folder, expected_manifest_sha, expected_renderer_sha, renderer_file, require_complete=False):
    require(isinstance(expected_manifest_sha, str) and SHA.fullmatch(expected_manifest_sha), 'invalid trusted manifest digest')
    require(isinstance(expected_renderer_sha, str) and SHA.fullmatch(expected_renderer_sha), 'invalid trusted renderer digest')
    renderer_bytes = safe_read(Path(renderer_file), 256 * 1024)
    require(digest(renderer_bytes) == expected_renderer_sha, 'renderer source bytes do not match reviewed digest')
    folder = Path(folder)
    require(folder.is_dir() and not folder.is_symlink(), 'invalid output directory')
    raw = safe_read(folder / 'manifest.json', MAX_JSON)
    require(digest(raw) == expected_manifest_sha, 'manifest does not match independently pinned digest')
    try:
        data = json.loads(raw)
    except (UnicodeError, ValueError) as ex:
        raise AuditError('manifest invalid JSON') from ex
    require(type(data) is dict and data.get('format') == 'AFA-OMEGA-ST02C-1', 'unknown manifest')
    require(data.get('source_sha256') == expected_renderer_sha, 'untrusted renderer digest')
    require(data.get('resolution') == [W, H] and data.get('fps') == 12 and data.get('color_mode') == 'RGB', 'invalid render parameters')
    require(type(data.get('pillow_version')) is str and bool(data['pillow_version']), 'missing image library version')
    frames = data.get('frames')
    require(type(frames) is dict and len(frames) <= COUNT, 'invalid frame inventory')
    verified = 0
    for key, value in frames.items():
        require(type(key) is str and bool(re.fullmatch(r'\d{4}', key)) and int(key) < COUNT, 'invalid frame index')
        require(type(value) is str and SHA.fullmatch(value), 'invalid image digest')
        name = f'frame_{key}_1080p.png'
        raw_frame = safe_read(folder / name, MAX_PNG)
        require(digest(raw_frame) == value, 'frame checksum mismatch: ' + key)
        try:
            with Image.open(BytesIO(raw_frame)) as image:
                require(image.format == 'PNG' and image.mode == 'RGB' and image.size == (W,H), 'unexpected raster spec: ' + key)
                image.verify()
            with Image.open(BytesIO(raw_frame)) as image:
                image.load()
        except (OSError, Image.DecompressionBombError) as ex:
            raise AuditError('invalid PNG: ' + key) from ex
        verified += 1
    actual = {p.name for p in folder.glob('frame_*_1080p.png')}
    expected = {f'frame_{key}_1080p.png' for key in frames}
    require(actual == expected, 'unexpected/untracked PNG inventory')
    complete = verified == COUNT and set(frames) == {f'{n:04d}' for n in range(COUNT)}
    if require_complete:
        require(complete, f'release gate blocked: only {verified}/{COUNT} image frames; audio, MP4, and human review must be separately checked')
    return {'ok': True, 'frames_verified': verified, 'expected_frames': COUNT,
            'complete_image_set': complete, 'release_ready': False,
            'manifest_sha256': expected_manifest_sha,
            'renderer_sha256': expected_renderer_sha,
            'reason': 'No independent audio/video/authorship/art review in this stage'}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--expected-manifest-sha256', required=True)
    p.add_argument('--expected-renderer-sha256', required=True)
    p.add_argument('--renderer-file', type=Path, required=True)
    p.add_argument('--require-complete', action='store_true')
    a = p.parse_args()
    try:
        result = audit(a.out, a.expected_manifest_sha256, a.expected_renderer_sha256, a.renderer_file, a.require_complete)
        print(json.dumps(result, sort_keys=True))
        return 0
    except (AuditError, OSError, ValueError) as ex:
        print(json.dumps({'ok': False, 'error': str(ex)}, sort_keys=True))
        return 2

if __name__ == '__main__':
    sys.exit(main())
