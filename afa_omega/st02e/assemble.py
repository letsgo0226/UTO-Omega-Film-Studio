"""AFA-Ω ST02-E. Offline, fail-closed 30s HD MP4 assembly from fully audited frames.

The 360-frame renderer, source video and manifest must be previously reviewed and
pinned by trusted digests supplied through separate CLI options. This is a
technical reconstruction, NOT permission to release or evidence of artistic merit.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'st02d'))
from audit import audit, AuditError

COUNT=360
FPS=12
W,H=1920,1080
LENGTH=30
MAX_SOURCE=50*1024*1024
MAX_OUTPUT=60*1024*1024
SHA=re.compile(r'[0-9a-f]{64}\Z')
class AssemblyError(ValueError):pass

def require(ok,msg):
    if not ok:raise AssemblyError(msg)

def sha_file(path):
    with Path(path).open('rb') as fh:return hashlib.file_digest(fh,'sha256').hexdigest()

def run(cmd, timeout=120, binary=False):
    try:
        p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
                         timeout=timeout,check=True)
    except (subprocess.SubprocessError,OSError) as exc:
        raise AssemblyError('external verifier/encoder failed or timed out') from exc
    return p.stdout if binary else p.stdout.decode('utf-8','replace')

def probe(path):
    result=json.loads(run(['ffprobe','-v','error','-show_entries',
       'format=duration,size:stream=codec_type,codec_name,width,height,nb_frames,r_frame_rate,sample_rate,channels,duration',
       '-of','json',str(path)],30))
    require(isinstance(result,dict),'bad probe result')
    return result

def check_streams(report,full_hd=False):
    streams=report.get('streams',[])
    videos=[v for v in streams if v.get('codec_type')=='video']
    audios=[v for v in streams if v.get('codec_type')=='audio']
    require(len(audios)==1, 'exactly one AAC audio track required')
    a=audios[0]
    require(a.get('codec_name')=='aac' and a.get('sample_rate')=='16000' and a.get('channels')==1,
            'unexpected AAC audio format')
    require(abs(float(report['format']['duration'])-LENGTH)<.03,'wrong media duration')
    if full_hd:
        require(len(videos)==1,'exactly one video stream required')
        v=videos[0]
        require(v.get('codec_name')=='h264' and (v.get('width'),v.get('height'))==(W,H), 'wrong HD video codec/size')
        require(v.get('r_frame_rate')=='12/1' and v.get('nb_frames')==str(COUNT),'wrong HD FPS/frame count')
    return True

def audio_packet_digest(path):
    # ADTS stream extracts AAC packets in a deterministic container-independent form.
    # Source and destination are compared, without transcoding.
    return hashlib.sha256(run(['ffmpeg','-v','error','-nostdin','-i',str(path),
          '-map','0:a:0','-c:a','copy','-f','adts','-'],40,binary=True)).hexdigest()

def check_audio(path,expected_sha):
    require(isinstance(expected_sha,str) and SHA.fullmatch(expected_sha),'invalid pinned source digest')
    path=Path(path)
    require(path.is_file() and not path.is_symlink() and path.stat().st_size<=MAX_SOURCE,
            'missing/linked/oversized sound source')
    require(sha_file(path)==expected_sha,'sound-source SHA-256 mismatch')
    check_streams(probe(path),full_hd=False)
    return audio_packet_digest(path)

def audit_sources(frames,renderer,manifest_sha,renderer_sha):
    try:report=audit(frames,manifest_sha,renderer_sha,renderer,require_complete=True)
    except (AuditError,OSError,ValueError) as exc:raise AssemblyError('frame provenance/completeness audit failed: '+str(exc)) from exc
    require(report['frames_verified']==COUNT and report['complete_image_set'],'incomplete frame set')
    return report

def assemble(frames,renderer,source_audio,output,manifest_sha,renderer_sha,audio_sha):
    # A completed PNG-only audit does not imply any film is ready for publication.
    require(shutil.which('ffmpeg') and shutil.which('ffprobe'),'FFmpeg/ffprobe required')
    frames=Path(frames)
    output=Path(output)
    require(output.suffix.lower()=='.mp4','output must have .mp4 suffix')
    require(not output.exists() and not output.is_symlink(), 'refusing to overwrite existing output')
    require(output.parent.is_dir() and not output.parent.is_symlink(),'output parent must exist and be non-symlink')
    report=audit_sources(frames,renderer,manifest_sha,renderer_sha)
    audio_digest=check_audio(source_audio,audio_sha)
    fd,tmp=tempfile.mkstemp(prefix='.afa-st02e-',suffix='.mp4',dir=output.parent)
    os.close(fd)
    try:
        run(['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-y',
          '-framerate',str(FPS),'-start_number','0',
          '-i',str(frames/'frame_%04d_1080p.png'), '-i',str(source_audio),
          '-map','0:v:0','-map','1:a:0','-c:v','libx264','-threads:v','2',
          '-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),
          '-frames:v',str(COUNT),'-c:a','copy','-movflags','+faststart',tmp],180)
        require(Path(tmp).stat().st_size<=MAX_OUTPUT,'encoded output exceeds size bound')
        meta=probe(tmp)
        check_streams(meta,full_hd=True)
        # Always fully decode BOTH streams before making the artifact visible.
        run(['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror',
             '-i',tmp,'-map','0:v:0','-map','0:a:0','-f','null','-'],120)
        require(audio_packet_digest(tmp)==audio_digest,'AAC packets changed during mux')
        artifact_sha=sha_file(tmp)
        with open(tmp,'rb') as f:os.fsync(f.fileno())
        require(not output.exists(),'destination created concurrently')
        os.replace(tmp,output)
        fd=os.open(str(output.parent),os.O_RDONLY | getattr(os,'O_DIRECTORY',0))
        try:os.fsync(fd)
        finally:os.close(fd)
    finally:
        if Path(tmp).exists():Path(tmp).unlink()
    return {'stage':'AFA-ST02-E','artifact':str(output),'sha256':artifact_sha,
            'bytes':output.stat().st_size,'resolution':[W,H],'fps':FPS,
            'frames':COUNT,'duration_seconds':LENGTH,'audio':'original ST02 AAC stream (copied)',
            'aac_packets_sha256':audio_digest,'manifest_sha256':manifest_sha,
            'renderer_sha256':renderer_sha,'sound_source_sha256':audio_sha,
            'frames_audited':report['frames_verified'],'decoded_both_streams':True,
            'technical_assembly_passed':True,'release_ready':False,
            'release_blockers':['human art review','human approval and authorship check',
                                'rights/film festival distribution review']}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frames',type=Path,required=True)
    p.add_argument('--renderer',type=Path,required=True)
    p.add_argument('--original-mp4',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--manifest-sha256',required=True)
    p.add_argument('--renderer-sha256',required=True)
    p.add_argument('--original-mp4-sha256',required=True)
    a=p.parse_args()
    try:
        result=assemble(a.frames,a.renderer,a.original_mp4,a.out,
                        a.manifest_sha256,a.renderer_sha256,a.original_mp4_sha256)
    except (AssemblyError,OSError,ValueError) as ex:
        print(json.dumps({'ok':False,'error':str(ex)},ensure_ascii=False));return 2
    print(json.dumps({'ok':True,**result},ensure_ascii=False,sort_keys=True));return 0

if __name__=='__main__':sys.exit(main())
