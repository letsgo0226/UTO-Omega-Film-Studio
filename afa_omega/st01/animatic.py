"""AFA-Omega ST01: deterministic, original 12-second timed story animatic.
Requires Pillow; standalone offline only. Not a Blender render or award-grade film.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

FPS = 12
FRAME_COUNT = 144
SIZE = (480, 270)
SHOTS = (
    (0, 35, "Alone / a diminishing tide"),
    (36, 71, "Discovery / a stranded luminous seed"),
    (72, 107, "Choice / share the final current"),
    (108, 143, "Hope / the waters join"),
)
PALETTE = {"sky": (10, 24, 55), "deep": (14, 42, 76), "sea": (26, 91, 122),
           "spirit": (87, 206, 222), "seed": (255, 222, 130), "white": (242, 250, 246)}

def smooth(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t*t*(3-2*t)

def describe(frame: int) -> dict:
    if type(frame) is not int or not 0 <= frame < FRAME_COUNT:
        raise ValueError("invalid frame")
    shot_index = frame // 36
    local = (frame % 36)/35
    return {"frame": frame, "shot": shot_index + 1, "shot_title": SHOTS[shot_index][2],
            "time_seconds": [frame, FPS], "progress": round(local, 6)}

def render(frame: int) -> Image.Image:
    d = describe(frame)
    w, h = SIZE
    idx = d["shot"] - 1
    t = (frame % 36) / 35
    im = Image.new("RGB", SIZE, PALETTE["sky"])
    pen = ImageDraw.Draw(im)
    # A modest painted horizon; emphasis on composition and legibility, not detail.
    for y in range(85, h):
        k = (y - 85) / (h - 85)
        pen.line((0, y, w, y), fill=(14 + int(14*k), 42 + int(46*k), 76 + int(38*k)))
    # Distant land and moving tide; the water line carries the visual story.
    pen.polygon([(0, 140), (65, 105), (140, 128), (205, 110), (280, 133), (365, 105), (480, 138), (480, 165), (0, 165)], fill=(17, 48, 81))
    tide = [205, 208, 224, 180][idx]
    if idx == 3:
        tide = int(224 - 48*smooth(t))
    pen.polygon([(0, tide), (480, tide), (480, h), (0, h)], fill=PALETTE["sea"])
    for j in range(3):
        x = int(22 + j*166 + 18*math.sin((frame+j*17)*0.06))
        pen.arc((x, tide+8+j*8, x+104, tide+18+j*8), 185, 355, fill=(70, 161, 174), width=2)
    # Original blue ocean spirit's facial expression and travel is tied to shot timing.
    x = 125 + (int(62*smooth(t)) if idx==2 else int(20*math.sin(t*math.pi)))
    y = 169 - (int(9*math.sin(t*math.pi)) if idx in (1,2) else 0)
    pen.ellipse((x-48, y-24, x+48, y+24), fill=PALETTE["spirit"])
    pen.polygon(((x-38,y), (x-78,y-21), (x-73,y+24)), fill=PALETTE["spirit"])
    pen.ellipse((x+15,y-10,x+22,y-3), fill=(5,24,42))
    if idx==2:
        pen.arc((x+12,y-2,x+30,y+13), 10, 140, fill=(5,24,42), width=2)
    else:
        pen.line((x+16,y+10,x+25,y+11), fill=(5,24,42), width=2)
    # The seed's location and light respond to the character's choice.
    sx, sy = 346, 183
    glow = 8
    if idx==1:glow = int(7+9*smooth(t))
    if idx==2:glow = int(15+13*smooth(t))
    if idx==3:glow = int(27-5*smooth(t))
    for radius, col in ((glow+16,(38,85,91)),(glow,(90,143,123)),(7,PALETTE["seed"])):
        pen.ellipse((sx-radius,sy-radius,sx+radius,sy+radius), fill=col)
    if idx>=2:
        flow = smooth(t)
        pen.arc((x+40, y-12, 340, 220), 10, 155, fill=(131,227,215), width=max(2,int(2+4*flow)))
    # Four distinct shots, with limited placement markers for editorial review.
    pen.rectangle((8,8,140,25), fill=(9,25,46))
    pen.text((13,11), f"SHOT {idx+1}/4   {frame/FPS:04.1f}s", fill=PALETTE["white"])
    return im

def build(outdir: Path, frames: int = FRAME_COUNT):
    if not 1 <= frames <= FRAME_COUNT:raise ValueError("frames outside validated budget")
    outdir.mkdir(parents=True, exist_ok=True)
    manifest = {"format":"AFA-OMEGA-ST01-v1","fps": FPS, "width":SIZE[0],
                "height":SIZE[1], "frames":frames, "shots":[],
                "source":"original procedural 2D animatic; no third-party assets"}
    for a,b,title in SHOTS:
        if a >= frames:break
        manifest["shots"].append({"start_frame":a,"end_frame":min(b,frames-1),"title":title})
    for frame in range(frames):
        img = render(frame)
        path = outdir / f"frame_{frame:04d}.png"
        img.save(path, format="PNG")
    manifest["frame_hashes"] = {
        f"frame_{frame:04d}.png":hashlib.sha256((outdir/f"frame_{frame:04d}.png").read_bytes()).hexdigest()
        for frame in range(frames)}
    (outdir/"manifest.json").write_text(json.dumps(manifest,sort_keys=True,indent=2)+"\n",encoding="utf-8")
    return manifest

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--frames",type=int,default=FRAME_COUNT)
    args=parser.parse_args()
    result=build(args.out,args.frames)
    print(json.dumps({"frames":result["frames"],"fps":FPS,"duration_seconds":result["frames"]/FPS,
                      "manifest":str(args.out/"manifest.json")},sort_keys=True))

if __name__=="__main__":main()
