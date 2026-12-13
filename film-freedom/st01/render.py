"""Offline hybrid renderer: hand-authored 2D cutouts + projected 3D lantern."""
import hashlib, json, math, os, random, subprocess as sp, sys, time
from fractions import Fraction
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, __version__ as pillow

ROOT=Path(__file__).resolve().parent
raw=(ROOT/'pilot.json').read_bytes()
spec=json.loads(raw)
assert tuple(spec['resolution'])==(1920,1080) and spec['fps']==24 and len(spec['shots'])==4
W,H=spec['resolution']; FPS=spec['fps']; SH=H/540
OUT=Path(sys.argv[1] if len(sys.argv)>1 else 'out').resolve(); OUT.mkdir(exist_ok=True)
fontdir=Path('/usr/share/fonts/opentype/noto')
font=lambda s:ImageFont.truetype(str(fontdir/'NotoSerifCJK-Regular.ttc'),s,index=3)
digest=lambda b:hashlib.sha256(b).hexdigest()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def cmd(args,timeout=35,**kw):
 return sp.run(args,check=True,timeout=timeout,**kw)
def stable(p,data):
 t=p.with_name(p.name+'.partial');t.write_bytes(data);os.replace(t,p)
def factor(x):return min(1,max(0,x))
def easing(x):
 x=factor(x);return x*x*(3-2*x)
def mix(v,w,a):return v+(w-v)*a
def pt(x,y):return (round(x*SH),round(y*SH))
def poly(d,p,c):d.polygon([pt(*v) for v in p],fill=c)
def ln(d,p,c,s=1):d.line([pt(*v) for v in p],fill=c,width=max(1,round(s*SH)),joint='curve')
def el(d,x,y,rx,ry,c):d.ellipse((*pt(x-rx,y-ry),*pt(x+rx,y+ry)),fill=c)
def tile(d,x,y,w,h,c):d.rectangle((*pt(x,y),*pt(x+w,y+h)),fill=c)
def background(n):
 im=Image.new('RGB',(W,H));d=ImageDraw.Draw(im);R=random.Random(7+n)
 colors=[[(18,26,56),(51,87,104),(28,53,71)],[(24,23,51),(89,73,95),(28,48,71)],[(16,32,50),(45,78,89),(21,44,58)],[(30,39,67),(133,103,115),(35,61,76)]][n]
 for y in range(H):
  v=y/H*2;k=int(v);a=v-k
  d.line((0,y,W,y),fill=tuple(round(mix(i,j,a)) for i,j in zip(colors[k],colors[k+1])))
 el(d,755-24*n,125,47,47,'#f9cc9e');el(d,769-24*n,119,46,43,'#423953')
 for _ in range(72):
  x=R.uniform(10,945);y=R.uniform(12,268);z=R.uniform(.4,1.4)
  el(d,x,y,z,z*.86,R.choice(('#dbbbb2','#a5b2c7','#637a91')))
 for j in range(3):
  y=286+j*31;p=[(-20,y)]+[(x,y-R.randrange(15,93-j*13)) for x in range(0,990,29)]+[(980,y),(980,375),(-20,375)]
  poly(d,p,('#323b60','#344c65','#3c5965')[j])
 for i in range(55):
  y=R.uniform(305,528);x=R.uniform(-20,970);length=R.uniform(5,48)*(1+(y-305)/130)
  ln(d,[(x,y),(x+length,y+.4)],R.choice(('#48707b','#436679','#4d7581','#688187')),R.choice((.5,1,1.5)))
 return im
def step(d,x,y,i,n):
 z=0.78+(i%4)*.04
 poly(d,[(x-52*z,y),(x-21*z,y-17*z),(x+56*z,y-12*z),(x+70*z,y+3*z),(x+46*z,y+20*z),(x-43*z,y+17*z)],'#273e55')
 poly(d,[(x-52*z,y),(x-21*z,y-17*z),(x+56*z,y-12*z),(x+70*z,y+3*z),(x+43*z,y+10*z),(x-38*z,y+8*z)],'#516676')
 ln(d,[(x-39*z,y+3),(x-16*z,y-10),(x+40*z,y-9)],'#91a0a0',1)
STONES=[(235,430),(365,409),(507,391),(646,372),(789,360)]
def lantern(d,x,y,a,opening,sz,phase):
 # Box model in three spatial axes, y-axis rotation, finite-face painter order.
 v=[(vx,vy,vz) for vy in (-1,1) for vz in (-1,1) for vx in (-1,1)]
 pts=[]
 for u,b,w in v:
  u,z=u*math.cos(a)+w*math.sin(a),w*math.cos(a)-u*math.sin(a)
  f=sz/(4.7-z)
  pts.append((x+u*f*2.24,y+b*f*2.8-z*f*.56,z))
 faces=[((0,1,3,2),'#eabc84'),((4,6,7,5),'#6e4953'),((0,4,5,1),'#f6d099'),((2,3,7,6),'#99716b'),((0,2,6,4),'#d79170'),((1,5,7,3),'#b57c65')]
 el(d,x,y,sz*1.05,sz*1.05,'#6d6765')
 el(d,x,y,sz*.79,sz*.77,'#a98772')
 for k,c in sorted(faces,key=lambda f:sum(pts[i][2] for i in f[0])):
  xy=[pts[i][:2] for i in k];poly(d,xy,c);ln(d,xy+[xy[0]],'#5b4956',2)
  if k==(0,4,5,1) or k==(1,5,7,3):
   m=lambda i,j,u:tuple(mix(p,q,u) for p,q in zip(xy[i],xy[j]))
   if k==(0,4,5,1): q=[m(0,1,.33),m(0,1,.71),m(3,2,.71),m(3,2,.33)]
   else:q=[m(0,1,.30),m(0,1,.74),m(3,2,.74),m(3,2,.30)]
   ctr=tuple(sum(e[i] for e in q)/4 for i in (0,1))
   q=[(mix(ctr[0],p[0],opening),p[1]) for p in q];poly(d,q,'#ffe9a9')
def moth(d,x,y,wing,look,k,blink,mouth=False):
 def p(xx,yy):return x+xx*k*look,y+yy*k
 def sh(seq,c):poly(d,[p(*q) for q in seq],c)
 def E(xx,yy,rx,ry,c):el(d,*p(xx,yy),rx*k,ry*k,c)
 sh([(-9,0),(-37,-15),(-68,-48*wing),(-33,-50*wing),(-2,-30*wing),(10,-7)],'#677fb0')
 sh([(-11,4),(-44,8),(-61,34*wing),(-34,36*wing),(-5,13)],'#756c9b')
 sh([(-31,-10),(-58,-40*wing),(-37,-40*wing),(-11,-22*wing)],'#9eaccf')
 E(0,4,23,14,'#cf9eaa');E(16,-3,18,16,'#efc0b6')
 ln(d,[p(12,-15),p(14,-27),p(21,-31)],'#e6b7b0',2)
 ln(d,[p(22,-15),p(28,-25),p(37,-26)],'#e6b7b0',2)
 E(24,-6,3.4,.9 if blink else 4.3,'#302a49')
 if not blink:E(25,-8,1.2,1.2,'#fff1df')
 if mouth:E(30,4,3,2,'#895561')
 else:ln(d,[p(29,4),p(31,4)],'#895561',1)
def frame(bg,n,j):
 t=j/FPS;im=bg.copy();d=ImageDraw.Draw(im)
 for i,(x,y) in enumerate(STONES):step(d,x,y,i,n)
 for k in range(14):
  px=(k*93+n*55+t*(7+k%5))%960;py=295+math.sin(t*.9+k*1.5)*25+k%5*13
  el(d,px,py,.7+k%3*.3,.6,'#ad9b92')
 if n==0:
  mx=mix(122,250,easing((t-.2)/4));my=364-15*math.sin(.65*t);lx,ly,sz=659,318,24;target=(mx,my)
 elif n==1:
  mx,my=343,349;lx,ly,sz=632,305,37;target=(mx,my)
 elif n==2:
  mx,my=295,354;lx,ly,sz=650,311,31
  a=easing((t-2.55)/2.4);target=(mix(mx,508,a),mix(my,395,a))
 else:
  x=easing((t-1.6)/3.9);mx=mix(361,725,x);my=mix(364,325,x)-math.sin(x*math.tau*2)*9
  lx,ly,sz=765,304,25;target=(mix(487,mx+56,x),mix(392,my+29,x))
 light=Image.new('RGB',(W,H));ld=ImageDraw.Draw(light)
 tx,ty=target
 for k in range(11,0,-1):
  w=k*3+4;poly(ld,[(lx,ly-4),(tx-15,ty-w),(tx+15,ty+w),(lx,ly+4)],(24+(11-k)*3,15+(11-k)*2,9+(11-k)))
 # Screen-like additive overlay drawn behind the hand-authored subject.
 from PIL import ImageChops
 im=ImageChops.add(im,light);d=ImageDraw.Draw(im)
 lantern(d,lx,ly,(-.45+.8*easing((t-2.6)/2)) if n==2 else -.43+.09*math.sin(t),.70 if n in (0,1) else .48,sz,t)
 if n==1:
  ln(d,[(mx-5,my+10),(mx+19,my-16),(mx+24,my-22)],'#cf9eaa',4)
 moth(d,mx,my,.67+math.sin(t*(9 if n in (0,3) else 4))*.27,1,1.26 if n==1 else 1, n==1 and 2.0<t<2.75 or j%79 in (72,73,74), n in (0,2) and 1.2<t<3.9 and j%7<4)
 return im
ff=sp.check_output(['ffmpeg','-version'],text=True).splitlines()[0]
compositor=sha(Path(__file__))
def params(s):
 return digest(json.dumps([compositor,raw.decode(),s,ff,pillow],ensure_ascii=False,separators=(',',':')).encode())
def probe(p):
 q=sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(p)],timeout=8)
 return json.loads(q)['streams']
ledger=[];offset=0
for n,s in enumerate(spec['shots']):
 assert type(s['seconds']) is int and 1<=s['seconds']<=6
 key=params(s);p=OUT/(key+'.mp4');mark=OUT/(key+'.json');start=time.monotonic()
 valid=False
 if p.is_file() and mark.is_file():
  try:
   m=json.loads(mark.read_text());v=probe(p)[0]
   valid=m=={'key':key,'sha256':sha(p)} and (v['width'],v['height'],v['r_frame_rate'],int(v['nb_frames']))==(W,H,'24/1',s['seconds']*FPS)
  except (RuntimeError,ValueError,KeyError,sp.SubprocessError):pass
 if not valid:
  tmp=p.with_suffix('.partial.mp4');tmp.unlink(missing_ok=True)
  bg=background(n)
  try:
   with sp.Popen(['ffmpeg','-nostdin','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-threads','2','-preset','ultrafast','-crf','21','-pix_fmt','yuv420p',str(tmp)],stdin=sp.PIPE) as proc:
    deadline=time.monotonic()+60
    for j in range(s['seconds']*FPS):
     if time.monotonic()>deadline:
      proc.kill();raise TimeoutError('shot exceeded cooperative time budget')
     proc.stdin.write(frame(bg,n,j).tobytes())
    proc.stdin.close()
    if proc.wait(timeout=10):raise RuntimeError('encoder failed')
   v=probe(tmp)[0];assert (v['width'],v['height'],int(v['nb_frames']))==(W,H,s['seconds']*FPS)
   os.replace(tmp,p)
   stable(mark,json.dumps({'key':key,'sha256':sha(p)},sort_keys=True).encode())
  finally:tmp.unlink(missing_ok=True)
 ledger.append(dict(shot=s['id'],artifact=p.name,key=key,sha256=sha(p),cache_hit=valid,machine_seconds=round(time.monotonic()-start,3),logical_tick=n+1,film_start=str(Fraction(offset,FPS)),frames=s['seconds']*FPS))
 offset+=s['seconds']*FPS
stable(OUT/'ledger.json',json.dumps(ledger,indent=2).encode()+b'\n')
def stamp(x):
 ms=round(x*1000)
 a,ms=divmod(ms,1000);m,a=divmod(a,60);h,m=divmod(m,60)
 return f'{h:02}:{m:02}:{a:02},{ms:03}'
for k in ('en','zh'):
 text='';seconds=0
 for j,s in enumerate(spec['shots'],1):
  a,b=s['cue'];assert 0<=a<b<=s['seconds']
  text+=f"{j}\n{stamp(seconds+a)} --> {stamp(seconds+b)}\n{s[k]}\n\n";seconds+=s['seconds']
 stable(OUT/(k+'.srt'),text.encode())
if '--pictures' in sys.argv:sys.exit()
# Original sound score and foley from fixed authored note progression, no samples.
import array,wave
sr=24000;seconds=offset//FPS;out=array.array('h')
notes=[(0,57),(2.5,64),(5.5,62),(8.5,55),(11.5,60),(14.0,67),(17.0,64),(20.0,69),(22.0,57)]
for j in range(sr*seconds):
 t=j/sr; val=.018*math.sin(t*math.tau*77+1.4*math.sin(t*math.tau*.23))
 for ti,no in notes:
  a=t-ti
  if 0<=a<3:
   u=440*2**((no-69)/12);v=math.tau*u*a
   val+=.065*factor(a/.045)*math.exp(-1.26*a)*factor((3-a)*9)*(math.sin(v)+.31*math.sin(2*v)+.14*math.sin(4.04*v))
 for ti in (4.65,14.66,19.1,20.7,21.45):
  a=t-ti
  if 0<=a<.19:val+=.038*math.sin(math.tau*(180*a+360*a*a))*factor(a*180)*math.exp(-24*a)
 out.append(int(32767*val))
with wave.open(str(OUT/'score.wav'),'wb') as f:
 f.setparams((1,2,sr,0,'NONE','not compressed'));f.writeframes(out.tobytes())
voices=[];offset=0
for i,s in enumerate(spec['shots']):
 plain=OUT/(str(i)+'.txt');plain.write_text(s['en']); voice=OUT/(str(i)+'.wav')
 a,b=s['cue']
 cmd(['ffmpeg','-v','error','-y','-f','lavfi','-i',f'flite=textfile={plain.name}:voice={s["voice"]}','-ar',str(sr),str(voice)],cwd=OUT)
 with wave.open(str(voice),'rb') as f:assert f.getnframes()/f.getframerate()<=b-a
 voices.append((voice,round((offset+a)*1000)));offset+=s['seconds']
concat=OUT/'concat.txt';concat.write_text(''.join("file '"+m['artifact']+"'\n" for m in ledger))
args=['ffmpeg','-v','error','-y','-f','concat','-safe','1','-i',concat.name,'-i','score.wav']
filters=[]
for i,(voice,start) in enumerate(voices):
 args+=['-i',voice.name];filters.append(f'[{i+2}:a]adelay={start},volume={(.76,1.05,.94,1.12)[i]}[v{i}]')
filters+=['[1:a]volume=1.0[bg]','[bg]'+''.join(f'[v{i}]' for i in range(len(voices)))+f'amix=inputs={len(voices)+1}:duration=first:normalize=0,alimiter=limit=.78:level=false,pan=stereo|c0=c0|c1=c0[a]']
for k in ('zh','en'):args+=['-i',k+'.srt']
p=OUT/'pilot.mp4';tmp=p.with_suffix('.partial.mp4')
cmd(args+['-filter_complex',';'.join(filters),'-map','0:v:0','-map','[a]','-map','6:s:0','-map','7:s:0','-metadata:s:s:0','language=zho','-metadata:s:s:1','language=eng','-c:v','copy','-c:a','aac','-b:a','128k','-c:s','mov_text','-movflags','+faststart',tmp.name],timeout=25,cwd=OUT)
os.replace(tmp,p)
poster=frame(background(2),2,114);d=ImageDraw.Draw(poster)
tile(d,0,0,960,104,'#15243b');d.text(pt(53,26),spec['title_zh'],font=font(70),fill='#f7ddab');d.text(pt(55,69),spec['title_en'],font=font(29),fill='#d2b7ad')
poster.save(OUT/'poster.png');poster.resize((1280,720),Image.Resampling.LANCZOS).save(OUT/'thumbnail.jpg',quality=91)
print(json.dumps({'file':p.name,'bytes':p.stat().st_size,'sha256':sha(p),'timeline_seconds':offset,'logical_commits':len(ledger),'ffmpeg':ff},ensure_ascii=False))
