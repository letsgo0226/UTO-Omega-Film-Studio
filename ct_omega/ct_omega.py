import hashlib, json, os, tempfile, time
from fractions import Fraction
from pathlib import Path

class Clock:
    def __init__(self, path, fps=24):
        self.path = Path(path)
        if type(fps) is not int or fps <= 0: raise ValueError('fps')
        self.fps = fps
        self.start = time.monotonic_ns()
        self.seen = set()
        if self.path.exists():
            d = json.loads(self.path.read_text())
            if d['fps'] != fps or d['version'] != 1: raise ValueError('checkpoint mismatch')
            self.seen = set(d['seen'])
            if len(self.seen) != d['tau']: raise ValueError('invalid checkpoint')
    @property
    def tau(self): return len(self.seen)
    def accept(self, task, result):
        # Caller must validate the result before acceptance.
        key = hashlib.sha256(json.dumps([task,result],sort_keys=True,allow_nan=False,separators=(',',':')).encode()).hexdigest()
        if key in self.seen: return False
        new = self.seen | {key}
        self.path.parent.mkdir(parents=True,exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w',dir=self.path.parent,delete=False) as f:
            tmp = f.name
            json.dump(dict(version=1,fps=self.fps,tau=len(new),seen=sorted(new)),f)
            f.flush(); os.fsync(f.fileno())
        try: os.replace(tmp,self.path)
        finally:
            if os.path.exists(tmp): os.unlink(tmp)
        self.seen = new
        return True
    def status(self, frame=0):
        return dict(physical_ns=time.monotonic_ns()-self.start,tau=self.tau,film_seconds=str(Fraction(frame,self.fps)))

if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as d:
        p=Path(d)/'clock.json'; c=Clock(p)
        assert c.accept('frame-1',{'verified':True})
        assert not c.accept('frame-1',{'verified':True})
        c=Clock(p); assert c.tau==1
        assert not c.accept('frame-1',{'verified':True})
        assert c.accept('frame-2',{'verified':True})
        assert c.status(24)['film_seconds']=='1'
        assert Clock(p).tau==2
        print(json.dumps({'tests':'passed',**c.status(24)}))
