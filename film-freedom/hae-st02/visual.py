# Included by build_hae.py after the pinned ST01 geometry library.
def path_points(parts,n=20):
 out=[parts[0]]
 for a,b,c in parts[1:]:
  o=out[-1]
  for i in range(1,n+1):
   t=i/n;u=1-t
   out.append(tuple(u**3*q+3*u*u*t*r+3*u*t*t*s+t**3*w for q,r,s,w in zip(o,a,b,c)))
 return out
def fancy_moth(d,x,y,k,s,t,react,look=1,acting=False):
 def loc(points):
  return [(x+k*look*a,y+k*b) for a,b in points]
 def P(parts,c):
  poly(d,loc(path_points(parts)),c)
 def L(parts,c,w=1):
  ln(d,loc(path_points(parts)),c,w*k)
 def E(a,b,c,h,col):
  el(d,x+a*k*look,y+b*k,c*k,h*k,col)
 s=.70+s*.32
 P([(-7,4),((-31,4),(-66,-6*s),(-88,-41*s)),((-75,-53*s),(-42,-60*s),(-21,-32*s)),((-10,-20*s),(2,-5),(-7,4))],'#786791')
 P([(-10,2),((-43,-2),(-73,-24*s),(-91,-57*s)),((-68,-73*s),(-28,-69*s),(-16,-36*s)),((-5,-20*s),(3,-7),(-10,2))],'#91a4cb')
 P([(-12,-1),((-49,-18*s),(-71,-43*s),(-77,-56*s)),((-61,-63*s),(-26,-69*s),(-18,-43*s)),((-14,-26*s),(-9,-13*s),(-12,-1))],'#baaed1')
 for a,b in ((-69,-52),(-52,-59),(-35,-53),(-27,-45)):
  L([(-11,-7),((-29,-18*s),((a-5)*.85,(b+5)*s),(a,b*s))],'#665c8a',.74)
  E(a,b*s,1.9,1.3,'#ebc7c6')
 P([(-3,4),((-19,10),(-52,17),(-55,41*s)),((-36,54*s),(-9,34*s),(4,15)),((7,9),(5,6),(-3,4))],'#77729a')
 for i in range(8):
  a=-51+i*5.2; b=(40-i*3.5)*s
  E(a,b,1.3,1.05,'#b7a6be')
 P([(-31,3),((-37,-10),(-17,-22),(-5,-15)),((4,-20),(18,-20),(27,-13)),((37,-5),(34,12),(21,17)),((7,21),(-25,19),(-31,3))],'#b0768d')
 E(-3,0,20,14,'#cc92a4');E(14,-4,19,17,'#ecb9b0');E(4,-8,8,4,'#f4c8ba')
 for a,b in ((8,-17),(21,-19)):
  L([(a,b),((a-1,b-11),(a+3,b-15),(a+10,b-19))],'#e3abaf',1.35)
  E(a+10,b-19,1.9,1.9,'#ffddba')
 blink=max(react,.85*math.exp(-((t-4.78)/.07)**2))
 E(22,-5,4.9,max(.95,6.3*(1-blink)),'#34324c')
 if blink<.65:E(23,-7,1.45,1.65,'#fff3dc')
 E(26,5,3,1.45,'#d28f94')
 if nsaid(t,acting):E(32,5,1.65,1.45,'#8b586a')
 else:L([(30,4),((31,5),(32,5),(34,4))],'#8b586a',.8)
 if react>.3:
  L([(4,11),((19,9),(27,-5),(25,-14))],'#c17f94',2.35)
  E(25,-13,2.5,2.2,'#e9b0a9')

def nsaid(t,acting):
 return acting==1 and 1.25<t<3.75 and math.sin(t*18)>-.3

def layers(bg,n,j):
 t=j/FPS
 im=bg.copy();d=ImageDraw.Draw(im)
 for i,(x,y) in enumerate(STONES):step(d,x,y,i,n)
 # Mid-water glints sit behind the projected light, with depth-dependent phase.
 envelope=damp(t)
 for k in range(33):
  x=(k*157.13+9*math.sin(k)+t*(5+k%6))%960
  y=361+(k*23.91)%156+1.55*math.sin(1.65*t+k*.6)
  u=(y-356)/178;length=(4+(k%8)*3)*(.3+u)
  v=round(82+(20+14*math.sin(t*2.5+k))*envelope)
  ln(d,[(x,y),(x+length*.4,y-.38),(x+length,y)],(v-26,v,v+8),.53+u*.76)
 for k in range(27):
  x=(k*97+n*29+t*(4+k%5))%960
  y=287+math.sin(t*1.0+k*1.5)*17+k%6*11
  a=.55+(k%3)*.33;el(d,x,y,a,a*.68,('#9b949a','#b9a4a2','#e0bca7')[k%3])
 if n==0:
  mx=mix(120,255,smooth((t-.2)/4));my=365-14*math.sin(.65*t);lx,ly,sz=669,312,24;target=(mx,my);k=1.09;react=0.;land=0.
 elif n==1:
  r=smooth((t-.68)/1.1);mx=mix(335,304,r);my=mix(348,359,r);lx,ly,sz=712,292,30
  target=(mx,my);k=mix(2.05,2.63,smooth(t/3.6));react=.83*r*(1-.37*smooth((t-3.4)/1.7));land=0.
 elif n==2:
  mx,my=288,361;lx,ly,sz=661,310,33;land=smooth((t-2.13)/2.75)
  target=(mix(mx,507,land),mix(my,389,land));k=1.24;react=.6*(1-land)
 else:
  x=smooth((t-1.05)/4.73);mx=mix(352,774,x);my=mix(364,327,x)-math.sin(x*math.tau*2)*8
  lx,ly,sz=781,305,25;land=1.;react=0.;k=1.0
  glide=mix(487,mx+52,smooth(t/5.3));target=(glide,mix(394,359,smooth(t/5.2)))
 tx,ty=target
 from PIL import ImageChops
 light=Image.new('RGB',(W,H)); ld=ImageDraw.Draw(light)
 for band in range(14,0,-1):
  w=band*(2.5+.88*land)+2
  val=(14-band)/13
  poly(ld,[(lx,ly-3),(tx-w*.57,ty-w*.28),(tx+6,ty+w*.36),(lx,ly+3)],(round(18+48*val),round(12+35*val),round(8+18*val)))
 if land>0:
  for i,(x,y) in enumerate(STONES):
   proximity=max(0,1-abs(x-tx)/135)*land
   if proximity<.015:continue
   for g in range(6):
    strength=proximity*(g+2)/7
    el(ld,x,y-3,45-5*g,11-g*.9,(round(123*strength),round(89*strength),round(42*strength)))
   for g in range(13):
    r=(g/13)**1.55; yy=y+14+r*104
    for b in range(2):
     xc=x+(17+r*21)*math.sin(g*1.81+b*2.2+t*(1.17+.24*r))
     v=proximity*envelope*(1-r)*(.68+.32*math.cos(t*1.5+b+g))
     ln(ld,[(xc-8-r*18,yy),(xc+9+r*16,yy+.4)],(round(135*v),round(94*v),round(51*v)),.65+r*.72)
 im=ImageChops.add(im,light);d=ImageDraw.Draw(im)
 # The lamp stops a moment before turning, allowing the listener's reaction to read.
 a=-.43+.065*math.sin(t)
 if n==2:a=mix(-.57,.56,land)
 lantern(d,lx,ly,a,.72-.23*land,sz,t)
 for z in range(8):
  u=z*.57+t*1.15
  x=lx+math.sin(u)*(sz+3+z*1.6);y=ly+math.cos(u)*(.6*sz+z*1.2)
  el(d,x,y,.77,.77,'#e0ae8a')
 fancy_moth(d,mx,my,k,pulse(t),t,react,1,acting=n in (0,2))
 return im
