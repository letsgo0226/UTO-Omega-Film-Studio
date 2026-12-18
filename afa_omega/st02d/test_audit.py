"""Independent ST02-D tests: use preexisting immutable sample bytes; no renderer import."""
import json
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from audit import AuditError, audit, digest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'st02b'))
from render_hd import render
RENDERER_SHA = '5d57e458cd83c9134d1af96dc6c8fb2af39cd61fb2627dbfa36a3cc80705f2ca'
RENDERER_FILE = Path(__file__).resolve().parent.parent / 'st02b' / 'render_hd.py'

class PinnedTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.p = Path(self.temp.name)
        frame_hashes = {}
        for index in (0, 1):
            name = f'frame_{index:04d}_1080p.png'
            path = self.p / name
            render(index).save(path, format='PNG')
            frame_hashes[f'{index:04d}'] = digest(path.read_bytes())
        manifest = {
            'format': 'AFA-OMEGA-ST02C-1',
            'fps': 12, 'resolution': [1920, 1080], 'color_mode': 'RGB',
            'source_sha256': RENDERER_SHA, 'renderer': 'st02b-native-1080p',
            'pillow_version': '12.3.0', 'frames': frame_hashes
        }
        (self.p / 'manifest.json').write_text(json.dumps(manifest, sort_keys=True) + '\n')
        self.pin = digest((self.p / 'manifest.json').read_bytes())

    def test_positive_two_images(self):
        a = audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)
        self.assertEqual(a['frames_verified'], 2)
        self.assertFalse(a['release_ready'])

    def test_full_release_gate_rejects_eight_or_fewer(self):
        with self.assertRaisesRegex(AuditError, 'release gate blocked'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE, require_complete=True)

    def test_manifest_mutation_rejected_even_if_hashes_recomputed(self):
        p = self.p / 'manifest.json'
        m = json.loads(p.read_text())
        m['frames']['0000'] = 'a' * 64
        p.write_text(json.dumps(m))
        with self.assertRaisesRegex(AuditError, 'independently pinned'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)

    def test_wrong_external_pin(self):
        with self.assertRaisesRegex(AuditError, 'independently pinned'):
            audit(self.p, '0' * 64, RENDERER_SHA, RENDERER_FILE)

    def test_wrong_renderer_pin(self):
        with self.assertRaisesRegex(AuditError, 'renderer source bytes'):
            audit(self.p, self.pin, '0' * 64, RENDERER_FILE)

    def test_modified_renderer_file_rejected(self):
        fake = self.p / 'fake_renderer.py'
        fake.write_bytes(RENDERER_FILE.read_bytes() + b'\n# tampered')
        with self.assertRaisesRegex(AuditError, 'renderer source bytes'):
            audit(self.p, self.pin, RENDERER_SHA, fake)

    def test_corrupted_png(self):
        p = self.p / 'frame_0001_1080p.png'
        p.write_bytes(b'damaged')
        with self.assertRaisesRegex(AuditError, 'frame checksum mismatch'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)

    def test_missing_png(self):
        (self.p / 'frame_0000_1080p.png').unlink()
        with self.assertRaisesRegex(AuditError, 'file missing'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)

    def test_extra_png(self):
        (self.p / 'frame_0002_1080p.png').write_bytes((self.p / 'frame_0000_1080p.png').read_bytes())
        with self.assertRaisesRegex(AuditError, 'untracked PNG'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)

    def test_symlinked_frame(self):
        p = self.p / 'frame_0000_1080p.png'
        q = self.p / 'backing.png'
        p.rename(q)
        p.symlink_to(q)
        with self.assertRaisesRegex(AuditError, 'non-regular'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)

    def test_manifest_symlink(self):
        p = self.p / 'manifest.json'
        q = self.p / 'backup.json'
        p.rename(q)
        p.symlink_to(q)
        with self.assertRaisesRegex(AuditError, 'non-regular'):
            audit(self.p, self.pin, RENDERER_SHA, RENDERER_FILE)

    def test_invalid_digest_syntax(self):
        with self.assertRaisesRegex(AuditError, 'invalid trusted'):
            audit(self.p, 'BAD', RENDERER_SHA, RENDERER_FILE)

if __name__ == '__main__': unittest.main()
