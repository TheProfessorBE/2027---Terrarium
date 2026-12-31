"""Animated blue-tongue skink, modelled after the user's reference photo. All lengths in mm.
k=Skink(ln); k.pose(path=..., d=..., ...) rewrites the mesh for the current frame."""
import bpy,math,random,numpy as np
from mathutils import Vector,noise
HX=78.0                                # head texture covers nose .. HX
LIP=-.26                               # angle of the mouth line
HINGE=47.0
def sst(a,b,x): t=np.clip((np.asarray(x,float)-a)/(b-a),0,1); return t*t*(3-2*t)
def pchip(tab):
    X=np.array([r[0] for r in tab],float); Y=np.array([r[1:] for r in tab],float); D=np.diff(Y,axis=0)/np.diff(X)[:,None]; M=np.zeros_like(Y)
    a,b=D[:-1],D[1:]; s=a+b; M[1:-1]=np.where(a*b>0,2*a*b/np.where(s==0,1,s),0); M[0],M[-1]=D[0],D[-1]
    def f(x):
        x=np.clip(np.asarray(x,float),X[0],X[-1]); i=np.clip(np.searchsorted(X,x)-1,0,len(X)-2); h=(X[i+1]-X[i])[...,None]; u=(x[...,None]-X[i][...,None])/h
        return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h*M[i]+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*h*M[i+1]
    return f
#           X     half-width up  down centre
PROF=pchip([(0,1.5,1.2,1.2,11.5),(1.2,6.6,4.2,3.0,11.5),(4.5,11.4,7.6,4.8,11.6),(10,14.6,10.8,6.4,11.9),(18,18.0,14.0,7.8,12.3),(28,22.6,16.8,9.0,12.8),(40,27.6,17.8,10.2,13.3),(50,29.6,17.6,10.9,13.6),(60,28.2,17.2,11.4,13.8),(76,24.2,17.4,12.4,14.2),(97,29,19.5,14.8,15.4),(141,39,23.5,17.6,18),(198,42,24.5,18.2,18.5),(242,37.5,22,17,17.3),(270,28,18.8,15.4,15.6),(295,22,16.5,14.2,14.4),(334,17.6,13.4,12,12.2),(378,12,9.2,8.8,9),(414,7,5.6,5.4,5.6),(433,3.2,2.7,2.6,2.9),(440,.6,.6,.6,1.6)])
def fbm(*p): return noise.fractal(Vector(p),1.0,2.0,4)
def lattice(U,V,nv):
    ci=np.full(U.shape,-1); cj=np.zeros(U.shape,int); hh=np.zeros(U.shape); ed=np.zeros(U.shape)
    for k in(-2,-1,0,1):
        i=np.floor(U)+k; off=.5*(i%2); j=np.floor(V-off); dv=V-off-j-.5; du=U-i; tip=2.05-3.0*np.abs(dv)**2.2
        hit=(ci<0)&(du<tip); e=np.minimum(tip-du,(.5-np.abs(dv))*2.4)
        dome=np.clip(e/.55,0,1); dome=dome*(2-dome); keel=.16*np.exp(-(dv/.10)**2)
        ci=np.where(hit,i,ci).astype(int); cj=np.where(hit,j%nv,cj).astype(int); hh=np.where(hit,.30*np.clip(du/2,0,1)+.58*dome+keel,hh); ed=np.where(hit,np.clip(1-e/.20,0,1),ed)
    return ci,cj,hh,ed
def image(name,arr):
    h,w=arr.shape[:2]; im=bpy.data.images.new(name,w,h,float_buffer=True,is_data=True); px=np.ones((h,w,4),np.float32); px[...,:3]=arr if arr.ndim==3 else arr[...,None]; im.pixels.foreach_set(px.ravel()); im.update(); im.pack(); return im
def pbsdf(name,col,rough,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for i,v in k.items(): b.inputs[i.replace('_',' ')].default_value=v
    return m
def skinmat(name,col,h,rgh,dist,sss=.10):
    m=pbsdf(name,(1,1,1),.4,Specular_IOR_Level=.5,Coat_Weight=.22,Coat_Roughness=.22,Subsurface_Weight=sss,Subsurface_Scale=.0016); nt=m.node_tree; b=nt.nodes['Principled BSDF']; b.inputs['Subsurface Radius'].default_value=(1,.45,.22); L=nt.links.new; uv=nt.nodes.new('ShaderNodeUVMap'); T=[]
    for n,a in(('col',col),('h',h),('r',rgh)): t=nt.nodes.new('ShaderNodeTexImage'); t.image=image(name+' '+n,a); t.interpolation='Cubic'; L(uv.outputs[0],t.inputs[0]); T.append(t)
    fine=nt.nodes.new('ShaderNodeTexNoise'); fine.inputs['Scale'].default_value=1900; fine.inputs['Detail'].default_value=3; at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='rest'; L(at.outputs['Vector'],fine.inputs['Vector'])
    b0=nt.nodes.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.22; b0.inputs['Distance'].default_value=.0002; L(fine.outputs[0],b0.inputs['Height'])
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.85; bu.inputs['Distance'].default_value=dist; L(T[1].outputs[0],bu.inputs['Height']); L(b0.outputs[0],bu.inputs['Normal'])
    L(T[0].outputs[0],b.inputs['Base Color']); L(T[2].outputs[0],b.inputs['Roughness']); L(bu.outputs[0],b.inputs['Normal']); L(bu.outputs[0],b.inputs['Coat Normal']); return m
C_=lambda *c:np.array(c)
CREAM,DARK,FLANK,BELLY=C_(.56,.46,.36),C_(.050,.022,.015),C_(.47,.20,.085),C_(.60,.49,.37)
RED,RED2=C_(.375,.070,.018),C_(.46,.125,.034)
CROWN,CHEEK,JAW,SNOUT=C_(.40,.150,.060),C_(.50,.27,.145),C_(.60,.50,.41),C_(.43,.175,.085)
def scalecol(X,an,rnd):       # brick orange, crossed by fine bars of cream flecks between dark scales
    up=math.sin(an); ca=math.cos(an); q=X/40; top=float(sst(-.50,.25,up)); tl=float(sst(255,300,X))
    c=RED+(RED2-RED)*float(np.clip(.5+fbm(q*2,ca*2,up*2),0,1)); c=c+(FLANK-c)*float(1-sst(-.1,.55,up))*.75; c=c+(DARK*2.2-c)*tl*.62
    per=23.5 if X<262 else 17.5; ph=(X-88)/per+.55*fbm(q*1.1,ca*.9,4)+.16*abs(ca); d=abs((ph%1)-.5)*2; wide=.40+.18*fbm(q*3,ca*2,8)+.22*tl
    if X>84 and d>1-wide:
        core=d>1-wide*.62; k=rnd.random(); c=(CREAM if (core and k<.60+.10*tl) else DARK) if up>-.45 else c
        if up<.25 and rnd.random()<.35: c=c*.5+FLANK*.5
    c=c+(BELLY-c)*float(1-sst(-.80,-.35,up)); nk=float(1-sst(80,112,X)); c=c+((CROWN*1.05 if up>.2 else CHEEK)-c)*nk*.85
    return c*rnd.uniform(.84,1.15)
NU,NV=124,38; UL=440/NU
class Skink:
    def __init__(s,ln=440,coll=None):
        s.rnd=random.Random(5); s.coll=coll or bpy.context.scene.collection; s.textures(); s.build()
    def textures(s):
        R=s.rnd; cols=np.zeros((NU+6,NV,3))
        for i in range(NU+6):
            for j in range(NV): cols[i,j]=scalecol((i+1)*UL,2*math.pi*(j+.5+.5*(i%2))/NV,R)
        def body(X,V): ci,cj,hh,ed=lattice(X/UL,V/(2*math.pi)*NV,NV); return cols[np.clip(ci,0,NU+5),cj]*(1-.62*ed)[...,None],hh,ed
        TW,TH=4096,2048; X,V=np.meshgrid((np.arange(TW)+.5)/TW*440,(np.arange(TH)+.5)/TH*2*math.pi); bc,bh,be=body(X,V); s.mbody=skinmat('skink body',np.clip(bc,0,1),bh,.40+.22*be,.0013)
        N=2048; X,V=np.meshgrid((np.arange(N)+.5)/N*HX,(np.arange(N)+.5)/N*2*math.pi); an=(V+math.pi/2)%(2*math.pi)-math.pi/2; side=np.where(an>math.pi/2,math.pi-an,an); r=np.interp(X,[0,4.5,10,18,28,40,50,78],[5,9.5,12.6,16,19.5,22.5,23.5,21]); Y=(math.pi/2-side)*r
        rr=lambda x:float(np.interp(x,[0,4.5,10,18,28,40,50,78],[5,9.5,12.6,16,19.5,22.5,23.5,21])); at=lambda x,a:(x,(math.pi/2-a)*rr(x))
        lip,eye=LIP,(25,.50); S=[]       # (x, y, class)  0 crown 1 cheek 2 upper lip 3 lower lip 4 chin 5 eye ring
        for x,y in((1.5,0),(10.5,0),(19.5,4.6),(29,0),(27,9.2),(34,8.8),(39.5,3.6),(47.5,0),(46.5,8.6),(54.5,5.2),(54.5,13.5),(41,14.2),(62,0),(62.5,9),(63,17),(70,4.5),(71,13)): S.append((x,y,0))
        S+= [(*at(x,a),1) for x,a in((5.2,.42),(11.5,.52),(12.5,.14),(18,.62),(18.6,.20),(17.5,.40),(33.5,.62),(35.5,.26),(41.5,.42),(43,.08),(49,.52),(50.5,.18),(57,.34),(57.5,-.08),(64,.42),(65,.05),(71,.3),(72,-.1),(51,-.2))]
        for n_,r_,o_ in((17,7.3,0),(20,9.9,.5)):
            for k in range(n_): q=2*math.pi*(k+o_)/n_; S.append((eye[0]+r_*math.cos(q),at(*eye)[1]+r_*.92*math.sin(q),5))
        S=[z for z in S if z[2]==5 or math.hypot(z[0]-eye[0],z[1]-at(*eye)[1])>12.3]
        for k in range(8): S.append((*at(3.2+k*6.3,lip+.21),2)); S.append((*at(2+k*6.3,lip-.20),3))
        for k in range(9):
            for a in(-.72,-1.0,-1.32): S.append((*at(3+k*7.2+(3.4 if a==-1.0 else 0),a),4))
        wx=X+.22*np.sin(Y*.55+X*.2); wy=Y+.22*np.sin(X*.5+1); f1=np.full(X.shape,1e9); f2=f1.copy(); idn=np.zeros(X.shape,int)
        for k,(x,y,_) in enumerate(S):
            d=np.minimum(np.hypot(wx-x,wy-y),np.hypot(wx-x,wy+y)); n=d<f1; f2=np.where(n,f1,np.minimum(f2,d)); idn=np.where(n,k,idn); f1=np.where(n,d,f1)
        gap=f2-f1; kl=np.array([q[2] for q in S])[idn]; pill=1-np.exp(-gap/1.5); groove=np.exp(-(gap/.62)**2); er=np.hypot(X-eye[0],(Y-at(*eye)[1])*1.08); soft=np.clip((er-6.0)/.8,0,1); pill=pill*soft+.55*(1-soft); groove=groove*soft
        lowf=np.array([[fbm(i/26*7,j/26*9,1) for i in range(26)] for j in range(26)]); from_=lambda sc:lowf[(np.arange(N)*26//N)][:, (np.arange(N)*26//N)]
        gi=(np.arange(N)/N*25); i0=gi.astype(int); fr=gi-i0; A=lowf[:,i0]*(1-fr)+lowf[:,i0+1]*fr; mot=A[i0]*(1-fr)[:,None]+A[i0+1]*fr[:,None]
        g=np.random.default_rng(2); sp=g.random((512,512)); sp=np.kron(sp,np.ones((4,4)))
        base=np.array([CROWN,CHEEK,CHEEK*.35+JAW*.68,JAW,BELLY*1.02,CROWN*.92])[kl]; hi=np.clip((side-.30)/.45,0,1)[...,None]*np.isin(kl,(1,))[...,None]; base=base*(1-hi)+(CROWN*1.35)*hi
        sn=np.clip(1-X/17,0,1)[...,None]*(kl==0)[...,None]; base=base*(1-sn)+SNOUT*sn
        ton=np.array([R.uniform(.88,1.13) for _ in S])[idn]; ton2=np.array([R.uniform(-.05,.07) for _ in S])[idn]; c=base*(ton*(1+.45*mot)*(.86+.28*sp))[...,None]; c[...,0]*=1+ton2; c=c*(1-groove*np.where(np.isin(kl,(2,3,4)),.45,.74))[...,None]
        hc,hh,he=body(X,V); mix=sst(60,71,X+3*np.sin(V*11)); c=c*(1-mix[...,None])+hc*mix[...,None]; h=pill*(1-mix)+hh*.62*mix
        nd=np.hypot(X-5.4,(Y-at(5.4,.40)[1])*1.25); nd=np.minimum(nd,9); pit=np.clip(1.5-nd/1.25,0,1); c=c*(1-pit[...,None])+C_(.012,.006,.005)*pit[...,None]; h=h*(1-pit)
        ed=np.hypot(X-58,(Y-at(58,.02)[1])*.75); pe=np.clip(1.6-ed/2.4,0,1); c=c*(1-pe[...,None])+C_(.010,.006,.005)*pe[...,None]; h=h*(1-pe)
        lp=np.exp(-((side-lip)/.028)**2)*np.clip((HINGE+4-X)/5,0,1); c=c*(1-.55*lp[...,None]); s.hmap=h; s.pit=pit; s.earp=pe
        s.mhead=skinmat('skink head',np.clip(c,0,1),h,np.clip(.30+.30*groove+.10*sp-.04*pill,.2,.9),.00055,.14)
        W=1024; U,V=np.meshgrid((np.arange(W)+.5)/W*32,(np.arange(512)+.5)/512*20); ci,cj,hh,ed=lattice(U,V,20); lc=np.zeros((40,20,3))
        for i in range(40):
            for j in range(20): q=float(sst(-.05,.22,fbm(i*.24,j*.33,7))); lc[i,j]=(C_(.33,.115,.055)*(1-q)+C_(.085,.040,.028)*q+(C_(.30,.26,.21) if R.random()<.10 else 0))*R.uniform(.82,1.15)
        s.mleg=skinmat('skink leg',np.clip(lc[np.clip(ci,0,39),cj]*(1-.55*ed)[...,None],0,1),hh,.42+.2*ed,.0009)
    def add(s,P): i=s.n; s.V.append(np.asarray(P,float)); s.n+=len(P); return i
    def build(s):
        s.V=[]; s.n=0; F=[]; n2=240; s.n2=n2
        Xs=np.concatenate([HX*(np.arange(170)/170)**1.18,np.linspace(HX,440,300)]); Xs[0]=0; nr=len(Xs); an=LIP+2*math.pi*np.arange(n2)/n2          # column 0 = left lip, column jr = right lip
        jr=int(round((math.pi-2*LIP)/(2*math.pi)*n2)); an=np.concatenate([LIP+(math.pi-2*LIP)*np.arange(jr)/jr, math.pi-LIP+(math.pi+2*LIP)*np.arange(n2-jr)/(n2-jr)])
        X,A=np.meshgrid(Xs,an,indexing='ij'); w,ht,hb,cz=np.moveaxis(PROF(X),-1,0); ca,sa=np.cos(A),np.sin(A); hd=1-sst(56,84,X); side=np.arcsin(np.clip(sa,-1,1))
        yy=w*np.sign(ca)*np.abs(ca)**(.88-.20*hd); zz=np.where(sa>0,ht,hb)*np.sign(sa)*np.abs(sa)**(1-.10*hd); G=lambda x0,sx,a0,s_:np.exp(-((X-x0)/sx)**2-((side-a0)/s_)**2)
        k=1+.085*G(24,8,.86,.20)-.085*G(25,5.4,.48,.22)-.045*G(14,6,.45,.24)+.05*G(46,10,.0,.42)-.03*G(33,6,.15,.3)+.05*G(90,10,-.1,.5)+.05*G(253,10,-.1,.5)
        yy*=k; zz=zz*k+cz
        u=np.clip(X/HX*2048-.5,0,2047).astype(int); v=np.clip((A%(2*math.pi))/(2*math.pi)*2048-.5,0,2047).astype(int); inh=X<HX; disp=np.where(inh,(s.hmap[v,u]-.7)*.62*sst(0,6,X)*(1-sst(66,HX,X)),0)-np.where(inh,s.pit[v,u]*1.5+s.earp[v,u]*3.2,0)
        nx=np.stack([np.zeros_like(X),ca/np.maximum(w,3),sa/np.maximum(ht,3)],-1); nx/=np.linalg.norm(nx,axis=-1,keepdims=True); yy+=nx[...,1]*disp; zz+=nx[...,2]*disp
        P=np.stack([X,yy,np.where(X>70,np.maximum(.4,zz),zz)],-1); i0=s.add(P.reshape(-1,3)); idx=lambda i,j:i0+i*n2+j%n2
        ih=int(np.searchsorted(Xs,HINGE)); s.lower=np.zeros(0)                       # split the lips in front of the hinge
        dupL=s.add(P[:ih,0]); dupR=s.add(P[:ih,jr]); uvs=[]; mats=[]; fa=F.append
        def q(ids,uv,m): F.append(ids); uvs.append(uv); mats.append(m)
        vv=(an%(2*math.pi))/(2*math.pi); 
        for i in range(nr-1):
            m=0 if Xs[i+1]<=HX+1e-6 else 1; sc=HX if m==0 else 440
            for j in range(n2):
                a_,b_,c_,d_=idx(i,j),idx(i+1,j),idx(i+1,j+1),idx(i,j+1)
                if j>=jr:                               # lower jaw uses its own lip vertices
                    if j==jr: a_=dupR+i if i<ih else a_; b_=dupR+i+1 if i+1<ih else b_
                    if j==n2-1: d_=dupL+i if i<ih else d_; c_=dupL+i+1 if i+1<ih else c_
                v0=vv[j]; v1=vv[(j+1)%n2]; v1=v1+1 if v1<v0-.5 else v1
                q((a_,b_,c_,d_),((Xs[i]/sc,v0),(Xs[i+1]/sc,v0),(Xs[i+1]/sc,v1),(Xs[i]/sc,v1)),m)
        q(tuple(idx(0,j) for j in range(0,jr+1)),((0,.25),)*(jr+1),0); q(tuple([dupR]+[idx(0,j) for j in range(jr+1,n2)]+[dupL]),((0,.75),)*(n2-jr+1),0); q(tuple(idx(nr-1,j) for j in range(n2))[::-1],((1,.25),)*n2,1)
        jw=np.zeros(nr*n2); jw.reshape(nr,n2)[:,jr+1:]=1; s.jw=[jw,np.ones(ih),np.ones(ih)]                      # 1 = belongs to the lower jaw side
        m_=17                                            # mouth lining: palate and floor, each lip to lip
        for up in(1,0):
            L=P[:ih,0]; Rr=P[:ih,jr]; f=np.linspace(0,1,m_)[None,:,None]; M=L[:,None]*(1-f)+Rr[:,None]*f; bow=np.sin(math.pi*f[...,0])**.6; dep=(np.minimum(PROF(Xs[:ih])[:,1],14)*.40)[:,None] if up else (PROF(Xs[:ih])[:,2]*.55)[:,None]
            M[...,2]+=bow*dep*(1 if up else -1); M[...,1]*=.95; g0=s.add(M.reshape(-1,3)); s.jw.append(np.full(ih*m_,0. if up else 1.))
            for i in range(ih-1):
                for j in range(m_-1): e=(g0+i*m_+j,g0+i*m_+j+1,g0+(i+1)*m_+j+1,g0+(i+1)*m_+j); q(e if up else e[::-1],((0,0),)*4,2)
        s.headparts=[]
        def ball(c,r,ax,mf,nu=36,nv=26):
            ax=Vector(ax).normalized(); e1=ax.orthogonal().normalized(); e2=ax.cross(e1); pts=[]
            for a_ in range(nv+1):
                th=math.pi*a_/nv
                for b_ in range(nu): ph=2*math.pi*b_/nu; pts.append(tuple(Vector(c)+(ax*math.cos(th)+(e1*math.cos(ph)+e2*math.sin(ph))*math.sin(th))*r))
            g=s.add(pts); s.jw.append(np.zeros(len(pts)))
            for a_ in range(nv):
                for b_ in range(nu): d=(b_+1)%nu; q((g+a_*nu+b_,g+(a_+1)*nu+b_,g+(a_+1)*nu+d,g+a_*nu+d),((.5,.5),)*4,mf(math.pi*(a_+.5)/nv))
            return g,len(pts)
        iE=int(np.searchsorted(Xs,25)); s.lids=[]
        for sd,aa in((1,.47),(-1,math.pi-.47)):
            jE=int(np.argmin(np.abs(an-aa))); p=Vector(P[iE,jE]); ax=Vector((-.30,sd*1.0,.34)).normalized(); c=p-ax*2.35; R_=5.2; ball(c,R_,ax,lambda th:4 if th<.33 else(3 if th<.86 else 5))
            g=[];e1=Vector((1,0,0))-ax*ax.x; e1.normalize(); e2=ax.cross(e1)
            for k_,(rr_,hh_,rad) in enumerate(((4.45,2.75,.8),(5.7,1.7,.75))):       # two rings of small lid scales
                pts=[]
                for a_ in range(66):
                    t=2*math.pi*a_/66; o=e1*math.cos(t)*1.10+e2*math.sin(t)*.88; m=c+ax*hh_+o*rr_; bead=rad*(.78+.30*abs(math.sin(t*(7+3*k_))))
                    for w_ in range(10): z=2*math.pi*w_/10; pts.append(tuple(m+(o*math.cos(z)+ax*math.sin(z))*bead))
                g=s.add(pts); s.jw.append(np.zeros(len(pts)))
                for a_ in range(66):
                    for w_ in range(10): b_=(a_+1)%66; d=(w_+1)%10; q((g+a_*10+w_,g+b_*10+w_,g+b_*10+d,g+a_*10+d),((.5,.5),)*4,8)
            # lower lid: quarter shell that swings over the eye when it blinks
            pts=[]; up=Vector((0,0,1))-ax*ax.z; up.normalize(); fw=ax.cross(up)
            for a_ in range(13):
                for b_ in range(19): el=-math.pi/2*(a_/12)*1.05; az=math.pi*(b_/18)-math.pi/2; pts.append((el,az))
            g=s.add(np.zeros((len(pts),3))); s.jw.append(np.zeros(len(pts))); s.lids.append((g,pts,c,ax,up,fw,R_+.22))
            for a_ in range(12):
                for b_ in range(18): q((g+a_*19+b_,g+a_*19+b_+1,g+(a_+1)*19+b_+1,g+(a_+1)*19+b_),((.5,.5),)*4,8)
        s.nTv=(27,13); s.tg=s.add(np.zeros((27*13*2,3))); s.jw.append(np.zeros(27*13*2))
        for l in(0,1):
            for i in range(26):
                for j in range(12): b=s.tg+l*27*13; e=(b+i*13+j,b+(i+1)*13+j,b+(i+1)*13+j+1,b+i*13+j+1); q(e if l==0 else e[::-1],((i/26,j/12),)*4,6)
        s.nbody=s.n; s.jwv=np.concatenate(s.jw); s.B=np.concatenate(s.V).copy(); s.limbF=[]; s.L0=s.n
        W=s.limbs([(Vector((-90-q_*160,sd*45,0)),Vector((1,0,0)),Vector((0,sd,0)),Vector((-90-q_*160+15,sd*62,0)),1.,sd,q_) for q_ in(0,1) for sd in(1,-1)],q); s.n+=len(W)
        me=bpy.data.meshes.new('skink'); allv=np.concatenate([s.B,W]); me.from_pydata((allv/1000).tolist(),[],F); s.ob=bpy.data.objects.new('skink',me); s.coll.objects.link(s.ob)
        for m in(s.mhead,s.mbody,pbsdf('mouth lining',(.52,.20,.17),.22,Subsurface_Weight=.35,Subsurface_Scale=.003,Coat_Weight=.5),pbsdf('iris',(.21,.062,.018),.10,Coat_Weight=1,Coat_Roughness=.01,Subsurface_Weight=.15,Subsurface_Scale=.001),pbsdf('pupil',(.002,.002,.002),.03,Coat_Weight=1,Coat_Roughness=.01),pbsdf('eye rim',(.012,.008,.006),.25),pbsdf('tongue',(.022,.042,.135),.30,Subsurface_Weight=.30,Subsurface_Scale=.003,Coat_Weight=.7,Coat_Roughness=.12),pbsdf('claw',(.13,.085,.06),.28,Coat_Weight=.4),pbsdf('lid',(.27,.105,.048),.42,Subsurface_Weight=.1,Subsurface_Scale=.001),s.mleg): me.materials.append(m)
        uvl=me.uv_layers.new(name='UVMap'); me.polygons.foreach_set('material_index',mats); uvl.data.foreach_set('uv',np.array([c for f in uvs for u_ in f for c in u_],np.float32)); me.polygons.foreach_set('use_smooth',[True]*len(F))
        at=me.attributes.new('rest','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',(allv/1000).astype(np.float32).ravel()); me.update()
    # limbs are swept every frame: (shoulder, forward, outward, foot, planted 0-1, side, hind)
    def limbs(s,LS,q=None):
        out=[]; n=[0]
        def sweep(P,Rw,Rh,mi,seg,sub):
            P=[Vector(p) for p in P]; m=len(P)-1; g0=s.L0+n[0]; rows=0; ph=np.arange(seg)*2*math.pi/seg; cs,sn=np.cos(ph)[:,None],np.sin(ph)[:,None]
            for i in range(m*sub+1):
                f=min(i/sub,m-1e-6); a=int(f); u=f-a; g=[P[max(0,min(m,a+k))] for k in(-1,0,1,2)]
                c=.5*((2*g[1])+(g[2]-g[0])*u+(2*g[0]-5*g[1]+4*g[2]-g[3])*u*u+(3*g[1]-g[0]-3*g[2]+g[3])*u**3); d=.5*((g[2]-g[0])+2*(2*g[0]-5*g[1]+4*g[2]-g[3])*u+3*(3*g[1]-g[0]-3*g[2]+g[3])*u*u); d.normalize()
                sv=Vector((0,0,1)).cross(d); sv=sv.normalized() if sv.length>.05 else Vector((1,0,0)); up=d.cross(sv); us=u*u*(3-2*u); rw=Rw[a]*(1-us)+Rw[a+1]*us; rh=Rh[a]*(1-us)+Rh[a+1]*us
                out.append(np.array(c)+cs*rw*np.array(sv)+sn*rh*np.array(up)); rows+=1
            n[0]+=rows*seg
            if q:
                for i in range(rows-1):
                    for j in range(seg): k=(j+1)%seg; q((g0+i*seg+j,g0+(i+1)*seg+j,g0+(i+1)*seg+k,g0+i*seg+k),((i/rows,j/seg),((i+1)/rows,j/seg),((i+1)/rows,(j+1)/seg),(i/rows,(j+1)/seg)),mi)
                q(tuple(g0+(rows-1)*seg+j for j in range(seg)),((1,0),)*seg,mi)
        for sh,fw,ou,ft,pl,sd,hind in LS:
            Z=Vector((0,0,1)); wr=ft+Vector((0,0,8+7*(1-pl)))-fw*(9 if not hind else 7)-ou*2; v=wr-sh; L1,L2=(28,25) if not hind else (30,27); D=min(v.length,L1+L2-1); a=(L1*L1-L2*L2+D*D)/(2*D); h=math.sqrt(max(1,L1*L1-a*a)); vd=v.normalized(); pole=(ou*.75+Z*.65+fw*(-.75 if not hind else .75)); pole=(pole-vd*pole.dot(vd)).normalized(); el=sh+vd*a+pole*min(h,17)
            mid=sh.lerp(el,.5)+pole*2; pal=ft+Vector((0,0,4.6))
            sweep([sh-ou*9,mid,el,el.lerp(wr,.55),wr,pal,pal+fw*5-Z*1],[12.5,11.2,9.2,8.0,6.2,7.6,6.8],[11.5,10.4,8.8,7.4,5.6,4.2,3.3],9,20,6)
            for k,(a_,l_) in enumerate(((-.95,8),(-.45,11.5),(0,13.5 if not hind else 15.5),(.42,12.5 if not hind else 16),(.95,8.5))):
                t=a_*sd+(.30 if not hind else .55)*sd; u=fw*math.cos(a_*1+(.22 if not hind else .45))+ou*math.sin(a_+(.22 if not hind else .45)); b=pal+u*4.5-Z*.6; dr=1-pl
                sweep([b-u*3,b+u*l_*.4+Z*1.1,b+u*l_*.8-Z*(.6+3*dr),b+u*l_-Z*(1.6+5*dr)],[2.9,2.6,2.2,1.6],[2.6,2.4,2.0,1.5],9,12,4)
                sweep([b+u*(l_-1.6)-Z*(1.2+5*dr),b+u*(l_+1.8)-Z*(1.1+6*dr),b+u*(l_+4.6)-Z*(3.2+7*dr)],[1.25,.95,.18],[1.2,.9,.18],7,10,4)
        return np.concatenate(out)
    def pose(s,line,d,ground,feet,walk=0,und=0.,yaw=0,pitch=0,roll=0,neck=0,jaw=0,tongue=0,tcurl=0,blink=0,breath=0,lift=11,sway=(0,0),fold=0):
        """line(s)->(xy, unit tangent) along the walked path; d = nose distance; ground(x,y) = height; line z via ground smoothing in line.z(s)"""
        P=s.B.copy(); X,Y,Z=P[:,0],P[:,1],P[:,2]
        g=sst(80,125,X)*(1-sst(215,260,X)); Y=Y*(1+.035*breath*g); Z=np.where(X>70,Z*(1+.022*breath*g),Z)
        if jaw:                                  # hinge at the back of the mouth
            wj=s.jwv*(1-sst(HINGE-9,HINGE+16,X)); a=wj*jaw; zx=PROF(np.array([HINGE]))[0]; z0=zx[3]+zx[2]*math.sin(LIP); dx,dz=X-HINGE,Z-z0; X=HINGE+dx*np.cos(a)+dz*np.sin(a)*1; Z=z0+dz*np.cos(a)+dx*np.sin(a)
            up=(1-s.jwv)*(1-sst(HINGE-9,HINGE+16,P[:,0]))*jaw*.28; dx,dz=X-HINGE,Z-z0; X=HINGE+dx*np.cos(up)-dz*np.sin(up)*-1*0; Z=z0+dz*np.cos(up)-dx*np.sin(up)
        Q=np.stack([X,Y,Z],-1)
        for g0,pts,c,ax,upv,fwv,R_ in s.lids:       # lids
            sw=-.95+1.75*blink; e=np.array([p[0] for p in pts])+sw; az=np.array([p[1] for p in pts]); A_,U_,W_=map(np.array,(ax,upv,fwv)); dirs=(np.cos(e)*np.cos(az))[:,None]*A_+(np.sin(e))[:,None]*U_+(np.cos(e)*np.sin(az))[:,None]*W_; Q[g0:g0+len(pts)]=np.array(c)+dirs*R_
        nt,mt=s.nTv; t=np.linspace(0,1,nt)[:,None]; y=np.linspace(-1,1,mt)[None,:]; e=max(.0,tongue); base=33.; Lt=24+34*e; xx=base-t*Lt; ww=np.where(t<.70,7.6+.6*t,8.0*np.sqrt(np.clip(1-((t-.70)/.30)**2*.93,0,1)))*(.55+.45*min(1,e*3)); notch=1.1*np.exp(-(y/.20)**2)*sst(.80,1,t); xx=xx+notch
        zx=PROF(np.array([12.]))[0]; zl=zx[3]+zx[2]*math.sin(LIP); jd=-jaw*np.clip(HINGE-xx,0,HINGE)*.55; out=np.clip(-xx,0,None); zc=zl+jd-.055*(1+tcurl)*out**1.55*1.0+1.4*np.abs(y)**2*(1-fold)-(1-min(1,e*4))*1.0
        th=2.1*np.sqrt(np.clip(1-y*y,0,1))*(1-.6*t)+.12
        for l,sg in((0,1),(1,-1)): Q[s.tg+l*nt*mt:s.tg+(l+1)*nt*mt]=np.stack([np.broadcast_to(xx,(nt,mt)),y*ww,zc+sg*th],-1).reshape(-1,3)
        # head turns about the neck
        w=1-sst(50,98,s.B[:,0]); w[s.tg:s.tg+2*nt*mt]=1
        for g0,pts,*_ in s.lids: w[g0:g0+len(pts)]=1
        pv=np.array([80.,0,15.]); q=Q-pv; a=-pitch*w; x1=q[:,0]*np.cos(a)-q[:,2]*np.sin(a)*-1*-1; 
        x1=q[:,0]*np.cos(a)+q[:,2]*np.sin(a); z1=-q[:,0]*np.sin(a)*-1+q[:,2]*np.cos(a); r=roll*w; y1=q[:,1]*np.cos(r)-z1*np.sin(r); z1=q[:,1]*np.sin(r)+z1*np.cos(r); a=yaw*w; x2=x1*np.cos(a)-y1*np.sin(a); y2=x1*np.sin(a)+y1*np.cos(a); Q=np.stack([x2,y2,z1],-1)+pv; Q[:,2]+=neck*w
        S=d-Q[:,0]; xy,tn=line(S); nl=np.stack([-tn[:,1],tn[:,0]],-1); ph=lambda x:und*(np.sin(sway[0]-x*2*math.pi/300))*sst(35,150,x)*(1+.9*sst(260,440,x)); W=np.empty_like(Q); W[:,:2]=xy+nl*(Q[:,1]+ph(Q[:,0]))[:,None]*[1,1]
        lf=lift*(1-sst(30,115,Q[:,0]))+walk*7*sst(40,90,Q[:,0])*(1-sst(255,330,Q[:,0])); W[:,2]=line.z(S)+Q[:,2]+lf
        tail=Q[:,0]>300; W[tail,2]=np.maximum(W[tail,2],line.z(S[tail])+.4)
        LS=[]
        for (bx,sd,hind),(fxy,plz,pl,hdg) in zip(((92,1,0),(92,-1,0),(252,1,1),(252,-1,1)),feet):
            sp=np.array([d-bx]); c,t_=line(sp); c=c[0];t_=t_[0]; nn=np.array([-t_[1],t_[0]]); hw=PROF(np.array([float(bx)]))[0]; o=c+nn*(sd*(hw[0]-10)+float(ph(np.array([bx]))[0])); sh=Vector((o[0],o[1],float(line.z(sp)[0])+hw[3]+1+walk*7)); LS.append((sh,Vector((hdg[0],hdg[1],0)),Vector((-hdg[1]*sd,hdg[0]*sd,0)),Vector((fxy[0],fxy[1],plz)),pl,sd,hind))
        allv=np.concatenate([W,s.limbs(LS)])/1000; s.ob.data.vertices.foreach_set('co',allv.astype(np.float32).ravel()); s.ob.data.update(); s.head=W; return W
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
def feet_at(line,d,ground,moving=1.):
    """planted footsteps as a function of distance walked, diagonal walk"""
    out=[]
    for (bx,sd,hind),ph in zip(((92,1,0),(92,-1,0),(252,1,1),(252,-1,1)),(.0,.5,.55,.05)):
        lat=(PROF(np.array([float(bx)]))[0][0]+(26 if not hind else 25))*sd; fwd=16 if not hind else 6
        def plant(k): dm=(k-ph+DUTY/2)*STR; xy,t=line(np.array([dm-bx+fwd])); xy,t=xy[0],t[0]; p=xy+np.array([-t[1],t[0]])*lat; return p,t
        u=d/STR+ph; k=math.floor(u); f=u-k; p0,t0=plant(k)
        if f<DUTY: out.append((p0,ground(*p0),1.,t0))
        else: q=(f-DUTY)/(1-DUTY); e=q*q*(3-2*q); p1,t1=plant(k+1); p=p0+(p1-p0)*e; l=math.sin(math.pi*q)*moving; t=t0+(t1-t0)*e; out.append((p,ground(*p0)*(1-e)+ground(*p1)*e+15*l,1-.9*l,t/np.linalg.norm(t)))
    return out
