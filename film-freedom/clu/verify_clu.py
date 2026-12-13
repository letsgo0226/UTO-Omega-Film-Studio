"""Registry and screenplay continuity constraints; not an artistic evaluator."""
import json,re,unittest
from pathlib import Path
P=Path(__file__).resolve().parent
R=json.loads((P/'registry.json').read_text())
def validate(r,read):
 fs=r['films'];assert len(fs)>=3
 assert len({x['id'] for x in fs})==len({x['title'] for x in fs})==len(fs)
 assert len({x['world']['law'] for x in fs})==len({x['story']['turn'] for x in fs})==len(fs)
 for x in fs:
  assert x['status'] in ('concept','screenplay')
  assert set(x['world'])=={'premise','law','cost'} and all(x['world'].values())
  assert set(x['story'])=={'question','conflict','turn','ending','unresolved'} and all(x['story'].values())
  chars=x['characters'];assert len(chars)>=2 and len({c['id'] for c in chars})==len(chars)
  assert all(c['name'] and c['want'] and c['refusal'] for c in chars)
  if x['status']=='concept':assert 'screenplay' not in x
  else:
   n=x['screenplay'];assert re.fullmatch(r'clu-\d{3}-screenplay\.md',n)
   s=read(n);match=re.findall(r'^## (\d\d):(\d\d)–(\d\d):(\d\d)｜',s,re.M)
   spans=[(60*int(a)+int(b),60*int(c)+int(d)) for a,b,c,d in match]
   assert len(spans)>=5 and spans[0][0]==0 and spans[-1][1]==x['seconds']
   assert all(b>a for a,b in spans) and all(spans[i-1][1]==a for i,(a,b) in enumerate(spans) if i)
   assert all(c['name'] in s for c in chars)
class Test(unittest.TestCase):
 def setUp(self): self.r=json.loads(json.dumps(R));self.read=lambda n:(P/n).read_text()
 def test_registry(self):validate(self.r,self.read)
 def test_domain_reskin(self):
  self.r['films'][1]['story']['turn']=self.r['films'][0]['story']['turn']
  with self.assertRaises(AssertionError):validate(self.r,self.read)
 def test_hole_in_timeline(self):
  with self.assertRaises(AssertionError):validate(self.r,lambda n:self.read(n).replace('00:16–00:35','00:17–00:35'))
 def test_duplicate_identity(self):
  self.r['films'][0]['characters'][0]['id']=self.r['films'][0]['characters'][1]['id']
  with self.assertRaises(AssertionError):validate(self.r,self.read)
 def test_missing_cost(self):
  self.r['films'][0]['world']['cost']=''
  with self.assertRaises(AssertionError):validate(self.r,self.read)
 def test_false_film_acceptance(self):
  self.r['films'][0]['status']='film_accepted'
  with self.assertRaises(AssertionError):validate(self.r,self.read)
if __name__=='__main__':unittest.main(verbosity=2)
