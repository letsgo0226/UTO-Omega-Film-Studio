"""Build a deterministic derivative of the historical source, not the MP4."""
import argparse,hashlib,json,os,subprocess,sys
from pathlib import Path
P=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def replace(text,a,b):
 assert text.count(a)==1,a
 return text.replace(a,b)
p=argparse.ArgumentParser()
p.add_argument('--historical',type=Path,default=P.parent/'st01')
p.add_argument('--out',type=Path,default=P/'out')
p.add_argument('--mode',choices=['1080','stills-1080','stills-4k'],default='1080')
a=p.parse_args()
old=a.historical
src=(old/'render.py').read_bytes();sp=(old/'pilot.json').read_bytes()
assert sha(src)=='9a9e8066683f09c5000b0e10d7dcbfc77cd49cd86918fe05822d29a250ccf8e4'
assert sha(sp)=='150bacb7e5ed15515a46dbe380b6e08491c69e46e29b4d462784d1bacb93074f'
model=(P/'model.py').read_text();vis=(P/'visual.py').read_text()
spec=json.loads(sp);spec['fps']=30;spec['version']='HAE-ST02'
if a.mode=='stills-4k':spec['resolution']=[3840,2160]
source=src.decode().split('def frame(')
assert len(source)==2
b=source[1].index('ff=sp.check_output')
source=source[0]+model+'\n'+vis+'\nframe=layers\n'+source[1][b:]
source=replace(source,"assert tuple(spec['resolution'])==(1920,1080) and spec['fps']==24","assert tuple(spec['resolution']) in ((1920,1080),(3840,2160)) and spec['fps']==30")
source=replace(source,"'24/1',s['seconds']*FPS","'30/1',s['seconds']*FPS")
source=replace(source,"'-preset','ultrafast','-crf','21'","'-preset','veryfast','-crf','20'")
source=replace(source,"val+=.065*factor(a/.045)", "val+=.051*factor(a/.045)")
out=a.out.resolve();out.mkdir(exist_ok=True,parents=True)
build=out/'build';build.mkdir(exist_ok=True)
if a.mode.startswith('stills-'):
 source=source[:source.index('ff=sp.check_output')]+"""
for n,j in ((1,52),(2,133),(3,132)):
 im=frame(background(n),n,j)
 im.save(OUT/f'hae-{W}-{n}-{j}.png')
"""
(build/'render.py').write_text(source)
(build/'pilot.json').write_text(json.dumps(spec,ensure_ascii=False,indent=2)+'\n')
p=subprocess.run([sys.executable,str(build/'render.py'),str(out)],check=True,timeout=140)
