"""Every part of the terrarium as a box in space (mm), derived from ../model/params.py, with a fit check.
x = length (left to right seen from the front), y = depth (front is negative), z = height above the cabinet."""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','model'))
from params import *
HL,HD=L/2,D/2; XB,YB=XI+LIN,YI+LIN              # inner faces of the wall battens
BAYX=X_BAY+CAL                                  # left edge of the dry-bay floor
P=[]                                            # (material, name, group, x0,x1,y0,y1,z0,z1)
def add(m,n,g,*k): assert k[0]<k[1] and k[2]<k[3] and k[4]<k[5],(n,k); P.append((m,n,g,*map(float,k)))
B='betonplex'
add(B,'Lid','lid',-HL,HL,-HD,HD,Z_LID,H)
add(B,'Floor','floor',-HL+PLY,HL-PLY,-HD+PLY,HD,FEET,FEET+PLY)
add(B,'Back','back',-HL+PLY,HL-PLY,HD-PLY,HD,FEET+PLY,Z_LID)
add(B,'Left side','left',-HL,-HL+PLY,-HD,HD,FEET,Z_LID); add(B,'Right side','right',HL-PLY,HL,-HD,HD,FEET,Z_LID)
add(B,'Front board','front',-HL+PLY,HL-PLY,-HD,-HD+PLY,FEET,Z_DAM)
add(B,'Canopy front','canopy',-HL+PLY,HL-PLY,-HD+8,-HD+8+PLY,Z_CEIL,Z_LID)
add(B,'Front post','front',-HL+PLY,-XI,-HD,-HD+PLY,Z_DAM,Z_CEIL); add(B,'Front post','front',XI,HL-PLY,-HD,-HD+PLY,Z_DAM,Z_CEIL)
CF0,CF1=-HD+8+PLY,-HD+8+2*PLY                    # stiffeners behind the canopy front, cut from betonplex offcuts
for z0 in(Z_CEIL,Z_LID-30): add(B,'Canopy rail','canopy',-XB,XB,CF0,CF1,z0,z0+30)
add(B,'Dry-bay floor','bay',BAYX,XI,-YI+1,YI-1,Z_CEIL+25,Z_CEIL+37)
add(B,'Dry-bay divider','bay',X_BAY+26,X_BAY+38,-YI+1,YI-1,Z_CEIL+37,Z_CAV)
def frame(g,axis,at,u0,u1,v0,v1,ins,mids=(),t=INS,w=30):
    def b(m,n,a0,a1,b0,b1): add(m,n,g,*((at,at+t,a0,a1,b0,b1) if axis=='x' else (a0,a1,at,at+t,b0,b1) if axis=='y' else (a0,a1,b0,b1,at,at+t)))
    b('batten','Long',u0,u1,v0,v0+w); b('batten','Long',u0,u1,v1-w,v1); us=[u0,*mids,u1-w]
    for u in us: b('batten','Cross',u,u+w,v0+w,v1-w)
    for p,q in zip(us[:-1],us[1:]): b(ins,'Field',p+w,q,v0+w,v1-w)
M=(-215,185); ZT=Z_DAM-WIN_LAP; ZU=Z_CEIL+WIN_LAP
frame('floor','z',FEET+PLY,-XB,XB,-HD+PLY,HD-PLY,'pir',M)
frame('right','x',XB,-HD+PLY,HD-PLY,FEET+PLY,Z_CEIL,'pir')
frame('right, canopy','x',XB,CF0,HD-PLY,Z_CEIL,Z_LID,'wool')
frame('left','x',-XB-INS,-HD+PLY,HD-PLY,FEET+PLY,ZT,'pir')
add('batten','Window upright, front','left',-XB-INS,-XB,-HD+PLY,WIN_Y0-WIN_LAP,ZT,Z_CEIL); add('batten','Window upright, back','left',-XB-INS,-XB,WIN_Y1+WIN_LAP,HD-PLY,ZT,Z_CEIL)
frame('left, canopy','x',-XB-INS,CF0,HD-PLY,ZU,Z_LID,'wool')
frame('back','y',YB,-XB,XB,Z_FLOOR-LIN,Z_CEIL,'pir',M); frame('back, canopy','y',YB,-XB,XB,Z_CEIL,Z_LID,'wool',M)
add('pir','Front field','front',-XI,XI,-HD+PLY,-YB,Z_FLOOR-LIN,Z_DAM-30); add('batten','Under bottom track','front',-XI,XI,-HD+PLY,-YB,Z_DAM-30,Z_DAM)
add('wool','Canopy front field (press to 12 mm)','canopy',-XB,XB,CF0,CF1,Z_CEIL+30,Z_LID-30)
frame('lid','z',Z_LID-INS,-XI,XI,-YI,YI,'wool',M)
# dry bay: ledgers carry the floor, wool between them
for y0,y1 in((-YI+1,-YI+31),(YI-31,YI-1)): add('batten','Bay ledger','bay',BAYX,XI,y0,y1,Z_CEIL+5,Z_CEIL+25)
add('wool','Under bay floor','bay',BAYX,XI,-YI+31,YI-31,Z_CEIL+5,Z_CEIL+25); add('wool','In divider','bay',BAYX,X_BAY+26,-YI+1,YI-1,Z_CEIL+37,Z_CAV)
V='pvc'
add(V,'Floor','liner',-XB,XB,-YB,YB,Z_FLOOR-LIN,Z_FLOOR); add(V,'Back','liner',-XB,XB,YI,YB,Z_FLOOR,Z_CEIL); add(V,'Front, low','liner',-XB,XB,-YB,-YI,Z_FLOOR,Z_DAM)
add(V,'Right','liner',XI,XB,-YI,YI,Z_FLOOR,Z_CEIL); add(V,'Left, low','liner',-XB,-XI,-YI,YI,Z_FLOOR,ZT); add(V,'Left, strip behind window','liner',-XB,-XI,WIN_Y1+WIN_LAP,YI,ZT,Z_CEIL)
add(V,'Under dry bay','bay',BAYX,XI,-YI+1,YI-1,Z_CEIL,Z_CEIL+5)
C='calsil'
add(C,'Back','lamp box',-XB,XB,YB-CAL,YB,Z_CEIL,Z_CAV); add(C,'Front','lamp box',-XB,XB,-YB,-YB+CAL,Z_CEIL,Z_CAV)
add(C,'Left','lamp box',-XB,-XB+CAL,-YB+CAL,YB-CAL,ZU,Z_CAV); add(C,'Right (dry bay)','lamp box',XB-CAL,XB,-YB+CAL,YB-CAL,Z_CEIL+37,Z_CAV)
add(C,'Divider face','bay',X_BAY,X_BAY+CAL,-YB+CAL,YB-CAL,Z_CEIL,Z_CAV); add(C,'Lid lining','lid',-XI+2,X_BAY+38,-YI+4,YI-4,Z_CAV,Z_CAV+CAL)
G='glass'
add(G,'Front pane, left','glass',-XI,20,-HD+7,-HD+13,Z_DAM+4,Z_CEIL-11); add(G,'Front pane, right','glass',-20,XI,-HD+18,-HD+24,Z_DAM+4,Z_CEIL-11)
add(G,'Left pane, fixed','glass',-HL+PLY+1,-HL+PLY+7,WIN_Y0-WIN_LAP,WIN_Y1+WIN_LAP,ZT,ZU)
for y0,y1,z0,z1 in((WIN_Y0-WIN_LAP,WIN_Y1+WIN_LAP,ZT,Z_DAM),(WIN_Y0-WIN_LAP,WIN_Y1+WIN_LAP,Z_CEIL,ZU),(WIN_Y0-WIN_LAP,WIN_Y0,Z_DAM,Z_CEIL),(WIN_Y1,WIN_Y1+WIN_LAP,Z_DAM,Z_CEIL)): add('stop','Glass stop','glass',-HL+PLY+8,-XB,y0,y1,z0,z1)
# openings: panel, name, low corner and size in panel coordinates measured from the panel's lower edge and from the front (sides) or left end seen from the front (back)
EX=(-538,-456,535,617); INL=(-270,30,259,319); BV=(-140,140,709,743); GL_=(500,720)
def dims(p): return sorted((p[4]-p[3],p[6]-p[5],p[8]-p[7]))
def check():
    bad=[]
    for i,p in enumerate(P):
        for q in P[i+1:]:
            ov=[min(p[4+2*a],q[4+2*a])-max(p[3+2*a],q[3+2*a]) for a in range(3)]
            if min(ov)>.01:
                if {'Left side','Left pane, fixed'}=={p[1],q[1]}: continue
                bad.append((p[:3],q[:3],[round(o,1) for o in ov]))
    # openings must miss every batten; exhaust and vents pass through panel, insulation and liner
    for n,ax,(a0,a1,z0,z1),grp in(('exhaust','x',EX,('back','back, canopy')),('inlet','y',INL,('right','right, canopy')),('bay vent','y',BV,('right','right, canopy'))):
        for p in P:
            if p[0]=='batten' and p[2] in grp:
                b0,b1=(p[3],p[4]) if ax=='x' else (p[5],p[6])
                if min(a1,b1)-max(a0,b0)>0 and min(z1,p[8])-max(z0,p[7])>0: bad.append((n,p[:3]))
    return bad
if __name__=='__main__':
    b=check(); print(len(P),'parts,',len(b),'clashes'); [print(x) for x in b]
    e=[(min(p[3+2*a] for p in P),max(p[4+2*a] for p in P)) for a in range(3)]; print('overall',e)
    for p in P:
        if p[0] in(B,V,C,G): print(p[0],p[1],[round(v,1) for v in dims(p)])
