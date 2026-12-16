"""Bounded offline structural and content tests of ST02 sketches."""
import hashlib
import sys
import tempfile
import unittest
import wave
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
from proof import FPS, COUNT, SIZE, SCENES, art, build, shot

class TestSketch(unittest.TestCase):
    def test_timeline(self):
        self.assertEqual(COUNT/FPS,30)
        self.assertEqual(len(SCENES),5)
        self.assertEqual([shot(i*72)[0] for i in range(5)],list(range(5)))
        with self.assertRaises(ValueError):shot(COUNT)
    def test_stable_images(self):
        a,b=art(120),art(120)
        self.assertEqual(a.size,SIZE)
        self.assertEqual(hashlib.sha256(a.tobytes()).digest(),hashlib.sha256(b.tobytes()).digest())
        self.assertNotEqual(art(20).tobytes(),art(280).tobytes())
    def test_bounded_resume_inputs(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t); a=build(p,2); b=build(p,2)
            self.assertEqual(a,b)
            with wave.open(str(p/'score.wav'),'rb') as wav:
                self.assertEqual((wav.getnchannels(),wav.getframerate(),wav.getnframes()),(1,16000,2667))
            with self.assertRaises(ValueError):build(p,COUNT+1)
            with self.assertRaises(ValueError):build(p,0)

if __name__=='__main__':unittest.main()
