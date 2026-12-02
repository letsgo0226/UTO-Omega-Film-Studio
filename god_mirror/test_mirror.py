import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mirror import run,G,D,E,B
class Tests(unittest.TestCase):
 def case(self,**kw):return dict(state=kw.get('state',0),operator=kw.get('operator',{}),mirror=kw.get('mirror',{}),limit=kw.get('limit',5),accept=kw.get('accept',['0']))
 def test_fixed(self):
  r=run(self.case());self.assertTrue(r['fixed'] and r['restored'] and r['accepted']);self.assertEqual(r['steps'],1)
 def test_converge(self):
  r=run(self.case(operator={'0':1},accept=['1']));self.assertEqual(r['end'][0],1);self.assertTrue(r['fixed']);self.assertTrue(r['restored'])
 def test_cycle(self):
  r=run(self.case(operator={'0':1,'1':0},limit=5));self.assertFalse(r['fixed']);self.assertTrue(r['restored'])
 def test_operator_rewrite(self):
  r=run(self.case(operator={'0':1},mirror={'{"0":1}':{'0':2}}));self.assertEqual(r['end'],[1,{'0':2}])
 def test_zero_limit(self):
  r=run(self.case(limit=0));self.assertFalse(r['fixed']);self.assertEqual(r['steps'],0)
 def test_roundtrip(self):
  for b in (b'',b'abc',bytes(range(256))):self.assertEqual(D(G(b)),b)
  for x in (None,[0,{'a':True}],{'中文':'🎬'}):self.assertEqual(B(E(x)),x)
 def test_bad_limit(self):
  with self.assertRaises(ValueError):run(self.case(limit=-1))
 def test_noncanonical_key(self):
  with self.assertRaises(ValueError):run(self.case(operator={' 0':1}))
if __name__=='__main__':unittest.main()
