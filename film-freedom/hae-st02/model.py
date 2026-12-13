"""Resolution-independent scene parameters, not a global spatial holomorphic model."""
import cmath, math
def g_local(z,n=48):
 if abs(z)>=1:raise ValueError('origin Taylor disk')
 return sum(z**k for k in range(n+1))
def g_continued(z,n=48):
 c=-.5
 q=(z-c)/(1-c)
 if abs(q)>=1:raise ValueError('second Taylor disk')
 return sum(q**k for k in range(n+1))/(1-c)
def err_bound(z,c,n):
 q=abs((z-c)/(1-c))
 if q>=1:raise ValueError('outside disk')
 return q**(n+1)/(abs(1-c)*(1-q))
def smooth(x):
 x=min(1,max(0,x));return x*x*x*(10+x*(-15+6*x))
def damp(t):
 # Water envelope: crosses the original Taylor radius at t>~3.53.
 return float(g_continued(-.5-.85*t/6,32).real)
def pulse(t):
 return 0.58+.27*cmath.sin(8*t+.2).real
def finite_counterexample(samples,z):
 return math.prod(z-x for x in samples)
