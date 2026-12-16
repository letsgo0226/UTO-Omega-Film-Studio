"""AFA-Omega ST02: bounded offline 30-second proof-of-craft sketch.
Original procedural art and synthesized sound. Not a finished film.
"""
import argparse
import hashlib
import json
import math
import random
import struct
import wave
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

FPS, COUNT, SIZE, RATE = 12, 360, (640, 360), 16000
SCENES = ('The ebb', 'The seed', 'The choice', 'The current', 'The tide')
RNG = random.Random(20261216)
STARS = tuple((RNG.randrange(8, 632), RNG.randrange(10, 170), RNG.randrange(1, 3)) for _ in range(35))


def ease(x):
    x = max(0., min(1., x))
    return x*x*(3-2*x)


def shot(frame):
    if type(frame) is not int or not 0 <= frame < COUNT:
        raise ValueError('frame outside 0..359')
    return frame//72, (frame%72)/71


def art(frame):
    ix, local = shot(frame)
    phase = frame/(COUNT-1)
    width, height = SIZE
    im = Image.new('RGB', SIZE)
    draw = ImageDraw.Draw(im)
    for y in range(height):
        k = y/height
        draw.line((0,y,width,y), fill=(int(8+15*k), int(22+46*k), int(53+43*k)))
    for x,y,r in STARS:
        glow = (math.sin(frame*.06+x*.07)+1)/2
        shade = int(95+130*glow)
        draw.ellipse((x-r,y-r,x+r,y+r), fill=(shade,shade,int(min(255,shade+28))))
    # Three parallax mountain layers, no external textures.
    drift = int(4*math.sin(frame*.013))
    draw.polygon([(0,215),(80+drift,135),(180,200),(285-drift,119),(400,196),(535+drift,139),(640,207),(640,360),(0,360)],fill=(16,41,73))
    draw.polygon([(0,256),(95-drift,192),(190,237),(345+drift,176),(495,232),(615,186),(640,216),(640,360),(0,360)],fill=(18,58,87))
    # Tide initially falls and later returns, linked to the choice.
    if ix < 3:
        water_y = int(267+34*ease(frame/215))
    else:
        water_y = int(301-92*ease((frame-216)/143))
    draw.polygon([(0,water_y),(640,water_y),(640,360),(0,360)],fill=(25,105,137))
    for j in range(6):
        y = water_y + 9 + 9*j
        if y < height:
            shift = int(20*math.sin(frame*.04+j*2))
            for x in (-60,170,400):
                draw.arc((x+shift,y,x+165+shift,y+21),190,350,fill=(63,163,181),width=2)
    # Ocean spirit is a simple original drawing; animate travel and hesitation.
    travel = 115*ease((frame-126)/123)
    px = int(153+travel+7*math.sin(frame*.05))
    py = int(225+6*math.sin(frame*.09))
    draw.ellipse((px-67,py-28,px+56,py+30),fill=(93,204,219))
    draw.polygon([(px-49,py-5),(px-95,py-27),(px-91,py+27)],fill=(83,185,210))
    draw.polygon([(px-12,py-22),(px+5,py-48),(px+24,py-19)],fill=(101,216,227))
    draw.ellipse((px+29,py-11,px+36,py-4),fill=(8,28,47))
    draw.arc((px+29,py+2,px+51,py+18),12,152,fill=(8,43,58),width=2)
    # Soft seed glow on a separate layer; exact size is controlled by timeline.
    glow = Image.new('RGBA', SIZE, (0,0,0,0))
    gd = ImageDraw.Draw(glow)
    sx, sy = 502, 243
    luminosity = ease((frame-82)/110)
    luminosity = max(.2, luminosity)
    radius = int(13+27*luminosity+12*ease((frame-265)/70))
    gd.ellipse((sx-radius,sy-radius,sx+radius,sy+radius),fill=(232,195,93,155))
    glow = glow.filter(ImageFilter.GaussianBlur(22))
    im = Image.alpha_composite(im.convert('RGBA'),glow)
    draw = ImageDraw.Draw(im)
    draw.ellipse((sx-10,sy-13,sx+10,sy+13),fill=(250,224,158,255))
    draw.ellipse((sx-4,sy-7,sx+4,sy+5),fill=(255,248,209,255))
    # Exchange: a current emerges as a curved series of luminous motes.
    strength = ease((frame-185)/90)
    if strength:
        for j in range(27):
            t = j/26
            if t > strength: break
            x = int(px+47+(sx-px-59)*t)
            y = int(py+8+28*math.sin(t*math.pi))
            rr = 2 + (j%3)
            draw.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(145,233,222,255))
    if ix == 4:
        for j in range(18):
            x = int(sx+(j-9)*19)
            y = int(200-27*math.sin(frame*.07+j*.8))
            rr = 2+j%3
            draw.ellipse((x-rr,y-rr,x+rr,y+rr),fill=(171,231,199,190))
    return im.convert('RGB')


def sound(out, seconds=30):
    if type(seconds) not in (int,float) or not 0 < seconds <= 30:
        raise ValueError('invalid sound duration')
    notes = (196.0, 246.94, 293.66, 329.63, 293.66)
    n = round(seconds*RATE)
    with wave.open(str(out),'wb') as wav:
        wav.setnchannels(1); wav.setsampwidth(2); wav.setframerate(RATE)
        for start in range(0,n,4096):
            buf = bytearray()
            for i in range(start,min(n,start+4096)):
                t = i/RATE
                ix = min(4,int(t//6))
                freq = notes[ix]
                env = min(1,t/.7,max(0,(seconds-t)/1.5))
                wobble = 1+.015*math.sin(2*math.pi*.35*t)
                v = env*(.12*math.sin(2*math.pi*freq*t*wobble)+.035*math.sin(2*math.pi*freq*1.5*t))
                buf += struct.pack('<h',int(max(-1,min(1,v))*32767))
            wav.writeframesraw(buf)
    return n


def build(folder, frames=COUNT):
    if type(frames) is not int or not 1 <= frames <= COUNT:
        raise ValueError('frames outside 1..360')
    folder = Path(folder); folder.mkdir(parents=True,exist_ok=True)
    digests = {}
    for i in range(frames):
        path=folder/f'frame_{i:04d}.png'
        art(i).save(path)
        digests[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
    wav=folder/'score.wav'
    sound(wav,frames/FPS)
    manifest={'format':'AFA-ST02-sketch-v1','fps':FPS,'size':SIZE,'frames':frames,
              'score_hz':RATE,'scene_names':SCENES,'frame_sha256':digests,
              'score_sha256':hashlib.sha256(wav.read_bytes()).hexdigest(),
              'rights':'Original procedural drawings and original synthesized sound only'}
    (folder/'manifest.json').write_text(json.dumps(manifest,sort_keys=True,indent=2)+'\n')
    return manifest


def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True,type=Path)
    p.add_argument('--frames',type=int,default=COUNT);a=p.parse_args()
    m=build(a.out,a.frames)
    print(json.dumps({'frames':m['frames'],'fps':FPS,'seconds':m['frames']/FPS,
                      'size':SIZE,'score':str(a.out/'score.wav')}))


if __name__ == '__main__':main()
