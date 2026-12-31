"""Animated blue-tongue skink, version 3. Drop-in for skink_rig.py: same names, units (mm) and signs.
k=Skink(coll=C); k.pose(line,d,ground,feet,...) rewrites the mesh for the current frame.
Signs, identical to skink_rig: positive pitch lifts the nose, positive jaw opens the mouth, x runs from the nose (0) to the tail tip (440).

How it is built
  head    cross-sections from the HEAD table (dome, brow, cheek, lip, jaw, throat); plates are polygons placed by hand in PLATES
  body    PROF, overlapping cycloid scales from lattice()
  mouth   lips, gums, teeth, palate with inner nostrils, throat, airway, tongue, saliva film and strands
  B       rest mesh; B[tg:] is everything that moves by itself or is thin (tongue, teeth, saliva)"""
import bpy,math,random,numpy as np
from mathutils import Vector
HX=78.0                                # head texture covers nose .. HX
LIP=-.26                               # column angle of the mouth line
HINGE=47.0                             # jaw axis
CORNER=42.0                            # mouth corner, in front of the axis so that the skin there stretches
NHEAD,NBODY=4096,6144                  # texture sizes
F4=np.float32
def sst(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def pchip(tab):
    X=np.array([r[0] for r in tab],float); Y=np.array([r[1:] for r in tab],float); D=np.diff(Y,axis=0)/np.diff(X)[:,None]; M=np.zeros_like(Y)
    a,b=D[:-1],D[1:]; s=a+b; M[1:-1]=np.where(a*b>0,2*a*b/np.where(s==0,1,s),0); M[0],M[-1]=D[0],D[-1]
    def f(x):
        x=np.clip(np.asarray(x,float),X[0],X[-1]); i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2); h=(X[i+1]-X[i])[...,None]; u=(x[...,None]-X[i][...,None])/h
        return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h*M[i]+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*h*M[i+1]
    return f
#           X     half-width up  down centre
PROF=pchip([(0,1.5,1.2,1.2,11.5),(18,18.0,14.0,7.8,12.3),(40,27.6,17.8,10.2,13.3),(60,27.5,20.5,12.4,14.0),(76,25.4,20,13.2,14.6),(97,29,20.2,14.8,15.4),(141,39,23.5,17.6,18),(198,42,24.5,18.2,18.5),(242,37.5,22,17,17.3),(270,29.5,19.6,15.6,15.8),(295,24.5,17.6,14.8,15),(334,19.0,14.4,12.6,12.8),(378,12.6,9.8,9.2,9.4),(414,7,5.6,5.4,5.6),(433,3.0,2.5,2.4,2.7),(440,.6,.6,.6,1.6)])
#           x    top  | brow y,z | cheek y,z | lip y,z | jaw y,z | throat z
HEAD=pchip([(0,11.0,0,11.0,0,11.0,0,10.4,0,10.2,10.2),(.5,13.4,2.0,12.8,3.1,11.5,3.4,10.0,2.6,8.9,8.5),(2,15.9,3.6,14.8,5.4,12.4,5.8,9.7,4.8,7.7,7.1),(5,19.1,5.9,17.6,8.4,13.7,8.7,9.5,7.6,6.6,5.7),
 (10,23.6,8.2,22.2,12.2,15.3,12.6,9.4,11.6,5.7,4.4),(13.5,26.6,9.8,25,14.6,16.4,15.2,9.4,14.2,5.3,3.8),(17,29.6,11.6,27.6,16.8,17.6,17.6,9.4,16.6,4.9,3.2),(25,33.8,14.6,31.3,20.6,19.6,21.6,9.8,20.8,4.3,2.2),(34,36.7,16.4,33.2,25.0,21.0,25.8,10.7,25.0,4.0,1.2),
 (44,37.8,17.0,33.8,28.8,21.8,29.2,12.0,27.6,4.6,1.0),(54,37.2,16.6,33.2,29.2,21.4,29.0,12.6,26.4,4.6,1.0),(66,35.6,15.6,31.6,26.4,20.4,26.6,12.0,23,4.0,1.1),(80,34.6,15,30.8,24.8,20,24.6,11.6,21,4,1.4),(110,38,17,33,32,20,31,13,26,5,1)])
QN=np.array([0,.40,.72,1,1.36,2.])
def q_of(A):                            # column angle -> (chart coordinate 0 back, 1 lip, 2 throat ; side +1/-1)
    sd=np.arcsin(np.clip(np.sin(A),-1,1)); return np.where(sd>=LIP,(math.pi/2-sd)/(math.pi/2-LIP),1+(LIP-sd)/(LIP+math.pi/2)),np.where(np.cos(A)>=0,1.,-1.),sd
def bell(x,c,w): return np.exp(-((x-c)/w)**2)
def surface(X,q):
    """smooth skin without scales, right half; X (n,), q (m,) -> y,z (n,m)"""
    h=HEAD(X); Y=np.stack([h[:,0]*0,h[:,1],h[:,3],h[:,5],h[:,7],h[:,0]*0],1); Z=np.stack([h[:,0],h[:,2],h[:,4],h[:,6],h[:,8],h[:,9]],1)
    Q=np.concatenate([[-QN[1]],QN,[4-QN[4]]]); Ye=np.concatenate([-Y[:,1:2],Y,-Y[:,4:5]],1); Ze=np.concatenate([Z[:,1:2],Z,Z[:,4:5]],1)
    def her(V):
        d=np.diff(V,axis=1)/np.diff(Q); hq=np.diff(Q); m=(d[:,:-1]*hq[1:]+d[:,1:]*hq[:-1])/(hq[1:]+hq[:-1]); i=np.clip(np.searchsorted(QN,q,side='right')-1,0,4); w=QN[i+1]-QN[i]; u=(q-QN[i])/w; v=V[:,1:-1]
        return (2*u**3-3*u*u+1)*v[:,i]+(u**3-2*u*u+u)*w*m[:,i]+(-2*u**3+3*u*u)*v[:,i+1]+(u**3-u*u)*w*m[:,i+1]
    y,z=her(Ye),her(Ze); XX,QQ=X[:,None],q[None,:]
    b=2.3*bell(QQ,.495,.062)*sst(8,20,XX)*(1-sst(31,42,XX))-1.0*bell(QQ,.63,.07)*bell(XX,25.2,5.5)-1.0*bell(QQ,.62,.10)*bell(XX,14,6)+1.7*bell(QQ,.80,.20)*bell(XX,49,9)+.8*bell(QQ,1.22,.16)*bell(XX,47,12)-.9*bell(QQ,.58,.10)*bell(XX,36,4.5)-.7*bell(QQ,0,.10)*bell(XX,14,7)+.5*bell(QQ,.90,.07)*sst(2,8,XX)*(1-sst(38,46,XX))+.45*bell(QQ,1.10,.07)*sst(2,8,XX)*(1-sst(38,46,XX))
    y=y+b*np.sin(np.clip(QQ*math.pi/2,0,math.pi)); z=z+b*np.cos(np.clip(QQ*math.pi/2,0,math.pi))
    w=np.moveaxis(PROF(X),-1,0)[...,None]; sd=np.where(QQ<=1,math.pi/2-QQ*(math.pi/2-LIP),LIP-(QQ-1)*(LIP+math.pi/2)); sa=np.sin(sd); by=w[0]*np.cos(sd)**.88; bz=w[3]+np.where(sa>0,w[1],w[2])*sa; k=1+.09*bell(XX,92,11)*bell(sd,-.15,.45)+.05*bell(XX,253,12)*bell(sd,-.1,.5); by=by*k
    t=sst(62,100,XX); y=y*(1-t)+by*t; z=z*(1-t)+bz*t; return y,z
# chart helpers: T = arc length along the head (so that the blunt snout front gets its share), f = arc fraction 0 back .. 1 lip .. 2 throat
_x=np.concatenate([np.linspace(0,3,61),np.linspace(3,HX,226)[1:]]); _q=np.linspace(0,2,161); _y,_z=surface(_x,_q)
_dr=np.sqrt(np.diff(_x)[:,None]**2+np.diff(_y,axis=0)**2+np.diff(_z,axis=0)**2)[:,:].mean(1); _T=np.concatenate([[0],np.cumsum(_dr)]); TMAX=_T[-1]
_s=np.concatenate([np.zeros((len(_x),1)),np.cumsum(np.hypot(np.diff(_y,axis=1),np.diff(_z,axis=1)),1)],1); _S1=_s[:,80:81]; _S2=_s[:,-1:]-_S1; _f=np.where(_q[None]<=1,_s/_S1,1+(_s-_S1)/_S2)
T_of=lambda x:np.interp(x,_x,_T); X_of=lambda t:np.interp(t,_T,_x)
def fq(x,f):                            # chart (x,f) -> q
    i=int(np.clip(np.searchsorted(_x,x),1,len(_x)-1)); u=(x-_x[i-1])/(_x[i]-_x[i-1]); return float(np.interp(f,_f[i-1]*(1-u)+_f[i]*u,_q))
def p3(x,f): y,z=surface(np.array([float(x)]),np.array([fq(x,f)])); return np.array([x,y[0,0],z[0,0]])
EYE=(25.2,.625); EU,EW=3.05,2.15; ER=3.75                                  # eye place, half opening, ball radius
def pnoise(H,W,nv,nu,seed,oct=3):
    """smooth noise -1..1 on a texture grid, periodic in v"""
    g=np.random.default_rng(seed); out=np.zeros((H,W),F4); a=1.; tot=0
    for o in range(oct):
        G=g.uniform(-1,1,(nv,nu+2)).astype(F4); v=(np.arange(H)+.5)/H*nv; u=(np.arange(W)+.5)/W*nu; i=v.astype(int); j=u.astype(int); a_=(v-i).astype(F4); b_=(u-j).astype(F4); a_=(a_*a_*(3-2*a_))[:,None]; b_=b_*b_*(3-2*b_)
        R=G[:,j]*(1-b_)+G[:,j+1]*b_; out+=a*(R[i%nv]*(1-a_)+R[(i+1)%nv]*a_); tot+=a; a*=.5; nv*=2; nu*=2
    return out/tot*1.5
def up2(G,H,W,v0=0.,v1=1.):               # small grid -> texture size, linear
    h,w=G.shape; v=np.clip((np.arange(H)+.5)/H*(h-1),0,h-1.001); u=np.clip((np.arange(W)+.5)/W*(w-1),0,w-1.001); i=v.astype(int); j=u.astype(int); a=(v-i)[:,None]; b=u-j; R=G[:,j]*(1-b)+G[:,j+1]*b; return (R[i]*(1-a)+R[i+1]*a).astype(F4)
def lattice(U,V,nv):
    """overlapping cycloid scales. row, column, height 0..1, distance to the free edge, along 0..1, across -.5...5"""
    sh=np.broadcast_shapes(U.shape,V.shape); ci=np.full(sh,-9,np.int32); cj=np.zeros(sh,np.int32); ed=np.zeros(sh,F4); al=np.zeros(sh,F4); ac=np.zeros(sh,F4)
    fl=np.floor(U).astype(np.int32)
    for k in(-1,0):
        i=fl+k; off=(F4(.5)*(i%2)).astype(F4); vo=V-off; j=np.floor(vo); dv=vo-j-F4(.5); du=(U-i).astype(F4); dv2=dv*dv; tip=F4(1.999)-dv2*(F4(1.4)+F4(2.6)*dv2); hit=(ci<-5)&(du<tip); e=np.minimum(tip-du,(.5-np.abs(dv))*2.6)
        ci=np.where(hit,i,ci); cj=np.where(hit,(j%nv).astype(np.int32),cj); ed=np.where(hit,e,ed); al=np.where(hit,du*.5,al); ac=np.where(hit,dv,ac)
    r=np.clip(ed/.42,0,1); hh=.52*np.clip(al,0,1)+.48*np.sqrt(np.clip(1-(1-r)**2,0,1)); return ci,cj,hh.astype(F4),ed,al,ac
def image(name,arr,data=True,flt=True):
    """arr (h,w), (h,w,3) or (h,w,4). Not packed: call Skink.pack() before saving a .blend"""
    h,w=arr.shape[:2]; im=bpy.data.images.new(name,w,h,alpha=True,float_buffer=flt,is_data=data); im.alpha_mode='CHANNEL_PACKED'; px=np.ones((h,w,4),F4)
    if arr.ndim==2: px[...,:3]=arr[...,None]
    else: px[...,:arr.shape[2]]=arr
    if not data: c=px[...,:3]; np.clip(c,0,1,out=c); px[...,:3]=np.where(c<.0031308,c*12.92,1.055*np.maximum(c,1e-5)**(1/2.4)-.055)
    im.pixels.foreach_set(px.ravel()); im.update(); return im
def pbsdf(name,col,rough,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for i,v in k.items(): b.inputs[i.replace('_',' ')].default_value=v
    return m
def restnoise(nt,scale,detail=3,kind='ShaderNodeTexNoise'):
    n=nt.nodes.new(kind); n.inputs['Scale'].default_value=scale
    if 'Detail' in n.inputs: n.inputs['Detail'].default_value=detail
    a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='rest'; nt.links.new(a.outputs['Vector'],n.inputs['Vector']); return n
def bump(nt,h,dist,strength=1.,prev=None):
    b=nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=strength; b.inputs['Distance'].default_value=dist; nt.links.new(h,b.inputs['Height'])
    if prev: nt.links.new(prev.outputs[0],b.inputs['Normal'])
    return b
def skinmat(name,col,rgh,h,sss=.07,coat=.06):
    """col linear rgb, rgh roughness, h height in mm"""
    m=pbsdf(name,(1,1,1),.5,Specular_IOR_Level=.45,Coat_Weight=coat,Coat_Roughness=.30,Subsurface_Weight=sss,Subsurface_Scale=.0011); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Subsurface Radius'].default_value=(1,.52,.32); L=nt.links.new; uv=nt.nodes.new('ShaderNodeUVMap')
    a=np.concatenate([col.astype(F4),np.clip(rgh,0,1).astype(F4)[...,None]],-1); T=[]
    for im in(image(name+' col',a,False,False),image(name+' h',h.astype(F4))): t=nt.nodes.new('ShaderNodeTexImage'); t.image=im; t.interpolation='Cubic'; L(uv.outputs[0],t.inputs[0]); T.append(t)
    f=restnoise(nt,2600,4); b0=bump(nt,f.outputs[0],.00006,.55); bu=bump(nt,T[1].outputs[0],.001,1.,b0)
    L(T[0].outputs[0],b.inputs['Base Color']); L(T[0].outputs[1],b.inputs['Roughness']); L(bu.outputs[0],b.inputs['Normal']); L(bu.outputs[0],b.inputs['Coat Normal']); return m
C_=lambda *c:np.array(c,F4)
CREAM,DARK,ORANGE,BRICK,FLANK,BELLY=C_(.60,.47,.33),C_(.042,.019,.011),C_(.36,.080,.014),C_(.20,.036,.012),C_(.54,.130,.012),C_(.56,.43,.28)
CROWN,TEMPLE,CHEEK,JAW,SNOUT=C_(.255,.088,.029),C_(.33,.108,.032),C_(.48,.225,.095),C_(.60,.47,.32),C_(.27,.115,.050)
# ---------------------------------------------------------------- head plates, half chart (x mm, f)
def plates():
    P=[]; R=random.Random(11)
    def add(kind,*pts): P.append((kind,pts))
    rx=lambda f,a=1.7,b=3.4: float(X_of(T_of(a)+(T_of(b)-T_of(a))*f/1.04))
    add('rostral',(0,-.1),(rx(-.1),-.1),(rx(1.04),1.04),(0,1.04))
    add('nasal',(1.7,0),(4.6,0),(9.4,.42),(9.2,.80),(rx(.80),.80))
    add('frontonasal',(4.6,-.1),(16,-.1),(16,0),(12.6,.40),(9.4,.42),(4.6,0))
    add('prefrontal',(16,0),(18.6,0),(21,.15),(20.6,.38),(17,.47),(12.6,.40))
    add('frontal',(18.6,-.1),(32.6,-.1),(32.6,0),(29.6,.125),(25.4,.175),(21,.15),(18.6,0))
    add('supraocular',(21,.15),(25.4,.175),(25,.415),(20.6,.38)); add('supraocular',(25.4,.175),(29.6,.125),(29.8,.415),(25,.415)); add('supraocular',(29.6,.125),(34.2,.19),(33.6,.385),(29.8,.415))
    add('frontoparietal',(32.6,0),(35.8,0),(37.4,.115),(34.2,.19),(29.6,.125))
    add('interparietal',(35.8,-.1),(47.5,-.1),(47.5,0),(37.4,.115),(35.8,0))
    add('parietal',(37.4,.115),(47.5,0),(49.6,0),(49.8,.17),(47.4,.285),(40.6,.33),(35.4,.31),(34.2,.19))
    xs=[16.4,19.4,22.3,25.2,28.1,31,34]                                    # supraciliaries = brow
    top=lambda x:float(np.interp(x,[12.6,17,20.6,25,29.8,33.6,36],[.40,.47,.38,.415,.415,.385,.43])); bot=lambda x:float(np.interp(x,[16,19,25,31,34],[.545,.545,.553,.555,.545]))
    for a,b in zip(xs[:-1],xs[1:]): add('brow',(a,top(a)),(b,top(b)),(b+.5,bot(b)),(a+.5,bot(a)))
    lt=[rx(.80),5.6,9.2,14.2,17.6,22.6,28.6,33.0,38.0,42.0]; lb=[rx(1.04),7.4,11.4,16.0,20.2,25.6,30.4,36.0,40.4,44.4]; tf=[.80,.80,.80,.835,.84,.835,.80,.81,.85,.93]       # upper lip row
    for k in range(9): add('upper lip',(lt[k],tf[k]),(lt[k+1],tf[k+1]),(lb[k+1],1.04),(lb[k],1.04))
    add('loreal',(9.4,.42),(12.6,.405),(13.55,.66),(9.3,.62)); add('loreal',(9.3,.62),(13.55,.66),(14.2,.835),(9.2,.80)); add('loreal',(12.6,.405),(17,.47),(16.9,.545),(17.1,.60),(13.36,.61)); add('loreal',(13.36,.61),(17.1,.60),(17.6,.84),(14.2,.835))
    add('preocular',(16.9,.545),(19.8,.55),(19.6,.69),(17.3,.69)); add('preocular',(17.3,.69),(19.6,.69),(20.4,.755),(20.4,.85),(17.6,.84))
    add('subocular',(20.4,.755),(25.4,.765),(25.9,.85),(20.4,.85)); add('subocular',(25.4,.765),(29.6,.745),(30.4,.80),(25.9,.85))
    add('mental',(0,.90),(3.2,.90),(3.2,2.1),(0,2.1))
    ll=[3.2,6.2,11.2,14.9,20.6,24.8,30.9,35.0,40.6,44.6]
    for k in range(9): add('lower lip',(ll[k],.90),(ll[k+1]-(0 if k<8 else 1.5),.90),(ll[k+1]+(2.0 if k<8 else 0),1.27 if k<7 else (1.24 if k==7 else 1.13)),(ll[k]+2.0 if k else 3.2,1.27 if k<8 else 1.24))
    cols=[3.2,8.6,14.4,20.6,27.0,33.4,39.8,46.0]
    for r,(a,b) in enumerate(((1.27,1.52),(1.52,1.76),(1.76,2.1))):
        o=[1,0,1.6][r]; o=0 if r==0 else o
        for k in range(7): s,e=cols[k]+(o if k else 0),cols[k+1]+o; add('chin',(s,a),(e,a),(e+1.2,(a+min(b,2))/2),(e+.4,b),(s+(.4 if k else 0),b))
    return P
UL=440/124; NV=38; NR=130
class Skink:
    def __init__(s,ln=440,coll=None):
        s.rnd=random.Random(5); s.coll=coll or bpy.context.scene.collection; s.eyeframe(); s.textures(); s.build()
    def pack(s):
        for m in s.ob.data.materials:
            for n in m.node_tree.nodes:
                if n.type=='TEX_IMAGE' and n.image: n.image.pack()
    def eyeframe(s):
        x,f=EYE; p=p3(x,f); a=p3(x+.6,f)-p3(x-.6,f); b=p3(x,f-.02)-p3(x,f+.02); fw=-a/np.linalg.norm(a); n=np.cross(b,fw); n/=np.linalg.norm(n); n=n if n[1]>0 else -n; n=n+np.array([-.10,0,-.02]); n/=np.linalg.norm(n); fw-=n*(fw@n); fw/=np.linalg.norm(fw); up=np.cross(fw,n); up=up if up[2]>0 else -up
        s.ep,s.en,s.ef,s.eu=p,n,fw,up; s.ec=p-n*(ER+.15)                    # left eye; the right one is mirrored in y
    # ------------------------------------------------------------ textures
    def bodycols(s):
        g=np.random.default_rng(4); i=np.arange(NR)[:,None]; j=np.arange(NV)[None,:]; X=(i+1.2)*UL; an=2*math.pi*(j+.5+.5*(i%2))/NV; up=np.sin(an)*np.ones_like(X); ca=np.cos(an); lat=np.abs(ca)
        n1=np.array([[g.uniform(-1,1) for _ in range(NV)] for _ in range(NR)]); lo=pnoise(NV,NR,7,26,8,3).T; lo2=pnoise(NV,NR,5,11,9,2).T
        per=np.where(X<262,18.2,15.5); ph=np.where(X<262,(X-88)/18.2,(262-88)/18.2+(X-262)/15.5)+.20*lo+.10*lat+.10*np.sign(ca)*lo2; d=np.abs((ph%1)-.5)*2                 # d=1 bar centre, 0 between bars
        tl=sst(255,300,X); on=sst(84,96,X); dorsal=sst(-.05,.45,up); side=(1-dorsal)*sst(-.62,-.28,up)
        bar=(d+.10*n1>(.50-.20*tl)*dorsal+(.60-.25*tl)*(1-dorsal))&(on+.25*n1>.5)
        c=ORANGE+(BRICK-ORANGE)*np.clip(.45+.8*lo,0,1)[...,None]; c=c+(FLANK-c)*side[...,None]; c=c+(BRICK*.8-c)*(tl*.55)[...,None]
        k=g.random((NR,NV)); cr=np.zeros((NR,NV)); c=np.where(bar[...,None],DARK*(1+.5*n1[...,None]),c); wh_=bar&(k<.40+.25*lo2)&(up>-.4); cr=np.where(wh_,.95,cr); c=np.where((~bar&(d>.26)&(on>.5)&(k<.13))[...,None],c*.4+DARK*.6,c); red=(~bar)&(k>.80); c=np.where(red[...,None],c*C_(.80,.68,.70),c)      # cr: cream stroke on the scale
        blot=(tl>.35)&(np.abs((ph%1)-.5)*2<.52+.2*lo)&(k<.74); c=np.where(blot[...,None],np.where((g.random((NR,NV))<.80)[...,None],CREAM*C_(1,.80,.70),FLANK*.8),c)
        
        be=1-sst(-.86,-.52,up+.10*n1); c=c+(BELLY*(1-.15*tl[...,None])-c)*(be*.93)[...,None]; cr=cr*(1-be)
        nk=1-sst(74,104,X+6*n1); uu=(up+.10*n1)[...,None]; tone=CROWN*1.02+(TEMPLE*.98-CROWN*1.02)*sst(.75,.25,uu); tone=tone+(CHEEK*.92-tone)*sst(.20,-.10,uu); tone=tone+(JAW*.96-tone)*sst(-.04,-.32,uu); c=c+(tone-c)*(nk*.92)[...,None]; cr=cr*(1-nk)
        c=c*(1+.10*g.uniform(-1,1,(NR,NV,1)))*(1+.03*g.uniform(-1,1,(NR,NV,3))); return c.astype(F4),cr.astype(F4)
    def body(s,X,V,grain):
        ci,cj,hh,ed,al,ac=lattice(X/UL,V/(2*math.pi)*NV,NV); i=np.clip(ci,0,NR-1); c=s.bc[i,cj]; cr=s.cr[i,cj]
        st=cr*np.clip((al+.35*np.abs(ac)-.30)/.22,0,1)*(.88+.10*grain); c=c+(CREAM-c)*np.clip(st,0,1)[...,None]                        # cream along the scale sides
        gr=np.clip(1-ed/.17,0,1); c=c*(1-.72*gr*gr)[...,None]*(.90+.16*np.clip(al,0,1))[...,None]*(1+.10*grain)[...,None]; ridge=np.cos(ac*2*math.pi*3)*.012*np.clip(ed/.3,0,1)
        return c,hh*.30+ridge,.40+.16*gr+.06*grain,gr
    def textures(s):
        s.bc,s.cr=s.bodycols(); TW,TH=NBODY,NBODY//2; X=((np.arange(TW)+.5)/TW*440).astype(F4)[None]; V=((np.arange(TH)+.5)/TH*2*math.pi).astype(F4)[:,None]
        big=pnoise(TH,TW,14,24,3,3); gr=pnoise(TH,TW,TH//5,TW//5,21,1); c,h,r,_=s.body(X+.45*big,V+.012*pnoise(TH,TW,17,30,5,2),gr); c*=(1+.20*big)[...,None]*(1-.42*np.clip((gr-.5)/.3,0,1)*np.clip(.5+big,0,1))[...,None]; dust=np.clip(.10+.35*big,0,.3)[...,None]*.35; c+=(C_(.42,.27,.17)-c)*dust; s.mbody=skinmat('skink body',np.clip(c,0,1),np.clip(r+.13*big,.3,.85),h); del c,h,r,big,gr
        s.headtex(); s.legtex()
    def headtex(s):
        W=NHEAD; H=NHEAD; T=((np.arange(W)+.5)/W*TMAX).astype(F4); X=X_of(T).astype(F4); A=(np.arange(H)+.5)/H*2*math.pi; q,sg,_=q_of(A)
        Fg=np.stack([np.interp(np.linspace(0,2,241),_q,_f[np.searchsorted(_x,min(x,HX-1e-6),side='right')-1]) for x in X_of(np.linspace(0,TMAX,257))],1)      # f over (q,T)
        u=np.clip((np.arange(W)+.5)/W*256,0,255.99); ju=u.astype(int); fu=(u-ju).astype(F4); vq=np.clip(q/2*240,0,239.99); iv=vq.astype(int); fv=(vq-iv).astype(F4)[:,None]; R=(Fg[:,ju]*(1-fu)+Fg[:,ju+1]*fu).astype(F4); F=R[iv]*(1-fv)+R[iv+1]*fv
        S=np.interp(X,_x,_S1[:,0]).astype(F4); w1=.34*pnoise(H,W,26,22,31,2)+.06*pnoise(H,W,160,140,32,1); w2=.34*pnoise(H,W,26,22,33,2)+.06*pnoise(H,W,160,140,34,1); mid=np.minimum(F/.06,(2-F)/.05).clip(0,1); TT=T[None]+w1*sst(0,6,T)[None].astype(F4); FF=np.abs(F*sg[:,None].astype(F4)+w2*np.minimum((2-F)/.05,1).clip(0,1)/np.maximum(S,4)*sst(0,9,X)) if 0 else np.where(F<1,np.abs(F+w2*sg[:,None].astype(F4)*sst(0,8,X).astype(F4)/np.maximum(S,4)),F+w2*mid/np.maximum(S,4))
        D=np.zeros((H,W),F4); ID=np.full((H,W),-1,np.int16); AL=np.zeros((H,W),F4); KN=['lattice']; tone=[1.]; tint=[0.]; Rn=random.Random(3); PL=plates(); left=np.where(sg>0)[0]; rght=np.where(sg<0)[0]; rows={}
        for sd,idx in((1,left),(-1,rght)): rows[sd]=(idx,q[idx])
        for kd,pts in PL:
            pt=np.array([(T_of(x),f) for x,f in pts]); fc=np.clip(pt[:,1],0,2); cx=float(X_of(pt[:,0].mean())); cf=float(fc.mean()); e=.02; px=(p3(min(cx+.4,HX),cf)-p3(max(cx-.4,0),cf)); dT=float(T_of(min(cx+.4,HX))-T_of(max(cx-.4,0))); px=px/dT; pf=(p3(cx,cf+e)-p3(cx,cf-e))/(2*e); mT=max(np.linalg.norm(px),.4); mF=np.linalg.norm(pf); uv=pt*[mT,mF]
            ar=.5*np.sum(uv[:,0]*np.roll(uv[:,1],-1)-np.roll(uv[:,0],-1)*uv[:,1]); uv=uv if ar>0 else uv[::-1]; E=[]
            for a,b in zip(uv,np.roll(uv,-1,0)):
                t=b-a; l=np.hypot(*t)
                if l<.05: continue
                n=np.array([-t[1],t[0]])/l; E.append((n[0]*mT,n[1]*mF,-(n@a)))
            c0,c1=int(np.clip((pt[:,0].min()-.8)/TMAX*W,0,W)),int(np.clip((pt[:,0].max()+.8)/TMAX*W,0,W)); qs=[fq(float(np.clip(X_of(t),.4,HX-1)),f) for (t,_),f in zip(pt,fc)]; q0,q1=min(qs)-.09,max(qs)+.09; side=1 if kd in('rostral','upper lip') else -1 if kd in('mental','lower lip') else 0
            for sd in(1,-1):
                idx,qq=rows[sd]; sel=idx[(qq>=q0)&(qq<=q1)]; spans=np.split(sel,np.where(np.diff(sel)>1)[0]+1); KN.append(kd); tone.append(Rn.uniform(.86,1.13)); tint.append(Rn.uniform(-.07,.07)); k=len(KN)-1
                for sp in spans:
                    if not len(sp): continue
                    w=(slice(sp[0],sp[-1]+1),slice(c0,c1)); t_,f_=TT[w],FF[w]; acc=np.zeros(t_.shape,F4); mn=np.full(t_.shape,9,F4)
                    for a,b,c in E: d=F4(a)*t_+F4(b)*f_+F4(c); mn=np.minimum(mn,d); d=1/np.maximum(d,.01); d=d*d; acc+=d*d
                    m=mn>0; sm=acc**(-1/4); m&=sm>D[w]; m=m&(F[w]<1) if side>0 else m&(F[w]>=1) if side<0 else m; D[w]=np.where(m,sm,D[w]); ID[w]=np.where(m,k,ID[w]); AL[w]=np.where(m,(t_-pt[:,0].min())/(np.ptp(pt[:,0])+.01),AL[w])
        KN=np.array(KN); tone=np.array(tone,F4); tint=np.array(tint,F4); cov=ID>=0
        # granular scales round the eye
        exT=T_of(EYE[0]); r1=np.linalg.norm(p3(EYE[0]+.5,EYE[1])-p3(EYE[0]-.5,EYE[1]))/(T_of(EYE[0]+.5)-T_of(EYE[0]-.5)); S0=float(np.interp(EYE[0],_x,_S1[:,0])); s.er=np.full((H,W),9,F4); KE=np.zeros((H,W),bool)
        for sd in(1,-1):
            idx,qq=rows[sd]; sel=idx[(qq>.38)&(qq<.92)]; w=(slice(sel[0],sel[-1]+1),slice(int((exT-9)/TMAX*W),int((exT+9)/TMAX*W))); a=(TT[w]-exT)*r1; b=-(FF[w]-EYE[1])*S0; er=np.sqrt((a/EU)**2+(b/EW)**2); s.er[w]=er
            G=np.random.default_rng(17+sd); se=[]
            for i in range(-7,8):                                      # small, uneven granules on a jittered grid
                for j in range(-7,8): x,y=(i+.5*(j%2))*.92+G.uniform(-.24,.24),j*.78+G.uniform(-.22,.22); rq=math.hypot(x/EU,y/EW); (se.append((x,y)) if 1.10<rq<2.1 else None)
            f1=np.full(a.shape,99,F4); f2=f1.copy(); id_=np.zeros(a.shape,np.int16)
            for k,(x,y) in enumerate(se): d=np.hypot(a-x,b-y); n=d<f1; f2=np.where(n,f1,np.minimum(f2,d)); id_=np.where(n,k,id_); f1=np.where(n,d,f1)
            use=(er<1.42+.10*np.sin(3*np.arctan2(b,a)+sd))&~((KN[ID[w]]=='brow')&(er>1.08)); base=len(KN); KN=np.concatenate([KN,['eye ring']*len(se)]); tone=np.concatenate([tone,G.uniform(.82,1.12,len(se)).astype(F4)]); tint=np.concatenate([tint,G.uniform(-.05,.05,len(se)).astype(F4)])
            ID[w]=np.where(use,id_+base,ID[w]); D[w]=np.where(use,(f2-f1)*.5,D[w]); KE[w]=use
        # temple, cheek and nape: rounded scales, overlapping backwards, small at the eye, larger on the jaw muscle, neck size at the back
        G=np.random.default_rng(29); Sx=lambda x:float(np.interp(x,_x,_S1[:,0])); ye=EYE[1]*S0; sd_=[]
        def size(x,y): e=math.hypot((x-EYE[0])/1.15,y-ye); return (1.45+2.75*float(sst(3.6,13,e)))*(1-.16*float(sst(46,60,x)))
        for _ in range(9000):
            x=G.uniform(17,61); f=G.uniform(0,.90); y=f*Sx(x)
            if math.hypot((x-EYE[0])/EU,(y-ye)/EW)<1.35 or (f<.43 and x<33.5): continue
            z=size(x,y)
            if all((x-a)**2+((y-b)*1.12)**2>(.5*(z+c))**2 for a,b,c,_ in sd_): sd_.append((x,y,z,f))
        sd_.sort()
        for x,y,z,f in sd_+[(a,b,c*1.45,d) for a,b,c,d in sd_]:                 # second, larger pass closes the gaps from below
            t0=float(T_of(x)); mT=1.; s0=Sx(x); ha,hb=.98*z*G.uniform(.92,1.08),.74*z*G.uniform(.92,1.08); c0,c1=int(max(0,(t0-ha-.6)/TMAX*W)),int(min(W,(t0+ha+.9)/TMAX*W))
            for sd in(1,-1):
                idx,qq=rows[sd]; sel=idx[(qq>fq(x,max(0,f-hb/s0))-.06)&(qq<fq(x,min(2,f+hb/s0))+.06)]; KN=np.append(KN,'temporal' if f>.40 else 'nuchal'); tone=np.append(tone,F4(G.uniform(.78,1.18))); tint=np.append(tint,F4(G.uniform(-.09,.09))); k=len(KN)-1
                for sp in np.split(sel,np.where(np.diff(sel)>1)[0]+1):
                    if not len(sp): continue
                    w=(slice(sp[0],sp[-1]+1),slice(c0,c1)); u=(TT[w]-t0-.12*z)/ha; v=(FF[w]*s0-y)/hb; u2=u*u; v2=v*v; q4=np.where(u>0,u2*np.sqrt(np.abs(u))+v2*np.sqrt(np.abs(v)),v2*np.sqrt(np.abs(v))+u2*u2); d=(1-np.maximum(q4,1e-6)**.4)*hb; m=(ID[w]<0)&(d>0); D[w]=np.where(m,d,D[w]); ID[w]=np.where(m,k,ID[w]); AL[w]=np.where(m,np.clip(.5+.5*u,0,1),AL[w])
        cov=(ID>=0)|((X[None]<57)&(F<.9)); kn=np.maximum(ID,0); N1=pnoise(H,W,30,26,41,3); N2=pnoise(H,W,300,260,42,2); g=np.random.default_rng(7); wh=pnoise(H,W,1000,1000,43,1); fd=sst(1.,6.,T).astype(F4)[None]; N1*=fd; N2*=fd; wh*=fd
        g1=np.exp(-(D/.085)**2); g2=np.exp(-(D/.32)**2); rim=1-np.exp(-(D/.55)**1.4); flat=np.isin(KN,('upper lip','lower lip','chin','rostral','mental'))[kn]; tem=np.isin(KN,('temporal','nuchal'))[kn]&(ID>=0)
        h=.46*rim-.16*g1+np.where(tem,.26*AL*rim-.10*rim,0)+np.where(flat,-.13*rim,0); h=np.where(tem,h*(1-.42*sst(43,58,X))[None].astype(F4),h); h=np.where(KE,.20*rim-.05*g1,h)
        # colours per plate kind
        cmap=dict(lattice=CROWN,rostral=SNOUT*1.12,nasal=SNOUT*1.05,frontonasal=SNOUT,prefrontal=CROWN*.97,frontal=CROWN*.95,supraocular=CROWN*.92,frontoparietal=CROWN,interparietal=CROWN*.98,parietal=CROWN*1.05,postparietal=CROWN*1.08,nuchal=CROWN*1.10,brow=CROWN*1.05,loreal=TEMPLE*.95+CHEEK*.12,preocular=TEMPLE*.85+CHEEK*.15,postocular=TEMPLE*.95,subocular=TEMPLE*.6+CHEEK*.4,temporal=TEMPLE,mental=JAW,chin=JAW*1.02); cmap['upper lip']=CHEEK*.80+TEMPLE*.20; cmap['lower lip']=JAW*.94+CHEEK*.05; cmap['eye ring']=TEMPLE*.92
        c=np.array([cmap[k] for k in KN],F4)[kn]; low=sst(.60,.95,F).astype(F4)[...,None]*np.isin(KN,('temporal','postocular','subocular','loreal','preocular','nasal','rostral'))[kn][...,None]; c+=(CHEEK*1.05-c)*low*.62
        pale=sst(.90,1.0,F)[...,None].astype(F4)*(KN=='upper lip')[kn][...,None]; c+=(JAW-c)*pale*.45
        t=tone[kn]*(1+.34*N1+.10*N2); c*=t[...,None]; c[...,0]*=1+tint[kn]; c[...,2]*=1-tint[kn]
        sp=np.clip((wh-.45)/.3,0,1)*np.clip(.65+N1,0,1)*sst(1.15,.6,F); c*=(1-.50*sp)[...,None]; N3=pnoise(H,W,16,14,44,3)*fd; rd=np.clip(N3*1.6-.05,0,1)*sst(.95,.55,F); c+=(C_(.17,.036,.012)-c)*(rd*.55)[...,None].astype(F4); fk=np.clip((N2-.42)/.16,0,1)*np.clip(.4+N3,0,1)*sst(1.3,.7,F); c*=(1-.45*fk)[...,None].astype(F4)                                       # fine dark peppering, as in the photo
        sut=np.where(flat,.55,.92)*g1+np.where(flat,.08,.30)*g2; sut=np.where(KE,.55*g1+.10*g2,sut); c=c*(1-np.clip(sut,0,.9))[...,None]+C_(.05,.022,.013)*(np.clip(sut,0,.9)*.35)[...,None]
        r=.37+.12*N1+.16*g1+.05*wh+.04*N2+np.where(flat,-.03,0)
        h=h+.012*wh+.010*N2*rim
        # body scales behind the plates
        V=A.astype(F4)[:,None]; x0=int(np.searchsorted(X,38)); z=slice(None),slice(x0,None); bc,bh,br,bg=s.body(X[None,x0:],V,wh[z]); m=~cov[z]; bc*=((1+.20*N1[z])*(1-.4*sp[z]))[...,None].astype(F4); c[z]=np.where(m[...,None],bc,c[z]); h[z]=np.where(m,bh,h[z]); r[z]=np.where(m,br,r[z])
        # dust in the grooves and on the back
        du=np.clip(.22*g2+.12*N1,0,.3)[...,None]*sst(1.1,.7,F)[...,None].astype(F4); c+=(C_(.44,.29,.19)-c)*du*.45
        def loc(x,f): return (T-T_of(x))[None],(F-f)*float(np.interp(x,_x,_S1[:,0]))
        a,b=loc(6.9,.60); nd=np.sqrt((a/1.0)**2+((b+.25*a)/1.30)**2); pit=np.clip((1.12-nd)/.30,0,1).astype(F4); ring=np.exp(-((nd-1.45)/.35)**2).astype(F4); c=c*(1-.93*pit)[...,None]; h=np.where(nd<2.2,h*(1-ring)+.40*ring,h)*(1-pit)-1.1*pit; r=r+.2*pit
        a,b=loc(57.5,.80); rag=.35*pnoise(H,W,150,120,51,2); ed_=np.sqrt((a/1.9)**2+((b-.25*a)/3.6)**2)+rag*.25; pe=np.clip((1.12-ed_)/.30,0,1).astype(F4); er=np.exp(-((ed_-1.35)/.25)**2).astype(F4); c=c*(1-.94*pe)[...,None]+C_(.03,.012,.008)*pe[...,None]*.5; h=h*(1-pe)+.10*er-.3*pe
        k=np.clip((1.13-s.er)/.10,0,1); c=c*(1-.86*k)[...,None]; r=r*(1-k)+.28*k                                                       # dark wet lid rim
        lp=np.exp(-((F-1)/.010)**2)*np.clip((CORNER+3-X)/3,0,1); c=c*(1-.45*lp)[...,None]
        s.H=np.stack([h,s.er,pit,pe],-1)[::4,::4].copy(); sm=s.H[...,0].copy()
        for ax in(0,1): sm=sum(np.roll(sm,k,ax) for k in range(-4,5))/9
        s.H[...,0]=sm; s.debug=(c,h) if getattr(s,'keep',0) else None; s.mhead=skinmat('skink head',np.clip(c,0,1),np.clip(r,.22,.9),h,.09,.10)
    def legtex(s):
        W=2048; H=1024; U=((np.arange(W)+.5)/W).astype(F4)[None]; V=((np.arange(H)+.5)/H).astype(F4)[:,None]; nu,nv=66,22; ci,cj,hh,ed,al,ac=lattice(U*nu,V*nv,nv); g=np.random.default_rng(6); n=pnoise(nv,nu+6,4,13,3,2).T; k=g.random((nu+6,nv)); i=np.arange(nu+6)[:,None]
        fr=TEMPLE*.80+(ORANGE*.70-TEMPLE*.80)*np.clip(.4+n,0,1)[...,None]; fr=np.where((k<.06)[...,None],fr*.55,fr); hi=np.where((n+.5*(k-.5)>.10)[...,None],DARK*1.8,C_(.24,.10,.05)); hi=np.where((k<.25)[...,None],CREAM*.72,hi); lc=np.where((i<nu//2)[...,None],fr,hi)*(1+.16*(g.random((nu+6,nv))-.5))[...,None]*2**0
        gr=np.clip(1-ed/.16,0,1); c=lc[np.clip(ci,0,nu+5),cj]*(1-.6*gr*gr)[...,None]; s.mleg=skinmat('skink leg',np.clip(c,0,1),.50+.12*gr,hh*.27,.06,.05)
        H=256; W=512; U=((np.arange(W)+.5)/W).astype(F4)[None]*9; V=((np.arange(H)+.5)/H).astype(F4)[:,None]; q=U%1; e=np.minimum(q,1-q); gr=np.exp(-(e/.07)**2); top=np.exp(-((V-.25)/.16)**2); hh=np.clip(e/.25,0,1)**.5; t=(.85+.3*g.random((1,10)))[0][np.floor(U).astype(int)]; c=(C_(.21,.10,.06)*(1+.5*top)[...,None])*(t*(1-.6*gr))[...,None]; s.mtoe=skinmat('skink toe',np.broadcast_to(np.clip(c,0,1),(H,W,3)),np.broadcast_to(.46+.1*gr,(H,W)),np.broadcast_to(hh*.20,(H,W)),.10,.10)
    # ------------------------------------------------------------ mesh
    def add(s,P,col=(1,1,1),jw=0.,rest=None):
        P=np.asarray(P,float).reshape(-1,3); i=s.n; s.V.append(P); s.n+=len(P); s.C.append(np.broadcast_to(np.asarray(col,float).reshape(-1,3),P.shape)); s.J.append(np.broadcast_to(np.asarray(jw,float).ravel(),(len(P),))); s.Rr.append(P if rest is None else rest); return i
    def quads(s,Q,m,uv=None):
        Q=np.asarray(Q,np.int32).reshape(-1,4); s.Q.append(Q); s.M.append(np.full(len(Q),m,np.int32)); s.U.append(np.zeros((len(Q),4,2),F4)+.5 if uv is None else np.asarray(uv,F4).reshape(-1,4,2))
    def grid(s,g0,a,b,m,wrap=False,flip=False,uv=None):
        i,j=np.meshgrid(np.arange(a-1),np.arange(b if wrap else b-1),indexing='ij'); k=(j+1)%b; Q=np.stack([g0+i*b+j,g0+(i+1)*b+j,g0+(i+1)*b+k,g0+i*b+k],-1)
        if uv is None: u=np.stack([np.stack([i/(a-1),j/b],-1),np.stack([(i+1)/(a-1),j/b],-1),np.stack([(i+1)/(a-1),(j+1)/b],-1),np.stack([i/(a-1),(j+1)/b],-1)],-2)
        else: u=uv
        if flip: Q=Q[...,::-1]; u=u[...,::-1,:]
        s.quads(Q,m,u)
    def build(s):
        s.V=[];s.C=[];s.J=[];s.Rr=[];s.Q=[];s.M=[];s.U=[];s.n=0; tris=[]
        den=lambda x:1/np.interp(x,[0,.4,2,5,10,18,20,31,34,60,HX],[.045,.09,.20,.34,.42,.40,.22,.22,.38,.46,.62]); gx=np.linspace(0,HX,4000); cu=np.concatenate([[0],np.cumsum((den(gx[1:])+den(gx[:-1]))/2*np.diff(gx))]); nh=int(cu[-1]); Xs=np.concatenate([np.interp(np.linspace(0,cu[-1],nh+1),cu,gx),np.linspace(HX,440,255)[1:]]); nr=len(Xs)
        def cols(a0,a1,n,cs):                                              # columns denser at eyes and lips
            g=np.linspace(a0,a1,3000); w=1+sum(k*np.exp(-((g-c)/r)**2) for c,r,k in cs); c=np.concatenate([[0],np.cumsum((w[1:]+w[:-1])/2)]); return np.interp(np.arange(n)/n*c[-1],c,g)
        ae=math.pi/2-fq(*EYE)*(math.pi/2-LIP); n1,n2_=216,100; an=np.concatenate([cols(LIP,math.pi-LIP,n1,[(ae,.17,1.7),(math.pi-ae,.17,1.7),(LIP,.10,1.),(math.pi-LIP,.10,1.)]),cols(math.pi-LIP,2*math.pi+LIP,n2_,[(math.pi-LIP,.12,1.),(2*math.pi+LIP,.12,1.)])]); jr=n1; n2=n1+n2_; s.n2=n2
        q,sg,sd=q_of(an); q[0]=1; q[jr]=1; sg[0]=1; sg[jr]=-1; y,z=surface(Xs,q); P=np.stack([np.repeat(Xs[:,None],n2,1),y*sg,z],-1)
        t1=np.roll(P,-1,1)-np.roll(P,1,1); t0=np.gradient(P,axis=0); N=np.cross(t1,t0); N/=np.linalg.norm(N,axis=-1,keepdims=True)+1e-9; ctr=np.stack([Xs*0,Xs*0,(z.max(1)+z.min(1))/2],-1)[:,None]; N*=np.sign(((P-ctr)*N).sum(-1).mean()); N[0]=(-1,0,0)
        ih0=int(np.searchsorted(Xs,HX+1e-6)); hs=s.H.shape[0]; Tx=T_of(Xs[:ih0]); cu_=np.clip((Tx/TMAX*hs-.5).round().astype(int),0,hs-1); cv=((an%(2*math.pi))/(2*math.pi)*hs-.5).round().astype(int)%hs; hv=s.H[cv][:,cu_].transpose(1,0,2); Xh=Xs[:ih0,None]
        nearlip=1-np.exp(-(np.abs(q-1)/.03)**2)[None]*(Xh<CORNER+4); P[:ih0]+=N[:ih0]*((hv[...,0]-.2)*.95*sst(.5,8,Xh)*(1-sst(68,HX-1,Xh))*nearlip-hv[...,2]*1.6-hv[...,3]*2.0)[...,None]
        # eye socket and lids: the skin hugs the ball, inside the opening it dives under it
        for sgn in(1,-1):
            m=np.array([1,sgn,1]); c=s.ec*m; near=(np.abs(P[:ih0,:,0]-EYE[0])<8)&(P[:ih0,:,1]*sgn>0); p=P[:ih0][near]; o=p-s.ep*m; a=o@(s.ef*m); b=o@(s.eu*m); bb=np.where(b>0,b/EW,b/EW); ta=np.abs(a)/EU; rho=(ta**1.75+np.abs(bb)**2)**.5; v=p-c; r=np.linalg.norm(v,axis=1,keepdims=True); dirv=v/r
            lid=ER+.46+.34*bell(rho,1.14,.11); w=np.clip(1-sst(1.12,1.95,rho),0,1)*(rho>=1)+(rho<1); tr=np.where(rho>=1,lid*w+r[:,0]*(1-w),lid-(ER*.55)*sst(1.0,.80,rho)); tr=np.where((b>EW*.9)&(rho>1.3),np.maximum(tr,r[:,0]),tr); q_=P[:ih0]; q_[near]=c+dirv*tr[:,None]
        ih=int(np.searchsorted(Xs,CORNER)); lipz=HEAD(Xs)[:,5]
        # lips roll inwards and part by a hair
        for i0,i1,sgq in((0,jr+1,1),(jr,n2+1,-1)):
            pass
        jw=np.zeros((nr,n2)); low=np.zeros(n2,bool); low[jr+1:]=1; bx=sst(CORNER-10,CORNER,Xs)[:,None]; near=np.exp(-(np.abs(q-1)/.16)**2)[None]; jw=np.where(low[None],1-.5*bx*near,.5*bx*near); s.bx=lambda x:sst(CORNER-10,CORNER,x)
        P[:,:,2]=np.where(P[:,:,0]>70,np.maximum(.4,P[:,:,2]),P[:,:,2]); i0=s.add(P,jw=jw); s.nskin=nr*n2
        lipL,lipR=P[:ih,0].copy(),P[:ih,jr].copy(); lo=np.array([.35,0,-.12]); dupL=s.add(lipL+lo*(1-bx[:ih]),jw=1-.5*bx[:ih,0]); dupR=s.add(lipR+lo*(1-bx[:ih]),jw=1-.5*bx[:ih,0])
        vv=(an%(2*math.pi))/(2*math.pi); I,Jj=np.meshgrid(np.arange(nr-1),np.arange(n2),indexing='ij'); K_=(Jj+1)%n2; idx=lambda i,j:i0+i*n2+j; Q=np.stack([idx(I,Jj),idx(I+1,Jj),idx(I+1,K_),idx(I,K_)],-1)
        for j,c0,c1,dup in((jr,0,1,dupR),(n2-1,3,2,dupL)): r=np.arange(ih); Q[r,j,c0]=dup+r; r=np.arange(ih-1); Q[r,j,c1]=dup+r+1
        hd=np.arange(nr-1)<ih0-1; Tn=T_of(np.minimum(Xs,HX))/TMAX; ua=np.where(hd,Tn[:-1],Xs[:-1]/440); ub=np.where(hd,Tn[1:],Xs[1:]/440); va=vv[Jj]; vb=vv[K_]; vb=np.where(vb<va-.5,vb+1,vb); ua=ua[I]; ub=ub[I]; UV=np.stack([np.stack([ua,va],-1),np.stack([ub,va],-1),np.stack([ub,vb],-1),np.stack([ua,vb],-1)],-2)
        s.Q.append(Q.reshape(-1,4).astype(np.int32)); s.M.append(np.repeat(np.where(hd,0,1),n2).astype(np.int32)); s.U.append(UV.reshape(-1,4,2).astype(F4))
        s.mouth(Xs,ih,lipL,lipR,dupL,dupR)
        s.headparts=[]; s.lids=[]
        for sgn in(1,-1):
            m=np.array([1,sgn,1]); ax,fw,up,c=s.en*m,s.ef*m,s.eu*m,s.ec*m; nu,nv=40,30; th=np.concatenate([np.linspace(0,.9,20),np.linspace(.9,2.4,11)[1:]])[:,None]; ph=2*math.pi*np.arange(nu)/nu; R_=ER+.14*np.exp(-(th/.42)**2)                    # cornea bulge
            pts=c+(ax*np.cos(th)[...,None]+(fw*np.cos(ph)[None,:,None]+up*np.sin(ph)[None,:,None])*np.sin(th)[...,None])*R_[...,None]; col=np.zeros((nv,nu,3)); col[...,0]=th/1.0; col[...,1]=ph/(2*math.pi); g=s.add(pts,col); s.grid(g,nv,nu,3,True,flip=sgn<0)
            na,nb=16,27; el,az=np.meshgrid(-np.linspace(0,1,na)*1.75,np.linspace(-1.45,1.45,nb),indexing='ij'); e_=el.ravel()+.6; a_=az.ravel(); g=s.add(np.tile(c,(na*nb,1)),(.2,.08,.04),rest=c+((np.cos(e_)*np.cos(a_))[:,None]*ax+np.sin(e_)[:,None]*up+(np.cos(e_)*np.sin(a_))[:,None]*fw)*ER); s.lids.append((g,np.stack([el.ravel(),az.ravel()],1),c,ax,up,fw,ER+.30)); s.grid(g,na,nb,8)
        s.anch=s.add([(5.,0,9.5),(34.,0,12.)],jw=[1.,0.])                    # film.py looks these two up in B: floor of the mouth front, palate back
        nt,mt=46,27; s.nTv=(nt,mt); s.tg=s.n; t=np.linspace(0,1,nt)[:,None]; y=np.linspace(-1,1,mt)[None]; e=t*np.ones_like(y); y=y*np.ones_like(t); blue=C_(.022,.036,.165); pink=C_(.44,.13,.14); k=sst(.16,.55,e+.05*np.sin(y*9+e*20))[...,None]; col=pink*(1-k)+blue*k; col=col*(1-.55*np.exp(-(y/.08)**2)*sst(.15,.5,e))[...,None]; rest=np.stack([30-e*40,y*8,0*e],-1)
        for l in(0,1): c_=col if l==0 else col*.6+C_(.35,.13,.16)*.4; s.add(np.zeros((nt*mt,3)),c_.reshape(-1,3),rest=(rest+[0,0,3*l]).reshape(-1,3)); s.grid(s.tg+l*nt*mt,nt,mt,6,flip=l==1)
        s.teeth(); s.saliva()
        s.B=np.concatenate(s.V).copy(); s.jwv=np.concatenate(s.J); s.L0=s.n; s.limbF=1; s.gnd=None
        W_=s.limbs([(Vector((-90-q_*160,sd*45,0)),Vector((1,0,0)),Vector((0,sd,0)),Vector((-90-q_*160+15,sd*62,0)),1.,sd,q_) for q_ in(0,1) for sd in(1,-1)],True); s.limbF=0
        me=bpy.data.meshes.new('skink'); allv=np.concatenate([s.B,W_]).astype(F4)/1000; Q=np.concatenate(s.Q); caps=s.caps; nq=len(Q); lv=[len(c) for c in caps]; loops=np.concatenate([Q.ravel()]+[np.array(c) for c in caps]).astype(np.int32); me.vertices.add(len(allv)); me.vertices.foreach_set('co',allv.ravel()); me.loops.add(len(loops)); me.loops.foreach_set('vertex_index',loops); tot=np.concatenate([np.full(nq,4),lv]).astype(np.int32); me.polygons.add(len(tot)); me.polygons.foreach_set('loop_start',np.concatenate([[0],np.cumsum(tot)[:-1]]).astype(np.int32)); me.polygons.foreach_set('loop_total',tot)
        eye=s.eyemat(); wet=s.wetmats()
        for m in(s.mhead,s.mbody,wet[0],eye,wet[2],wet[3],wet[1],pbsdf('claw',(.045,.030,.024),.30,Coat_Weight=.3),s.lidmat(),s.mleg,s.mtoe): me.materials.append(m)
        me.update(calc_edges=True); me.polygons.foreach_set('material_index',np.concatenate(s.M+[np.array(s.capm,np.int32)])); me.polygons.foreach_set('use_smooth',np.ones(len(tot),bool)); uvl=me.uv_layers.new(name='UVMap'); uvl.data.foreach_set('uv',np.concatenate([np.concatenate(s.U).ravel(),np.full(2*sum(lv),.5)]).astype(F4))
        rest=np.concatenate(s.Rr+[W_]).astype(F4)/1000; me.attributes.new('rest','FLOAT_VECTOR','POINT').data.foreach_set('vector',rest.ravel()); C=np.ones((len(allv),4),F4); cc=np.concatenate(s.C); C[:len(cc),:3]=cc; me.attributes.new('mcol','FLOAT_COLOR','POINT').data.foreach_set('color',C.ravel()); me.validate(); me.update()
        s.ob=bpy.data.objects.new('skink',me); s.coll.objects.link(s.ob)
        # index sets for the pose
        X=s.B[:,0]; w=1-sst(50,98,X); w[s.tg:]=1
        for g,p_,*_ in s.lids: w[g:g+len(p_)]=1
        s.w=w; s.hi=np.where(w>0)[0]; s.wh=w[s.hi]; fade=1-sst(HINGE-3,HINGE+19,X); fade[s.tg:s.tg+2*nt*mt]=0; s.wd=s.jwv*fade; s.wu=(1-s.jwv)*fade; s.wd[s.tg:s.tg+2*nt*mt]=0; s.ji=np.where((s.wd>0)|(s.wu>0))[0]; s.head=s.B
    def mouth(s,Xs,ih,lipL,lipR,dupL,dupR):
        """gums, palate with inner nostrils, floor, throat and airway: one upper and one lower sheet from lip to lip"""
        h=HEAD(Xs[:ih]); yl=np.abs(lipL[:,1]); zl=lipL[:,2]; dy=np.gradient(yl,Xs[:ih]); nn=np.hypot(dy,1); nx,ny=dy/nn,-1/nn; Tl=T_of(Xs[:ih]); s.gum={}
        #      inward mm, up mm: lip edge, wet inner lip, fold, gum outside, gum crest, gum inside, start of the vault
        up_=[(0,0),(.45,-.30),(1.0,-.38),(1.5,-.05),(1.85,.75),(2.15,1.05),(2.5,.75),(3.0,.28),(3.55,.24),(4.1,.65),(4.7,1.4),(5.6,2.3)]; lo_=[(0,0),(.45,.34),(1.0,.42),(1.5,.02),(1.85,-1.05),(2.15,-1.45),(2.5,-.90),(3.0,-.48),(3.55,-.45),(4.1,-.9),(4.8,-2.0),(5.7,-3.2)]
        K=13; nd=len(up_); mh=nd+K; thr=22
        for U in(1,0):
            src=np.array(up_ if U else lo_); hw=np.zeros((ih+thr,mh,3)); co=np.zeros((ih+thr,mh,3)); jw=np.zeros((ih+thr,mh)); lipz=zl if U else zl-.12*(1-s.bx(Xs[:ih])); xoff=0 if U else .35*(1-s.bx(Xs[:ih])); V=np.clip(.27*(h[:,0]-h[:,6]),1.5,7.4) if U else np.clip(.56*(h[:,6]-h[:,9]),1.2,5.2); wav=pnoise(ih+thr,mh,40,9,70+U,2)
            for k,(d,u) in enumerate(src): hw[:ih,k]=np.stack([Xs[:ih]+xoff+d*nx,np.maximum(yl+d*ny,0),lipz+u],-1)
            e=hw[:ih,nd-1]; xc=np.maximum(e[:,0],5.9+.0*Xs[:ih]); f=np.linspace(0,1,K+1)[1:]
            for k,g in enumerate(f): bow=math.sin(g*math.pi/2)**.8; z0=lipz+src[-1][1]; z1=lipz+(V if U else -np.maximum(V,3.2)); hw[:ih,nd+k]=np.stack([e[:,0]*(1-g)+xc*g,e[:,1]*(1-g),z0+(z1-z0)*bow],-1)
            hw[:ih,1:,2]+=wav[:ih,1:]*.16; X3,Y3=hw[:ih,:,0],hw[:ih,:,1]; W=np.zeros((ih+thr,mh))
            if U:                                                         # ridges, median fold, inner nostrils
                vault=sst(4.2,6.5,np.concatenate([src[:,0],np.full(K,7.)]))[None]; rug=np.sin(X3*2*math.pi/2.5+1.6*np.cos(Y3*.35)); hw[:ih,:,2]+=vault*.30*rug*(1-sst(30,38,X3))*np.clip(Y3/1.5,0,1); hw[:ih,:,2]-=vault*(.75*bell(Y3,0,.7)-.35*bell(Y3,1.5,.6))*sst(6,10,X3)
                cx,cy=(X3-20.5)/5.0,(Y3-3.3-.10*(X3-20))/1.15; ch=np.clip(1.15-np.hypot(cx,cy),0,1)*vault; hw[:ih,:,2]+=2.2*ch; hw[:ih,:,2]-=.55*bell(np.hypot(cx,cy),1.35,.28)*vault; W[:ih]=np.clip(ch*1.7,0,1)
            else:                                                         # mound under the tongue, airway behind it
                hw[:ih,:,2]+=2.4*bell(Y3,0,5.5)*sst(13,24,X3)*sst(5,6.5,np.concatenate([src[:,0],np.full(K,7.)]))[None]
            # throat: the sheet edge runs from the mouth corner inwards
            c0=hw[ih-1].copy(); xt=np.linspace(0,1,thr+1)[1:]
            for k,g in enumerate(xt):
                sc=1-.80*sst(0,1,g)**.9; zc=c0[0,2]*(1-g)+15.5*g; r=c0.copy(); r[:,1]*=sc; r[:,2]=zc+(c0[:,2]-c0[0,2])*(1-.45*g)*np.clip(sc*1.4,0,1); r[:,0]=c0[:,0]+g*24; r[:nd,2]=zc+(r[:nd,2]-zc)*(1-sst(0,.5,g)); fold=.45*np.sin(np.arange(mh)*1.25)*sst(.1,.5,g)*sst(nd,nd+3,np.arange(mh)); r[:,2]+=fold; hw[ih+k]=r
            X3,Y3=hw[...,0],hw[...,1]
            if not U: gl=np.hypot((X3-46.5)/3.0,Y3/2.6); hw[...,2]+=1.7*bell(gl,.75,.5); sl=np.clip(1.1-np.hypot((X3-46.5)/2.1,Y3/.75),0,1); hw[...,2]-=2.2*sl; W=np.maximum(W,np.clip(sl*2,0,1))
            inw=np.concatenate([src[:,0],np.full(K,7.)])[None]; gumc,lipc,pal=C_(.60,.235,.205),C_(.56,.27,.21),C_(.64,.27,.235); flo=C_(.55,.19,.17); base=pal if U else flo
            a=sst(.5,1.6,inw)[...,None]; b=sst(4,6.2,inw)[...,None]; col=lipc*(1-a)+gumc*a; col=col*(1-b)+base*b; col=np.repeat(col,ih+thr,0); col*=(1+.10*wav)[...,None]; ed=np.exp(-((inw-2.1)/.35)**2)[...,None]; col=col*(1-.40*ed)
            if U: col[:ih]*=(1+.09*vault*rug)[...,None]
            deep=sst(35,54,X3)[...,None]; col=col*(1-deep)+C_(.030,.007,.006)*deep; col=col*(1-.90*W[...,None])+C_(.03,.006,.006)*.9*W[...,None]
            bb=np.where(X3<CORNER,s.bx(X3),1.); cl=np.exp(-(inw/6.)**2); g_=np.concatenate([np.zeros(ih),xt])[:,None]; near=.5*bb*np.maximum(cl,g_); jw=near if U else 1-near
            full=np.concatenate([hw,hw[:,::-1][:,1:]*[1,-1,1]],1); cf=np.concatenate([col,col[:,::-1][:,1:]],1); jf=np.concatenate([jw,jw[:,::-1][:,1:]],1); n=2*mh-1; g0=s.add(full,cf,jf); s.grid(g0,ih+thr,n,2,flip=not U); s.gum[U]=dict(crest=hw[:ih,8].copy(),pool=hw[:ih,4:7].copy(),T=Tl,jw=jw[:ih,8].copy(),hw=hw[:ih].copy())
    def teeth(s):
        """blunt pegs, broad and round at the back"""
        for U in(1,0):
            c=s.gum[U]['crest']; keep=c[:,1]>.02; L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(c,axis=0),axis=1))]); a=.55 if U else 1.3; g=np.random.default_rng(80+U)
            while a<L[-1]-3.2:
                i=[float(np.interp(a,L,c[:,k])) for k in range(3)]; t=a/L[-1]; r=.44+.46*sst(.25,.95,t); hh=.68+.10*bell(t,.45,.35); j=float(np.interp(a,L,s.gum[U]['jw']))
                for sd in(1,-1):
                    r_=r*g.uniform(.92,1.06); h_=hh*g.uniform(.80,1.14); lean=g.uniform(-.10,.10); pr=np.array([(1.30,-1.1),(1.26,-.2),(1.12,.30),(.92,.62),(.66,.84),(.34,.97),(.02,1.02)]); ph=2*math.pi*np.arange(10)/10; sgn=-1 if U else 1
                    x=i[0]+pr[:,:1]*r_*np.cos(ph)+lean*pr[:,1:]*h_; y=(i[1]+pr[:,:1]*r_*.92*np.sin(ph))*sd-sd*.10*pr[:,1:]*h_; z=i[2]+sgn*(pr[:,1:]*h_)+0*x; col=C_(.44,.355,.235)*(1-.5*np.clip(.35-pr[:,1:,None],0,.6)); g0=s.add(np.stack([x,y,z],-1),np.broadcast_to(col,(7,10,3)).reshape(-1,3),j); s.grid(g0,7,10,4,True,flip=(sgn>0)^(True))
                a+=r*2+.26+g.uniform(-.08,.18)
    def saliva(s):
        """a wet bead in the fold behind the lower lip, a little pool beside the tongue, and strands made in pose()"""
        g=np.random.default_rng(90)
        for U in(1,0):
            p=s.gum[U]['pool']; hw=s.gum[U]['hw']; n=len(p); sel=np.arange(0,n,2); f=np.clip(.55+.9*pnoise(n,4,16,2,91+U,2)[:,1],0,1)[sel]*sst(0,6,np.arange(len(sel)))*(1-sst(len(sel)-14,len(sel)-2,np.arange(len(sel)))); a,b,m=hw[sel,3],hw[sel,7],hw[sel,5]; v=np.linspace(0,1,7)[None,:,None]; top=a[:,None]*(1-v)+b[:,None]*v; q=1-(2*v-1)**2; depth=(a+b)/2-m; pts=top-depth[:,None]*(1-.85*f[:,None,None])*q*1.0+np.array([0,0,(-.10 if U else .10)])*f[:,None,None]*q
            jw=np.repeat(np.interp(np.arange(n)[sel],np.arange(n),s.gum[U]['jw']),7)
            for sd in(1,-1): g0=s.add(pts*[1,sd,1],jw=jw); s.grid(g0,len(sel),7,5,flip=(sd<0)^(U==1))
        hw=s.gum[0]['hw']; i=[int(np.argmin(np.abs(hw[:,14,0]-x))) for x in np.linspace(9,33,40)]; a,b=hw[i,11],hw[i,17]; v=np.linspace(0,1,9)[None,:,None]; f=(np.sin(np.linspace(0,math.pi,40))**.5)[:,None,None]; base=hw[i][:,11:18]; bz=np.stack([np.interp(np.linspace(0,6,9),range(7),r) for r in base[...,2]]); by=np.stack([np.interp(np.linspace(0,6,9),range(7),r) for r in base[...,1]]); bxx=np.stack([np.interp(np.linspace(0,6,9),range(7),r) for r in base[...,0]]); lev=bz.min(1)[:,None]+1.7*f[:,:,0]
        for sd in(1,-1): g0=s.add(np.stack([bxx,by*sd,np.maximum(bz+.03,lev)-.06*(bz>lev)],-1),jw=1.); s.grid(g0,40,9,5,flip=sd<0)
        # small drops on gums and palate
        for U in(1,0):
            hw=s.gum[U]['hw']
            for k in range(60):
                i=int(g.integers(25,len(hw)-30)); c=hw[i,int(g.integers(6,18))]; r=g.uniform(.13,.34); sd=g.choice((-1,1)); th,ph=np.meshgrid(np.linspace(0,math.pi,7),2*math.pi*np.arange(10)/10,indexing='ij'); g0=s.add(np.stack([c[0]+r*1.5*np.sin(th)*np.cos(ph),(c[1]+r*np.sin(th)*np.sin(ph))*sd,c[2]+r*.55*np.cos(th)],-1),jw=0. if U else 1.); s.grid(g0,7,10,5,True)
        s.strands=[]; a,b=s.gum[1],s.gum[0]
        for k,(x,sd,kind,brk) in enumerate(((13,1,'gum',.30),(24,-1,'gum',.36),(30,1,'gum',.50),(33.5,-1,'gum',.62),(18,1,'tongue',.27),(27,-1,'tongue',.44),(35,1,'gum',.70))):
            i=int(np.argmin(np.abs(a['hw'][:,7,0]-x))); j=int(np.argmin(np.abs(b['hw'][:,7,0]-x-.6))); A=a['hw'][i,8 if kind=='gum' else 17]*[1,sd,1]; B=b['hw'][j,8]*[1,sd,1]; ns,nc=19,8; g0=s.add(np.tile(A,(ns*nc,1)),jw=0.); s.grid(g0,ns,nc,5,True); s.strands.append((g0,ns,nc,A,B,kind,brk,g.uniform(.20,.31),g.uniform(.3,.7)))
    # ------------------------------------------------------------ materials
    def eyemat(s):
        """iris drawn from the ball angle kept in mcol.r"""
        m=pbsdf('eye',(.2,.05,.01),.22,Coat_Weight=1,Coat_Roughness=.012,Coat_IOR=1.38); nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='mcol'; sp=nt.nodes.new('ShaderNodeSeparateColor'); L(a.outputs['Color'],sp.inputs[0]); r=nt.nodes.new('ShaderNodeValToRGB'); cr=r.color_ramp; pts=[(0,(.002,.002,.002)),(.225,(.002,.002,.002)),(.250,(.20,.045,.010)),(.40,(.38,.066,.010)),(.58,(.27,.038,.007)),(.66,(.05,.012,.005)),(.72,(.012,.006,.004))]
        while len(cr.elements)<len(pts): cr.elements.new(.5)
        for e,(p,c) in zip(cr.elements,pts): e.position=p; e.color=(*c,1)
        w=nt.nodes.new('ShaderNodeCombineXYZ'); mu=nt.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=6.2832; L(sp.outputs[1],mu.inputs[0])
        for i,o in enumerate(('COSINE','SINE')): q=nt.nodes.new('ShaderNodeMath'); q.operation=o; L(mu.outputs[0],q.inputs[0]); L(q.outputs[0],w.inputs[i])
        L(sp.outputs[0],w.inputs[2]); n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=7; n.inputs['Detail'].default_value=5; L(w.outputs[0],n.inputs['Vector']); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.45; mr.inputs['To Max'].default_value=1.45; L(n.outputs[0],mr.inputs[0]); L(sp.outputs[0],r.inputs[0]); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; L(r.outputs[0],mx.inputs[0]); L(mr.outputs[0],mx.inputs['Scale']); L(mx.outputs[0],b.inputs['Base Color']); return m
    def lidmat(s):
        m=pbsdf('lid',(.20,.070,.026),.45,Subsurface_Weight=.0,Subsurface_Scale=.001,Coat_Weight=.15); nt=m.node_tree; v=restnoise(nt,1150,0,'ShaderNodeTexVoronoi'); b=bump(nt,v.outputs['Distance'],-.00030,1.); nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal']); return m
    def wetmats(s):
        """mouth lining, tongue, tooth, saliva"""
        out=[]
        for name,sss,scale,cell,cd in(('mouth lining',.55,.0026,900,.00006),('tongue',.38,.0020,2300,.00010),('tooth',.30,.0012,500,.00001)):
            m=pbsdf(name,(.6,.2,.2),.30,Specular_IOR_Level=.65,Subsurface_Weight=sss,Subsurface_Scale=scale,Coat_Weight=1.,Coat_Roughness=.07,Coat_IOR=1.5); nt=m.node_tree; b=nt.nodes['Principled BSDF']; L=nt.links.new; b.inputs['Subsurface Radius'].default_value=(1,.34,.24) if name!='tongue' else (.6,.45,.8); a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='mcol'
            n=restnoise(nt,420,5); mx=nt.nodes.new('ShaderNodeVectorMath'); mx.operation='SCALE'; mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; mr.inputs['To Min'].default_value=.80; mr.inputs['To Max'].default_value=1.16; L(n.outputs[0],mr.inputs[0]); L(a.outputs['Color'],mx.inputs[0]); L(mr.outputs[0],mx.inputs['Scale']); L(mx.outputs[0],b.inputs['Base Color'])
            v=restnoise(nt,cell,2,'ShaderNodeTexVoronoi'); b1=bump(nt,v.outputs['Distance'],-cd,.9); b2=bump(nt,restnoise(nt,650,3).outputs[0],.00022,.6,b1); L(b2.outputs[0],b.inputs['Normal']); w=bump(nt,restnoise(nt,520,2).outputs[0],.00030,.6); wv=bump(nt,v.outputs['Distance'],-cd*.35,.8,w); L(wv.outputs[0],b.inputs['Coat Normal'])          # the film smooths the tissue below
            cr=nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value=.35; cr.inputs['From Max'].default_value=.65; cr.inputs['To Min'].default_value=.03; cr.inputs['To Max'].default_value=.17; L(restnoise(nt,260,3).outputs[0],cr.inputs[0]); L(cr.outputs[0],b.inputs['Coat Roughness']); out.append(m)
        m=pbsdf('saliva',(1,.985,.96),.03,Transmission_Weight=1,IOR=1.34); nt=m.node_tree; b=bump(nt,restnoise(nt,700,2).outputs[0],.00012,.5); nt.links.new(b.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])                    # light must pass: glass casts no caustics here
        lp=nt.nodes.new('ShaderNodeLightPath'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); o=nt.nodes['Material Output']; nt.links.new(lp.outputs['Is Shadow Ray'],mx.inputs[0]); nt.links.new(nt.nodes['Principled BSDF'].outputs[0],mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); out.append(m); return out
    # ------------------------------------------------------------ limbs are swept every frame: (shoulder, forward, outward, foot, planted 0-1, side, hind)
    def limbs(s,LS,first=False):
        out=[]; n=[0]
        if first: s.caps=[]; s.capm=[]
        def sweep(P,Rw,Rh,mi,seg,sub,u0=0.,u1=1.):
            P=np.array([tuple(p) for p in P]); m=len(P)-1; f=np.minimum(np.arange(m*sub+1)/sub,m-1e-6); a=f.astype(int); u=(f-a)[:,None]; g=[P[np.clip(a+k,0,m)] for k in(-1,0,1,2)]
            c=.5*((2*g[1])+(g[2]-g[0])*u+(2*g[0]-5*g[1]+4*g[2]-g[3])*u*u+(3*g[1]-g[0]-3*g[2]+g[3])*u**3); d=.5*((g[2]-g[0])+2*(2*g[0]-5*g[1]+4*g[2]-g[3])*u+3*(3*g[1]-g[0]-3*g[2]+g[3])*u*u); d/=np.linalg.norm(d,axis=1,keepdims=True)+1e-9
            sv=np.stack([-d[:,1],d[:,0],0*d[:,0]],1); l=np.linalg.norm(sv,axis=1,keepdims=True); sv=np.where(l>.05,sv/np.maximum(l,1e-9),[1,0,0]); up=np.cross(d,sv); us=(u*u*(3-2*u)); Rw_,Rh_=np.array(Rw,float),np.array(Rh,float); rw=Rw_[a][:,None]*(1-us)+Rw_[a+1][:,None]*us; rh=Rh_[a][:,None]*(1-us)+Rh_[a+1][:,None]*us
            ph=np.arange(seg)*2*math.pi/seg; V=c[:,None]+np.cos(ph)[None,:,None]*(rw*sv)[:,None]+np.sin(ph)[None,:,None]*(rh*up)[:,None]; g0=s.L0+n[0]; n[0]+=V.shape[0]*seg; out.append(V.reshape(-1,3))
            if first:
                r=len(V); i,j=np.meshgrid(np.arange(r-1),np.arange(seg),indexing='ij'); U=lambda i:u0+(u1-u0)*i/(r-1); s.grid(g0,r,seg,mi,True,uv=np.stack([np.stack([U(i),j/seg],-1),np.stack([U(i+1),j/seg],-1),np.stack([U(i+1),(j+1)/seg],-1),np.stack([U(i),(j+1)/seg],-1)],-2)); s.caps+=[[g0+(r-1)*seg+j for j in range(seg)],[g0+j for j in range(seg)][::-1]]; s.capm+=[mi,mi]
        Z=Vector((0,0,1))
        for sh,fw,ou,ft,pl,sd,hind in LS:
            dr=1-pl; wr=ft+Z*(7.2+6*dr)-fw*(6.5 if not hind else 5.5)-ou*1.5; v=wr-sh; L1,L2=(20,18) if not hind else (22,20); D=min(v.length,L1+L2-1); a=(L1*L1-L2*L2+D*D)/(2*D); h=math.sqrt(max(4,L1*L1-a*a)); vd=v.normalized(); pole=(ou*.70+Z*.30+fw*(-1.0 if not hind else .85)); pole=(pole-vd*pole.dot(vd)).normalized(); el=sh+vd*a*max(1,v.length/(L1+L2-1))+pole*min(h,14)
            if s.gnd: el.z=min(max(el.z,s.gnd(el.x,el.y)+7.5),el.z+6,sh.z+3); wr.z=max(wr.z,s.gnd(wr.x,wr.y)+4.5)
            mid=sh.lerp(el,.5)+pole*1.5; pal=ft+Z*3.6-fw*.5; o_=.5*hind
            sweep([sh-ou*15-Z*3,mid,el,el.lerp(wr,.5),wr,pal,pal+fw*4.2-Z*.5],[10.8,10.4,9.0,7.0,5.3,7.0,6.0],[9.0,9.8,8.8,6.6,4.7,3.4,2.6],9,24,6,.02+o_,.46+o_)
            for k,(a_,l_) in enumerate(((-.98,6.0),(-.48,8.0),(0,9.0 if not hind else 10.5),(.45,8.4 if not hind else 11.5),(.98,6.2))):
                b_=.22 if not hind else .42; u=fw*math.cos(a_+b_)+ou*math.sin(a_+b_); b=pal+u*3.9-Z*.9; lz=lambda q,z:b+u*q+Z*z
                sweep([lz(-2.5,.4),lz(l_*.30,.75),lz(l_*.68,.15-1.5*dr),lz(l_*.92,-.65-3*dr),lz(l_*1.04,-.95-3.6*dr)],[2.2,2.15,1.95,1.65,.8],[2.0,1.95,1.75,1.45,.7],10,14,4,.02,.98)
                sweep([lz(l_*.90,-.25-3*dr),lz(l_+1.0,-.35-4*dr),lz(l_+2.3,-1.0-4.7*dr),lz(l_+3.2,-2.1-5.4*dr)],[.85,.80,.50,.07],[.95,.90,.55,.07],7,10,3)
        return np.concatenate(out)
    # ------------------------------------------------------------ one frame
    def pose(s,line,d,ground,feet,walk=0,und=0.,yaw=0,pitch=0,roll=0,neck=0,jaw=0,tongue=0,tcurl=0,blink=0,breath=0,lift=11,sway=(0,0),fold=0):
        """line(s)->(xy, unit tangent) along the walked path; d = nose distance; ground(x,y) = height; line z via ground smoothing in line.z(s)"""
        Q=s.B.copy(); X=s.B[:,0]; Q[s.anch]=(4.1,0,7.7); Q[s.anch+1]=(33.5,0,15.9)
        g=sst(80,125,X)*(1-sst(215,260,X)); Q[:,1]*=1+.035*breath*g; Q[:,2]*=np.where(X>70,1+.022*breath*g,1)
        gul=.9*breath*bell(X,40,14)*s.jwv; Q[:,2]-=np.where(Q[:,2]<6,gul,0)*(X<70)
        zl=HEAD(np.array([HINGE]))[0][6]; pv=np.array([HINGE,0,zl])
        def turn(p,a,sgn):                                                 # sgn -1 opens downwards, +1 lifts the snout
            dx,dz=p[...,0]-pv[0],p[...,2]-pv[2]; c,si=np.cos(a),np.sin(a)*sgn; return np.stack([pv[0]+dx*c+dz*si,p[...,1],pv[2]+dz*c-dx*si],-1)
        UPK=.28
        if jaw: i=s.ji; q=Q[i]; q=turn(q,s.wd[i]*jaw,-1); Q[i]=turn(q,s.wu[i]*jaw*UPK,1)
        for g0,pts,c,ax,up,fw,R_ in s.lids:                                # lower lid swings up over the eye
            top=-1.02+1.80*blink; e=np.maximum(pts[:,0]+top,-1.9)-.05*(pts[:,1]/1.45)**2; az=pts[:,1]; r=R_+.10*(pts[:,0]>-.12); Q[g0:g0+len(pts)]=c+((np.cos(e)*np.cos(az))[:,None]*ax+np.sin(e)[:,None]*up+(np.cos(e)*np.sin(az))[:,None]*fw)*np.reshape(r,(-1,1))
        # tongue: thick root on the floor, flat and broad towards the tip
        nt,mt=s.nTv; t=np.linspace(0,1,nt)[:,None]; y=np.linspace(-1,1,mt)[None]; e=max(0.,tongue); e1=min(1,e*3); base=37.; Lt=base-9+34*e; xx=base-t*Lt; wd=(5.0+3.4*sst(0,.35,t)-.7*sst(.35,.62,t)+1.0*e1*sst(.60,.85,t))*np.sqrt(np.clip(1-(np.clip((t-.80)/.20,0,1))**2.3,.004,1)); xx=xx+1.0*np.exp(-(y/.15)**2)*sst(.86,1,t)
        hz=HEAD(np.maximum(xx[:,mt//2],6))[:,6][:,None]; out=np.clip(-xx,0,None); a=jaw*np.where(xx<HINGE,1,0)*(1-.30*sst(12,-22,xx)); mid=-2.1+(.9*(1-e1)+4.0*e1)*sst(.18,.52,t)-1.0*(1-e1)*sst(.7,1,t); th=(3.3-1.15*sst(.25,.75,t)-.65*e1*sst(.25,.6,t))*np.sqrt(np.clip(1-(np.clip((t-.86)/.14,0,1))**2.2,.02,1)); pr=np.sqrt(np.clip(1-np.abs(y)**2.2,0,1)); lap=(1-fold)*1.0*np.abs(y)**2*sst(.45,.9,t)
        zc=hz+mid+lap-(.050+.105*tcurl)*out**1.5; groove=.55*np.exp(-(y/.10)**2)*sst(.12,.4,t)*(1-.5*sst(.9,1,t)); rip=.05*np.sin(xx*3.3+2*np.cos(y*3))*sst(.05,.3,t)*(1-sst(.8,1,t)); k0=s.tg
        for l,sg_ in((0,1),(1,-1)):
            z=zc+sg_*th*pr+(rip-groove if l==0 else 0)+.0*y; p=np.stack([np.broadcast_to(xx,(nt,mt)),y*wd,z],-1); Q[k0+l*nt*mt:k0+(l+1)*nt*mt]=turn(p,np.broadcast_to(a,(nt,mt)),-1).reshape(-1,3)
        # saliva strands: stretch, thin out, snap
        for g0,ns,nc,A,B,kind,brk,r0,sag in s.strands:
            a_=turn(A,jaw*UPK,1);
            if kind=='tongue': j=int(np.argmin(np.abs(xx[:,mt//2]-A[0]))); b_=Q[k0+j*mt+int(mt*(.5+.22*np.sign(A[1])))]
            else: b_=turn(B,jaw,-1)
            u=np.linspace(0,1,ns)[:,None]; L=np.linalg.norm(a_-b_); br=float(sst(brk*.93,brk*1.05,jaw)); rad=r0*min(1.,(2.2/max(L,2.2))**.75)*(.42+.9*np.abs(2*u-1)**3+.35*np.exp(-((u-sag)/.07)**2)); c=a_*(1-u)+b_*u; c[:,2]-=(np.sin(math.pi*u)*.10*L*sag)[:,0]
            if br>0:                                                      # broken: a hanging thread above, a bead below
                hang=.22+.20*sag; cu=a_+(b_-a_)*0+np.array([0,0,-1.])*L*hang*u; bead=.8*np.exp(-((u-.93)/.09)**2); rr=r0*(.30+.5*(1-u)**3+bead)*np.sqrt(np.clip((1.0-u)/.05,0,1)); up_=u<.88; c=c*(1-br)+cu*br; rad=rad*(1-br)+rr*br
            rad=rad*float(sst(.02,.07,jaw)); ph=2*math.pi*np.arange(nc)/nc; Q[g0:g0+ns*nc]=(c[:,None]+rad[:,:,None]*np.stack([np.cos(ph),np.sin(ph),0*ph],-1)[None]).reshape(-1,3)
        # head turns about the neck
        i=s.hi; w=s.wh; pn=np.array([80.,0,15.]); q=Q[i]-pn; a=-pitch*w; c,si=np.cos(a),np.sin(a); x1=q[:,0]*c-q[:,2]*si; z1=q[:,0]*si+q[:,2]*c; r=roll*w; c,si=np.cos(r),np.sin(r); y1=q[:,1]*c-z1*si; z1=q[:,1]*si+z1*c; a=yaw*w; c,si=np.cos(a),np.sin(a); Q[i]=np.stack([x1*c-y1*si,x1*si+y1*c,z1+(neck+12*min(max(jaw,0),.42))*w],-1)+pn
        S=d-Q[:,0]; xy,tn=line(S); nl=np.stack([-tn[:,1],tn[:,0]],-1); ph=lambda x:und*(np.sin(sway[0]-x*2*math.pi/300))*sst(35,150,x)*(1+.9*sst(260,440,x)); W=np.empty_like(Q); W[:,:2]=xy+nl*(Q[:,1]+ph(Q[:,0]))[:,None]
        lf=lift*(1-sst(30,115,Q[:,0]))+walk*7*sst(40,90,Q[:,0])*(1-sst(255,330,Q[:,0])); lz=line.z(S); W[:,2]=lz+Q[:,2]+lf; tail=Q[:,0]>300; W[tail,2]=np.maximum(W[tail,2],lz[tail]+.4)
        LS=[]; s.gnd=ground
        for (bx,sd,hind),(fxy,plz,pl,hdg) in zip(((92,1,0),(92,-1,0),(252,1,1),(252,-1,1)),feet):
            sp=np.array([d-bx]); c,t_=line(sp); c=c[0]; t_=t_[0]; nn=np.array([-t_[1],t_[0]]); hw=PROF(np.array([float(bx)]))[0]; o=c+nn*(sd*(hw[0]-9)+float(ph(np.array([bx]))[0])); sh=Vector((o[0],o[1],float(line.z(sp)[0])+hw[3]-3+walk*7+lift*float(1-sst(30,115,bx)))); LS.append((sh,Vector((hdg[0],hdg[1],0)),Vector((-hdg[1]*sd,hdg[0]*sd,0)),Vector((fxy[0],fxy[1],plz)),pl,sd,hind))
        allv=np.concatenate([W,s.limbs(LS)])/1000; s.ob.data.vertices.foreach_set('co',allv.astype(F4).ravel()); s.ob.data.update(); s.head=W; return W
class Path:
    """smooth walked line with body height; pts from tail to goal"""
    def __init__(s,pts,ground,start):
        p=np.array(pts,float); o=[]; n=len(p)
        for i in range(n-1):
            a,b,c,e=(p[max(0,min(n-1,i+k))] for k in(-1,0,1,2)); u=np.linspace(0,1,60,endpoint=False)[:,None]; o.append(.5*((2*b)+(c-a)*u+(2*a-5*b+4*c-e)*u*u+(3*b-a-3*c+e)*u**3))
        o=np.concatenate(o+[p[-1:]]); L=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(o,axis=0),axis=1))]); s.S=np.arange(-20,L[-1]+80,2.); s.len=L[-1]
        s.xy=np.stack([np.interp(s.S,L,o[:,k]) for k in(0,1)],-1); e=s.S>L[-1]; tl=(o[-1]-o[-4])/np.linalg.norm(o[-1]-o[-4]); s.xy[e]=o[-1]+tl*(s.S[e]-L[-1])[:,None]
        k=np.exp(-.5*(np.arange(-15,16)/7)**2); k/=k.sum(); s.xy=np.stack([np.convolve(np.pad(s.xy[:,i],15,'reflect',reflect_type='odd'),k,'valid') for i in(0,1)],-1); t=np.gradient(s.xy,axis=0); s.t=t/np.linalg.norm(t,axis=1,keepdims=True)
        nn=np.stack([-s.t[:,1],s.t[:,0]],-1); z=np.max([[ground(*q) for q in s.xy+nn*o_] for o_ in(-14,0,14)],0); w=12; z=np.array([z[max(0,i-w):i+w+1].max() for i in range(len(z))]); k=np.exp(-.5*(np.arange(-30,31)/13)**2); k/=k.sum(); s.zz=np.convolve(np.pad(z,30,'edge'),k,'valid')
        s.start=float(L[np.argmin(np.linalg.norm(o-np.array(start),axis=1))])
    def __call__(s,q): q=np.asarray(q,float); return np.stack([np.interp(q,s.S,s.xy[:,k]) for k in(0,1)],-1),np.stack([np.interp(q,s.S,s.t[:,k]) for k in(0,1)],-1)
    def z(s,q): return np.interp(q,s.S,s.zz)
STR,DUTY=92.,.66
FOOTTRY=[(e,f) for f in(0,-8,8,-15,15) for e in(0,-4,4,-8,9,14,20)]
def feet_at(line,d,ground,moving=1.):
    """planted footsteps as a function of distance walked, diagonal walk"""
    out=[]
    for (bx,sd,hind),ph in zip(((92,1,0),(92,-1,0),(252,1,1),(252,-1,1)),(.0,.5,.55,.05)):
        lat=(PROF(np.array([float(bx)]))[0][0]+(9.5 if not hind else 10))*sd; fwd=9 if not hind else 5
        def plant(k):
            dm=(k-ph+DUTY/2)*STR; at=np.array([dm-bx+fwd]); xy,t=line(at); xy,t=xy[0],t[0]; n=np.array([-t[1],t[0]]); z0=float(line.z(at)[0]); best=None
            for e,f_ in FOOTTRY:                                          # near a ledge: stand on it, or reach clear of it, never through it
                q=xy+n*(lat+e*sd)+t*f_; z=ground(*q); rim=max(ground(*(q+n*sd*u+t*v)) for u,v in((5,0),(-6,0),(-13,0),(0,8),(0,-7))); c=abs(e)*.5+abs(f_)*.35+1.6*max(0,rim-z-3)+.55*max(0,z0-z-10)
                if best is None or c<best[0]-1e-6: best=(c,q)
                if c<1: break
            return best[1],t
        u=d/STR+ph; k=math.floor(u); f=u-k; p0,t0=plant(k)
        if f<DUTY: out.append((p0,ground(*p0),1.,t0))
        else: q=(f-DUTY)/(1-DUTY); e=q*q*(3-2*q); p1,t1=plant(k+1); p=p0+(p1-p0)*e; l=math.sin(math.pi*q)*moving; t=t0+(t1-t0)*e; out.append((p,ground(*p0)*(1-e)+ground(*p1)*e+15*l,1-.9*l,t/np.linalg.norm(t)))
    return out
