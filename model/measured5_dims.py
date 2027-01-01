"""Measurements for the pictures of the 1300 x 600 x 800 box, all taken from box5.py. Heights count from the cabinet top, widths from the outside edges.
dim: line between two points, then the edges it refers to. note: label with a leader. circ: circle, middle and a point on it."""
import box5 as B
HL,HD,Z,T=B.HL,B.HD,B.CAB,B.ZT; ZD,ZC=B.ZD,B.ZC
def dim(p,q,*ext,pre=''):                 # the number is always the real distance between the points
    d=sum((a-b)**2 for a,b in zip(p,q))**.5; return dict(k='dim',p=[p,q,*[x for e in ext for x in e]],t=pre+f'{round(d,1):g}')
def note(at,to,t,al='l'): return dict(k='note',p=[at,to],t=t,al=al)
def circ(c,e): return dict(k='circ',p=[c,e],t='')
def h(x,y,z0,z1,x0,**k): e=15 if x>x0 else -15; return dim((x,y,z0),(x,y,z1),((x0,y,z0),(x+e,y,z0)),((x0,y,z1),(x+e,y,z1)),**k)
def hs(x,y,z0,z1,y0,**k): e=15 if y>y0 else -15; return dim((x,y,z0),(x,y,z1),((x,y0,z0),(x,y+e,z0)),((x,y0,z1),(x,y+e,z1)),**k)
def w(y,z,x0,x1,z0,**k): e=15 if z>z0 else -15; return dim((x0,y,z),(x1,y,z),((x0,y,z0),(x0,y,z+e)),((x1,y,z0),(x1,y,z+e)),**k)
def ws(x,z,y0,y1,z0,**k): e=15 if z>z0 else -15; return dim((x,y0,z),(x,y1,z),((x,y0,z0),(x,y0,z+e)),((x,y1,z0),(x,y1,z+e)),**k)
y=-HD-8; yb=HD+8; ap=B.AIR; f=B.FAN; c1,c2=B.CABLE; az=ap[0][1]; r=ap[0][2]/2
D=dict(
hero=[dim((-HL,-HD-28,Z+2),(HL,-HD-28,Z+2)),dim((-HL-32,-HD,Z+2),(-HL-32,HD,Z+2)),dim((-HL-30,-HD-30,Z),(-HL-30,-HD-30,T))],
front=[w(y,Z-60,-HL,HL,Z),h(-HL-70,y,Z,T,-HL),dim((B.XL,y,ZC-60),(B.XR,y,ZC-60),pre='opening '),
 h(HL+70,y,ZC,T,HL),h(HL+70,y,ZD,ZC,HL),h(HL+70,y,B.Z0,ZD,HL),note((HL+70,y,Z-35),(590,y,Z+9),f'base {B.Z0-Z:g}')],
left=[ws(-HL,Z-60,HD,-HD,Z),hs(-HL,HD+110,Z,T,HD),ws(-HL,T+55,B.WY1,B.WY0,ZC,pre='window '),ws(-HL,T+55,-HD,B.WY0,T),ws(-HL,T+55,B.WY1,HD,T),
 hs(-HL,-HD-60,ZD,ZC,-HD),hs(-HL,-HD-60,ZC,T,-HD),hs(-HL,-HD-60,Z,ZD,-HD),note((-HL,-HD+110,Z-102),(-HL,-HD+110,Z-102),'FRONT','r'),note((-HL,HD-10,Z-102),(-HL,HD-10,Z-102),'BACK')],
right=[ws(HL,Z-60,-HD,HD,Z),hs(HL,HD+110,Z,T,HD),hs(HL,-HD-60,Z,az,ap[0][0]),
 *[circ((HL,a[0],a[1]),(HL,a[0]+r,a[1])) for a in ap],
 *[ws(HL,az+90+i*75,-HD,a[0],az) for i,a in enumerate(ap)],note((HL,130,az-75),(HL,ap[2][0]+r*.7,az-r*.7),'3 holes Ø 80'),
 note((HL,-HD+10,Z-102),(HL,-HD+10,Z-102),'FRONT'),note((HL,HD-90,Z-102),(HL,HD-90,Z-102),'BACK','r')],
back=[w(yb,Z-60,HL,-HL,Z),h(-HL-70,yb,Z,T,-HL),h(HL+70,yb,Z,c1[1],c1[0]),
 *[circ((a[0],yb,a[1]),(a[0]+a[2]/2,yb,a[1])) for a in(f,c1,c2)],
 w(yb,f[1]-110,f[0],-HL,f[1]),h(f[0]+120,yb,Z,f[1],f[0]),w(yb,T+50,c2[0],HL,c2[1]),w(yb,T+125,c1[0],HL,c1[1]),
 note((f[0]+230,yb,f[1]+75),(f[0]+28,yb,f[1]+28),'fan hole Ø 80','r'),note((c1[0]-110,yb,c1[1]-110),(c1[0]-9,yb,c1[1]-9),'2 cable holes Ø 25.5')],
inside=[w(y,Z-60,B.XL,B.XR,B.Z0+B.T,pre='inside '),h(HL+70,y,B.Z0+B.T,T-B.T,B.XR),h(-HL-70,y,Z,T,-HL)])
