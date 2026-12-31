"""blender -b -P film.py -- SHOT FOLDER samples scale% first last step
Product film shots. Sets are built from build.py; the skink comes from skink_v3.py. Labels for the edit go to FOLDER/SHOT.json"""
import bpy,sys,os,math,json,random,numpy as np
from mathutils import Vector,noise
from mathutils.bvhtree import BVHTree
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
A=sys.argv[sys.argv.index('--')+1:]; SHOT,DIR,SMP,SCL,F0,F1,STEP=A[0],os.path.abspath(A[1]),int(A[2]),int(A[3]),*(int(v) for v in(A[4:7] or(0,0,1))); GPU=int(A[7]) if len(A)>7 else -1
FILM=True; FPS=24
LEN=dict(room=128,glide=96,explode=160,canopy=144,day=224,heat=224,air=128,wake=128,walk1=128,walk2=128,eat=208,drink=112,final=176)
N=LEN[SHOT]; F0=F0 or 1; F1=min(F1 or N,N); SET={'explode':'exploded','canopy':'canopy'}.get(SHOT,'hero')
sys.argv=['x','--',SET,os.path.join(DIR,'x.png'),str(SMP),str(SCL)]
src=open(os.path.join(HERE,'build.py'),encoding='utf8').read(); src=src[:src.index('# ---------- labels for overlays')]
def R_(a,b):
    global src
    assert a in src,a; src=src.replace(a,b)
R_("cyl('socket',x,y,z,Z_CAV,21","cyl('socket',x,y,z,Z_CAV-6,21"); R_("elif not CAN and not EX: skink(","elif False: skink("); R_("+off[2]/1000)\n    if bev","+off[2]/1000); o['off']=off\n    if bev"); R_("o.location=[(p[i]+off[i])/1000 for i in range(3)]; return o","o.location=[(p[i]+off[i])/1000 for i in range(3)]; o['off']=off; return o"); R_("ml.inputs[1].default_value=.22","ml.inputs[1].default_value=.34")
__file__=os.path.join(HERE,'build.py'); exec(compile(src,'build.py','exec'))
import skink_v3 as SR
V3=Vector; ss=lambda a,b,x:float(SR.sst(a,b,x)); lerp=lambda a,b,t:a+(b-a)*t
def mix3(p,q,t): return tuple(lerp(a,b,t) for a,b in zip(p,q))
def keys(K,f):          # smooth keyframes [(frame, value or tuple)]
    if f<=K[0][0]: return K[0][1]
    for (a,p),(b,q) in zip(K[:-1],K[1:]):
        if f<=b: t=ss(a,b,f); return mix3(p,q,t) if isinstance(p,tuple) else lerp(p,q,t)
    return K[-1][1]
for m in bpy.data.materials:        # living leaves pass some light
    if m.name.startswith(('grass','shrub','leaf','dry')) and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes: b=m.node_tree.nodes['Principled BSDF']; b.inputs['Subsurface Weight'].default_value=.22; b.inputs['Subsurface Scale'].default_value=.0012; b.inputs['Subsurface Radius'].default_value=(.8,1,.3); b.inputs['Coat Weight'].default_value=.10
def hide(*pre):
    for o in C.objects:
        if o.name.startswith(pre): o.hide_render=True
LAB=[]                                   # (text key, point in mm)
upd=lambda f:None; THERM=False
# ---------------------------------------------------------------- hero set: dishes, water, skink
if SET=='hero':
    FBX,FBY,FBR=298,-28,43
    LG=[o for o in C.objects if o.type=='LIGHT']; spot=[o for o in LG if o.data.type=='SPOT'][0]; ar=[o for o in LG if o.data.type=='AREA']; uvl,ledl,rooml=ar[:3]; EL={k:bpy.data.materials[k].node_tree.nodes for k in('halogen glow','uvb','led','outside','printer led')}
    BASE=dict(spot=spot.data.energy,uv=uvl.data.energy,led=ledl.data.energy,room=rooml.data.energy,world=bg.inputs[1].default_value)
    def emis(k,v,c=None):
        for n in EL[k]:
            if n.type=='EMISSION': n.inputs[1].default_value=v; c and setattr(n.inputs[0],'default_value',(*c,1))
    def lamps(sp=1,uv=1,led=1,room=1,world=1,ledc=(1,.96,.90),roomc=(1,.95,.88),out=1,outc=(.78,.87,1)):
        spot.data.energy=BASE['spot']*sp; uvl.data.energy=BASE['uv']*uv; ledl.data.energy=BASE['led']*led; ledl.data.color=ledc; rooml.data.energy=BASE['room']*room; rooml.data.color=roomc; bg.inputs[1].default_value=BASE['world']*world
        emis('halogen glow',22*sp); emis('uvb',5*uv); emis('led',5*led,ledc); emis('outside',1.1*out,outc)
    dgr=bpy.context.evaluated_depsgraph_get(); vs=[];fs=[]
    for o in C.objects:
        if o.name.split('.')[0] in('basking slab','lower slab','step','earth','foundation','stair 1','stair 2','cobble','water basin','ledge'):
            if o.name.startswith('ledge'): continue
            e=o.evaluated_get(dgr); me=e.to_mesh(); i=len(vs); vs+=[o.matrix_world@v.co for v in me.vertices]; fs+=[tuple(i+j for j in p.vertices) for p in me.polygons]; e.to_mesh_clear()
    BV=BVHTree.FromPolygons(vs,fs); GX,GY=np.arange(-600,601,5.),np.arange(-300,301,5.); GZ=np.zeros((len(GX),len(GY)))
    for i,x in enumerate(GX):
        for j,y in enumerate(GY): h=BV.ray_cast(V3((x/1000,y/1000,.6)),V3((0,0,-1)))[0]; GZ[i,j]=h.z*1000 if h else 185
    def ground_(x,y): a=min(max((x+600)/5,0),239.99); b=min(max((y+300)/5,0),119.99); i,j=int(a),int(b); u,v=a-i,b-j; return (GZ[i,j]*(1-u)+GZ[i+1,j]*u)*(1-v)+(GZ[i,j+1]*(1-u)+GZ[i+1,j+1]*u)*v
    # shallow stone food dish
    fz=ground_(FBX,FBY)-3; prof=[(0,0),(.82,0),(1.0,7),(1.02,14),(.97,17),(.90,15),(.80,9),(.5,7),(0,6.6)]; bm=bmesh.new(); rg=[]
    for i,(rr,z) in enumerate(prof): rg.append([bm.verts.new((rr*FBR*(1+.07*noise.noise(V3((math.cos(t)*1.4,math.sin(t)*1.4,5)))+.02*noise.noise(V3((math.cos(t)*5,math.sin(t)*5,i))))*math.cos(t)/1000,rr*FBR*(1+.07*noise.noise(V3((math.cos(t)*1.4,math.sin(t)*1.4,5))))*math.sin(t)/1000,z/1000)) for t in [2*math.pi*k/90 for k in range(90)]] if rr else [bm.verts.new((0,0,z/1000))])
    for p,q in zip(rg[:-1],rg[1:]):
        for k in range(90): t=(k+1)%90; bm.faces.new(list(dict.fromkeys([p[k%len(p)],p[t%len(p)],q[t%len(q)],q[k%len(q)]])))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('dish'); bm.to_mesh(me); bm.free(); dish=obj('dish',me,bpy.data.materials['stone'],True); dish.location=(FBX/1000,FBY/1000,fz/1000); dish.modifiers.new('s','SUBSURF').render_levels=2
    # snails
    SHM=SR.pbsdf('shell',(1,1,1),.42,Subsurface_Weight=.2,Subsurface_Scale=.0015,Coat_Weight=.35,Coat_Roughness=.2); nt=SHM.node_tree; uvn=nt.nodes.new('ShaderNodeUVMap'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(uvn.outputs[0],sx.inputs[0]); ns=nt.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=26; mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(9,1,1); nt.links.new(uvn.outputs[0],mp.inputs[0]); nt.links.new(mp.outputs[0],ns.inputs['Vector'])
    ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; nt.links.new(ns.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.22; nt.links.new(sx.outputs[1],ad.inputs[2])
    nt.links.new(ramp(nt,ad.outputs[0],[(.12,(.36,.24,.13)),(.24,(.060,.030,.016)),(.34,(.40,.29,.17)),(.52,(.46,.35,.22)),(.60,(.075,.036,.020)),(.72,(.38,.26,.15)),(1,(.30,.19,.10))]),nt.nodes['Principled BSDF'].inputs['Base Color']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.4; bp.inputs['Distance'].default_value=.0004; nt.links.new(ns.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],nt.nodes['Principled BSDF'].inputs['Normal'])
    SNB=noisy('snail body',[(.3,(.20,.14,.08)),(.7,(.42,.33,.22))],420,rough=.28,bump=.6,dist=.0006); SNB.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.45; SNB.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value=.003; SNB.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.9
    def tubemesh(name,rows,m,uv=True):
        bm=bmesh.new(); L=bm.loops.layers.uv.new('UVMap'); R=[[bm.verts.new(V3(p)/1000) for p in r] for r in rows]; n=len(R[0])
        for i in range(len(R)-1):
            for k in range(n):
                t=(k+1)%n; fc=bm.faces.new((R[i][k],R[i+1][k],R[i+1][t],R[i][t]))
                for lp,c in zip(fc.loops,((i/len(R),k/n),((i+1)/len(R),k/n),((i+1)/len(R),(k+1)/n),(i/len(R),(k+1)/n))): lp[L].uv=c
        bm.faces.new(R[0]); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,m,True)
    def snail(x,y,z,rot,sc=1,out=1.):
        root=bpy.data.objects.new('snail root',None); C.objects.link(root); rows=[]; T=3.9*2*math.pi
        for i in range(260):
            th=T*i/259; g=math.exp(.155*(th-T)); r=11.2*g; cr=6.9*g; cy=-6.5*(1-g)*1.0; c=V3((r*math.cos(th-T-.9)*.62,cy+1.5,r*math.sin(th-T-.9)*.62+12.5)); e=V3((math.cos(th-T-.9),0,math.sin(th-T-.9)))
            rows.append([tuple(c+(e*math.cos(p)+V3((0,1,0))*math.sin(p))*cr*(1+.012*math.sin(th*46))) for p in [2*math.pi*k/28 for k in range(28)]])
        a=[tubemesh('snail shell',rows,SHM)]; rows=[]
        for i in range(40):
            t=i/39; w=4.6*math.sin(math.pi*min(1,.06+t*.98))**.55*(1-.35*t)+.2; h=(3.2+2.6*math.exp(-((t-.45)/.22)**2))*math.sin(math.pi*min(1,.05+t*.97))**.5+.2; xx=19*out-40*out*t; zc=h*.72+(5.0*(1-t)**6)
            rows.append([(xx,w*math.cos(p),max(0,zc+h*math.sin(p))) for p in [2*math.pi*k/20 for k in range(20)]])
        a.append(tubemesh('snail foot',rows,SNB))
        for sd in(-1,1):
            for x0,l,r in((16.5,8.5,.75),(18.5,3,.5)): pts=[V3((x0*out,sd*1.7,6.5)).lerp(V3((x0*out+l*.75,sd*(1.7+l*.3),6.5+l*(.85 if l>5 else -.35))),k/8) for k in range(9)]; a.append(tubemesh('snail horn',[[tuple(p+V3((0,math.cos(q),math.sin(q)))*(r*(1-.05*k)+(.55 if k>6 and l>5 else 0))) for q in [2*math.pi*j/10 for j in range(10)]] for k,p in enumerate(pts)],SNB))
        for o in a: o.parent=root
        root.location=(x/1000,y/1000,z/1000); root.rotation_euler=(0,0,rot); root.scale=(sc,)*3; return root
    BZ=fz+7.5; prey=snail(FBX-24,FBY-2,BZ,.50,.98); extra=[snail(FBX+14,FBY+14,BZ,.95,.9),snail(FBX+8,FBY-19,BZ,.05,.8)]
    GRN=SR.pbsdf('greens',(.10,.26,.045),.38,Subsurface_Weight=.3,Subsurface_Scale=.0015); Rg=random.Random(3)
    for i in range(9):                    # a few leaves of greens
        l=Rg.uniform(20,34); bm=bmesh.new(); pr=None
        for k in range(15):
            t=k/14; w=l*.24*math.sin(math.pi*min(1,t*.93+.05))**.8*(1+.18*math.sin(t*26)); z=5*math.sin(t*3+i)+1.2*math.sin(t*19); q=[bm.verts.new(V3(((t-.5)*l,s*w,z+abs(s)*3.2+.8*math.sin(t*22+s*3)))/1000) for s in(-1,-.5,0,.5,1)]
            if pr: [bm.faces.new((pr[j],q[j],q[j+1],pr[j+1])) for j in range(4)]
            pr=q
        me=bpy.data.meshes.new('green'); bm.to_mesh(me); bm.free(); o=obj('green',me,GRN,True); a=Rg.uniform(0,6.3); r=Rg.uniform(4,26); gx=FBX+10+r*math.cos(a)*.75; o.location=(gx/1000,(FBY+r*math.sin(a))/1000,(BZ+3+i*.6)/1000); o.rotation_euler=(Rg.uniform(-.4,.4),Rg.uniform(-.3,.3),Rg.uniform(0,6.3))
    # water that can ripple
    WM=bpy.data.materials['water']; nt=WM.node_tree; wb=nt.nodes['Principled BSDF']; wb.inputs['Base Color'].default_value=(.80,.90,.88,1); tc=nt.nodes.new('ShaderNodeNewGeometry'); vm=nt.nodes.new('ShaderNodeVectorMath'); vm.operation='DISTANCE'; nt.links.new(tc.outputs['Position'],vm.inputs[0]); vm.inputs[1].default_value=(.332,-.150,.211)
    def mth(op,a,b=None,c=None):
        q=nt.nodes.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: nt.links.new(v,q.inputs[i])
        return q
    wph=mth('MULTIPLY_ADD',vm.outputs['Value'],620,0); si=mth('SINE',wph.outputs[0]); fall=mth('EXPONENT',mth('MULTIPLY',vm.outputs['Value'],-16).outputs[0]); rip=mth('MULTIPLY',mth('MULTIPLY',si.outputs[0],fall.outputs[0]).outputs[0],0.); wbp=nt.nodes.new('ShaderNodeBump'); wbp.inputs['Strength'].default_value=1; wbp.inputs['Distance'].default_value=.0012; wfr=mth('MULTIPLY_ADD',vm.outputs['Value'],-70.,0.); wfr.use_clamp=True; nt.links.new(mth('MULTIPLY',rip.outputs[0],wfr.outputs[0]).outputs[0],wbp.inputs['Height']); nt.links.new(wbp.outputs[0],wb.inputs['Normal'])
    K=SR.Skink(coll=C); G_=ground_
    P1=SR.Path([(-566,128),(-470,112),(-380,45),(-290,-22),(-185,-98),(-110,-150),(-30,-130),(50,-88),(130,-50),(195,-40),(246,-31)],G_,(-185,-98)); P2=SR.Path([(-150,-152),(-60,-132),(40,-92),(130,-56),(200,-66),(262,-114),(326,-150)],G_,(326,-150)); D0=P1.start-24
    def sk(line,d,mv=0.,**k):
        und=k.pop('und',7*mv+2.5); K.pose(line,d,G_,SR.feet_at(line,d,G_,mv),walk=mv,und=und,sway=(2*math.pi*d/SR.STR*.5,0),**k); return K.head
    br=lambda f:.5+.5*math.sin(f/FPS*2*math.pi*.42); PZ=K.B.copy(); PZ[K.tg:]=1e6; PAL=int(np.argmin(np.linalg.norm(PZ-np.array([5.,0,9.5]),axis=1))); BCK=int(np.argmin(np.linalg.norm(PZ-np.array([34.,0,12.]),axis=1)))
    def flick(f,at,l=1.): return sum(l*ss(a,a+5,f)*(1-ss(a+9,a+16,f))*(.86+.14*math.sin((f-a)*1.3)) for a in at)
    def blink(f,at): return sum(ss(a,a+3,f)*(1-ss(a+5,a+9,f)) for a in at)
    def sit(f): sk(P1,D0,breath=br(f),blink=blink(f,(40,150)),lift=12)
    upd=sit
    if SHOT in('walk2','eat','drink'): l=light('AREA',470,-300,560,1.5,(1,.90,.78),.28,.28); l.rotation_euler=(V3((270,-60,220))-V3((470,-300,560))).to_track_quat('-Z','Y').to_euler(); l=light('AREA',120,150,560,.8,(1,.86,.70),.2,.2); l.rotation_euler=(V3((250,-60,220))-V3((120,150,560))).to_track_quat('-Z','Y').to_euler()
    INCAM=dict(loc0=(60,-1120,450),loc1=(-60,-1040,430),t0=(0,60,372),t1=(-15,60,372),lens=31)
c=bpy.data.cameras.new('film'); cam=bpy.data.objects.new('film',c); C.objects.link(cam); S.camera=cam; c.dof.use_dof=True; cam.rotation_mode='QUATERNION'
def look(loc,tgt,lens,fs,focus=None):
    cam.location=V3(loc)/1000; q=(V3(tgt)-V3(loc)).to_track_quat('-Z','Y'); cam.rotation_quaternion=q; c.lens=lens; c.dof.aperture_fstop=fs; c.dof.focus_distance=(V3(focus or tgt)-V3(loc)).length/1000
def move(f,a,b,ta,tb,la,lb,fs,e0=0,e1=1.): t=lerp((f-1)/(N-1),ss(1,N,f),.55); look(mix3(a,b,t),mix3(ta,tb,t),lerp(la,lb,t),fs)
XP=dict(room=.5,glide=.4,day=.45,heat=.45,air=.45,wake=.25,walk1=.35,walk2=.6,eat=.55,drink=.55,final=.5,explode=-.1,canopy=0)[SHOT]
# ---------------------------------------------------------------- shots
if SHOT=='room':
    def upd(f):
        sit(f); k=ss(26,40,f); k2=ss(40,58,f); k3=ss(56,76,f); lamps(k3,k2,k,.20,.22,out=.22,outc=(.40,.52,.85),roomc=(.62,.74,1)); move(f,(-1500,-2850,960),(-1180,-1900,720),(150,0,390),(-10,0,350),38,40,9)
elif SHOT=='glide':
    def upd(f): sit(f); lamps(room=.55,world=.6); move(f,(560,-660,560),(-760,-560,470),(230,-300,470),(-420,-120,330),42,42,6.3); c.dof.focus_distance=(V3((-235,-60,262))/1000-cam.location).length
elif SHOT=='explode':
    OB=[(o,V3(o['off'])/1000,o.location.copy()) for o in C.objects if 'off' in o and any(o['off'])]; lamv=V3(lam)/1000; MXO=max(q[1].length for q in OB); GU=[(o,o.location.copy()) for o in C.objects if o.name.startswith('guard')]; GR=next(o for o in bpy.data.objects if o.name.startswith('ground')); GZ=GR.location.z; FT=[q for q in OB if q[0].name.startswith('foot')]; assert FT
    # lights inside the box come on as it closes, and the studio mirrors less in the front glass, so the habitat reads
    INL=[light('AREA',x,-150,655,0,(1,.93,.82),.45,.14) for x in(-300,60)]
    for l in INL: l.visible_camera=False; l.visible_glossy=False
    for n in GLASSM.node_tree.nodes:
        if n.type=='FRESNEL': n.inputs['IOR'].default_value=1.16
        if n.type=='BSDF_GLASS': n.inputs['IOR'].default_value=1.16
    LAB=[('ply',(-HL+e(LT,2)[0],-120,120+e(LT,2)[2])),('ins',(-200,0,H+E(UP,1.2)[2]))] if 'HL' in globals() else []
    def upd(f):
        t=max(0,min(1,(f-44)/(128-44)))
        for i,(o,off,l0) in enumerate(OB): d=.28*off.length/MXO; q=ss(d,.72+d,t); q=1-(1-q)**1.4; o.location=l0-off*q
        for o,l0 in GU: o.location=l0-lamv*ss(.1,.9,t)
        GR.location.z=GZ+.4+min(o.location.z-(l0-off).z for o,off,l0 in FT)  # the floor stays under the feet
        for l in INL: l.data.energy=6*ss(.55,1,t)
        a=lerp(-1.02,-.72,ss(1,N,f)); r=lerp(4650,3150,ss(20,140,f)); look((r*math.cos(a)+20,r*math.sin(a),lerp(2150,1420,ss(20,140,f))),(20,-40,lerp(430,400,ss(20,140,f))),45,11)
elif SHOT=='canopy':
    bg.inputs[1].default_value=.30; bg.inputs[0].default_value=(.80,.87,1,1)
    scr=emit('screen',(.25,.85,1),2.4); gl=emit('status',(.15,1,.35),5); al=emit('status2',(1,.35,.05),5); CB=SR.pbsdf('cable',(.012,.012,.014),.38); CR=SR.pbsdf('cable r',(.35,.03,.02),.38); LBL=mat('plate label',(.75,.76,.77),.5)
    def top(x,y):
        h=S.ray_cast(bpy.context.evaluated_depsgraph_get(),V3((x/1000,y/1000,1.2)),V3((0,0,-1))); return h[1].z*1000
    for (x,y),m,w in(((460,-25),scr,58),((460,167),LBL,70),((402,-212),LBL,34),((512,-212),LBL,34)): z=top(x,y); box('dev plate',x-w/2,x+w/2,y-11,y+11,z,z+1.2,m,.4); [box('led dot',x-w/2+8+j*9,x-w/2+11+j*9,y-22,y-19,z,z+1.6,gl if j else al,0) for j in range(3)]; [cyl('screw',x+a_*(w/2+8),y+b_*26 if y>-100 else y+b_*20,z,z+1,2.2,STEEL) for a_ in(-1,1) for b_ in(-1,1)]
    zt=top(460,-25)
    for x,y in((LAMP_X,LAMP_Y),(hx,hy)): box('clamp',x-15,x+15,y-17,y+17,Z_CAV-3,Z_CAV-1,STEEL,.6); [cyl('clamp screw',x,y+k,Z_CAV-1,Z_CAV+1.5,4,BLK) for k in(-10,10)]
    for i,(a_,b_) in enumerate((((430,-25),(LAMP_X,LAMP_Y)),((430,-10),(hx,hy)),((430,167),(-20,UVB_Y)),((490,-212),(262,-200)))):
        za,zb=top(*a_)-8,(UVB_Z+40 if i>1 else LAMP_FACE+92); pts=[]
        for k in range(81): t=k/80; zl=lerp(za,zb,t); up=ss(0,48/abs(a_[0]-b_[0]),t)*ss(0,.16,1-t); pts.append((lerp(a_[0],b_[0],t),lerp(a_[1],b_[1],t)+(-95,34,-20,34)[i]*math.sin(math.pi*t),lerp(zl,max(zl,Z_CAV+3),up)))
        tube('cable',pts,2.6,CR if i==1 else CB)
    LAB=[('halogen',(LAMP_X,LAMP_Y,LAMP_FACE+60)),('uvb',(-330,UVB_Y,UVB_Z+40)),('heater',(hx,hy,LAMP_FACE+60)),('led',(110,-200,UVB_Z+40)),('ctrl',(460,-25,738))]
    def upd(f): move(f,(-520,-980,1500),(420,-900,1480),(-250,20,650),(170,10,650),44,44,8)
elif SHOT in('day','heat','air'):
    # soft moonlight from the room side: every lamp is off at night, but the tank must stay readable
    moon=light('AREA',-150,-275,660,0,(.34,.50,1),.95,.10); moon.rotation_euler=(V3((0,60,230))-V3((-150,-275,660))).to_track_quat('-Z','Y').to_euler(); moon.visible_camera=False; moon.visible_glossy=False
    hide('pane','finger','lock'); MV=dict(day=0,heat=.33,air=.66)[SHOT]
    def cm(f): t=MV+.34*(f-1)/(N-1); q=INCAM; look(mix3(q['loc0'],q['loc1'],t),mix3(q['t0'],q['t1'],t),q['lens'],9)
    if SHOT=='day':
        def upd(f):
            sit(f); cm(f); led=keys([(1,.0),(12,.0),(60,.55),(84,1.),(134,1.),(178,.32),(200,.0)],f); lc=keys([(20,(1,.42,.16)),(60,(1,.66,.38)),(88,(1,.96,.90)),(132,(1,.95,.88)),(168,(1,.55,.25)),(196,(.9,.28,.10))],f); day=keys([(1,.05),(30,.10),(84,1.),(134,1.),(180,.16),(204,.05)],f); oc=keys([(1,(.20,.32,.75)),(40,(1,.55,.32)),(84,(.78,.87,1)),(134,(.78,.87,1)),(172,(1,.42,.20)),(204,(.14,.22,.55))],f)
            moon.data.energy=2.2*(1-day)**2; lamps(ss(64,86,f)*(1-ss(136,152,f)),ss(74,92,f)*(1-ss(130,146,f)),led,day*.9+.05,day+.16,ledc=lc,roomc=mix3(oc,(1,.95,.88),.45*day),out=day,outc=oc)
    if SHOT=='heat':
        THERM=True; hide('ceiling')
        def upd(f): sit(f); cm(f); n=ss(122,160,f); TV.outputs[0].default_value=n; moon.data.energy=2.2*n; lamps(1-n,1-n,max(.0,1-n),lerp(.9,.06,n),lerp(1,.08,n),out=1-.95*n)
        LAB=[('bask',(-385,-20,BASK_TOP+2)),('cool',(455,-120,Z_SUB+20)),('heater',(hx,hy,612))]
    if SHOT=='air':
        am=bpy.data.materials.new('air'); am.use_nodes=True; nt=am.node_tree; nt.nodes.clear(); o_=nt.nodes.new('ShaderNodeOutputMaterial'); em=nt.nodes.new('ShaderNodeEmission'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.62; ge=nt.nodes.new('ShaderNodeNewGeometry'); sp_=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.55; mr.inputs[2].default_value=.5
        for a_,b_ in((ge.outputs['Position'],sp_.inputs[0]),(sp_.outputs[0],mr.inputs[0]),(em.outputs[0],mx.inputs[2]),(tr.outputs[0],mx.inputs[1]),(mx.outputs[0],o_.inputs[0])): nt.links.new(a_,b_)
        nt.links.new(ramp(nt,mr.outputs[0],[(0,(1,.16,.03)),(.35,(1,.42,.12)),(.68,(.45,.72,1)),(1,(.10,.42,1))]),em.inputs[0]); em.inputs[1].default_value=2.6; Q=random.Random(6); ST=[]
        for i in range(38):
            y=Q.uniform(-165,10); pts=[(XI+4,y,Q.uniform(258,300))]; y1=Q.uniform(-215,130); zb=Q.uniform(0,1)
            for x in(470,330,170,0,-170,-330): s_=(470-x)/800; pts.append((x+Q.uniform(-18,18),lerp(y,y1,min(1,s_*2.2))+Q.uniform(-14,14),lerp(278,lerp(330,520,zb),s_**.9)+Q.uniform(-10,10)+(70*math.exp(-((x-440)/150)**2) if y1>-30 else 0)))
            pts+=[(-430,lerp(y1,150,.6),lerp(480,560,zb)),(-485,190,585),(-497,YI-14,592+Q.uniform(-25,25))]
            cu=bpy.data.curves.new('air','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0009; cu.resolution_u=16; s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
            for bp_,p in zip(s.bezier_points,pts): bp_.co=V3(p)/1000; bp_.handle_left_type=bp_.handle_right_type='AUTO'
            for w in(0,1):
                c2=cu.copy(); o=bpy.data.objects.new('air',c2); C.objects.link(o); c2.materials.append(am); o.visible_shadow=False; ST.append((c2,Q.uniform(-.25,.25)+w*.5,Q.uniform(.16,.26)))
        LAB=[('in',(XI-6,-80,280)),('out',(-497,YI-20,592))]
        def upd(f):
            sit(f); cm(f); lamps(room=.55,world=.55,sp=.8,led=.7)
            for c2,ph,ln_ in ST:
                h=(f/92+ph)%1.0*(1+ln_); on=ss(6,30,f); c2.bevel_factor_end=max(0,min(1,h)); c2.bevel_factor_start=max(0,min(1,h-ln_)); c2.bevel_depth=.0009*on+.00001
elif SHOT=='wake':
    hide('pane','finger','lock')
    EYV=int(np.argmin(np.linalg.norm(K.B-np.array([25.,-14.,20.]),axis=1)))
    def upd(f):
        w=ss(24,46,f); h=sk(P1,D0,breath=br(f),blink=1-w+blink(f,(74,)) if f<120 else 0,lift=lerp(1.5,17,ss(34,64,f)),yaw=keys([(40,.0),(66,-.34),(92,-.30),(118,.06)],f),pitch=keys([(34,-.03),(64,.09),(120,.03)],f),tongue=flick(f,(76,98)),jaw=.13*flick(f,(76,98)))
        p=h[PAL]; move(f,(-40,-372,292),(-92,-318,280),(-214,-88,270),(-200,-98,277),66,69,8); c.dof.focus_distance=(V3(h[EYV])/1000-cam.location).length
elif SHOT in('walk1','walk2'):
    hide('pane','finger','lock')
    if SHOT=='walk1':
        def upd(f):
            d=D0+232*lerp(ss(8,134,f),max(0,(f-14))/114,.6); m=ss(8,22,f); h=sk(P1,d,m,breath=br(f),yaw=.10*math.sin(f*.09),pitch=.05*math.sin(f*.13+1)-.02,blink=blink(f,(66,)),tongue=flick(f,(88,)),jaw=.12*flick(f,(88,)),lift=13); p=P1(np.array([d-70]))[0][0]; look((p[0]+lerp(60,120,f/N),-452,lerp(318,440,ss(20,120,f))),(p[0]-8,p[1],float(P1.z(d-90))+20),lerp(47,44,f/N),7.5,(p[0]+40,p[1]-20,float(P1.z(d))+20))
    else:
        def upd(f):
            d=lerp(D0+262,P1.len-6,lerp((f-1)/(N-1),ss(-30,N,f),.4)); h=sk(P1,d,1-.8*ss(112,128,f),breath=br(f),yaw=.08*math.sin(f*.10),pitch=.04*math.sin(f*.12)+.02,tongue=flick(f,(34,92)),jaw=.12*flick(f,(34,92)),blink=blink(f,(60,)),lift=13); p=P1(np.array([d-22]))[0][0]; look((lerp(372,352,f/N),lerp(-138,-150,f/N),lerp(236,258,f/N)),(lerp(p[0],p[0]+10,.5),p[1],float(P1.z(d))+24),44,6.3,(p[0],p[1],float(P1.z(d))+24))
elif SHOT=='eat':
    hide('pane','finger','lock'); Rf=random.Random(9); FR=[]
    for i in range(26):
        s=Rf.uniform(1.6,4.2); bm=bmesh.new(); vv=[bm.verts.new(V3((Rf.uniform(-1,1)*s,Rf.uniform(-1,1)*s,Rf.uniform(-.2,.2)*s))/1000) for _ in range(7)]; r=bmesh.ops.convex_hull(bm,input=vv); me=bpy.data.meshes.new('chip'); bm.to_mesh(me); bm.free(); o=obj('chip',me,SHM); a=Rf.uniform(0,6.3); FR.append((o,V3((math.cos(a)*Rf.uniform(8,46),math.sin(a)*Rf.uniform(8,46),Rf.uniform(10,55))),Rf.uniform(2,9),Rf.choice((64,64,64,82,101))))
    pin=[None]; p0=prey.location.copy(); r0=prey.rotation_euler.copy(); cache={}
    def body(f):
        ch=sum(ss(a,a+6,f)*(1-ss(a+7,a+13,f)) for a in(82,100,118,135)); reach=ss(28,50,f)*(1-.9*ss(64,86,f))
        jw=.40*ss(36,49,f)*(1-ss(50,56,f))+.20*ss(50,56,f)*(1-ss(63,66,f))+.10*ss(64,66,f)*(1-ss(110,132,f))+.13*ch+.12*flick(f,(150,168))
        return sk(P1,P1.len-6+lerp(0,33,reach),0,breath=br(f),jaw=jw,pitch=keys([(1,.02),(28,-.02),(49,-.30),(58,-.27),(80,.10),(140,.10),(165,.0)],f)-.05*ch,yaw=keys([(1,.0),(20,-.10),(48,.0),(80,-.24),(112,-.10),(140,-.32),(175,-.12)],f)+.03*math.sin(f*.5)*ss(66,76,f)*(1-ss(140,150,f)),roll=.10*math.sin(f*.36)*ss(66,76,f)*(1-ss(140,150,f)),lift=keys([(1,13),(26,25),(50,25),(60,25),(82,24),(150,18)],f),tongue=max(flick(f,(12,),.8),flick(f,(150,168))),blink=blink(f,(56,92,144))+.55*ss(48,51,f)*(1-ss(54,57,f)),und=2.5)
    def fall(p,v,t): return p+V3((v.x*1.7,v.y*1.7,v.z*1.5))*t+V3((0,0,-1500*t*t))
    def upd(f):
        if 'st' not in cache:   # start and landing of every chip up front, so any frame gives the same picture whatever chunk it is in
            cache['st']={t0:V3(body(t0)[PAL]) for t0 in sorted({q[3] for q in FR})}
            for o,v,sp,t0 in FR:
                for k_ in range(1,400):
                    p=fall(cache['st'][t0],v,k_/240); gz=max(ground_(p.x,p.y),BZ if math.hypot(p.x-FBX,p.y-FBY)<FBR*.8 else 0)+1
                    if p.z<gz: break
                cache[o.name]=(k_/240,V3((p.x,p.y,gz)))
        h=body(f); q=V3(h[PAL])
        if f<54: prey.location=p0; prey.rotation_euler=r0; prey.scale=(.92*(1-.12*ss(46,54,f)),)*3; cache['o']=None
        else:
            k=ss(52,60,f); inn=ss(66,96,f); tip=(V3(h[PAL])-V3(h[BCK])).normalized(); loc=(p0*1000).lerp(q+V3((0,0,lerp(-9.5,-.5,ss(59,66,f)))),k)+tip*(3*ss(56,64,f)-26*inn); prey.location=loc/1000; prey.rotation_euler=(r0[0]+.5*k,r0[1]+.35*k,r0[2]+.4*k); s=.81*(1-.38*ss(64,82,f))*(1-.5*ss(76,92,f))*(1-ss(92,108,f)); prey.scale=(max(.001,s),max(.001,s),max(.001,s*(1-.42*ss(63,67,f))))
        for o,v,sp,t0 in FR:
            t=(f-t0)/FPS; tl,pl=cache[o.name]
            if t<0: o.location=(0,0,-1); continue
            o.location=(fall(cache['st'][t0],v,t) if t<tl else pl)/1000; tt=min(t,tl); o.rotation_euler=(sp*tt*2,sp*1.4*tt,sp)
        move(f,(470,-318,318),(408,-262,288),(262,-34,222),(248,-36,236),72,74,7.1)
elif SHOT=='drink':
    hide('pane','finger','lock'); L=(18,32,46,60,74,88)
    def upd(f):
        fl=flick(f,L,.75); dip=lerp(.62,1,ss(1,18,f))-.22*ss(100,124,f); sk(P2,P2.len-4+25*dip,0,breath=br(f),jaw=.10*dip+.10*fl,tongue=fl,tcurl=1.2,pitch=-.36*dip,neck=5*(1-dip),lift=24-3*dip,blink=blink(f,(52,)),und=2.5); lp=[a for a in L if f>=a+5]; wph.inputs[2].default_value=-(f/FPS)*34; rip.inputs[1].default_value=sum(math.exp(-(f-a-5)/11)*ss(a+3,a+9,f) for a in lp); wfr.inputs[2].default_value=max(0,f-L[0]-4)/FPS*.085*70; move(f,(500,-430,345),(452,-392,325),(330,-146,224),(328,-146,224),62,67,7.1)
elif SHOT=='final':
    def upd(f): sk(P2,P2.len-4,0,breath=br(f),lift=22,yaw=keys([(1,0),(60,.25),(120,-.1)],f),und=2.5); lamps(room=.62,world=.7); move(f,(-620,-1250,560),(-1500,-2900,980),(0,0,340),(300,0,400),38,36,9)
# ---------------------------------------------------------------- thermal look
if THERM:
    tm=bpy.data.materials.new('thermal'); tm.use_nodes=True; nt=tm.node_tree; nt.nodes.clear(); L_=nt.links.new; ge=nt.nodes.new('ShaderNodeNewGeometry'); TV=nt.nodes.new('ShaderNodeValue'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); L_(ge.outputs['Position'],sx.inputs[0]); X_,Y_,Z_=sx.outputs
    def M(op,a,b=None,c=None):
        q=nt.nodes.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((a,b,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L_(v,q.inputs[i])
        return q.outputs[0]
    def blob(x,y,z,rx,ry,rz):
        s=None
        for v,c0,r in((X_,x,rx),(Y_,y,ry),(Z_,z,rz)): d=M('DIVIDE',M('SUBTRACT',v,c0),r); d=M('MULTIPLY',d,d); s=d if s is None else M('ADD',s,d)
        return M('EXPONENT',M('MULTIPLY',s,-1))
    gx=M('MULTIPLY',M('SUBTRACT',.58,X_),1/1.16); hz=M('MULTIPLY',M('SUBTRACT',Z_,.2),1/.45); day=M('ADD',M('ADD',M('MULTIPLY',M('POWER',M('MAXIMUM',gx,0.),1.5),9.0),M('MULTIPLY',hz,3.0)),22.); day=M('ADD',day,M('MULTIPLY',blob(-.38,.0,.255,.13,.13,.075),14.)); day=M('ADD',day,M('MULTIPLY',blob(-.371,.024,.66,.075,.075,.06),40.))
    ngt=M('ADD',M('MULTIPLY',hz,1.6),18.6); ngt=M('ADD',ngt,M('MULTIPLY',blob(-.06,.01,.66,.075,.075,.055),45.)); ngt=M('ADD',ngt,M('MULTIPLY',blob(-.06,.02,.45,.26,.30,.34),8.5)); T_=M('ADD',M('MULTIPLY',day,M('SUBTRACT',1,TV.outputs[0])),M('MULTIPLY',ngt,TV.outputs[0]))
    ins=M('MULTIPLY',M('LESS_THAN',M('ABSOLUTE',X_),.5815),M('MULTIPLY',M('GREATER_THAN',Y_,-.313),M('LESS_THAN',Y_,.30))); T_=M('ADD',M('MULTIPLY',T_,ins),M('MULTIPLY',M('SUBTRACT',1,ins),M('MULTIPLY_ADD',TV.outputs[0],-3.,18.6))); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=34; nz.inputs['Detail'].default_value=6; T_=M('ADD',T_,M('MULTIPLY',M('SUBTRACT',nz.outputs[0],.5),2.6)); dt=nt.nodes.new('ShaderNodeVectorMath'); dt.operation='DOT_PRODUCT'; L_(ge.outputs['Normal'],dt.inputs[0]); L_(ge.outputs['Incoming'],dt.inputs[1]); shd=M('MULTIPLY_ADD',M('ABSOLUTE',dt.outputs['Value']),.55,.45)
    col=ramp(nt,M('DIVIDE',M('SUBTRACT',T_,15.),30.),[(0,(.010,.004,.05)),(.16,(.055,.012,.22)),(.33,(.24,.018,.30)),(.50,(.62,.06,.13)),(.66,(.93,.22,.025)),(.82,(1,.58,.03)),(1,(1,.96,.62))]); em=nt.nodes.new('ShaderNodeEmission'); L_(col,em.inputs[0]); L_(shd,em.inputs[1]); o_=nt.nodes.new('ShaderNodeOutputMaterial'); L_(em.outputs[0],o_.inputs[0])
# ---------------------------------------------------------------- render
S.render.resolution_x,S.render.resolution_y=1920,1080; S.render.resolution_percentage=SCL; S.render.engine='CYCLES'; cy=S.cycles; cy.use_denoising=True; cy.max_bounces=9; cy.transparent_max_bounces=20; cy.sample_clamp_indirect=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.02
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices(); cy.device='GPU'; cy.denoiser='OPTIX'
OD=[d for d in pr.devices if d.type=='OPTIX']
for d in pr.devices: d.use=False
for i,d in enumerate(OD): d.use=GPU in(-1,i)
assert any(d.use for d in OD),'no OptiX GPU '+str(GPU)
print('GPU',[d.name for d in OD if d.use],flush=True)
S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=XP; S.render.image_settings.file_format='PNG'
from bpy_extras.object_utils import world_to_camera_view as w2c
out=os.path.join(DIR,SHOT); os.makedirs(out,exist_ok=True); lab={}
for f in range(1,N+1):
    if not LAB: break
    upd(f) if SHOT in('explode','canopy') else (cm(f) if SHOT in('heat','air') else None); bpy.context.view_layer.update(); lab[f]={k:[round(v,4) for v in w2c(S,cam,V3(p)/1000)[:2]] for k,p in LAB}
if LAB: json.dump(lab,open(os.path.join(DIR,SHOT+'.json'),'w'))
if SHOT in('walk1','walk2'):
    dd=[]; o_=sk
    def sk(line,d,mv=0.,**k): dd.append(float(d)); return o_(line,d,mv,**k)
    for f in range(1,N+1): upd(f)
    sk=o_; ev=[[f+1,i] for i,ph in enumerate((.0,.5,.55,.05)) for f in range(1,N) if math.floor(dd[f]/SR.STR+ph)>math.floor(dd[f-1]/SR.STR+ph)]; json.dump(dict(footfalls=sorted(ev),speed=[round((dd[min(N-1,i+1)]-dd[max(0,i-1)])/2,3) for i in range(N)]),open(os.path.join(DIR,SHOT+'_events.json'),'w'))
VL=bpy.context.view_layer
for f in range(F0,F1+1,STEP):
    if all(os.path.exists(os.path.join(out,p+f'{f:04d}.png')) for p in(('','t') if THERM and f>=20 else('',))): continue
    upd(f); S.frame_set(f); cy.samples=SMP; cy.seed=f; S.render.filepath=os.path.join(out,f'{f:04d}.png'); bpy.ops.render.render(write_still=True)
    if THERM and f>=20:
        VL.material_override=tm; cy.samples=16; S.view_settings.view_transform='Standard'; S.view_settings.look='None'; S.view_settings.exposure=0; S.render.filepath=os.path.join(out,f't{f:04d}.png'); bpy.ops.render.render(write_still=True); VL.material_override=None; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=XP
print('SHOTDONE',SHOT,flush=True)
