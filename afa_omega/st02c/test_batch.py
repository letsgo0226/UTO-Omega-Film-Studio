import fcntl
import subprocess
import json
import tempfile
import unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from batch import render_batch,read_manifest,audit,Rejected,acquire_lock,source_digest

class Tests(unittest.TestCase):
 def setUp(self):
  self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
  self.p=Path(self.tmp.name)
 def test_render_resume(self):
  a=render_batch(self.p,0,2);b=render_batch(self.p,0,2)
  self.assertEqual((a['rendered'],b['resumed']), (2,2))
  self.assertEqual(a['manifest_sha256'],b['manifest_sha256'])
  self.assertEqual(audit(self.p)['verified'],2)
 def test_tamper_rejected_then_repaired(self):
  render_batch(self.p,0,1);q=self.p/'frame_0000_1080p.png';q.write_bytes(b'tamper')
  with self.assertRaisesRegex(Rejected,'mismatch'):render_batch(self.p,0,1)
  r=render_batch(self.p,0,1,repair=True)
  self.assertEqual(r['repaired'],1);self.assertEqual(audit(self.p)['verified'],1)
 def test_untracked_crash_recovery(self):
  with self.assertRaisesRegex(RuntimeError,'injected crash'):
   render_batch(self.p,0,1,crash_after_image=0)
  self.assertTrue((self.p/'frame_0000_1080p.png').is_file())
  self.assertEqual(read_manifest(self.p)['frames'],{})
  self.assertEqual(render_batch(self.p,0,1)['rendered'],1)
 def test_missing_checkpoint_fail_closed(self):
  render_batch(self.p,0,1);(self.p/'frame_0000_1080p.png').unlink()
  with self.assertRaisesRegex(Rejected,'missing'):render_batch(self.p,0,1)
  self.assertEqual(render_batch(self.p,0,1,repair=True)['repaired'],1)
 def test_reject_source_hash_change(self):
  render_batch(self.p,0,1)
  path=self.p/'manifest.json';m=json.loads(path.read_text());m['source_sha256']='0'*64;path.write_text(json.dumps(m))
  with self.assertRaisesRegex(Rejected,'incompatible manifest: source_sha256'):render_batch(self.p,0,1)
 def test_malformed_manifest_fail_closed(self):
  (self.p/'manifest.json').write_bytes(b'{oops')
  with self.assertRaisesRegex(Rejected,'malformed manifest'):render_batch(self.p,0,1)
 def test_lock_busy(self):
  with acquire_lock(self.p):
   # flock same process may succeed on an independent fd? Linux separate opens conflict.
   with self.assertRaisesRegex(Rejected,'lock busy'):render_batch(self.p,0,1)
 def test_bounds_and_symlinks(self):
  for s,n in [(0,9),(358,3),(-1,1),(360,1),(0,0)]:
   with self.assertRaisesRegex(Rejected,'bounded range'):render_batch(self.p,s,n)
  fake=self.p.parent/'st02c-test-symlink'
  try:
   fake.symlink_to(self.p,target_is_directory=True)
   with self.assertRaisesRegex(Rejected,'symlink'):render_batch(fake,0,1)
  finally:fake.unlink(missing_ok=True)
 def test_frame_symlink_rejected(self):
  render_batch(self.p,0,1);p=self.p/'frame_0000_1080p.png';b=self.p/'backup.png';p.rename(b);p.symlink_to(b)
  with self.assertRaisesRegex(Rejected,'not regular file'):render_batch(self.p,0,1)
 def test_process_exit_between_frame_and_manifest(self):
  code = """import os,sys
sys.path.insert(0, {path!r})
import batch
original=batch.atomic_write
def crash(folder,name,data):
 original(folder,name,data)
 if name.endswith('.png'): os._exit(66)
batch.atomic_write=crash
batch.render_batch({folder!r},0,1)
""".format(path=str(Path(__file__).resolve().parent),folder=str(self.p))
  result=subprocess.run([sys.executable,'-I','-c',code],capture_output=True,text=True,timeout=20)
  self.assertEqual(result.returncode,66,result.stderr)
  self.assertTrue((self.p/'frame_0000_1080p.png').is_file())
  self.assertFalse((self.p/'manifest.json').exists())
  self.assertEqual(render_batch(self.p,0,1)['rendered'],1)
  self.assertEqual(audit(self.p)['verified'],1)
 def test_manifest_symlink_rejected(self):
  target=self.p/'other.txt';target.write_text('{}')
  (self.p/'manifest.json').symlink_to(target)
  with self.assertRaisesRegex(Rejected,'not regular file'):
   render_batch(self.p,0,1)
 def test_audit_missing_manifest_cannot_claim(self):
  self.assertEqual(audit(self.p)['verified'],0)
  self.assertEqual(len(source_digest()),64)
if __name__=='__main__':unittest.main()
