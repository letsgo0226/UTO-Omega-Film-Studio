"""Single-process bounded frame ledger; no renderer or network access."""
import hashlib, json, time, tempfile
from pathlib import Path
from ct_omega import Clock

def inspect_frames(root, clock, max_steps=100, seconds=10):
    if type(max_steps) is not int or max_steps < 1 or not 0 < seconds <= 3600:
        raise ValueError('invalid budget')
    deadline = time.monotonic() + seconds
    checked = accepted = 0
    for p in sorted(Path(root).glob('frame_*.png')):
        if checked >= max_steps or time.monotonic() >= deadline: break
        checked += 1
        # Verify decoding, not artistic quality.
        from PIL import Image
        try:
            data = p.read_bytes()
            import io
            with Image.open(io.BytesIO(data)) as im:
                if im.format != 'PNG': continue
                im.verify()
            with Image.open(io.BytesIO(data)) as im: im.load()
        except (OSError, ValueError, SyntaxError): continue
        if time.monotonic() >= deadline: break
        accepted += clock.accept(p.name, hashlib.sha256(data).hexdigest())
    return dict(checked=checked, accepted=accepted, tau=clock.tau)

if __name__ == '__main__':
    from PIL import Image
    with tempfile.TemporaryDirectory() as d:
        root=Path(d); p=root/'clock.json'
        Image.new('RGB',(8,8),'blue').save(root/'frame_0001.png')
        Image.new('RGB',(8,8),'red').save(root/'frame_0002.png')
        (root/'frame_0003.png').write_bytes(b'invalid')
        a=inspect_frames(root,Clock(p),1); assert a==dict(checked=1,accepted=1,tau=1)
        b=inspect_frames(root,Clock(p)); assert b==dict(checked=3,accepted=1,tau=2)
        c=inspect_frames(root,Clock(p)); assert c==dict(checked=3,accepted=0,tau=2)
        print(json.dumps(dict(tests='passed',first=a,resume=b,replay=c)))
