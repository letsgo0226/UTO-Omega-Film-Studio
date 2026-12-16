"""ST02-A negative integrity cases, isolated temporary data; no network."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent / 'st02' if (HERE.parent / 'st02' / 'proof.py').exists() else HERE / 'st02'))
from proof import build
from validate import ValidationError, verify_frames


class ValidatorTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        build(self.root, 2)

    def test_valid_two_frames(self):
        result = verify_frames(self.root)
        self.assertEqual(result['frames_verified'], 2)
        self.assertEqual(result['wav_samples'], 2667)

    def test_modified_png_bytes_rejected(self):
        p = self.root / 'frame_0000.png'
        p.write_bytes(p.read_bytes()[:-1] + b'!')
        with self.assertRaisesRegex(ValidationError, 'SHA-256 mismatch'):
            verify_frames(self.root)

    def test_missing_png_rejected(self):
        (self.root / 'frame_0001.png').unlink()
        with self.assertRaisesRegex(ValidationError, 'missing or unexpected'):
            verify_frames(self.root)

    def test_unexpected_png_rejected(self):
        shutil.copyfile(self.root/'frame_0001.png', self.root/'frame_0099.png')
        with self.assertRaisesRegex(ValidationError, 'missing or unexpected'):
            verify_frames(self.root)

    def test_modified_wav_bytes_rejected(self):
        p = self.root / 'score.wav'
        p.write_bytes(p.read_bytes()[:-1] + b'!')
        with self.assertRaisesRegex(ValidationError, 'WAV SHA-256 mismatch'):
            verify_frames(self.root)

    def test_modified_manifest_rejected(self):
        p = self.root / 'manifest.json'
        m=json.loads(p.read_text())
        m['fps'] = 24
        p.write_text(json.dumps(m))
        with self.assertRaisesRegex(ValidationError, 'wrong FPS'):
            verify_frames(self.root)

    def test_manifest_path_traversal_rejected(self):
        p = self.root / 'manifest.json'
        m = json.loads(p.read_text())
        m['frame_sha256']['../escape.png'] = m['frame_sha256'].pop('frame_0001.png')
        p.write_text(json.dumps(m))
        with self.assertRaisesRegex(ValidationError, 'manifest frame index gap'):
            verify_frames(self.root)

    def test_symlink_rejected(self):
        p = self.root / 'frame_0001.png'
        other = self.root / 'original.png'
        p.rename(other)
        p.symlink_to(other)
        with self.assertRaisesRegex(ValidationError, 'linked'):
            verify_frames(self.root)

if __name__ == '__main__':
    unittest.main()
