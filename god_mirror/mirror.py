"""God's Mirror: finite dual-state/operator research machine."""
import argparse,json,sys

def J(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def G(b):
 n=1
 for x in b:n=257*n+x+1
 return n
def D(n):
 if type(n)!=int or n<1:raise ValueError('invalid code')
 a=[]
 while n>1:n,r=divmod(n-1,257);a.append(r)
 return bytes(a[::-1])
def E(x):return G(J(x).encode())
def B(n):return json.loads(D(n))
def check(d):
 if type(d)!=dict or any(k not in d for k in ('state','operator','mirror','limit','accept')):raise ValueError('missing field')
 if type(d['limit'])!=int or not 0<=d['limit']<=10000:raise ValueError('invalid limit')
 if type(d['operator'])!=dict or type(d['mirror'])!=dict or type(d['accept'])!=list:raise ValueError('invalid structure')
 for rules in (d['operator'],d['mirror']):
  for key in rules:
   try:
    if J(json.loads(key))!=key:raise ValueError('noncanonical key')
   except ValueError:raise ValueError('noncanonical key')
 for key in d['accept']:
  if type(key)!=str or J(json.loads(key))!=key:raise ValueError('invalid accept key')
 J(d)
def run(d):
 check(d);s,f=d['state'],d['operator'];h=[];fixed=False
 for _ in range(d['limit']):
  t,g=f.get(J(s),s),d['mirror'].get(J(f),f)
  h.append((E([s,f]),E([t,g])))
  fixed=J([s,f])==J([t,g]);s,f=t,g
  if fixed:break
 end=[s,f];accepted=J(s) in d['accept']
 for a,b in reversed(h):
  if E([s,f])!=b:raise ValueError('mirror mismatch')
  s,f=B(a)
 return dict(end=end,fixed=fixed,accepted=accepted,restored=J([s,f])==J([d['state'],d['operator']]),steps=len(h),exhausted=not fixed and len(h)==d['limit'])
def main():
 p=argparse.ArgumentParser();p.add_argument('--max-bytes',type=int,default=1048576);a=p.parse_args()
 if not 1<=a.max_bytes<=16777216:raise ValueError('invalid byte limit')
 data=sys.stdin.buffer.read(a.max_bytes+1)
 if len(data)>a.max_bytes:raise ValueError('input too large')
 print(J(run(json.loads(data))))
if __name__=='__main__':main()
