from model import g_local,g_continued,err_bound,finite_counterexample,smooth,damp,pulse
import math,unittest
class Math(unittest.TestCase):
 def test_overlap(self):
  for z in [-.8,-.2,0,.25+.27j,.4j,-.58+.4j]:
   self.assertLessEqual(abs(g_local(z)-g_continued(z)),err_bound(z,0,48)+err_bound(z,-.5,48)+1e-14)
 def test_beyond_original_disk(self):
  z=-1.25+.16j
  with self.assertRaises(ValueError):g_local(z)
  self.assertLessEqual(abs(g_continued(z)-1/(1-z)),err_bound(z,-.5,48)+1e-14)
 def test_pole_is_not_filled(self):
  with self.assertRaises(ValueError):g_continued(1)
 def test_tail(self):
  for n in (0,1,3,12):
   for z in (-1.3,-.6+.5j,.1+1.35j):
    self.assertLessEqual(abs(g_continued(z,n)-1/(1-z)),err_bound(z,-.5,n)+1e-14)
 def test_finite_samples_not_unique(self):
  nodes=[0,.1,.25,.31,.75,1]
  self.assertTrue(all(finite_counterexample(nodes,x)==0 for x in nodes))
  self.assertNotEqual(finite_counterexample(nodes,.53),0)
 def test_nonanalytic_ease_boundary(self):
  self.assertEqual(smooth(0),smooth(-.001))
  self.assertGreater(smooth(.001),smooth(0))
 def test_water_domain(self):
  a=[damp(i/30) for i in range(181)]
  self.assertTrue(all(i>j>0 for i,j in zip(a,a[1:])))
  self.assertLessEqual(abs(a[-1]-1/2.35),err_bound(-1.35,-.5,32)+1e-15)
 def test_analytic_wing_signal(self):
  self.assertAlmostEqual(pulse(0),pulse(math.tau/8),places=14)
if __name__=='__main__':unittest.main(verbosity=2)
