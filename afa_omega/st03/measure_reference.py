"""Recompute low-level ST03 reference measurements from a pinned 30s MP4.

Needs local FFmpeg, ffprobe and NumPy. This measures signal motion and RMS,
not cinematic quality or acting. Bounded to the existing 360-frame movie.
"""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import numpy as np

REFERENCE_SHA='e1dfe3c410f0a10a1db843be1b8374ec934203b08d961ef163a98312fae596c0'

def call(args,limit,timeout):
    result=subprocess.run(args,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=timeout,check=True)
    if len(result.stdout)>limit:raise ValueError('decoded data exceeds limit')
    return result.stdout

def measure(path):
    path=Path(path)
    if not path.is_file() or path.is_symlink() or path.stat().st_size>60_000_000:raise ValueError('invalid media file')
    if hashlib.sha256(path.read_bytes()).hexdigest()!=REFERENCE_SHA:raise ValueError('wrong MP4 digest')
    info=json.loads(call(['ffprobe','-v','error','-of','json','-show_entries','format=duration:stream=codec_type,width,height,nb_frames,r_frame_rate',str(path)],30000,20))
    streams=info['streams']; videos=[x for x in streams if x.get('codec_type')=='video']
    if len(videos)!=1 or (videos[0].get('width'),videos[0].get('height'),videos[0].get('nb_frames'),videos[0].get('r_frame_rate'))!=(1920,1080,'360','12/1'):raise ValueError('wrong video specification')
    if abs(float(info['format']['duration'])-30)>.02:raise ValueError('wrong duration')
    raw=call(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:v:0','-vf','scale=320:180:flags=area,format=gray','-f','rawvideo','-pix_fmt','gray','-'],360*320*180+1024,120)
    sound=call(['ffmpeg','-nostdin','-v','error','-xerror','-i',str(path),'-map','0:a:0','-ar','16000','-ac','1','-acodec','pcm_s16le','-f','s16le','-'],960000+8192,60)
    if len(raw)!=360*320*180 or len(sound)%2 or not 960000<=len(sound)<=968192:raise ValueError('wrong decoded length')
    frames=np.frombuffer(raw,np.uint8).reshape((360,180,320))
    pcm=np.frombuffer(sound,'<i2')[:480000]
    delta=np.abs(np.diff(frames.astype(np.int16),axis=0)).mean(axis=(1,2))
    results=[]
    for i in range(5):
        start=i*72; end=start+72
        vals=pcm[i*96000:(i+1)*96000].astype(np.float64)/32768
        entry={'index':i+1,'range':[start,end-1],
               'mean_adjacent_frame_MAD':round(float(delta[start:end-1].mean()),5),
               'mean_luma':round(float(frames[start:end].mean()),3),
               'audio_rms':round(float(np.sqrt(np.mean(vals**2))),6)}
        if i:entry['boundary_MAD']=round(float(delta[start-1]),5)
        results.append(entry)
    return results

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('video',type=Path)
    p.add_argument('--metrics',type=Path,required=True)
    a=p.parse_args()
    expected=json.loads(a.metrics.read_text())['segments']
    actual=measure(a.video)
    if actual!=expected:raise SystemExit('FAIL: measured video metrics differ from committed reference')
    print(json.dumps({'ok':True,'sections':len(actual),'source':'verified original MP4','art_quality_certified':False}))
if __name__=='__main__':main()
