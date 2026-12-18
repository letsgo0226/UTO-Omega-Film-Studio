"""Unit tests for ST02-E verification gates (no 360-frame render in tests)."""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assemble import (AssemblyError,check_streams,check_audio,audit_sources,
                      assemble,audio_packet_digest,sha_file)

VALID={
 'format':{'duration':'30.000000'},
 'streams':[{'codec_type':'video','codec_name':'h264','width':1920,'height':1080,
             'nb_frames':'360','r_frame_rate':'12/1'},
            {'codec_type':'audio','codec_name':'aac','sample_rate':'16000',
             'channels':1,'duration':'30.000000'}]
}

class Checks(unittest.TestCase):
 def test_valid_spec(self):self.assertTrue(check_streams(VALID,True))
 def test_wrong_frame_count(self):
  m=json.loads(json.dumps(VALID));m['streams'][0]['nb_frames']='359'
  with self.assertRaisesRegex(AssemblyError,'frame count'):check_streams(m,True)
 def test_wrong_size(self):
  m=json.loads(json.dumps(VALID));m['streams'][0]['width']=640
  with self.assertRaisesRegex(AssemblyError,'codec/size'):check_streams(m,True)
 def test_wrong_audio_rate(self):
  m=json.loads(json.dumps(VALID));m['streams'][1]['sample_rate']='44100'
  with self.assertRaisesRegex(AssemblyError,'AAC audio'):check_streams(m,True)
 def test_two_audio_tracks(self):
  m=json.loads(json.dumps(VALID));m['streams'].append(m['streams'][1].copy())
  with self.assertRaisesRegex(AssemblyError,'exactly one'):check_streams(m,True)
 def test_duration(self):
  m=json.loads(json.dumps(VALID));m['format']['duration']='29.8'
  with self.assertRaisesRegex(AssemblyError,'duration'):check_streams(m,True)
 def test_bad_audio_pin(self):
  with self.assertRaisesRegex(AssemblyError,'invalid pinned'):check_audio('none','bad')
 def test_wrong_audio_contents(self):
  with tempfile.TemporaryDirectory() as t:
   f=Path(t)/'audio.mp4';f.write_bytes(b'some-data')
   with self.assertRaisesRegex(AssemblyError,'SHA-256 mismatch'):check_audio(f,'0'*64)
 def test_fail_closed_missing_output(self):
  with tempfile.TemporaryDirectory() as t:
   f=Path(t)/'existing.mp4';f.write_text('do not overwrite')
   with self.assertRaisesRegex(AssemblyError,'refusing to overwrite'):
    assemble('unused','unused','unused',f,'0'*64,'0'*64,'0'*64)
   self.assertEqual(f.read_text(),'do not overwrite')
 def test_source_manifest_must_pass_prior_audit(self):
  with self.assertRaisesRegex(AssemblyError,'frame provenance/completeness'):
   audit_sources('/does/not/exist','/does/not/exist','0'*64,'0'*64)
 def test_bare_sha_file(self):
  with tempfile.TemporaryDirectory() as t:
   p=Path(t)/'hashme';p.write_bytes(b'hello')
   self.assertEqual(sha_file(p),hashlib.sha256(b'hello').hexdigest())

if __name__=='__main__':unittest.main()
