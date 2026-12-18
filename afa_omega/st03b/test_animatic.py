"""Local, bounded regression tests for ST03-B director animatic."""
import hashlib
import sys
import importlib.util
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from PIL import Image
from animatic import WIDTH,HEIGHT,FPS,N,SHOTS,timeline,draw_frame,render_sound,build

class Tests(unittest.TestCase):
    def test_01_runtime_length(self):
        self.assertEqual((N,FPS,N//FPS),(720,24,30))
    def test_02_five_distinct_directorial_shots(self):
        self.assertEqual(len(SHOTS),5)
        self.assertEqual([timeline(i*144)[0] for i in range(5)],[0,1,2,3,4])
    def test_03_malformed_frame_rejected(self):
        for value in (-1,720,720.0,True):
            with self.subTest(value=value), self.assertRaises(ValueError):timeline(value)
    def test_04_960x540_native(self):
        self.assertEqual(draw_frame(0).size,(WIDTH,HEIGHT))
    def test_05_repeatable_raster(self):
        a=draw_frame(380).tobytes();b=draw_frame(380).tobytes()
        self.assertEqual(hashlib.sha256(a).digest(),hashlib.sha256(b).digest())
    def test_06_not_one_static_composition(self):
        # Scene 2: seed close up and scene 3: ocean spirit close up are distinct.
        self.assertNotEqual(draw_frame(144).tobytes(),draw_frame(288).tobytes())
    def test_07_ebb_exposes_ground(self):
        # At a fixed point, receding tide exposes ground rather than water.
        self.assertNotEqual(draw_frame(0).getpixel((500,420)),draw_frame(143).getpixel((500,420)))
    def test_08_deterministic_audio(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'score.wav'
            h1=render_sound(p);h2=render_sound(p)
            self.assertEqual(h1,h2)
            import wave
            with wave.open(str(p),'rb') as f:
                self.assertEqual((f.getnframes(),f.getframerate(),f.getnchannels(),f.getsampwidth()),(480000,16000,1,2))
    def test_09_limited_build(self):
        with tempfile.TemporaryDirectory() as d:
            r=build(d,2)
            self.assertEqual(r['frames'],2)
            self.assertEqual(len(r['frames_sha256']),2)
            self.assertFalse(r['release_ready'])
            for name,digest in r['frames_sha256'].items():
                self.assertEqual(hashlib.sha256((Path(d)/name).read_bytes()).hexdigest(),digest)
    def test_10_reject_out_of_range(self):
        with tempfile.TemporaryDirectory() as d:
            for bad in (-1,0,721,True,720.0):
                with self.subTest(bad=bad),self.assertRaises(ValueError):build(d,bad)
    def test_11_final_sprout_visible(self):
        # Green in final sprout is absent at start of opening shot.
        def green_count(im):
            return sum(1 for r,g,b in im.crop((690,260,820,405)).get_flattened_data() if g>r+30 and g>b+15)
        self.assertGreater(green_count(draw_frame(719)),green_count(draw_frame(576))+40)
    def test_12_film_does_not_authorize_release(self):
        with tempfile.TemporaryDirectory() as d:
            m=build(d,1)
            self.assertEqual(m['status'],'timed 2D animatic; no human artistic signoff')
            self.assertFalse(m['release_ready'])

if __name__=='__main__':unittest.main()
