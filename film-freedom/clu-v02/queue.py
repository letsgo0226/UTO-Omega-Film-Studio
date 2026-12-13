"""Independent check of completeness and deterministic planning only."""
import json,unittest
from pathlib import Path
from copy import deepcopy
P=Path(__file__).resolve().parent
NEW=json.loads((P/'seeds.json').read_text())
OLD_PATH=P.parent/'clu'/'registry.json'
if not OLD_PATH.is_file():OLD_PATH=P.parent/'registry.json'
OLD=json.loads(OLD_PATH.read_text())
def queue(new,old):
 w=new['weights']; assert w==[35,30,20,15] and sum(w)==100
 assert new['active']==['clu-001'] and new['scores']=='editorial_hypotheses_not_measured'
 fs=new['seeds'];ids=[f['id'] for f in fs]+[f['id'] for f in old['films']]
 t=lambda s:s.strip('《》').strip()
 titles=[t(f['title']) for f in fs+old['films']]
 assert len(set(ids))==len(ids) and len(set(titles))==len(titles)
 assert [f['id'] for f in fs if f['source']=='user-seed']==[f'clu-{n:03}' for n in range(4,11)]
 assert len({f['law'] for f in fs})==len(fs)
 assert all(f['source'] in ('user-seed','original-extension') and f['status']=='concept' for f in fs)
 assert all(f['premise'] and f['question'] and f['law'] and f['leads'] and f['turn'] and f['production'] for f in fs)
 assert all(len(f['score'])==4 and all(type(i)==int and 1<=i<=5 for i in f['score']) for f in fs)
 def score(f):return sum(a*b for a,b in zip(w,f['score']))
 return sorted(fs,key=lambda f:(-score(f),f['id'])), score
class Tests(unittest.TestCase):
 def test_first(self): self.assertEqual(queue(NEW,OLD)[0][0]['id'],'clu-006')
 def test_titles(self):
  self.assertEqual([f['title'] for f in NEW['seeds'][:7]],['《海豚與宇宙的秘密》','《無限圖書館》','《最後一個機器人的花園》','《時間修理師》','《上帝之鏡》','《當地球成為天堂》','《宇宙最後的一顆種子》'])
 def test_reproducible(self):
  n=deepcopy(NEW);n['seeds'][-2:]=reversed(n['seeds'][-2:]);self.assertEqual(queue(n,OLD)[0],queue(NEW,OLD)[0])
 def test_duplicate(self):
  n=deepcopy(NEW);n['seeds'][-1]['title']=OLD['films'][0]['title']
  with self.assertRaises(AssertionError):queue(n,OLD)
 def test_missing(self):
  n=deepcopy(NEW);n['seeds'].pop(0)
  with self.assertRaises(AssertionError):queue(n,OLD)
 def test_false_ready(self):
  n=deepcopy(NEW);n['seeds'][0]['status']='film_accepted'
  with self.assertRaises(AssertionError):queue(n,OLD)
 def test_false_metric(self):
  n=deepcopy(NEW);n['scores']='measured'
  with self.assertRaises(AssertionError):queue(n,OLD)
 def test_formula_bounds(self):
  n=deepcopy(NEW);n['seeds'][0]['score'][0]=6
  with self.assertRaises(AssertionError):queue(n,OLD)
if __name__=='__main__':
 import sys
 if len(sys.argv)>1:unittest.main(argv=[sys.argv[0]],verbosity=2)
 else:
  o,s=queue(NEW,OLD);print(json.dumps({'active':NEW['active'],'provisional_ranking':[{'id':f['id'],'title':f['title'],'editorial_points_x5':s(f)} for f in o]},ensure_ascii=False,indent=2))
