"""Dimensioned sections and cutting plan as SVG, from params.py"""
from params import *
import os
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','drawings'); os.makedirs(OUT,exist_ok=True)
INK,BLK,PIR,WOOL,LINC,CAL_,SOIL,ST,BLUE,RED='#231a16','#2b2522','#ecd27e','#b9a57c','#8a7864','#dcdad4','#b0583a','#9a7f6c','#1f4fc4','#c8391f'
class S:
    def __init__(s,w,h,ox,oy,k=1): s.w,s.h,s.ox,s.oy,s.k,s.b=w,h,ox,oy,k,[]
    def X(s,x): return s.ox+x*s.k
    def Y(s,z): return s.oy-z*s.k
    def r(s,x0,x1,z0,z1,f,st='none',extra=''): s.b.append(f'<rect x="{s.X(x0):.1f}" y="{s.Y(z1):.1f}" width="{(x1-x0)*s.k:.1f}" height="{(z1-z0)*s.k:.1f}" fill="{f}" stroke="{st}" {extra}/>')
    def l(s,x0,z0,x1,z1,c=INK,w=1.2,d=''): s.b.append(f'<line x1="{s.X(x0):.1f}" y1="{s.Y(z0):.1f}" x2="{s.X(x1):.1f}" y2="{s.Y(z1):.1f}" stroke="{c}" stroke-width="{w}" {"stroke-dasharray="+chr(34)+d+chr(34) if d else ""}/>')
    def t(s,x,z,t,a='middle',sz=17,c=INK,rot=0,w=400):
        X,Y=s.X(x),s.Y(z); s.b.append(f'<text x="{X:.1f}" y="{Y:.1f}" text-anchor="{a}" font-size="{sz}" fill="{c}" font-weight="{w}"{f" transform={chr(34)}rotate({rot} {X:.1f} {Y:.1f}){chr(34)}" if rot else ""}>{t}</text>')
    def dh(s,x0,x1,z,t): 
        s.l(x0,z,x1,z); [s.l(x,z-9,x,z+9) for x in(x0,x1)]; s.t((x0+x1)/2,z+8,t)
    def dv(s,x,z0,z1,t):
        s.l(x,z0,x,z1); [s.l(x-9,z,x+9,z) for z in(z0,z1)]; s.t(x-8,(z0+z1)/2,t,rot=-90)
    def save(s,n,title):
        v=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {s.w} {s.h}" role="img" aria-label="{title}" font-family="Segoe UI,Arial,sans-serif"><rect width="{s.w}" height="{s.h}" fill="#fff"/>'+''.join(s.b)+'</svg>'
        open(os.path.join(OUT,n),'w',encoding='utf8').write(v)
# ---- long section, seen from the front
FX=XI/613; d=S(1500,960,760,860); hl=L/2; LEC='#d98a5e'; GL='#5fb6a4'
def P(o,pts,f,ex=''): o.b.append('<polygon points="'+' '.join(f'{o.X(x):.1f},{o.Y(z):.1f}' for x,z in pts)+f'" fill="{f}" {ex}/>')
d.r(-hl,hl,FEET,H,BLK); d.r(-hl+PLY,hl-PLY,FEET+PLY,Z_CEIL,PIR); d.r(-hl+PLY,hl-PLY,Z_CEIL,Z_LID,WOOL)
d.r(-XI-LIN,XI+LIN,Z_FLOOR-LIN,Z_CEIL,LINC); d.r(-XI-LIN,X_BAY+38,Z_CEIL,Z_CAV+CAL,CAL_); d.r(X_BAY,XI+LIN,Z_CEIL,Z_CAV+CAL,LINC)
d.r(-XI,XI,Z_FLOOR,Z_CEIL,'#f6efe6'); d.r(-XI,X_BAY,Z_CEIL-1,Z_CAV,'#f6efe6'); d.r(X_BAY+38,XI,Z_CEIL+WALL,Z_CAV,'#e9edf0')
d.r(-hl,-XI,Z_DAM,Z_CEIL,'#fff'); d.r(-hl+PLY+1,-hl+PLY+1+GLASS,Z_DAM-WIN_LAP,Z_CEIL+WIN_LAP,GL)
d.r(-XI,XI,Z_FLOOR,Z_FLOOR+DRAIN,LEC); d.r(-XI,XI,Z_FLOOR+DRAIN,Z_SUB,SOIL)
for x0,x1 in((-540,-385),(-340,-205)): d.r(x0,x1,Z_FLOOR,BASK_TOP-52,ST)
d.r(-572,-155,BASK_TOP-68,BASK_TOP-34,ST,extra='rx="9"'); d.r(-560,-185,BASK_TOP-36,BASK_TOP,ST,extra='rx="9"')
for x0,x1 in((195,305),(488,578)): d.r(x0,x1,Z_FLOOR,TERR_TOP-34,ST)
d.r(190,XI-3,TERR_TOP-40,TERR_TOP,ST,extra='rx="8"'); d.r(20,170,Z_FLOOR,Z_SUB+34,ST,extra='rx="9"'); d.r(100,195,Z_FLOOR,Z_SUB+76,ST,extra='rx="9"')
d.b.append(f'<circle cx="{d.X(-80)}" cy="{d.Y(Z_SUB+42)}" r="70" fill="#3a2c22" stroke="#8a7864" stroke-width="13"/>')
P(d,[(LAMP_X-43,LAMP_FACE),(LAMP_X+43,LAMP_FACE),(LAMP_X+165,BASK_TOP),(LAMP_X-165,BASK_TOP)],'#ffcf70','opacity=".45"')
for x,wt,wb,c_ in((LAMP_X,18,47,'#777'),(-60,38,52,'#c9b8a4')):
    P(d,[(x-wb,LAMP_FACE),(x+wb,LAMP_FACE),(x+wt,LAMP_FACE+62),(x-wt,LAMP_FACE+62)],c_); d.r(x-20,x+20,LAMP_FACE+62,Z_CAV,'#aaa'); d.r(x-70,x+70,608,Z_CEIL+14,'none','#555','stroke-dasharray="4 4" stroke-width="1.6"')
d.r(-555,-6,UVB_Z-8,UVB_Z+8,BLUE); d.r(-570,280,UVB_Z+22,UVB_Z+36,'#e8b93a')
d.r(-545,-450,545,600,'#555'); d.t(-497,522,'fan, on back wall',sz=16)
d.r(XI-5,hl+6,250,307,'#555'); d.r(hl-40,hl+6,700,752,'#555')
d.l(LAMP_X,LAMP_FACE,LAMP_X,BASK_TOP,RED,1.6,'6 5'); d.t(LAMP_X+8,440,f'{LAMP_FACE-BASK_TOP} mm','start',18,RED,w=600)
d.t(-372,BASK_TOP+14,'basking slabs',sz=17); d.t(-80,Z_SUB+130,'hollow log',sz=17); d.t(397,Z_SUB+36,'cool cave',sz=17); d.t(385,TERR_TOP+16,'rock ledge',sz=17)
d.t(-140,Z_FLOOR+62,f'{SUB-DRAIN} mm soil',c='#fff',sz=18,w=600); d.t(-140,Z_FLOOR+9,f'{DRAIN} mm clay pebbles',c='#231a16',sz=15,w=600)
d.t(-190,545,'one 75 W basking flood, dimmed','start',17); d.l(-195,553,LAMP_X+45,628); d.t(10,UVB_Z-6,'24 W T5 UVB, 12%','start',17,BLUE); d.t(50,590,'100 W ceramic heater, night','start',17); d.l(45,597,-8,630)
d.t(458,Z_CAV-48,'dry bay',sz=17); d.t(120,Z_CAV-22,'LED bar','middle',16); d.t(hl-48,350,'air in','end',17); d.l(hl-62,345,hl-40,311); d.t(-XI+12,400,'fixed side glass',sz=16,rot=-90)
d.dh(-hl,hl,-60,f'{L} mm outside'); d.dh(-XI,XI,-15,f'{2*XI:.0f} mm inside'); d.dv(-hl-60,0,H,f'{H} mm'); d.dv(hl+75,Z_SUB,Z_CEIL,f'{Z_CEIL-Z_SUB} mm above soil')
d.save('section-front.svg','Long section with dimensions')
# ---- cross section
e=S(980,960,470,860); hd=D/2
e.r(-hd,hd,FEET,FEET+PLY,BLK); e.r(-hd+PLY,hd-PLY,FEET+PLY,FEET+PLY+INS,PIR); e.r(-YI,YI,Z_FLOOR-LIN,Z_FLOOR,LINC)
e.r(hd-PLY,hd,FEET+PLY,Z_LID,BLK); e.r(hd-PLY-INS,hd-PLY,FEET+PLY+INS,Z_CEIL,PIR); e.r(hd-PLY-INS,hd-PLY,Z_CEIL,Z_LID,WOOL); e.r(YI,YI+LIN,Z_FLOOR,Z_CEIL,LINC); e.r(YI,YI+LIN,Z_CEIL,Z_CAV,CAL_)
e.r(-hd,-hd+PLY,FEET,Z_DAM,BLK); e.r(-hd+PLY,-hd+PLY+INS,Z_FLOOR-LIN,Z_DAM,PIR); e.r(-YI-LIN,-YI,Z_FLOOR,Z_DAM,LINC)
e.r(-hd,-hd+8,Z_CEIL,Z_LID,'#c08a50'); e.r(-hd+8,-hd+PLY+8,Z_CEIL,Z_LID,BLK); e.r(-hd+PLY+8,-hd+PLY+INS,Z_CEIL,Z_LID,WOOL); e.r(-YI-LIN,-YI,Z_CEIL,Z_CAV,CAL_)
e.r(-hd,hd,Z_LID,H,BLK); e.r(-YI-LIN,YI+LIN,Z_LID-INS,Z_LID,WOOL); e.r(-YI,YI,Z_CAV,Z_LID-INS,CAL_)
rk=[(YI,Z_FLOOR+DRAIN),(YI,648),(YI-30,645),(YI-22,600),(YI-58,580),(YI-50,540),(YI-28,525),(YI-66,490),(YI-60,430),(YI-34,415),(YI-50,360),(YI-24,335),(YI-30,280),(YI-14,240),(YI-14,Z_FLOOR+DRAIN)]
P(e,[(-YI,Z_FLOOR+DRAIN),(-YI,Z_SUB-6),(0,Z_SUB),(YI,Z_SUB+30),(YI,Z_FLOOR+DRAIN)],SOIL); e.r(-YI,YI,Z_FLOOR,Z_FLOOR+DRAIN,LEC); P(e,rk,'#8f4427')
e.r(-125,170,Z_FLOOR,BASK_TOP-52,ST); e.r(-215,212,BASK_TOP-68,BASK_TOP-34,ST,extra='rx="9"'); e.r(-155,208,BASK_TOP-36,BASK_TOP,ST,extra='rx="9"')
for y in(-hd+7,-hd+18): e.r(y,y+GLASS,Z_DAM+4,Z_CEIL-3,GL)
P(e,[(LAMP_Y-47,LAMP_FACE),(LAMP_Y+47,LAMP_FACE),(LAMP_Y+18,LAMP_FACE+62),(LAMP_Y-18,LAMP_FACE+62)],'#777'); e.r(LAMP_Y-70,LAMP_Y+70,608,Z_CEIL+14,'none','#555','stroke-dasharray="4 4" stroke-width="1.6"')
e.r(UVB_Y-34,UVB_Y+34,UVB_Z+12,UVB_Z+30,'#999'); e.b.append(f'<circle cx="{e.X(UVB_Y)}" cy="{e.Y(UVB_Z)}" r="8" fill="{BLUE}"/>'); e.r(-215,-185,UVB_Z+20,UVB_Z+36,'#e8b93a')
e.l(UVB_Y,UVB_Z,LAMP_Y,BASK_TOP+SKINK,BLUE,1.6,'6 5'); e.t(85,430,'UVB to skink','end',17,BLUE,w=600); e.t(85,408,'about 440 mm','end',17,BLUE,w=600)
e.t(-150,722,'LED',sz=16); e.t(-215,115,'soil',c='#fff',sz=17,w=600); e.t(20,130,'foundation stones',c='#fff',sz=16); e.t(20,113,'on the tank floor',c='#fff',sz=16); e.t(YI-30,455,'rock wall',c='#fff',sz=16,rot=-90); e.t(-hd+48,440,'2 sliding panes, 6 mm','middle',17,rot=-90)
e.dh(-hd,hd,-60,f'{D} mm outside'); e.dh(-YI,YI,-15,f'{2*YI:.0f} mm inside'); e.dv(-hd-50,Z_DAM,Z_CEIL,f'{Z_CEIL-Z_DAM} mm opening'); e.dv(hd+60,FEET,Z_DAM,f'{Z_DAM-FEET}')
e.save('section-side.svg','Cross section with dimensions')
# ---- cutting plan: name, x along 2500, y across 1250, w, h
K=4; W_,H_=2500,1250; l_=L-2*PLY
A=[('Lid',0,0,D,L),('Floor',D+K,0,D-PLY,l_),('Back',2*D-PLY+2*K,0,756,l_)]
x=2*D-PLY+756+3*K; A+=[('Bay floor',x,0,int(XI-X_BAY),int(2*YI)),('Divider',x+int(XI-X_BAY)+K,0,Z_CAV-Z_CEIL,int(2*YI))]
fb,cf=Z_DAM-FEET,Z_LID-Z_CEIL; ph=Z_CEIL-Z_DAM
B=[('Side with window',0,0,768,D),('Side',768+K,0,768,D),('Front board',0,D+K,l_,fb),('Canopy front',0,D+fb+2*K,l_,cf),('Post',2*768+2*K,0,25,ph),('Post',2*768+3*K+25,0,25,ph)]
for sh in(A,B):
    for n,x,y,w,h in sh: assert x+w<=W_-10 and y+h<=H_-10,(n,x+w,y+h)
    for i,p in enumerate(sh):
        for q in sh[i+1:]: assert p[1]+p[3]+K<=q[1] or q[1]+q[3]+K<=p[1] or p[2]+p[4]+K<=q[2] or q[2]+q[4]+K<=p[2],(p,q)
c=S(1400,1500,0,0); k=.52
for i,sh in enumerate((A,B)):
    ox,oy=50,60+i*725; c.b.append(f'<text x="{ox}" y="{oy-18}" font-size="22" font-weight="600" fill="{INK}">Sheet {i+1}: betonplex 2500 × 1250 × 12 mm</text><rect x="{ox}" y="{oy}" width="{W_*k}" height="{H_*k}" fill="#e7ddd0" stroke="{INK}"/>')
    for n,x,y,w,h in sh:
        c.b.append(f'<rect x="{ox+x*k:.1f}" y="{oy+y*k:.1f}" width="{w*k:.1f}" height="{h*k:.1f}" fill="{BLK}"/>'); mx,my=ox+(x+w/2)*k,oy+(y+h/2)*k
        if n=='Side with window':
            wx,wy=Z_DAM-FEET,45; ww,wh=ph,WIN_Y1-WIN_Y0; c.b.append(f'<rect x="{ox+(x+wx)*k:.1f}" y="{oy+(y+wy)*k:.1f}" width="{ww*k:.1f}" height="{wh*k:.1f}" fill="#e7ddd0"/><text x="{ox+(x+wx+ww/2)*k:.1f}" y="{oy+(y+wy+wh/2)*k:.1f}" text-anchor="middle" font-size="18" fill="{INK}">window {ww:.0f} × {wh:.0f}</text><text x="{ox+(x+wx/2)*k:.1f}" y="{my:.1f}" text-anchor="middle" font-size="18" fill="#fff" transform="rotate(-90 {ox+(x+wx/2)*k:.1f} {my:.1f})">Left side {w} × {h}</text>')
        elif w<150:
            if n=='Divider': c.b.append(f'<text x="{mx+6:.1f}" y="{my:.1f}" text-anchor="middle" font-size="18" fill="#fff" transform="rotate(-90 {mx+6:.1f} {my:.1f})">Divider {w} × {h}</text>')
        else: c.b.append(f'<text x="{mx:.1f}" y="{my:.1f}" text-anchor="middle" font-size="19" fill="#fff">{n if n!="Side" else "Right side"}</text><text x="{mx:.1f}" y="{my+24:.1f}" text-anchor="middle" font-size="18" fill="#fff">{w} × {h}</text>')
    if i: c.b.append(f'<text x="{ox+1625*k:.1f}" y="{oy+230*k:.1f}" font-size="18" fill="{INK}">2 posts 25 × {ph}</text>')
    sx,sy=(2280,950) if i==0 else (1950,850); c.b.append(f'<text x="{ox+sx*k:.1f}" y="{oy+sy*k:.1f}" text-anchor="middle" font-size="19" fill="{INK}">spare</text>')
c.save('cutting-plan.svg','Cutting plan for two sheets')
for sh in(A,B):
    for p in sh: print(p[0],p[3],'x',p[4])
print('front panes 2 x',XI+20,'x',ph-7,'| side pane',WIN_Y1-WIN_Y0+2*WIN_LAP,'x',ph+2*WIN_LAP)
print('slats',138,'| spare share',round(1-sum(p[3]*p[4] for sh in(A,B) for p in sh)/(2*W_*H_),2))
