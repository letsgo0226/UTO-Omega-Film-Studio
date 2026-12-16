"""AFA-Omega ST02-B native 1080p raster research frames, no workflow or upload.

Self-contained original coordinate-based painter. Directly draws 1920x1080 geometry,
not pixel upscaling of the original 640x360 movie. Still a simple proof of concept:
more pixels are NOT a proxy for professionally illustrated details.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

W,H,FPS,COUNT = 1920,1080,12,360
SHOTS=('The ebb','The seed','The choice','The current','The tide')
STARS=tuple((x,y,r) for x,y,r in ((lambda q:(q.randrange(8,632),q.randrange(10,170),q.randrange(1,3)))(random.Random(20261216+i)) for i in range(35)))

def ease(x):
    x=max(0.,min(1.,float(x)))
    return x*x*(3-2*x)

def frame_info(f):
    if type(f) is not int or not 0<=f<COUNT: raise ValueError('invalid frame')
    return (f//72,(f%72)/71)

def render(f, size=(W,H)):
    ix,t=frame_info(f)
    if size not in ((W,H),(640,360)): raise ValueError('unsupported raster size')
    w,h=size; sx,sy=w/640,h/360; line_scale=min(sx,sy)
    X=lambda v:round(v*sx)
    Y=lambda v:round(v*sy)
    im=Image.new('RGB',(w,h),(0,0,0)); d=ImageDraw.Draw(im)
    for y in range(h):
        v=y/h
        d.line((0,y,w,y),fill=(int(8+15*v),int(22+46*v),int(53+43*v)))
    for x,y,r in STARS:
        q=(math.sin(f*.06+x*.07)+1)/2
        c=int(95+130*q)
        d.ellipse((X(x-r),Y(y-r),X(x+r),Y(y+r)),fill=(c,c,min(255,c+28)))
    drift=4*math.sin(f*.013)
    def poly(coords,color):d.polygon([(X(x),Y(y)) for x,y in coords],fill=color)
    poly([(0,215),(80+drift,135),(180,200),(285-drift,119),(400,196),(535+drift,139),(640,207),(640,360),(0,360)],(16,41,73))
    poly([(0,256),(95-drift,192),(190,237),(345+drift,176),(495,232),(615,186),(640,216),(640,360),(0,360)],(18,58,87))
    water=267+34*ease(f/215) if ix<3 else 301-92*ease((f-216)/143)
    poly([(0,water),(640,water),(640,360),(0,360)],(25,105,137))
    for j in range(6):
        y=water+9+9*j
        if y<360:
            shift=20*math.sin(f*.04+j*2)
            for x in (-60,170,400):
                d.arc((X(x+shift),Y(y),X(x+165+shift),Y(y+21)),190,350,fill=(63,163,181),width=max(1,round(2*line_scale)))
    px=153+115*ease((f-126)/123)+7*math.sin(f*.05)
    py=225+6*math.sin(f*.09)
    d.ellipse((X(px-67),Y(py-28),X(px+56),Y(py+30)),fill=(93,204,219))
    poly([(px-49,py-5),(px-95,py-27),(px-91,py+27)],(83,185,210))
    poly([(px-12,py-22),(px+5,py-48),(px+24,py-19)],(101,216,227))
    d.ellipse((X(px+29),Y(py-11),X(px+36),Y(py-4)),fill=(8,28,47))
    d.arc((X(px+29),Y(py+2),X(px+51),Y(py+18)),12,152,fill=(8,43,58),width=max(1,round(2*line_scale)))
    # Glow computed at requested resolution, not from a resized low-res frame.
    sx_seed,sy_seed=502,243
    strength=max(.2,ease((f-82)/110))
    rad=13+27*strength+12*ease((f-265)/70)
    glow=Image.new('RGBA',(w,h),(0,0,0,0));gd=ImageDraw.Draw(glow)
    gd.ellipse((X(sx_seed-rad),Y(sy_seed-rad),X(sx_seed+rad),Y(sy_seed+rad)),fill=(232,195,93,155))
    glow=glow.filter(ImageFilter.GaussianBlur(max(1,22*line_scale)))
    im=Image.alpha_composite(im.convert('RGBA'),glow)
    d=ImageDraw.Draw(im)
    d.ellipse((X(492),Y(230),X(512),Y(256)),fill=(250,224,158,255))
    d.ellipse((X(498),Y(236),X(506),Y(248)),fill=(255,248,209,255))
    # Film-time-dependent current: higher output pixel count doesn't add new story.
    current=ease((f-185)/90)
    for j in range(27):
        t2=j/26
        if t2>current:break
        x=px+47+(sx_seed-px-59)*t2
        y=py+8+28*math.sin(t2*math.pi)
        radius=2+j%3
        d.ellipse((X(x-radius),Y(y-radius),X(x+radius),Y(y+radius)),fill=(145,233,222,255))
    if ix==4:
        for j in range(18):
            x=sx_seed+(j-9)*19
            y=200-27*math.sin(f*.07+j*.8)
            radius=2+j%3
            d.ellipse((X(x-radius),Y(y-radius),X(x+radius),Y(y+radius)),fill=(171,231,199,190))
    return im.convert('RGB')

def estimate(frames=COUNT):
    if type(frames) is not int or not 1<=frames<=COUNT:raise ValueError('invalid frames')
    return {'frames':frames,'resolution':[W,H],'frame_rgb_bytes':W*H*3,
            'all_frames_uncompressed_rgb_bytes':frames*W*H*3,
            'scale_vs_640x360_pixels':9,'estimated_only':True,
            'note':'raw pixel arithmetic; not measured memory, encoding size, runtime or price'}

def build(folder,frames):
    if not frames or len(frames)>8 or any(type(i) is not int or not 0<=i<COUNT for i in frames) or len(set(frames))!=len(frames):raise ValueError('1..8 unique valid frames only')
    folder=Path(folder); folder.mkdir(parents=True,exist_ok=True)
    files={}
    for i in frames:
        p=folder/f'frame_{i:04d}_1080p.png';render(i).save(p,format='PNG')
        with Image.open(p) as check:
            check.load()
            if check.size!=(W,H):raise ValueError('wrong generated size')
        files[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    result={'stage':'AFA-ST02B','frame_hashes':files,'source_type':'original native-resolution procedural coordinate draw','size':[W,H],
            'full_duration_rendered':False,'artistic_quality_verified':False,'estimated_resources':estimate()}
    (folder/'manifest.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n')
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True)
    p.add_argument('--frames',type=int,nargs='+',default=[0,72,144,216,288]);a=p.parse_args()
    r=build(a.out,a.frames)
    print(json.dumps({'stage':r['stage'],'frames':len(r['frame_hashes']),'size':r['size'],'estimated_resources':r['estimated_resources']}))
if __name__=='__main__':main()
