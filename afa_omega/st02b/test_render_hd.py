import hashlib
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from render_hd import W,H,COUNT,SHOTS,render,frame_info,estimate,build

class ST02BTests(unittest.TestCase):
 def test_five_shots(self):
  self.assertEqual(len(SHOTS),5)
  self.assertEqual([frame_info(i*72)[0] for i in range(5)],list(range(5)))
  with self.assertRaises(ValueError):frame_info(360)
 def test_native_size_and_determinism(self):
  a=render(72);b=render(72)
  self.assertEqual(a.size,(1920,1080))
  self.assertEqual(hashlib.sha256(a.tobytes()).digest(),hashlib.sha256(b.tobytes()).digest())
 def test_native_versus_resample(self):
  from PIL import Image
  x=render(72)
  low=render(72,(640,360))
  self.assertNotEqual(x.tobytes(),low.resize((W,H),Image.Resampling.LANCZOS).tobytes())
 def test_budget(self):
  e=estimate(360)
  self.assertEqual(e['all_frames_uncompressed_rgb_bytes'],2239488000)
  with self.assertRaises(ValueError):estimate(361)
 def test_bounded_batch(self):
  with tempfile.TemporaryDirectory() as t:
   a=build(t,[0]); b=build(t,[0])
   self.assertEqual(a,b)
   self.assertEqual(len(a['frame_hashes']),1)
   with self.assertRaises(ValueError):build(t,list(range(9)))
if __name__=='__main__':unittest.main()
