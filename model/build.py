"""blender -b -P build.py -- VIEW OUT.png [samples] [scale%]   VIEW: hero front corner inside close exploded canopy\nvideo: -- video FOLDER samples scale first last step"""
import bpy,bmesh,sys,os,math,random,json
from mathutils import Vector,Matrix,noise
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from params import *
a=sys.argv[sys.argv.index('--')+1:]
VIEW,OUT=a[0],os.path.abspath(a[1]); SAMPLES=int(a[2]) if len(a)>2 else 64; SCALE=int(a[3]) if len(a)>3 else 50
random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=S.collection
EX=VIEW=='exploded'; CAN=VIEW=='canopy'; VID=VIEW=='video'; VIEW='hero' if VID else VIEW; NIGHT=VIEW=='night'

# ---------- materials ----------
def mat(name,col,rough=.5,metal=0,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    for i,v in k.items(): b.inputs[i.replace('_',' ')].default_value=v
    return m
def ramp(nt,fac,stops):
    r=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(fac,r.inputs[0])
    e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1)
    return r.outputs[0]
def noisy(name,stops,scale,stretch=(1,1,1),rough=.6,bump=.2,dist=.002,detail=8,distort=0,coord='Object',**k):
    m=mat(name,(1,1,1),rough,**k); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch
    n=nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Distortion'].default_value=distort
    nt.links.new(tc.outputs[coord],mp.inputs[0]); nt.links.new(mp.outputs[0],n.inputs['Vector'])
    nt.links.new(ramp(nt,n.outputs['Fac'],stops),b.inputs['Base Color'])
    if bump:
        bu=nt.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=bump; bu.inputs['Distance'].default_value=dist
        nt.links.new(n.outputs['Fac'],bu.inputs['Height']); nt.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
def emit(name,col,s):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear()
    e=nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=s
    nt.links.new(e.outputs[0],nt.nodes.new('ShaderNodeOutputMaterial').inputs[0]); return m
OAKS=[(.25,(.30,.155,.07)),(.5,(.47,.27,.13)),(.75,(.58,.36,.19))]
OAKX=noisy('oak x',OAKS,9,(.35,5,5),.45,.12,.0006,distort=.6)
OAKZ=noisy('oak z',OAKS,9,(5,5,.35),.45,.12,.0006,distort=.6)
PLYM=noisy('ply edge',[(.3,(.50,.33,.18)),(.7,(.72,.53,.33))],6,(1,1,30),.6,.1,.0005)
PINE=noisy('pine',[(.3,(.62,.42,.22)),(.7,(.80,.60,.36))],8,(.6,4,4),.6,.1,.0005)
PIR=noisy('pir',[(.3,(.80,.66,.30)),(.7,(.90,.78,.42))],60,rough=.9,bump=.1)
WOOL=noisy('wool',[(.3,(.40,.33,.20)),(.7,(.60,.52,.34))],40,(1,1,4),.95,.5)
PVC=mat('pvc',(.30,.26,.205),.5); CALM=mat('calsil',(.80,.79,.76),.85)
CORK=noisy('cork',[(.3,(.05,.028,.016)),(.5,(.19,.105,.055)),(.7,(.36,.225,.125))],75,rough=.95,bump=1,dist=.006,detail=12,distort=1.2)
BARK=noisy('bark',[(.3,(.06,.038,.024)),(.5,(.20,.13,.08)),(.72,(.42,.31,.21))],14,(1,5,5),.95,1,.006,distort=1)
SOIL=noisy('soil',[(.3,(.10,.045,.022)),(.5,(.25,.12,.055)),(.72,(.42,.23,.115))],55,rough=1,bump=.9,dist=.005)
SLATE=noisy('stone',[(.3,(.10,.075,.06)),(.5,(.27,.19,.14)),(.75,(.44,.32,.23))],9,(1,1,3),.8,.7,.005)
ALU=mat('alu',(.75,.76,.78),.3,1); BLK=mat('black',(.018,.018,.02),.45); STEEL=mat('steel',(.6,.6,.62),.25,1)
WHITE=mat('ceramic',(.85,.84,.8),.35); CLAY=noisy('clay',[(.3,(.33,.15,.08)),(.7,(.45,.22,.12))],12,rough=.7,bump=.1)
WATER=mat('water',(.55,.65,.65),.02,0,**{'Transmission_Weight':1.0,'IOR':1.33})
WALLM=mat('wall',(.60,.585,.55),.95); FLOORM=noisy('floor',[(.3,(.19,.12,.07)),(.7,(.33,.22,.13))],5,(.4,6,1),.4,.1,.0005)
CAB=OAKX
GREEN=mat('grass',(.20,.26,.07),.6,**{'Subsurface_Weight':0.0}); DRY=mat('dry grass',(.50,.38,.16),.7); SUCC=mat('succulent',(.16,.27,.16),.45)
LEAF=[mat('leaf%d'%i,c,.8) for i,c in enumerate([(.28,.12,.045),(.38,.21,.08),(.18,.085,.04)])]
PCB=mat('box grey',(.35,.37,.39),.5)
def glassmat():
    m=bpy.data.materials.new('glass'); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new
    o=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); t=N('ShaderNodeBsdfTransparent'); g=N('ShaderNodeBsdfGlossy'); f=N('ShaderNodeFresnel')
    t.inputs[0].default_value=(.955,.985,.97,1); g.inputs['Roughness'].default_value=0; f.inputs[0].default_value=1.45
    ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.22
    lp=N('ShaderNodeLightPath'); m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'
    nt.links.new(f.outputs[0],ml.inputs[0]); nt.links.new(ml.outputs[0],m2.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'],m2.inputs[1])
    nt.links.new(m2.outputs[0],mx.inputs[0]); nt.links.new(t.outputs[0],mx.inputs[1]); nt.links.new(g.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],o.inputs[0]); return m
GLASSM=glassmat(); GEDGE=mat('glass edge',(.10,.32,.25),.15)
GRAVEL=SLATE

# ---------- helpers (mm in, metres out) ----------
def obj(name,me,m=None,smooth=False):
    o=bpy.data.objects.new(name,me); C.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    return o
def box(name,x0,x1,y0,y1,z0,z1,m,bev=.8,off=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    dx,dy,dz=(x1-x0)/1000,(y1-y0)/1000,(z1-z0)/1000
    for v in bm.verts: v.co=Vector((v.co.x*dx,v.co.y*dy,v.co.z*dz))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=obj(name,me,m)
    o.location=((x0+x1)/2000+off[0]/1000,(y0+y1)/2000+off[1]/1000,(z0+z1)/2000+off[2]/1000)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev/1000; b.segments=2
    return o
def cyl(name,x,y,z0,z1,r0,m,r1=None,seg=48,axis='z',off=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r0/1000,radius2=(r0 if r1 is None else r1)/1000,depth=abs(z1-z0)/1000)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=obj(name,me,m,True); md=o.modifiers.new('e','EDGE_SPLIT'); md.split_angle=.7
    c=(z0+z1)/2
    if axis=='z': p=(x,y,c)
    elif axis=='x': p=(c,x,y); o.rotation_euler=(0,math.pi/2,0)
    else: p=(x,c,y); o.rotation_euler=(math.pi/2,0,0)
    o.location=[(p[i]+off[i])/1000 for i in range(3)]; return o
def tube(name,pts,r,m):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=r/1000; cu.bevel_resolution=3
    s=cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p,q in zip(s.points,pts): p.co=(q[0]/1000,q[1]/1000,q[2]/1000,1)
    o=bpy.data.objects.new(name,cu); C.objects.link(o); cu.materials.append(m); return o
def rock(name,x0,x1,y0,y1,z0,z1,m,rough=.12,seed=0):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=2); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=22,use_grid_fill=True)
    h=Vector(((x1-x0)/2000,(y1-y0)/2000,(z1-z0)/2000))
    for v in bm.verts:
        p=v.co.copy(); r=(abs(p.x)**5+abs(p.y)**5)**.2
        if r>1: p.x/=r; p.y/=r
        n=noise.noise(Vector((p.x*2.2+seed,p.y*2.2,p.z)))*rough*1.3+noise.noise(Vector((p.x*7+seed,p.y*7,p.z*3)))*rough*.4
        p.x*=1+n; p.y*=1+n; p.z+=(.35*n if p.z>0 else 0)
        v.co=Vector((p.x*h.x,p.y*h.y,p.z*h.z))
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o=obj(name,me,m,True)
    o.modifiers.new('e','EDGE_SPLIT').split_angle=.9
    o.location=((x0+x1)/2000,(y0+y1)/2000,(z0+z1)/2000); return o

FILM=noisy('betonplex film',[(.3,(.016,.012,.010)),(.7,(.026,.020,.017))],220,rough=.42,bump=.10,dist=.0004)
def panel(name,*k):
    o=box(name,*k[:6],FILM,*k[7:]); o.data.materials.append(PLYM); d=list(o.dimensions) if o.dimensions.length else None
    ex=(k[1]-k[0],k[3]-k[2],k[5]-k[4]); ax=ex.index(min(ex))
    for f in o.data.polygons:
        if abs(f.normal[ax])<.5: f.material_index=1
    return o
# ---------- shell ----------
def E(v,k): return tuple(c*k for c in v) if EX else (0,0,0)
HL,HD=L/2,D/2
gap=130
def frame(axis,at,u0,u1,v0,v1,m,off,t=INS,w=30,mids=()):
    """insulation layer with a batten round its edge. axis = normal axis, at = low coordinate"""
    def b(n,a0,a1,b0,b1,mt):
        if axis=='x': box(n,at,at+t,a0,a1,b0,b1,mt,.4,off)
        elif axis=='y': box(n,a0,a1,at,at+t,b0,b1,mt,.4,off)
        else: box(n,a0,a1,b0,b1,at,at+t,mt,.4,off)
    b('batten',u0,u1,v0,v0+w,PINE); b('batten',u0,u1,v1-w,v1,PINE)
    us=[u0]+list(mids)+[u1-w]
    for u in us: b('batten',u,u+w,v0+w,v1-w,PINE)
    for p,q in zip(us[:-1],us[1:]): b('insulation',p+w,q,v0+w,v1-w,m)
if not EX: OL=lambda *k:(0,0,0)
def e(d,n): return E(d,gap*n)
RT,LT,BK,DN,UP,FR=(1,0,0),(-1,0,0),(0,1,0),(0,0,-1),(0,0,1),(0,-1,0)
# sides
def side(sgn,dv):
    x0=-HL if sgn<0 else HL-PLY; x1=-HL+PLY if sgn<0 else HL-PLY-INS; x2=-HL+PLY+INS if sgn<0 else HL-WALL
    o2,o1,o0=e(dv,2.6),e(dv,1.5),e(dv,.5)
    if sgn>0:
        panel('side ply',x0,x0+PLY,-HD,HD,FEET,Z_LID,OAKZ,1.2,o2); frame('x',x1,-HD+PLY,HD-PLY,FEET+PLY,Z_CEIL,PIR,o1)
        box('side liner',x2,x2+LIN,-YI,YI,Z_FLOOR,Z_CEIL,PVC,.3,o0)
    else:                                   # one panel with a window; drawn as four flush strips
        def strip(*k):
            o=box('side ply',x0,x0+PLY,*k,FILM,0,o2); o.data.materials.append(PLYM)
            for f in o.data.polygons:
                if abs(f.normal.x)<.5: f.material_index=1
        strip(-HD,HD,FEET,Z_DAM); strip(-HD,HD,Z_CEIL,Z_LID); strip(-HD,WIN_Y0,Z_DAM,Z_CEIL); strip(WIN_Y1,HD,Z_DAM,Z_CEIL)
        zt=Z_DAM-WIN_LAP
        frame('x',x1,-HD+PLY,HD-PLY,FEET+PLY,zt,PIR,o1)
        for y0,y1 in((-HD+PLY,WIN_Y0-WIN_LAP),(WIN_Y1+WIN_LAP,HD-PLY)): box('batten',x1,x1+INS,y0,y1,zt,Z_CEIL,PINE,.4,o1)
        gx=x1+1
        box('side pane',gx,gx+GLASS,WIN_Y0-WIN_LAP,WIN_Y1+WIN_LAP,zt,Z_CEIL+WIN_LAP,GLASSM,0,e(dv,2.05))
        # black stops clamp the pane from inside, and a liner strip protects the lower wall
        sx0,sx1=gx+GLASS+1,x2+LIN
        for k in((WIN_Y0-WIN_LAP,WIN_Y1+WIN_LAP,zt,Z_DAM),(WIN_Y0-WIN_LAP,WIN_Y1+WIN_LAP,Z_CEIL,Z_CEIL+WIN_LAP),(WIN_Y0-WIN_LAP,WIN_Y0,Z_DAM,Z_CEIL),(WIN_Y1,WIN_Y1+WIN_LAP,Z_DAM,Z_CEIL)): box('glass stop',sx0,sx1,*k,BLK,.4,o0)
        box('side liner',x2,x2+LIN,-YI,YI,Z_FLOOR,zt,PVC,.3,o0)
        for y0,y1 in((-YI,WIN_Y0-WIN_LAP),(WIN_Y1+WIN_LAP,YI)):
            if y1>y0: box('side liner',x2,x2+LIN,y0,y1,zt,Z_CEIL,BLK,.3,o0)
    frame('x',x1,-HD+PLY,HD-PLY,Z_CEIL+(WIN_LAP if sgn<0 else 0),Z_LID,WOOL,o1)
    box('lamp box liner',x2,x2+LIN,-YI,YI,Z_CEIL,Z_CAV,CALM,.3,o0)
    panel('front post',*((-HL+PLY,-XI) if sgn<0 else (XI,HL-PLY)),-HD,-HD+PLY,Z_DAM,Z_CEIL,None,.6,e(FR,2.4))
side(-1,LT); side(1,RT)
# floor
panel('floor ply',-HL+PLY,HL-PLY,-HD+PLY,HD,FEET,FEET+PLY,OAKX,.8,e(DN,2))
frame('z',FEET+PLY,-HL+PLY+INS,HL-PLY-INS,-HD+PLY,HD-PLY,PIR,e(DN,1),mids=(-215,185))
box('floor liner',-XI,XI,-YI,YI,Z_FLOOR-LIN,Z_FLOOR,PVC,.3)
# back
panel('back ply',-HL+PLY,HL-PLY,HD-PLY,HD,FEET+PLY,Z_LID,OAKX,.8,e(BK,3))
frame('y',HD-PLY-INS,-HL+PLY+INS,HL-PLY-INS,FEET+PLY+INS,Z_CEIL,PIR,e(BK,1.8),mids=(-215,185)); frame('y',HD-PLY-INS,-HL+PLY+INS,HL-PLY-INS,Z_CEIL,Z_LID,WOOL,e(BK,1.8),mids=(-215,185))
box('back liner',-XI,XI,YI,YI+LIN,Z_FLOOR,Z_CEIL,PVC,.3,e(BK,.7))
box('back lamp liner',-XI,XI,YI,YI+LIN,Z_CEIL,Z_CAV,CALM,.3,e(BK,.7))
# front dam and fascia
panel('dam ply',-HL+PLY,HL-PLY,-HD,-HD+PLY,FEET,Z_DAM,OAKX,.8,e(FR,2.4))
box('dam core',-XI,XI,-HD+PLY,-HD+PLY+INS,Z_FLOOR-LIN,Z_DAM,PIR,.4,e(FR,1.4))
box('dam liner',-XI,XI,-YI-LIN,-YI,Z_FLOOR,Z_DAM,PVC,.3,e(FR,.5))
fo=e(FR,2.4)
panel('fascia ply',-HL+PLY,HL-PLY,-HD,-HD+PLY,Z_CEIL,Z_LID,OAKX if EX else mat('shadow',(.03,.02,.015),.9),.8,fo)
box('fascia core',-XI,XI,-HD+PLY+8,-HD+PLY+INS,Z_CEIL,Z_LID,WOOL,.4,e(FR,1.4))
box('fascia liner',-XI,XI,-YI-LIN,-YI,Z_CEIL,Z_CAV,CALM,.3,e(FR,.5))
# fluted canopy face: 8 mm slats, inside the 550 footprint would lose glass room, so ply is set back 8
for o in list(C.objects):
    if o.name.startswith('fascia ply'): o.location.y+=.008
n=64; pitch=(L-2*PLY)/n
for i in range(n):
    x=-HL+PLY+pitch*i+3
    box('slat',x,x+pitch-6,-HD,-HD+8,Z_CEIL,Z_LID,OAKZ,1.6,fo)
# glass tracks + two sliding panes
tr=e(FR,1.0) if EX else (0,0,0)
for z0,z1 in((Z_DAM,Z_DAM+10),(Z_CEIL-16,Z_CEIL)):
    box('track',-XI-LIN,XI+LIN,-HD+4,-HD+28,z0,z1,BLK,.6,tr)
go=e(FR,3.4)
for (x0,x1,y0) in((-XI,20,-HD+7),(-20,XI,-HD+18)):
    g=box('pane',x0,x1,y0,y0+GLASS,Z_DAM+4,Z_CEIL-3,GLASSM,0,go)
    for ex in((x1-1.0,x1) if x0==-XI else (x0,x0+1.0),): box('pane edge',ex[0],ex[1],y0,y0+GLASS,Z_DAM+10,Z_CEIL-16,GEDGE,0,go)
for x,y in((-45,-HD+5),(XI-60,-HD+16)): cyl('finger pull',x,430,y,y+2.5,15,STEEL,axis='y',off=go)
cyl('lock',0,Z_DAM+42,-HD+1,-HD+13,11,STEEL,axis='y',off=go)
# lid
lo=e(UP,3.4)
if not CAN:
    panel('lid ply',-HL,HL,-HD,HD,Z_LID,H,OAKX,1.2,lo)
    if EX:
        frame('z',Z_LID-INS,-XI,XI,-YI,YI,WOOL,e(UP,2.4),mids=(-215,185))
        box('lid liner',-XI,XI,-YI,YI,Z_CAV,Z_LID-INS,CALM,.3,e(UP,1.6))
    else: box('lid liner',-XI,X_BAY,-YI,YI,Z_CAV,Z_LID,CALM,.3)
# dry bay: insulated ceiling + divider
bo=e(UP,.7)
box('bay divider',X_BAY,X_BAY+38,-YI,YI,Z_CEIL,Z_CAV,CALM,.5,bo)
box('bay floor',X_BAY,XI,-YI,YI,Z_CEIL,Z_CEIL+WALL,PVC,.5,bo)
if CAN or EX:
    box('mains box',365,555,90,245,Z_CEIL+38,Z_CEIL+98,PCB,3,bo); box('controller',365,555,-90,40,Z_CEIL+38,Z_CEIL+88,mat('ctrl',(.04,.10,.13),.5),3,bo)
    box('limit stat',365,440,-250,-175,Z_CEIL+38,Z_CEIL+98,mat('stat',(.75,.12,.06),.5),3,bo); box('dimmer',470,555,-250,-175,Z_CEIL+38,Z_CEIL+80,PCB,3,bo)
for x in(-HL+70,0,HL-70):
    for y in(-HD+70,HD-70): cyl('foot',x,y,0,FEET,22,BLK,off=e(DN,2.8))
# vents: exhaust fan high on the hot (left) side, inlet low on the cool (right) side
def louvre(x,sgn,y0,y1,z0,z1,off):
    box('vent plate',x if sgn>0 else x-3,x+3 if sgn>0 else x,y0,y1,z0,z1,BLK,1,off)
    k=int((z1-z0)/11)
    for i in range(k): box('fin',x if sgn>0 else x-6,x+6 if sgn>0 else x,y0+8,y1-8,z0+7+i*10.5,z0+11+i*10.5,BLK,.5,off)
def louvre_back(y,sgn,x0,x1,z0,z1,off):
    box('vent plate',x0,x1,*((y,y+3) if sgn>0 else (y-3,y)),z0,z1,BLK,1,off)
    for i in range(int((z1-z0)/11)): box('fin',x0+8,x1-8,*((y,y+6) if sgn>0 else (y-6,y)),z0+7+i*10.5,z0+11+i*10.5,BLK,.5,off)
louvre_back(HD,1,-545,-450,545,640,e(BK,3)); louvre_back(YI-12,-1,-545,-450,545,640,(0,0,0))
for sg,y0,y1,z0,z1 in((1,-190,30,250,307),):
    louvre(sg*HL,sg,y0,y1,z0,z1,e(RT if sg>0 else LT,2.6))
    louvre(sg*XI,-sg,y0,y1,z0,z1,e(RT if sg>0 else LT,.5))

louvre(HL,1,-150,150,700,752,e(RT,2.6))   # dry bay breathes to the room
# ---------- lamps ----------
lam=e(UP,.7)
LAMPS=[(LAMP_X,LAMP_Y)]
for x in(-545,LAMP_X,-60,255): box('lamp rail',x-12,x+12,-YI,YI,Z_CAV-6,Z_CAV-3,ALU,.3,lam)
def socket(x,y,z): cyl('socket',x,y,z,Z_CAV,21,WHITE,off=lam)
GLOW=emit('halogen glow',(1,.72,.40),0 if NIGHT else 22) if not NIGHT else WHITE
for x,y in LAMPS:
    socket(x,y,LAMP_FACE+88); cyl('PAR30',x,y,LAMP_FACE,LAMP_FACE+62,47,ALU,18,off=lam); cyl('neck',x,y,LAMP_FACE+60,LAMP_FACE+90,16,ALU,off=lam)
    cyl('lens',x,y,LAMP_FACE-2,LAMP_FACE,43,GLOW,off=lam)
hx,hy=-60,10
socket(hx,hy,LAMP_FACE+82); cyl('ceramic heater',hx,hy,LAMP_FACE+5,LAMP_FACE+55,52,WHITE if not NIGHT else noisy('hot ceramic',[(.3,(.5,.4,.35)),(.7,(.6,.5,.42))],5),40,off=lam); cyl('cer neck',hx,hy,LAMP_FACE+55,LAMP_FACE+85,18,WHITE,off=lam)
box('UVB reflector',-575,15,UVB_Y-34,UVB_Y+34,UVB_Z+12,UVB_Z+40,ALU,4,lam)
cyl('UVB tube',UVB_Y,UVB_Z,-555,-6,8,emit('uvb',(.80,.88,1),0.02 if NIGHT else 5),axis='x',off=lam)
box('LED bar',-570,280,-215,-185,UVB_Z+22,UVB_Z+40,ALU,2,lam)
box('LED strip',-565,275,-209,-191,UVB_Z+20,UVB_Z+22,emit('led',(1,.97,.92),0.01 if NIGHT else 5),0,lam)
# guards: welded 12 mm mesh baskets
def guard(x0,x1,y0,y1,zt,zb,step=19):
    r=.9
    nx=round((x1-x0)/step); ny=round((y1-y0)/step)
    for i in range(nx+1):
        x=x0+(x1-x0)*i/nx; tube('guard',[tuple(p[j]+lam[j] for j in range(3)) for p in((x,y0,zt),(x,y0,zb),(x,y1,zb),(x,y1,zt))],r,STEEL)
    for i in range(ny+1):
        y=y0+(y1-y0)*i/ny; tube('guard',[tuple(p[j]+lam[j] for j in range(3)) for p in((x0,y,zt),(x0,y,zb),(x1,y,zb),(x1,y,zt))],r,STEEL)
    for z in(zb+14,zb+28): tube('guard',[tuple(p[j]+lam[j] for j in range(3)) for p in((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z),(x0,y0,z))],r,STEEL)
if not CAN:
    guard(LAMP_X-70,LAMP_X+70,LAMP_Y-70,LAMP_Y+70,Z_CEIL+14,608); guard(hx-68,hx+68,hy-68,hy+68,Z_CEIL+14,608)

# ---------- habitat ----------
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'habitat.py'),encoding='utf8').read(),'habitat.py','exec'))

# ---------- the skink ----------
HERE=os.path.dirname(os.path.abspath(__file__))
exec(compile(open(os.path.join(HERE,'skink.py'),encoding='utf8').read(),'skink.py','exec'))
if NIGHT: skink(100,-60,Z_SUB+4,math.radians(-15),tongue=False)
elif not CAN and not EX: skink(-182,-92,BASK_TOP+3,math.radians(-34),ln=440)

# ---------- lights inside ----------
def light(kind,x,y,z,energy,col,size=.05,sy=None,rot=(0,0,0),spot=None):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=col
    if kind=='AREA':
        l.size=size
        if sy: l.shape='RECTANGLE'; l.size_y=sy
    else: l.shadow_soft_size=size
    if spot: l.spot_size=math.radians(spot); l.spot_blend=.8
    o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=(x/1000,y/1000,z/1000); o.rotation_euler=rot; o.visible_camera=False; o.visible_glossy=abs(x)<1000; return o
if NIGHT: pass
elif not EX and not CAN:
    for x,y in LAMPS: light('SPOT',x,y,LAMP_FACE-6,15,(1,.70,.42),.03,spot=75)
    light('AREA',-280,UVB_Y,UVB_Z-12,1.6,(.85,.92,1),.55,.03); light('AREA',-145,-200,UVB_Z+16,4.6,(1,.96,.90),.88,.03)

# ---------- room ----------
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; bg=W.node_tree.nodes['Background']
def camera(loc,tgt,lens,fstop=None,focus=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); C.objects.link(o); o.location=[v/1000 for v in loc]
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=(Vector(focus)-Vector(loc)).length/1000
    S.camera=o; return o
exec(compile(open(os.path.join(HERE,'room.py'),encoding='utf8').read(),'room.py','exec'))
r=math.radians
if VIEW in('hero','front','close','night','inside','corner'):
    room(); bg.inputs[0].default_value=(.75,.83,1,1); bg.inputs[1].default_value=.025 if NIGHT else .22
    if not NIGHT:
        l=light('AREA',-2600,-1900,1700,95,(1,.95,.88),1.4,1.8); l.rotation_euler=(Vector((0,0,300))-Vector((-2600,-1900,1700))).to_track_quat('-Z','Y').to_euler()
    else:
        l=light('AREA',-2600,-1900,1700,7,(.45,.60,1),1.4,1.8); l.rotation_euler=(Vector((0,0,300))-Vector((-2600,-1900,1700))).to_track_quat('-Z','Y').to_euler()
        light('POINT',hx,hy,Z_CEIL-60,.8,(1,.30,.10),.05)
elif EX or CAN:
    bg.inputs[0].default_value=(.93,.95,.97,1); bg.inputs[1].default_value=.75
    l=light('AREA',-1800,-2400,3200,170,(1,.97,.93),1.6,1.6); l.rotation_euler=(Vector((0,0,400))-Vector((-1800,-2400,3200))).to_track_quat('-Z','Y').to_euler()
    S.render.film_transparent=False
    if EX: box('ground',-60000,60000,-60000,60000,-430,-400,mat('ground',(.80,.81,.80),1),0)
CAMS=dict(corner=((-1290,-900,560),(-190,40,330),40),inside=((-90,-760,470),(35,120,345),27),hero=((-1950,-3150,1060),(330,0,385),35.5),front=((340,-3600,560),(340,0,330),44),close=((110,-560,430),(-235,0,282),36),
  exploded=((2150,-3350,2150),(20,-60,430),45),canopy=((40,-1330,2080),(0,0,640),50),night=((0,-2700,470),(0,0,390),58))
cam=camera(*CAMS[VIEW],*((5.6,(-160,-66,285)) if VIEW=='close' else ()))
if VIEW in('close','inside'):
    for o in list(C.objects):
        if o.name.startswith(('pane','finger','lock')): bpy.data.objects.remove(o)

# ---------- labels for overlays ----------
from bpy_extras.object_utils import world_to_camera_view as w2c
PTS=dict(halogen=(LAMP_X,LAMP_Y,LAMP_FACE+90),uvb=(-330,UVB_Y,UVB_Z+40),led=(110,-200,UVB_Z+40),heater=(hx,hy,LAMP_FACE+90),mains=(460,167,748),controller=(460,-25,738),limit=(402,-212,748),dimmer=(512,-212,730))
bpy.context.view_layer.update()
S.render.resolution_x,S.render.resolution_y=(3840,2400) if VIEW!='exploded' else (3840,2800)
S.render.resolution_percentage=100
VID or json.dump({k:[round(c,4) for c in w2c(S,cam,Vector(v)/1000)] for k,v in PTS.items()},open(OUT.replace('.png','.json'),'w'))
S.render.resolution_percentage=SCALE
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=SAMPLES; cy.use_denoising=True; cy.max_bounces=10; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=4
pr=bpy.context.preferences.addons['cycles'].preferences
pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
cy.device='GPU'; cy.denoiser='OPTIX' if SAMPLES<100 else 'OPENIMAGEDENOISE'
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.view_settings.exposure={'corner':.5,'inside':.45,'hero':.55,'front':.45,'close':.25,'exploded':-.1,'canopy':0,'night':1.2}[VIEW]
if VID:        # args: folder samples scale first last step
    FPS,N=24,348; S.render.fps=FPS; S.frame_start,S.frame_end,S.frame_step=int(a[4]),int(a[5]),int(a[6])
    S.render.resolution_x,S.render.resolution_y=1920,1080; S.render.use_persistent_data=True
    KEY=[((-1800,-3150,1040),(330,0,390),34),((-1560,-2050,800),(60,0,330),37),((-1130,-1080,560),(-180,15,320),40),((-600,-800,440),(-235,-25,292),46),((-190,-640,372),(-218,-82,276),58)]
    def cr(i,t,f):
        g=[Vector(f(KEY[max(0,min(len(KEY)-1,i+k))])) for k in(-1,0,1,2)]; p0,p1,p2,p3=g
        return .5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)
    cam.data.dof.use_dof=True; cam.data.dof.aperture_fstop=9; cam.rotation_mode='QUATERNION'; q0=None
    KB=bpy.data.objects['skink'].data.shape_keys.key_blocks; ss=lambda a_,b_,f:sm(a_,b_,f)
    for f in range(1,N+1):
        t=min(1,max(0,(f-12)/(N-12-110))); t=t*t*t*(t*(6*t-15)+10)*.55+t*t*(3-2*t)*.45; u=t*(len(KEY)-1); i=min(int(u),len(KEY)-2)
        p,g=cr(i,u-i,lambda k:k[0]),cr(i,u-i,lambda k:k[1]); cam.location=p/1000; q=(g-p).to_track_quat('-Z','Y')
        if q0 and q.dot(q0)<0: q.negate()
        q0=q; cam.rotation_quaternion=q; cam.data.lens=KEY[i][2]+(KEY[i+1][2]-KEY[i][2])*(u-i); cam.data.dof.focus_distance=(g-p).length/1000
        for o_,pth in((cam,'location'),(cam,'rotation_quaternion'),(cam.data,'lens'),(cam.data,'dof.focus_distance')): o_.keyframe_insert(pth,frame=f)
        KB['breath'].value=.5+.5*math.sin(f/FPS*2*math.pi*.42)
        KB['turn'].value=ss(222,246,f)*(1-ss(262,282,f)); KB['tongue'].value=max(ss(290,296,f)*(1-ss(302,309,f)),ss(314,319,f)*(1-ss(325,331,f)))
        for n in('breath','turn','tongue'): KB[n].keyframe_insert('value',frame=f)
    S.render.image_settings.file_format='PNG'; S.render.filepath=OUT+'/f_'
    bpy.ops.render.render(animation=True); print('RENDERED video',a[4],a[5],flush=True); sys.exit(0)
S.render.filepath=OUT; S.render.image_settings.file_format='PNG'
if VIEW=='hero' and SAMPLES>=200: bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),'terrarium.blend'))
bpy.ops.render.render(write_still=True)
print('RENDERED',VIEW,flush=True)
