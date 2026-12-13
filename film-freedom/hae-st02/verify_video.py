"""Independent, offline checks for ST01. Does not import the renderer."""
import hashlib, json, math, re, statistics, subprocess, sys, wave
from pathlib import Path

D=Path(sys.argv[1])
expected=[('approach',0),('glare',6),('turn',12),('cross',18)]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def call(*a):
 return subprocess.run(a,check=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30).stdout
ledger=json.loads((D/'ledger.json').read_text())
assert [(m['shot'],int(m['film_start'])) for m in ledger]==expected
assert [m['logical_tick'] for m in ledger]==[1,2,3,4]
assert len({m['key'] for m in ledger})==4
for i,m in enumerate(ledger):
 p=D/m['artifact'];assert p.name==m['key']+'.mp4' and m['frames']==180
 assert sha(p)==m['sha256'] and m['machine_seconds']>=0
 assert json.loads(p.with_suffix('.json').read_text())=={'key':m['key'],'sha256':m['sha256']}
x=D/'pilot.mp4'
info=json.loads(call('ffprobe','-v','error','-show_streams','-show_format','-of','json',str(x)))
v,a,s0,s1=info['streams']
assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
assert (v['width'],v['height'],v['avg_frame_rate'],v['nb_frames'])==(1920,1080,'30/1','720')
assert float(v['duration'])==24.0 and a['codec_name']=='aac' and a['channels']==2
assert abs(float(a['duration'])-24.0)<.042
assert [p['tags']['language'] for p in [s0,s1]]==['zho','eng']
p=call('ffmpeg','-xerror','-v','error','-threads','2','-i',str(x),'-map','0:v','-an','-vf','scale=80:45,format=gray','-f','rawvideo','-')
N=80*45
assert len(p)==N*720
imgs=[p[i:i+N] for i in range(0,len(p),N)]
dist=lambda a,b:statistics.mean(abs(x-y) for x,y in zip(a,b))
motions=[round(dist(imgs[i*180+5],imgs[i*180+150]),3) for i in range(4)]
cuts=[round(dist(imgs[i*180-1],imgs[i*180]),3) for i in range(1,4)]
assert all(m>.35 for i,m in enumerate(motions) if i!=1) and motions[1]>.4 and min(cuts)>2 and len(set(imgs))>430
for i,(k,first,last) in enumerate([('zh','可以把燈轉開嗎？','這裡。等妳準備好了再走。'),('en','Can you turn the lamp away?','Here. Go when you are ready.')]):
 b=call('ffmpeg','-v','error','-i',str(x),'-map',f'0:s:{i}','-f','srt','-').decode()
 ref=(D/(k+'.srt')).read_text()
 norm=lambda z:z.replace('\r','').strip()
 assert norm(b)==norm(ref) and first in b and last in b
 stamps=re.findall(r'(\d\d:\d\d:\d\d,\d\d\d) --> (\d\d:\d\d:\d\d,\d\d\d)',b)
 assert len(stamps)==4 and all(a<b for a,b in stamps) and all(stamps[j-1][1]<=stamps[j][0] for j in range(1,4))
 with wave.open(str(D/'score.wav')) as w:
  assert w.getnframes()==24*w.getframerate()
audio=call('ffmpeg','-xerror','-v','error','-i',str(x),'-map','0:a:0','-ac','1','-ar','24000','-f','s16le','-')
import array
pcm=array.array('h');pcm.frombytes(audio)
if sys.byteorder!='little':pcm.byteswap()
sr=24000
rms=lambda t0,t1:math.sqrt(sum(c*c for c in pcm[int(t0*sr):int(t1*sr)])/((t1-t0)*sr))
voice=[round(rms(a,b)/max(1,rms(c,d)),2) for a,b,c,d in [(1.3,2.8,.4,1.0),(7,9,6.2,6.9),(13.1,15,12.2,13),(20.4,23,18.6,19.4)]]
assert min(voice)>1.30 and max(abs(c) for c in pcm)<32000
report={'level':'HAE-ST02 1080p source rerender; animation pilot','bytes':x.stat().st_size,'sha256':sha(x),'resolution':[1920,1080],'video_frames':720,'video_seconds':24,'english_voice_cues':4,'subtitles':['zho','eng'],'cut_difference':cuts,'movement_difference':motions,'voice_window_ratio':voice,'cache_hits':[m['cache_hit'] for m in ledger],'render_seconds_per_shot':[m['machine_seconds'] for m in ledger]}
print(json.dumps(report,indent=2))
