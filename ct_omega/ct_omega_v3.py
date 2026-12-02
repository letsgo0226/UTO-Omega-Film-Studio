"""Single-worker durable PNG queue. No network or renderer."""
import sqlite3, time, hashlib, io, json, tempfile
from pathlib import Path
from PIL import Image

class Queue:
    def __init__(self, db):
        self.db = sqlite3.connect(db)
        self.db.execute('CREATE TABLE IF NOT EXISTS tasks (id TEXT PRIMARY KEY, path TEXT NOT NULL, state TEXT NOT NULL DEFAULT "pending", digest TEXT)')
    def enqueue(self, path):
        p = Path(path).resolve()
        data = p.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        key = hashlib.sha256(json.dumps([str(p),digest]).encode()).hexdigest()
        with self.db:
            return self.db.execute('INSERT OR IGNORE INTO tasks(id,path,digest) VALUES(?,?,?)',(key,str(p),digest)).rowcount == 1
    def status(self):
        return dict(self.db.execute('SELECT state,count(*) FROM tasks GROUP BY state').fetchall())
    def run(self, max_steps=10, seconds=10, interval=1):
        if type(max_steps) is not int or not 1<=max_steps<=10000 or not 0<seconds<=3600 or not 0<interval<=60: raise ValueError('budget')
        start=time.monotonic(); deadline=start+seconds; checked=0
        while checked<max_steps and time.monotonic()<deadline:
            row=self.db.execute('SELECT id,path,digest FROM tasks WHERE state="pending" ORDER BY rowid LIMIT 1').fetchone()
            if row is None: break
            key,path,digest=row; state='done'
            try:
                with open(path,'rb') as f: data=f.read(16*1024*1024+1)
                if len(data)>16*1024*1024 or hashlib.sha256(data).hexdigest()!=digest: raise ValueError('changed or oversized')
                with Image.open(io.BytesIO(data)) as im:
                    if im.format!='PNG' or im.width*im.height>16000000: raise ValueError('format or size')
                    im.verify()
                with Image.open(io.BytesIO(data)) as im: im.load()
            except (OSError,ValueError,SyntaxError,Image.DecompressionBombError): state='rejected'
            if time.monotonic()>=deadline: break
            with self.db: self.db.execute('UPDATE tasks SET state=? WHERE id=? AND state="pending"',(state,key))
            checked+=1
            if checked>=max_steps or not self.db.execute('SELECT 1 FROM tasks WHERE state="pending" LIMIT 1').fetchone(): break
            time.sleep(max(0,min(interval,deadline-time.monotonic())))
        return {'checked':checked,'tau':self.status().get('done',0),'states':self.status(),'elapsed':round(time.monotonic()-start,3)}
    def close(self): self.db.close()

if __name__=='__main__':
    with tempfile.TemporaryDirectory() as d:
        p=Path(d); db=p/'queue.db'; a=p/'a.png'; b=p/'b.png'; c=p/'c.png'
        Image.new('RGB',(8,8),'red').save(a); Image.new('RGB',(8,8),'blue').save(b); c.write_bytes(b'bad')
        q=Queue(db); assert q.enqueue(a) and not q.enqueue(a); assert q.enqueue(b) and q.enqueue(c)
        first=q.run(max_steps=1); assert first['tau']==1; q.close()
        q=Queue(db); second=q.run(); assert second['tau']==2 and second['states']=={'done':2,'rejected':1}
        replay=q.run(); assert replay['checked']==0 and replay['tau']==2
        assert not q.enqueue(b); q.close()
        print(json.dumps(dict(tests='passed',first=first,resume=second,replay=replay)))
