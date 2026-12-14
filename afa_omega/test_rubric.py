"""Offline structural checks for AFA-Ω ST00 rubric, not artistic judgement."""
import json, pathlib, unittest

P=pathlib.Path(__file__).with_name('rubric.json')
class RubricTests(unittest.TestCase):
 def setUp(self):self.d=json.loads(P.read_text(encoding='utf-8'))
 def test_weights(self):
  w=self.d['weights'];self.assertEqual(sum(w.values()),100)
  self.assertEqual(len(w),8);self.assertTrue(all(type(v)==int and 0<v<=100 for v in w.values()))
 def test_stages(self):
  s=self.d['stages'];self.assertEqual(len(s),len(set(s)))
  self.assertEqual(s[0],'ST00-spec');self.assertIn('ST04-independent-review',s)
 def test_no_unsupported_claim(self):
  self.assertEqual(self.d['status'],'research-spec-only')
  gates=set(self.d['hard_gates']);self.assertIn('no_fabricated_artifacts',gates)
  self.assertIn('no_award_quality_claim_without_independent_evidence',gates)
if __name__=='__main__':unittest.main()
