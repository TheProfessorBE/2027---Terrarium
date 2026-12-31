# Blue-tongue skink, exec'd inside build.py. Built straight along -x (nose at 0), then bent. Shape keys: breath, turn, tongue.
import numpy as np
def curve(tab):
    X=[r[0] for r in tab]; Y=np.array([r[1:] for r in tab],float); D_=np.diff(Y,axis=0)/np.diff(X)[:,None]; S_=np.zeros_like(Y)
    for i in range(1,len(X)-1): S_[i]=np.where(D_[i-1]*D_[i]>0,2*D_[i-1]*D_[i]/np.where(D_[i-1]+D_[i]==0,1,D_[i-1]+D_[i]),0)
    S_[0]=D_[0]; S_[-1]=D_[-1]
    def f(t):
        i=max(0,min(len(X)-2,int(np.searchsorted(X,t))-1)); h=X[i+1]-X[i]; u=(t-X[i])/h
        return (2*u**3-3*u*u+1)*Y[i]+(u**3-2*u*u+u)*h*S_[i]+(-2*u**3+3*u*u)*Y[i+1]+(u**3-u*u)*h*S_[i+1]
    return f
#      t   half-width up down centre
PROF=curve([(0,1,1,1,11),(.004,6.5,4.5,3.6,11),(.012,10.5,7.4,5.2,11.2),(.028,14.2,10.6,6.8,11.6),(.055,18.6,14,8.4,12.2),(.085,23.6,15.6,9.8,12.6),(.110,26.4,16,10.6,12.8),(.135,25.2,15.6,11,13),(.170,21.8,15.6,12,13.6),(.22,27.5,18.5,14.5,15.2),(.32,36,22.5,17.5,17.8),(.45,38.5,23.5,18,18.3),(.55,35,21.5,17,17.3),(.61,27.5,18.5,15.5,15.7),(.67,21,16,14,14.2),(.76,17,13,11.8,12),(.86,11.8,9,8.6,8.8),(.94,6.8,5.4,5.2,5.4),(.985,3,2.5,2.4,2.7),(1,.5,.5,.5,1.4)])
MOUTH=-.20    # angle of the lip line
def sm(a_,b_,x_): q=max(0,min(1,(x_-a_)/(b_-a_))); return q*q*(3-2*q)
def lattice(TW,TH,nu,nv):
    """overlapping scales: returns column, row, height 0-1 and edge darkness"""
    U,V=np.meshgrid((np.arange(TW)+.5)/TW*nu,(np.arange(TH)+.5)/TH*nv); ci=np.full(U.shape,-1); cj=np.zeros(U.shape,int); hh=np.zeros(U.shape); ed=np.zeros(U.shape)
    for k in(-2,-1,0,1):          # scales nearer the head lie on top
        i=np.floor(U)+k; off=.5*(i%2); j=np.floor(V-off); dv=V-off-j-.5; du=U-i; tip=2.02-3.4*np.abs(dv)**2.3
        hit=(ci<0)&(du<tip)&(i>=0); e=np.minimum(tip-du,(.5-np.abs(dv))*2.6)
        ci=np.where(hit,i,ci).astype(int); cj=np.where(hit,j%nv,cj).astype(int); hh=np.where(hit,np.clip(du/2,0,1)*.55+.45*np.clip(e/.35,0,1),hh); ed=np.where(hit,np.clip(1-e/.17,0,1),ed)
    return np.maximum(ci,0),cj,hh,ed
def image(name,arr,data=False):
    h,w=arr.shape[:2]; im=bpy.data.images.new(name,w,h,float_buffer=True,is_data=True); px=np.ones((h,w,4),np.float32); px[...,:3]=arr if arr.ndim==3 else arr[...,None]; im.pixels.foreach_set(px.ravel()); im.pack() if False else None; im.update(); return im
def scalemat(name,colour,height,dist,rough=.36):
    m=mat(name,(1,1,1),rough,**{'Specular_IOR_Level':.45,'Coat_Weight':.12,'Coat_Roughness':.25}); nt=m.node_tree; b=nt.nodes['Principled BSDF']; uv=nt.nodes.new('ShaderNodeUVMap')
    a_,c_=nt.nodes.new('ShaderNodeTexImage'),nt.nodes.new('ShaderNodeTexImage'); a_.image=image(name+' col',colour); c_.image=image(name+' h',height)
    for q in(a_,c_): nt.links.new(uv.outputs[0],q.inputs[0]); q.interpolation='Cubic'
    bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.75; bu.inputs['Distance'].default_value=dist
    nt.links.new(a_.outputs[0],b.inputs['Base Color']); nt.links.new(c_.outputs[0],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal']); return m
TAN,ORG,DRK,CRM,HED=[np.array(c) for c in((.33,.205,.110),(.40,.185,.062),(.040,.022,.014),(.50,.385,.25),(.225,.145,.082))]
def bodymat(ln):
    TW,TH,nu,nv=4096,2048,118,36; ci,cj,hh,ed=lattice(TW,TH,nu,nv); cols=np.zeros((nu+4,nv,3)); rnd=random.Random(5)
    for i in range(nu+4):
        for j in range(nv):
            t=(i+.9)/nu; an=2*math.pi*(j+.5+.5*(i%2))/nv; up=math.sin(an); nz=noise.noise(Vector((t*16,math.cos(an)*1.3,up*1.3))); n2=noise.noise(Vector((t*50,math.cos(an)*3+9,up*3)))
            c=TAN+(ORG-TAN)*sm(.62,.12,up)
            c=c+(CRM-c)*(1-sm(-.62,-.22,up))
            ph=((t-.185)/.0585+noise.noise(Vector((t*7,1,2)))*.7+nz*.50+.14*math.cos(an*2)); d=abs((ph%1)-.5)*2          # 1 at band centre
            wide=.55+.30*noise.noise(Vector((round(ph)*3.7,5,1)))+.22*n2-.20*(1-sm(-.35,.45,up)); b=sm(1-wide-.10,1-wide+.12,d+n2*.30)*sm(.165,.20,t)*sm(-.62,-.15,up)
            c=c+(DRK-c)*b*.95; c=c*(1+rnd.uniform(-.17,.17)); cols[i,j]=c+(HED-c)*(1-sm(.13,.19,t))*sm(-.5,-.1,up)*(1-b)
    col=cols[np.minimum(ci,nu+3),cj]
    # head shields: mirrored cells on the crown and cheeks, a row of lip scales each side of the mouth
    w=int(TW*.15); X,V=np.meshgrid((np.arange(w)+.5)/TW*ln,(np.arange(TH)+.5)/TH*2*math.pi); an=(V+math.pi/2)%(2*math.pi)-math.pi/2; side=np.where(an>math.pi/2,math.pi-an,an)   # -pi/2 belly .. pi/2 crown
    r_=np.interp(X,[0,5,12,24,37,48,60],[4,8,12,16,19,21,20]); Y=(math.pi/2-side)*r_
    sd=[(1,0),(7,0),(6,6),(12,4.2),(13,10),(19,0),(26,0),(20,8.5),(25.5,9.5),(31,8.8),(35,3.6),(41,0),(42,8.6),(37,12.5),(50,4.5),(51,13),(45,17),(37,18),(30,17.5),(22,16),(16,15),(52,20),(44,23),(37,24)]
    seeds=[(x,y) for x,y in sd]; lip=(math.pi/2-MOUTH)
    for k in range(10): x=3+k*5.6; rr=np.interp(x,[0,5,12,24,37,48,60],[4,8,12,16,19,21,20]); seeds+=[(x,lip*rr-3),(x+2,lip*rr+3)]
    for k in range(12):
        for q in(9,15,21): seeds.append((3+k*5+(q%2)*2.5,lip*np.interp(3+k*5,[0,5,12,24,37,48,60],[4,8,12,16,19,21,20])+q))
    f1=np.full(X.shape,1e9); f2=f1.copy(); idn=np.zeros(X.shape,int)
    for k,(x,y) in enumerate(seeds):
        d=np.hypot((X-x)*.92,Y-y); d_=np.hypot((X-x)*.92,Y+y); d=np.minimum(d,d_); n_=d<f1; f2=np.where(n_,f1,np.minimum(f2,d)); idn=np.where(n_,k,idn); f1=np.where(n_,d,f1)
    gap=f2-f1; tone=np.array([rnd.uniform(.88,1.12) for _ in seeds])[idn]; bel=np.clip((MOUTH-.05-side)/.12,0,1)[...,None]
    hc=(HED*(1-bel)+CRM*bel)*tone[...,None]; hh_=.62+.38*np.clip(gap/.8,0,1); he=.42*np.clip(1-gap/.42,0,1)
    mix=np.clip((X-(50+3*np.sin(V*9)))/3,0,1)
    col[:,:w]=hc*(1-mix[...,None])+col[:,:w]*mix[...,None]; hh[:,:w]=hh_*(1-mix)+hh[:,:w]*mix; ed[:,:w]=he*(1-mix)+ed[:,:w]*mix
    # dusky stripe behind the eye, lip line, ear
    st=np.exp(-((side-.24-.004*(X-26))/.10)**2)*np.clip((X-22)/8,0,1)*np.clip((70-X)/20,0,1)*.42; col[:,:w]*=1-st[...,None]
    ml=np.exp(-((side-MOUTH-.010*np.sin(X*.16))/.022)**2)*np.clip((50-X)/4,0,1); col[:,:w]*=1-.88*ml[...,None]; hh[:,:w]*=1-.9*ml
    er=np.clip(1.6-np.hypot((X-58)/3.0,(side-.02)*r_/4.4)*1.6,0,1); col[:,:w]=col[:,:w]*(1-er[...,None])+np.array([.012,.006,.004])*er[...,None]
    col*=(1-.48*ed)[...,None]; return scalemat('skink',np.clip(col,0,1),hh,.0011)
def legmat():
    TW,TH,nu,nv=1024,512,24,14; ci,cj,hh,ed=lattice(TW,TH,nu,nv); q=random.Random(3); c=np.zeros((nu+4,nv,3))
    for i in range(nu+4):
        for j in range(nv): f=sm(-.10,.30,noise.noise(Vector((i*.42,j*.55,3)))); c[i,j]=(DRK*1.5+(TAN*.95-DRK*1.5)*f)*q.uniform(.85,1.15)
    return scalemat('skink leg',c[np.minimum(ci,nu+3),cj]*(1-.45*ed)[...,None],hh,.0007,.45)
def skink(x,y,z,yaw,ln=440,**_):
    V_=[];F_=[]                      # vertices as (straight xyz, tag); faces as (indices, uvs, material)
    def body(t,an,br=0):
        w,ht,hb,c=PROF(t); ca,sa=math.cos(an),math.sin(an); X=t*ln; side=math.asin(max(-1,min(1,sa))); hd=1-sm(.12,.19,t)
        ex=.86-.10*hd; yy=w*math.copysign(abs(ca)**ex,ca); zz=(ht if sa>0 else hb)*math.copysign(abs(sa)**(1-.06*hd),sa)
        k=1
        k-=.050*math.exp(-((side-MOUTH)/.045)**2)*sm(0,3,X)*(1-sm(44,50,X))                  # lip groove
        k+=.075*math.exp(-((X-27)/7)**2-((side-.80)/.24)**2)                                 # brow ridge
        k-=.085*math.exp(-((X-26)/4.6)**2-((side-.40)/.20)**2)                               # eye socket
        k-=.050*math.exp(-((X-14)/6)**2-((side-.45)/.25)**2)                                 # snout hollow
        k+=.045*math.exp(-((X-45)/9)**2-((side+.05)/.38)**2)                                 # jaw muscle
        k-=.12*math.exp(-((X-58)/2.4)**2-((side-.02)/.17)**2)                                # ear
        k+=.055*math.exp(-((t-.205)/.022)**2-((side+.1)/.5)**2)+.05*math.exp(-((t-.575)/.022)**2-((side+.1)/.5)**2)   # shoulders, hips
        yy*=k; zz*=k; zz=zz+c
        if t>.17: zz=max(.5,zz)
        if br: g=sm(.18,.28,t)*(1-sm(.5,.6,t)); yy*=1+.032*g; zz*=1+.022*g
        return (-X,yy,zz)
    def cen(s):            # bend: straight distance from nose -> centre line and its heading
        t=s/ln; return Vector((-s,34*math.sin((t-.12)*5.4)*sm(0,1,(t-.10)*3.2),0))
    def warp(p,turn=0):
        s=max(-60,-p[0]); c0=cen(max(0,s)); d=cen(max(0,s)+1)-cen(max(0,s)-1 if s>1 else 0); d.normalize(); sd_=Vector((d.y,-d.x,0))*-1; sd_=Vector((-d.y,d.x,0))*-1 if False else Vector((-d.y,d.x,0))
        if sd_.y<0: sd_=-sd_
        q=c0+sd_*p[1]+Vector((max(0,-s),0,0)); q.z=p[2]+13*(1-sm(.03,.25,s/ln))+(-.10*(s-30) if False else 0)
        if turn:
            pv=cen(.165*ln); g=1-sm(.095,.20,s/ln); q2=q-pv; a_=turn*g; q=pv+Vector((q2.x*math.cos(a_)-q2.y*math.sin(a_),q2.x*math.sin(a_)+q2.y*math.cos(a_),q2.z+4*g))
        return q
    pts=[]           # (basis, breath, turn, tongue)
    def add(p,b_=None,tg_=None): pts.append((warp(p),warp(b_ or p),warp(p,-.50),warp(tg_ or p))); return len(pts)-1
    faces=[]; n1,n2=440,160; R=[]
    ts=[]; 
    for i in range(n1+1): u=i/n1; ts.append(.16*(u/.34)**1.25 if u<.34 else .16+.84*(u-.34)/.66)
    for t in ts: R.append([add(body(t,2*math.pi*j/n2),body(t,2*math.pi*j/n2,1)) for j in range(n2)])
    for i in range(n1):
        for j in range(n2):
            k=(j+1)%n2; faces.append(((R[i][j],R[i+1][j],R[i+1][k],R[i][k]),((ts[i],j/n2),(ts[i+1],j/n2),(ts[i+1],(j+1)/n2),(ts[i],(j+1)/n2)),0))
    faces.append((tuple(R[0]),((0,.25),)*n2,0)); faces.append((tuple(R[-1][::-1]),((1,.25),)*n2,0))
    def ball(c,r,ax,mats,nu=28,nv=20,sq=(1,1,1)):      # sphere whose pole looks along ax; mats(polar angle)->material
        ax=Vector(ax).normalized(); e1=ax.orthogonal().normalized(); e2=ax.cross(e1); g=[]
        for a_ in range(nv+1):
            th=math.pi*a_/nv; g.append([add(tuple(Vector(c)+(ax*math.cos(th)*sq[0]+(e1*math.cos(2*math.pi*b_/nu)+e2*math.sin(2*math.pi*b_/nu))*math.sin(th))*r)) for b_ in range(nu)])
        for a_ in range(nv):
            for b_ in range(nu): d=(b_+1)%nu; faces.append(((g[a_][b_],g[a_+1][b_],g[a_+1][d],g[a_][d]),((.07,.25),)*4,mats(math.pi*(a_+.5)/nv)))
    for sd in(-1,1):
        p=Vector(body(26/ln,.40 if sd>0 else math.pi-.40)); ax=Vector((.22,sd*1,.30)).normalized(); c=p-ax*1.5
        ball(c,3.9,ax,lambda th:3 if th<.50 else (2 if th<1.02 else 4))
        e1=Vector((1,0,0))-ax*ax.x; e1.normalize(); e2=ax.cross(e1); g=[]                      # eyelid rim
        for a_ in range(36):
            q=2*math.pi*a_/36; m=c+ax*2.05+(e1*math.cos(q)*3.75+e2*math.sin(q)*3.05); o_=(e1*math.cos(q)+e2*math.sin(q)); g.append([add(tuple(m+(o_*math.cos(w_)+ax*math.sin(w_))*1.0)) for w_ in [2*math.pi*k/10 for k in range(10)]])
        for a_ in range(36):
            for k in range(10): b_=(a_+1)%36; d=(k+1)%10; faces.append(((g[a_][k],g[b_][k],g[b_][d],g[a_][d]),((.06,.25),)*4,1))
        nq=.62 if sd>0 else math.pi-.62; ball(Vector(body(4.6/ln,nq))-Vector((0,sd*.35,0)),.95,(.3,sd,.3),lambda th:4,12,8)
    # tongue: folded inside the head in the basis, out in the key
    zm=PROF(.012)[3]-1.6; pr=None; K=22
    for k in range(K+1):
        t=k/K; ww=6.0*(1-.12*t) if t<.78 else 5.3*math.sqrt(max(0,1-((t-.78)/.22)**2))+.25; row=[]
        for yy,hh_ in((-1,0),(-.55,.75),(0,.35),(.55,.75),(1,0),(.5,-.8),(-.5,-.8)):
            row.append(add((-22+4*t,yy*2.0,zm+hh_*.3),None,(-14+44*t,yy*ww,zm+hh_-15*max(0,t-.28)**1.7)))
        if pr:
            for m_ in range(7): faces.append(((pr[m_],row[m_],row[(m_+1)%7],pr[(m_+1)%7]),((0,0),)*4,5))
        pr=row
    faces.append((tuple(pr),((0,0),)*7,5))
    # limbs
    def limb(P,Rw,Rh,mi,seg=18,sub=9):
        P=[Vector(p) for p in P]; ring=[]; n=len(P)-1
        for i in range(n*sub+1):
            f=min(i/sub,n-1e-6); a_=int(f); u=f-a_; g=[P[max(0,min(n,a_+k))] for k in(-1,0,1,2)]
            c=.5*((2*g[1])+(g[2]-g[0])*u+(2*g[0]-5*g[1]+4*g[2]-g[3])*u*u+(3*g[1]-g[0]-3*g[2]+g[3])*u**3); d=.5*((g[2]-g[0])+2*(2*g[0]-5*g[1]+4*g[2]-g[3])*u+3*(3*g[1]-g[0]-3*g[2]+g[3])*u*u); d.normalize()
            sv=Vector((0,0,1)).cross(d); sv=sv.normalized() if sv.length>.05 else Vector((1,0,0)); up=d.cross(sv); us=u*u*(3-2*u); rw=Rw[a_]*(1-us)+Rw[a_+1]*us; rh=Rh[a_]*(1-us)+Rh[a_+1]*us
            r_=[]
            for j in range(seg): q=2*math.pi*j/seg; v=c+sv*rw*math.cos(q)+up*rh*math.sin(q); v.z=max(.3,v.z); w_=tuple(v); pts.append((v,v,v,v)); r_.append(len(pts)-1)
            ring.append(r_)
        for i in range(len(ring)-1):
            for j in range(seg): k=(j+1)%seg; faces.append(((ring[i][j],ring[i+1][j],ring[i+1][k],ring[i][k]),((i/len(ring),j/seg),((i+1)/len(ring),j/seg),((i+1)/len(ring),(j+1)/seg),(i/len(ring),(j+1)/seg)),mi))
        faces.append((tuple(ring[-1]),((1,0),)*seg,mi))
    for t,hind in((.205,0),(.575,1)):
        o0=cen(t*ln); w=PROF(t)[0]; d=cen(t*ln-1)-cen(t*ln+1); d.normalize(); sdv=Vector((-d.y,d.x,0))
        for sd in(-1,1):
            at=lambda f,s,z_: o0+d*f+sdv*sd*(w+s)+Vector((0,0,z_))
            if hind: J=[at(-2,-14,15),at(9,6,18),at(13,17,15),at(1,25,8),at(4,31,4.2)]; h0=J[-1]; hdg=.62
            else: J=[at(2,-14,16),at(-7,5,17),at(-9,14,14),at(4,22,8),at(12,25,4.2)]; h0=J[-1]; hdg=.28
            limb(J,[10.5,9.6,8.0,5.6,6.4],[10,9,7.6,5,3.6],1)
            for k,(a_,L_) in enumerate(((-.95,9),(-.42,13),(0,15.5 if not hind else 17),(.36,15 if not hind else 19),(.85,11))):
                q=hdg+a_; u=d*math.cos(q)+sdv*sd*math.sin(q); b0=h0-u*1.5
                limb([b0,h0+u*(4+L_*.35)+Vector((0,0,1.2)),h0+u*(4+L_*.72)+Vector((0,0,-.6)),h0+u*(4+L_)+Vector((0,0,-2.0))],[2.7,2.2,1.8,1.35],[2.5,2.1,1.7,1.2],1,10,5)
                limb([h0+u*(3+L_)+Vector((0,0,-1.8)),h0+u*(6+L_)+Vector((0,0,-1.4)),h0+u*(8.6+L_)+Vector((0,0,-3.4))],[1.1,.8,.12],[1.1,.8,.12],6,8,5)
    me=bpy.data.meshes.new('skink'); me.from_pydata([tuple(p[0]/1000) for p in pts],[],[f[0] for f in faces]); o=obj('skink',me,None,True)
    for m in(bodymat(ln),legmat(),mat('iris',(.20,.075,.018),.08,**{'Coat_Weight':1.0,'Coat_Roughness':.02}),mat('pupil',(.002,.002,.002),.03,**{'Coat_Weight':1.0,'Coat_Roughness':.02}),mat('eye dark',(.012,.007,.005),.35),mat('tongue',(.025,.075,.42),.16,**{'Coat_Weight':.6,'Coat_Roughness':.08}),mat('claw',(.10,.065,.04),.35)): me.materials.append(m)
    uvl=me.uv_layers.new(name='UVMap'); me.polygons.foreach_set('material_index',[f[2] for f in faces]); uvl.data.foreach_set('uv',[c for f in faces for u_ in f[1] for c in u_])
    bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    o.shape_key_add(name='Basis')
    for i,n in((1,'breath'),(2,'turn'),(3,'tongue')): kb=o.shape_key_add(name=n); kb.data.foreach_set('co',[c/1000 for p in pts for c in p[i]]); kb.value=0
    o.location=(x/1000,y/1000,z/1000); o.rotation_euler=(0,0,yaw); return o
