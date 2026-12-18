"""AFA-Omega ST03-B: original 5-shot, character-acting animatic, offline.

This creates a 30 s, 24 fps, 960x540 2D film draft with synthesized sound.
All artwork and audio are generated here; no licensed assets or cloud runs.
A technical/directorial animatic, not an award-ready film.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import wave
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

WIDTH, HEIGHT, FPS, N, AUDIO_RATE = 960, 540, 24, 720, 16000
SHOTS = ("Ebb", "Discovery", "Hesitation", "Gift", "Open hope")
FRAMES_PER_SHOT = 144
PALETTE = {"deep": (8, 23, 49), "spirit": (95, 204, 215),
           "gold": (255, 226, 159), "sea": (32, 101, 133)}
_rng = np.random.default_rng(20261218)
STARS = tuple((int(x), int(y), int(r)) for x,y,r in zip(
    _rng.integers(7, WIDTH-7, 85), _rng.integers(15, HEIGHT//2, 85),
    _rng.integers(1, 3, 85)))

def ease(t):
    t = max(0.0, min(1.0, float(t)))
    return t*t*(3-2*t)

def timeline(frame):
    if type(frame) is not int or not 0 <= frame < N:
        raise ValueError("frame outside 0..719")
    return frame//FRAMES_PER_SHOT, (frame % FRAMES_PER_SHOT)/(FRAMES_PER_SHOT-1)

# Compute the basic night sky once; new scenes use their own distinct composition.
_yy = np.linspace(0, 1, HEIGHT, dtype=np.float32)[:,None]
_sky = np.repeat(np.clip(np.stack([8+13*_yy, 22+32*_yy, 48+35*_yy], axis=-1), 0, 255).astype('uint8'), WIDTH, axis=1)
SKY = Image.fromarray(_sky, 'RGB')

def circle(draw, x,y,r,fill):
    draw.ellipse((int(x-r),int(y-r),int(x+r),int(y+r)), fill=fill)

def stars(draw, frame, transparency=1.0):
    for i,(x,y,r) in enumerate(STARS):
        light = 118 + int(85*(1+math.sin(i*2.3 + frame*.024))/2)
        col=(int(light*.82*transparency),int(light*.9*transparency),int(light*transparency))
        circle(draw,x,y,r,col)

def terrain(draw, depth=0, advance=0):
    shift = int(8*math.sin(advance*.01))
    draw.polygon([(0,341),(115+shift,236),(275,326),(455-shift,216),(652,336),(820+shift,238),(960,333),(960,540),(0,540)], fill=(18,46,76))
    draw.polygon([(0,393),(125-shift,337),(300,390),(485+shift,300),(676,376),(873,305),(960,349),(960,540),(0,540)], fill=(20,61,88))

def ocean(draw, y, frame, strength=1):
    y=int(y)
    draw.polygon([(0,y),(WIDTH,y),(WIDTH,HEIGHT),(0,HEIGHT)], fill=(26,102,129))
    for k in range(6):
        v=y+14+19*k
        if v>=HEIGHT:break
        xoff=20*math.sin(.027*frame+k*.8)
        for n in range(4):
            x= -120+n*288+xoff
            draw.arc((int(x),int(v),int(x+206),int(v+20)),185,352,fill=(55,139,158),width=2)

def seed_overlay(image, x, y, scale=1, light=1, sprout=0):
    # Localized glow follows the seed, not a resized texture.
    radius=int(43*scale*light)
    mask=Image.new('RGBA', image.size, (0,0,0,0))
    glow=ImageDraw.Draw(mask)
    circle(glow,x,y,radius,(251,181,74,int(115*light)))
    mask=mask.filter(ImageFilter.GaussianBlur(max(3,23*scale)))
    image=Image.alpha_composite(image.convert('RGBA'),mask)
    d=ImageDraw.Draw(image)
    seedwidth,seedheight=12*scale,18*scale
    d.ellipse((int(x-seedwidth),int(y-seedheight),int(x+seedwidth),int(y+seedheight)),fill=(255,221,148,255))
    d.ellipse((int(x-4*scale),int(y-9*scale),int(x+4*scale),int(y+6*scale)), fill=(255,251,217,255))
    if sprout:
        top_y=y-int(48*scale*sprout)
        d.line((int(x),int(y-13*scale),int(x+5*scale),int(top_y)),fill=(129,218,145),width=max(2,int(4*scale)))
        if sprout > .18:
            d.ellipse((int(x+4*scale),int(top_y),int(x+35*scale*sprout),int(top_y+15*scale)),fill=(114,210,158,255))
            d.ellipse((int(x-30*scale*sprout),int(top_y+9*scale),int(x+5*scale),int(top_y+23*scale)), fill=(105,196,158,255))
    return image

def spirit(draw, x,y,scale,frame, mood='aware', energy=1):
    # Simple acting keys: blink, downturned mouth, pupil direction, tail fatigue.
    turquoise = tuple(int(v*energy+35*(1-energy)) for v in PALETTE['spirit'])
    x,y,scale=float(x),float(y),float(scale)
    tail = math.sin(frame*.055) * (14 if mood=='playful' else 5 if mood=='rest' else 9)
    draw.ellipse((int(x-75*scale),int(y-38*scale),int(x+68*scale),int(y+40*scale)),fill=turquoise)
    draw.polygon([(int(x-61*scale),int(y)),(int(x-125*scale),int(y-(35+tail)*scale)),(int(x-124*scale),int(y+(35+tail)*scale))],fill=(75,179,198))
    draw.polygon([(int(x-9*scale),int(y-32*scale)),(int(x+9*scale),int(y-77*scale)),(int(x+41*scale),int(y-31*scale))],fill=(103,214,217))
    eye_x=x+38*scale
    eye_y=y-12*scale
    # Blink with expressive timing across closeups.
    blink=(frame%131 in (70,71,72)) or (mood=='rest')
    if blink:
        draw.arc((int(eye_x-7*scale),int(eye_y-4*scale),int(eye_x+10*scale),int(eye_y+5*scale)),0,180,fill=(4,37,56),width=max(2,int(2*scale)))
    else:
        circle(draw,eye_x,eye_y,max(2,5*scale),(7,35,57))
        circle(draw,eye_x+1*scale,eye_y-2*scale,max(1,1.5*scale),(245,248,238))
    if mood in ('worry','hesitate','tired'):
        draw.arc((int(x+37*scale),int(y+6*scale),int(x+63*scale),int(y+20*scale)),182,349,fill=(9,67,76),width=max(2,int(2*scale)))
        draw.line((int(x+26*scale),int(y-33*scale),int(x+46*scale),int(y-26*scale)),fill=(12,70,75),width=max(2,int(2.4*scale)))
    else:
        draw.arc((int(x+39*scale),int(y+4*scale),int(x+66*scale),int(y+24*scale)),5,150,fill=(13,73,79),width=max(2,int(2*scale)))

def draw_frame(frame):
    ix, t = timeline(frame)
    im=SKY.copy()
    d=ImageDraw.Draw(im)
    if ix == 0: # Establish diminishing water & vulnerable spirit.
        stars(d,frame)
        terrain(d,advance=frame)
        water=371+112*ease(t)
        ocean(d,water,frame)
        d.polygon([(0,int(water)-7),(960,int(water)-7),(960,int(water)),(0,int(water))],fill=(58,134,153))
        spirit(d,225,340-13*math.sin(t*math.pi),.78,frame,mood='playful' if t<.31 else 'worry')
        im=seed_overlay(im,763,342,.65,light=.68)
        d=ImageDraw.Draw(im)
        # Small contour marks reveal newly exposed sand.
        for x in range(440,880,60):
            d.arc((x,440,x+39,453),181,356,fill=(116,108,101),width=2)
    elif ix == 1: # Low angle/close-up: a fragile isolated seed.
        for y in range(285,HEIGHT):
            z=(y-285)/(HEIGHT-285)
            d.line((0,y,960,y),fill=(44+int(16*z),63+int(7*z),73+int(2*z)))
        # Near focal details: hairline cracks in dry sand.
        for n in range(9):
            x=50+n*135
            y=410+int(8*math.sin(n*2.6))
            d.line([(x,y),(x+24,y+12),(x+57,y+6),(x+80,y+22)], fill=(113,105,95),width=2)
        # Tiny distant spirit, deliberately not same wide composition.
        spirit(d,117,295,.24,frame,mood='worry')
        pulse=.73+.19*math.sin(t*math.pi*5)**2
        im=seed_overlay(im,603,340,3.9,light=pulse)
        d=ImageDraw.Draw(im)
        for n in range(5):
            d.arc((520+n*35,470+n%2*7,568+n*35,480+n%2*7),190,350,fill=(130,103,85),width=2)
    elif ix == 2: # Reaction close-up: eyes and recoil sell the choice.
        stars(d,frame,transparency=.62)
        terrain(d,advance=frame)
        d.rectangle((0,460,960,540),fill=(27,82,111))
        recoil=48*math.sin(math.pi*ease(t))
        x=425 - recoil + 20*ease(max(0,(t-.63)*2.8))
        y=314+int(9*math.sin(t*math.pi))
        spirit(d,x,y,2.15,frame,mood='hesitate')
        im=seed_overlay(im,830,258,.77,light=.54+.16*t)
        d=ImageDraw.Draw(im)
        if t>.72:
            # Shift eyeline deliberately toward the isolated seed.
            d.arc((int(x+134),int(y+50),int(x+200),int(y+80)),180,340,fill=(117,201,205),width=3)
    elif ix == 3: # Purpose-driven over-shoulder flow.
        stars(d,frame,transparency=.65)
        terrain(d,advance=frame)
        ocean(d,455,frame)
        energy=1-.26*ease(t)
        spirit(d,228+25*ease(t),343,1.25,frame,mood='tired',energy=energy)
        # Finite path: movement is connected across the dry gap, not endless magic.
        strength=ease((t-.13)/.75)
        for k in range(int(53*strength)):
            q=k/52
            x=320+(760-320)*q
            y=357+48*math.sin(q*math.pi)-8*ease(q)
            r=3.5+2.6*math.sin(q*math.pi)
            circle(d,x,y,r,(119,224,206))
            if k%6==0:
                circle(d,x,y-10*math.sin(q*math.pi),1.8,(207,241,227))
        im=seed_overlay(im,779,350,.9,light=.62+.55*strength)
    else: # Composition changes to a quiet dawn and final held tableau.
        for y in range(260):
            z=ease(t)
            col=(int(10+30*z+y*.018), int(28+25*z+y*.035), int(58+20*z+y*.018))
            d.line((0,y,WIDTH,y),fill=col)
        stars(d,frame,transparency=max(.3,1-.62*ease(t)))
        terrain(d,advance=frame)
        ocean(d,465-20*ease(t),frame)
        d.polygon([(380,460),(720,388),(812,442),(590,478)],fill=(38,122,145))
        # No smiling triumph; exhausted spirit closes its eye.
        spirit(d,244,408,.76,frame,mood='rest',energy=.82)
        sprout=ease((t-.14)/.65)
        im=seed_overlay(im,728,382,1.13,light=.7+.25*sprout,sprout=sprout)
        if t>.85:
            # Last >1 sec is predominantly a held emotional outcome.
            pass
    return im.convert('RGB')

def render_sound(path):
    n=AUDIO_RATE*30
    t=np.arange(n,dtype=np.float64)/AUDIO_RATE
    # Original sparse sustained tones; avoid costly external music models/services.
    notes=np.array([164.81,196.0,174.61,146.83,220.0])
    idx=np.minimum((t//6).astype(np.int32),4)
    hz=notes[idx]
    env=np.minimum(1,np.minimum(t/.8,(30-t)/1.25))
    melody=np.sin(2*np.pi*hz*t)+.21*np.sin(2*np.pi*1.505*hz*t)
    # Environment/tension scale follows the film act structure, without voiceover.
    volume=np.array([.065,.052,.036,.082,.07])[idx]
    tension=.018*np.sin(2*np.pi*(64+.6*np.sin(t*.3))*t)
    sound=env*(volume*melody+tension*.4)
    fades=np.minimum(1,np.maximum(0,np.minimum((t%6)/.24,(6-t%6)/.24)))
    sound*=.58+.42*fades
    sound=np.clip(sound,-.95,.95)
    pcm=(sound*32767).astype('<i2')
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(AUDIO_RATE)
        f.writeframes(pcm.tobytes())
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def build(out, frames=N):
    if type(frames) is not int or not 1<=frames<=N:
        raise ValueError('frames outside 1..720')
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    digests={}
    for i in range(frames):
        path=out/f'frame_{i:04d}.png'
        draw_frame(i).save(path,format='PNG')
        digests[path.name]=hashlib.sha256(path.read_bytes()).hexdigest()
    audio_sha=render_sound(out/'score.wav')
    manifest={'stage':'AFA-OMEGA-ST03B-1','status':'timed 2D animatic; no human artistic signoff',
        'width':WIDTH,'height':HEIGHT,'fps':FPS,'frames':frames,
        'shot_boundaries':[0,144,288,432,576,720],
        'source_story':'ST03 five-shot director proposal; no external assets',
        'original_audio_sha256':audio_sha,'frames_sha256':digests,
        'release_ready':False}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n',encoding='utf-8')
    return manifest

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out',required=True,type=Path)
    p.add_argument('--frames',type=int,default=N)
    a=p.parse_args()
    result=build(a.out,a.frames)
    print(json.dumps({'frames':result['frames'],'fps':result['fps'],'size':[WIDTH,HEIGHT], 'shot_count':5,'release_ready':False}))

if __name__=='__main__':main()
