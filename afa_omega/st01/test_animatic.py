"""Local bounded unit tests. Run: python3 -I -m unittest discover -s afa_omega/st01 -p 'test_*.py' """
import hashlib
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from animatic import FRAME_COUNT,FPS,SIZE,SHOTS,describe,render,build

class Tests(unittest.TestCase):
    def test_four_consecutive_shots(self):
        self.assertEqual(SHOTS[0][0],0)
        self.assertEqual(SHOTS[-1][1],FRAME_COUNT-1)
        for i in range(1,len(SHOTS)):
            self.assertEqual(SHOTS[i-1][1]+1,SHOTS[i][0])
        self.assertEqual(FRAME_COUNT/FPS,12)
    def test_describe(self):
        self.assertEqual(describe(0)["shot"],1)
        self.assertEqual(describe(36)["shot"],2)
        self.assertEqual(describe(72)["shot"],3)
        self.assertEqual(describe(108)["shot"],4)
        with self.assertRaises(ValueError):describe(144)
    def test_render_determinism(self):
        x=render(70);y=render(70)
        self.assertEqual(x.size,SIZE)
        self.assertEqual(hashlib.sha256(x.tobytes()).digest(),hashlib.sha256(y.tobytes()).digest())
        self.assertNotEqual(hashlib.sha256(render(10).tobytes()).digest(),hashlib.sha256(render(91).tobytes()).digest())
    def test_bounded_rebuild(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            a=build(p,3)
            self.assertEqual(a["frames"],3)
            self.assertEqual(len(a["frame_hashes"]),3)
            h=a["frame_hashes"]
            b=build(p,3)
            self.assertEqual(h,b["frame_hashes"])
            self.assertTrue((p/"manifest.json").is_file())
            with self.assertRaises(ValueError):build(p,FRAME_COUNT+1)
if __name__=="__main__":unittest.main()
