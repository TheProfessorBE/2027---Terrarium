"""Every part of the 1300 x 600 x 800 box (mm). Used by the 3D model (shell5.py) and by the build plan (build-plan/plan5.py).
x = length seen from the front, y = depth (front negative), z = scene height; the cabinet top is at CAB."""
import math
HL,HD,T=650,300,18
Z0=39; CAB=Z0-T; ZT=CAB+800; B=27                  # underside of the box, cabinet top, top of the box, inside strip 27 x 27
STR=10; YF=-HD+STR                                 # front boards and sides sit 10 back, the walnut strips fill that; mitred at both front corners
FB=170; ZD=Z0+T+FB; ZC=ZT-T-FB                     # front boards 170 high; glass opening between them
XL,XR,YA,YB=-HL+STR+T,HL-STR-T,YF+T,HD-T               # inside faces: left XL, right XR, front YA, back YB
WY0,WY1,LAP,WR=-225,235,15,0                       # left window opening, glass overlap, corner radius of the opening (0 = square)
FAN=(-497.5,592.5,80); CABLE=((470,750,25.5),(520,750,25.5)); AIR=[(-205,289,80),(-95,289,80),(15,289,80)]
# holes the CNC shop drills right through, all 4.5: screws for the walnut strips (from behind), the top (from above), the base (from below), the fan
DH=4.5; WZ=(25,65,105,145); WXF=(60,285,510,734,959,1184); WXS=(75,290,515)     # heights above a front board's lower edge; along the front board; from the side panel's front edge
TOPH=[(x,y) for y in(42,568) for x in(90,463,837,1210)]+[(x,y) for x in(42,1258) for y in(215,400)]    # from the left end and the front edge of the top
BL=[(x,50) for x in(50,320,590,860,1130)]; BC=[(40,30),(140,70),(240,30)]; FANS=71.5/2
P=[]                                               # material, name, group, box, exploded offset
def add(m,n,g,k,off=(0,0,0)): assert k[0]<k[1] and k[2]<k[3] and k[4]<k[5],(n,k); P.append((m,n,g,tuple(map(float,k)),off))
b='betonplex'
add(b,'Bottom','bottom',(-HL,HL,-HD,HD,Z0,Z0+T),(0,0,-230)); add(b,'Top','top',(-HL,HL,-HD,HD,ZT-T,ZT),(0,0,430))
add(b,'Left side','left',(-HL+STR,XL,YF,HD,Z0+T,ZT-T),(-430,0,0)); add(b,'Right side','right',(XR,HL-STR,YF,HD,Z0+T,ZT-T),(430,0,0))
add(b,'Back','back',(XL,XR,YB,HD,Z0+T,ZT-T),(0,390,0))
add(b,'Front board','front',(XL,XR,YF,YA,Z0+T,ZD),(0,-330,0)); add(b,'Front board','front',(XL,XR,YF,YA,ZC,ZT-T),(0,-330,0))
for y in(-240,140): add(b,'Base, long','base',(-590,590,y,y+100,CAB,Z0),(0,0,-330))
for x in(-590,-50,490): add(b,'Base, cross','base',(x,x+100,-140,140,CAB,Z0),(0,0,-330))
add(b,'Glass rest','left',(XL,XL+T,WY0-LAP,WY1+LAP,ZD-LAP-20,ZD-LAP),(-215,0,0))
s='strip 27'
for nm,z,oz in(('floor',Z0+T,-110),('top',ZT-T-B,250)):
    for y in(YA,YB-B): add(s,'Long',nm,(XL,XR,y,y+B,z,z+B),(0,0,oz))
    for x in(XL,XR-B): add(s,'Short',nm,(x,x+B,YA+B,YB-B,z,z+B),(0,0,oz))
for x,sg in((XL,-1),(XR-B,1)):
    add(s,'Back corner','upright',(x,x+B,YB-B,YB,Z0+T+B,ZT-T-B),(sg*170,150,0))
    for z0,z1 in((Z0+T+B,ZD),(ZC,ZT-T-B)): add(s,'Front corner','upright',(x,x+B,YA,YA+B,z0,z1),(sg*170,-150,0))
for z in(Z0+T,ZC):
    for i in range(4):
        add('walnut','Walnut strip','front',(-HL,HL,-HD,YF,z+10+i*40,z+40+i*40),(0,-480,0)); add('walnut','Walnut strip','left',(-HL,-HL+STR,-HD,HD,z+10+i*40,z+40+i*40),(-580,0,0)); add('walnut','Walnut strip','right',(HL-STR,HL,-HD,HD,z+10+i*40,z+40+i*40),(580,0,0))
add('calcium silicate','Heat plate','top',(XL+B+3,300,YA+B+3,YB-B-3,ZT-T-6,ZT-T),(0,0,340))
TB,TT=(ZD,ZD+9),(ZC-15,ZC)
for z0,z1 in(TB,TT): add('track','Track','glass',(XL,XR,YF,YF+23,z0,z1),(0,-330,0))
for x0,x1,y in((XL,20,YF+3),(-20,XR,YF+14)): add('glass','Front pane','glass',(x0,x1,y,y+6,ZD+3,ZC-11),(0,-640,0))
add('glass','Left pane','left',(XL,XL+6,WY0-LAP,WY1+LAP,ZD-LAP,ZC+LAP),(-300,0,0))
def dims(p): k=p[3]; return(k[1]-k[0],k[3]-k[2],k[5]-k[4])
def check():
    bad=[]
    for i,p in enumerate(P):
        for q in P[i+1:]:
            o=[min(p[3][2*a+1],q[3][2*a+1])-max(p[3][2*a],q[3][2*a]) for a in range(3)]
            if min(o)>.01 and not({p[0],q[0]}=={'track','glass'}) and not(p[0]==q[0]=='walnut'): bad.append((p[1],p[2],q[1],q[2],o))
    lo=[min(p[3][2*a] for p in P) for a in range(3)]; hi=[max(p[3][2*a+1] for p in P) for a in range(3)]
    if [h-l for l,h in zip(lo,hi)]!=[1300,600,800]: bad.append(('outside',lo,hi))
    for c in AIR:
        for p in P:
            k=p[3]
            if p[0]!=b and k[1]>XR-1 and k[2]<c[0]+c[2]/2 and k[3]>c[0]-c[2]/2 and k[4]<c[1]+c[2]/2 and k[5]>c[1]-c[2]/2: bad.append(('air hole hits',p[1]))
    for x,z,d in(FAN,*CABLE):
        for p in P:
            k=p[3]
            if p[0]!=b and k[3]>YB-1 and k[0]<x+d/2 and k[1]>x-d/2 and k[4]<z+d/2 and k[5]>z-d/2: bad.append(('back hole hits',p[1]))
    for x,y in TOPH:                         # top screws land in the middle of an inside strip
        if not any(p[0]=='strip 27' and p[2]=='top' and p[3][0]+8<x-HL<p[3][1]-8 and p[3][2]+8<y-HD<p[3][3]-8 for p in P): bad.append(('top screw misses',x,y))
    side=[(YF+a,z+o) for a in WXS for z in WZ for o in(Z0+T,ZC)]
    for y,z in side:
        for g in('left','right'):
            if not any(p[0]=='walnut' and p[2]==g and p[3][4]+8<z<p[3][5]-8 for p in P): bad.append(('walnut screw misses',g,y,z))
        if WY0-LAP<y<WY1+LAP and ZD-LAP-4<z<ZC+LAP+4: bad.append(('walnut screw behind the pane',y,z))
        if any(math.hypot(y-c[0],z-c[1])<c[2]/2+12 for c in AIR): bad.append(('walnut screw near an air hole',y,z))
        for p in P:
            if p[0]=='strip 27' and p[2]=='upright' and p[3][2]-3<y<p[3][3]+3: bad.append(('walnut screw behind an upright',y,z))
    return bad
if __name__=='__main__':
    print('problems:',check())
    for p in P: print(p[0],p[1],p[2],dims(p))
