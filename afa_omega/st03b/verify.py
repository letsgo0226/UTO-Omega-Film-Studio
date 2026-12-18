"""Read-only bounded ST03-B manifest/PNG/WAV and optional MP4 checker.
Hashes are self-declared except for separately supplied source digest; no release authorization.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import subprocess
from io import BytesIO
import wave
from PIL import Image

MAX_PNG=8*1024*1024
MAX_MEDIA=40*1024*1024
EXPECTED_SOURCE_SHA256='0ef1475d9c9383f0b5c5b4982067ea292a0f406f134fb437268bfaf4bec7cece'

class Invalid(ValueError):pass

def need(ok,reason):
    if not ok:raise Invalid(reason)

def read(path,maxlen):
    path=Path(path)
    try: mode=path.lstat().st_mode
    except FileNotFoundError as e:raise Invalid('missing: '+path.name) from e
    need(stat.S_ISREG(mode),'nonregular file: '+path.name)
    need(path.stat().st_size<=maxlen,'oversize: '+path.name)
    return path.read_bytes()

def checksum(data):return hashlib.sha256(data).hexdigest()

def verify(folder,source,video=None,full_decode=False):
    folder=Path(folder)
    need(folder.is_dir() and not folder.is_symlink(),'invalid artifact directory')
    need(checksum(read(source,200000))==EXPECTED_SOURCE_SHA256,'source does not match approved research reference')
    manifest=json.loads(read(folder/'manifest.json',150000))
    count=manifest.get('frames')
    need(type(count) is int and 1<=count<=720,'bad frame count')
    need([manifest.get(k) for k in ('width','height','fps')]==[960,540,24],'unexpected dimensions or FPS')
    need(manifest.get('stage')=='AFA-OMEGA-ST03B-1' and manifest.get('release_ready') is False,'unsupported stage or release declaration')
    inventory=manifest.get('frames_sha256')
    need(type(inventory) is dict,'missing frame checksums')
    expected={f'frame_{i:04d}.png' for i in range(count)}
    need(set(inventory)==expected,'wrong frame inventory')
    need({x.name for x in folder.glob('frame_*.png')}==expected,'extra/missing PNG')
    for i in range(count):
        name=f'frame_{i:04d}.png'
        raw=read(folder/name,MAX_PNG)
        need(checksum(raw)==inventory[name],'PNG tampered: '+name)
        with Image.open(BytesIO(raw)) as im:
            need(im.size==(960,540) and im.mode=='RGB' and im.format=='PNG','bad raster: '+name)
            im.verify()
    wavepath=folder/'score.wav'
    wav=read(wavepath,2*1024*1024)
    need(checksum(wav)==manifest['original_audio_sha256'],'WAV tampered')
    with wave.open(str(wavepath),'rb') as w:
        need((w.getframerate(),w.getnchannels(),w.getsampwidth(),w.getnframes())==(16000,1,2,480000),'bad WAV format')
    result={'ok':True,'verified_frames':count,'seconds':count/24,'original_sound':True,'release_ready':False}
    if video is not None:
        video=Path(video)
        read(video,MAX_MEDIA)
        probe=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames,sample_rate','-of','json',str(video)],capture_output=True,text=True,timeout=20,check=True)
        meta=json.loads(probe.stdout);streams=meta['streams']
        v=[s for s in streams if s.get('codec_type')=='video']
        a=[s for s in streams if s.get('codec_type')=='audio']
        need(len(v)==len(a)==1,'expected one video and one audio track')
        need((v[0].get('codec_name'),v[0].get('width'),v[0].get('height'),v[0].get('nb_frames'),v[0].get('r_frame_rate'))==('h264',960,540,str(count),'24/1'),'bad MP4 video')
        need(a[0].get('codec_name')=='aac' and a[0].get('sample_rate')=='16000','bad MP4 audio')
        need(abs(float(meta['format']['duration'])-count/24)<.05,'bad MP4 duration')
        if full_decode:
            subprocess.run(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(video),'-map','0:v:0','-map','0:a:0','-f','null','-'],capture_output=True,check=True,timeout=90)
        result['mp4_sha256']=checksum(read(video,MAX_MEDIA))
        result['complete_video_decode']=bool(full_decode)
    return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--frames',type=Path,required=True)
    p.add_argument('--source',type=Path,required=True)
    p.add_argument('--video',type=Path)
    p.add_argument('--full-decode',action='store_true')
    args=p.parse_args()
    try:
        print(json.dumps(verify(args.frames,args.source,args.video,args.full_decode),sort_keys=True))
    except (Invalid,ValueError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({'ok':False,'error':str(e)}));raise SystemExit(2)

if __name__=='__main__':main()
