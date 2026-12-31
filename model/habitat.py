"""Naturalistic interior: sandstone escarpment, red earth, deadwood, tussocks. Executed inside build.py's namespace."""
V=Vector
def fbm(p,o=4): return noise.fractal(p,1.0,2.0,o)
def hsh(*k): return random.Random(hash(tuple(int(v) for v in k))).random()
def sst(a,b,x): t=max(0,min(1,(x-a)/(b-a))); return t*t*(3-2*t)
def finish(name,bm,m,smooth=True):
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name,me,m,smooth)
FX,FY=XI/613,YI/238     # layout was drawn on a 1226 x 476 floor; it stretches with the box
# ---- materials
def stone_mat(name,pal,dust=.55,sc=1):
    m=mat(name,(1,1,1),.88); nt=m.node_tree; N=nt.nodes.new; lk=nt.links.new; b=nt.nodes['Principled BSDF']
    tc=N('ShaderNodeTexCoord').outputs['Object']
    def ns(scale,detail=10,stretch=(1,1,1),dist=0,rough=.6):
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=stretch; lk(tc,mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; lk(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    def mixc(f,a,c,mode='MIX'):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        if hasattr(f,'node'): lk(f,x.inputs[0])
        else: x.inputs[0].default_value=f
        for i,v in((6,a),(7,c)):
            if hasattr(v,'node'): lk(v,x.inputs[i])
            else: x.inputs[i].default_value=(*v,1)
        return x.outputs[2]
    strata=ramp(nt,ns(5*sc,6,(.35,.35,7),.4),[(.30,pal[0]),(.43,pal[1]),(.54,pal[2]),(.66,pal[3])])
    blot=ramp(nt,ns(11*sc,12),[(.38,(.45,.42,.40)),(.60,(1.0,1.0,1.0))])
    c=mixc(.85,strata,blot,'MULTIPLY')
    speck=ramp(nt,ns(190,4),[(.35,(.62,.60,.58)),(.62,(1.12,1.10,1.06))]); c=mixc(.7,c,speck,'MULTIPLY')
    g=N('ShaderNodeNewGeometry')
    cav=ramp(nt,g.outputs['Pointiness'],[(.43,(.30,.26,.24)),(.50,(.92,.92,.92)),(.57,(1.25,1.18,1.08))]); c=mixc(.9,c,cav,'MULTIPLY')
    sp=N('ShaderNodeSeparateXYZ'); lk(g.outputs['Normal'],sp.inputs[0]); up=ramp(nt,sp.outputs[2],[(.55,(0,0,0)),(.95,(dust,)*3)])
    c=mixc(up,c,mixc(ns(40,8),(.20,.085,.038),(.40,.20,.10)))
    lich=ramp(nt,ns(17,12,dist=.8),[(.63,(0,0,0)),(.67,(.55,)*3)]); c=mixc(lich,c,(.33,.33,.25))
    lk(c,b.inputs['Base Color'])
    bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.75; bu.inputs['Distance'].default_value=.0035; lk(ns(48,14,(1,1,2.2),rough=.72),bu.inputs['Height'])
    b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.0009; lk(ns(420,3),b2.inputs['Height']); lk(bu.outputs[0],b2.inputs['Normal']); lk(b2.outputs[0],b.inputs['Normal']); return m
RED=stone_mat('sandstone',[(.17,.062,.032),(.36,.150,.070),(.47,.245,.125),(.30,.115,.055)])
SLAB=stone_mat('slab',[(.24,.120,.070),(.37,.200,.115),(.46,.290,.180),(.30,.155,.090)],.35)
def wood_mat():
    m=mat('deadwood',(1,1,1),.85); nt=m.node_tree; N=nt.nodes.new; lk=nt.links.new; b=nt.nodes['Principled BSDF']; uv=N('ShaderNodeUVMap').outputs[0]
    def ns(sx,sy,d=10,dist=.4):
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sx,sy,1); lk(uv,mp.inputs[0]); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=.65; n.inputs['Distortion'].default_value=dist; lk(mp.outputs[0],n.inputs['Vector']); return n.outputs['Fac']
    a_=ramp(nt,ns(7,34),[(.32,(.035,.024,.017)),(.46,(.17,.118,.080)),(.58,(.33,.255,.185)),(.72,(.50,.42,.33))])
    bl=ramp(nt,ns(9,4),[(.35,(.45,.38,.32)),(.62,(1.05,1,.95))]); x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.85; lk(a_,x.inputs[6]); lk(bl,x.inputs[7])
    g=N('ShaderNodeNewGeometry'); cav=ramp(nt,g.outputs['Pointiness'],[(.42,(.22,.19,.17)),(.50,(.95,.95,.95)),(.58,(1.25,1.2,1.12))]); y=N('ShaderNodeMix'); y.data_type='RGBA'; y.blend_type='MULTIPLY'; y.inputs[0].default_value=.9; lk(x.outputs[2],y.inputs[6]); lk(cav,y.inputs[7]); lk(y.outputs[2],b.inputs['Base Color'])
    bu=N('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.0022; lk(ns(9,60,12),bu.inputs['Height']); lk(bu.outputs[0],b.inputs['Normal']); return m
WOOD=wood_mat()
EARTH=noisy('earth',[(.28,(.070,.026,.013)),(.45,(.17,.068,.032)),(.60,(.27,.120,.058)),(.75,(.36,.185,.098))],38,rough=1,bump=1,dist=.005,detail=14)
def plantmat(n,c,r=.55):
    m=mat(n,c,r); m.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=0; return m
GR=[plantmat('g%d'%i,c,.6) for i,c in enumerate([(.13,.17,.055),(.20,.22,.080),(.36,.29,.12),(.50,.38,.18),(.075,.12,.045)])]
SHR=[plantmat('s%d'%i,c,.6) for i,c in enumerate([(.10,.155,.065),(.17,.20,.11),(.065,.11,.045)])]
LV=[mat('lv%d'%i,c,.75) for i,c in enumerate([(.22,.095,.038),(.36,.20,.085),(.135,.060,.030),(.42,.29,.155),(.23,.105,.055),(.24,.18,.12)])]

# ---- ground
BX,BY=415,-172
def soil_z(x,y):
    p=V((x,y,0)); f=(y/YI+1)/2
    z=Z_SUB-12+40*f**1.6+15*noise.noise(p*.0042+V((5,2,0)))+6*fbm(p*.013,3)+2.2*fbm(p*.05,4)
    d=math.hypot((x-BX)/140,(y-BY)/92); z=z+(Z_SUB+2-z)*(1-sst(.9,1.5,d))
    z=min(z,Z_DAM-14+34*f); lim=Z_DAM-16      # stay below the sill of the side window
    return z if z<lim else lim+(z-lim)*sst(-XI,-XI+110,x)
nx,ny=420,164; bm=bmesh.new()
g=[[bm.verts.new((( -XI+2*XI*i/nx)/1000,(-YI+2*YI*j/ny)/1000,soil_z(-XI+2*XI*i/nx,-YI+2*YI*j/ny)/1000)) for j in range(ny+1)] for i in range(nx+1)]
for i in range(nx):
    for j in range(ny): bm.faces.new((g[i][j],g[i+1][j],g[i+1][j+1],g[i][j+1]))
zb=(Z_FLOOR+DRAIN)/1000
LECA=noisy('clay pebbles',[(.3,(.10,.035,.02)),(.5,(.36,.15,.08)),(.7,(.50,.25,.15))],95,rough=1,bump=1,dist=.006,detail=2)
box('drainage',-XI+1,XI-1,-YI+1,YI-1,Z_FLOOR,Z_FLOOR+DRAIN-2,LECA,0); box('mesh',-XI+1,XI-1,-YI+1,YI-1,Z_FLOOR+DRAIN-2,Z_FLOOR+DRAIN,BLK,0)
def skirt(col):
    lo_=[bm.verts.new((v.co.x,v.co.y,zb)) for v in col]
    for i in range(len(col)-1): bm.faces.new((col[i],col[i+1],lo_[i+1],lo_[i]))
skirt([r_[0] for r_ in g]); skirt(g[0]); skirt(g[-1])
finish('earth',bm,EARTH)

# ---- rock wall: layered blocks on a height field (carved foam, tile adhesive, pigment)
def layers(u,z,sd,big):
    zz=z+30*noise.noise(V((u*.0028,sd,z*.002)))+9*noise.noise(V((u*.013,z*.012,sd)))+3*noise.noise(V((u*.05,z*.05,sd)))+u*.10
    acc=-160; k=0
    while True:
        h_=9+78*hsh(k,sd,1)**2.1
        if acc+h_>zz: break
        acc+=h_; k+=1
    soft=.5+.5*noise.noise(V((u*.006,k*1.7,sd)))                      # how far this bed has weathered back
    e_=min(zz-acc,acc+h_-zz)
    t=big*(.75*hsh(k,sd,7)*(.45+.9*soft)+.35*soft)*sst(-4,4+h_*.32,e_)
    if h_>30:                                                         # only thick beds crack, irregularly, along slanted joints
        w=170+420*hsh(k,sd,2); uu=u+(z-acc)*(hsh(k,sd,4)-.5)*1.5+400*hsh(k,sd,3)+22*noise.noise(V((z*.022,k,sd)))+9*noise.noise(V((z*.08,k,sd)))
        c_=math.floor(uu/w); g_=min(uu-c_*w,(c_+1)*w-uu)*(1+.8*noise.noise(V((z*.05,u*.02,sd))))
        t+=(hsh(k,c_,sd)-.45)*big*.42*sst(0,14,g_)-11*(1-sst(0,5+6*hsh(c_,k,9),g_))*hsh(c_,k,5)
    return t
def wall(name,u0,u1,place,sd,big,mask=None,z1=648):
    nu,nz=int((u1-u0)/2.6),int((z1-Z_SUB+45)/2.6); bm=bmesh.new(); G=[]
    for i in range(nu+1):
        c=[]
        for k in range(nz+1):
            u=u0+(u1-u0)*i/nu; z=Z_SUB-45+(z1-Z_SUB+45)*k/nz
            env=.30+.70*sst(200,360,z)
            but=big*.75*noise.noise(V((u*.0042,z*.0022,sd+3)))+big*.30*noise.noise(V((u*.011,z*.007,sd+8)))
            t=11+max(0,layers(u,z,sd,big)+but)*env+9*fbm(V((u*.012,z*.020,sd)),5)*env+3.0*fbm(V((u*.045,z*.075,sd)),5)
            if mask: t*=mask(u,z)*(1 if 'back' in name else .12+.88*sst(-YI,-YI+75,u))
            c.append(bm.verts.new(V(place(u,max(1.5,t),z))/1000))
        G.append(c)
    for i in range(nu):
        for k in range(nz): bm.faces.new((G[i][k],G[i+1][k],G[i+1][k+1],G[i][k+1]))
    if 'back' in name:                       # close the end that shows through the side window
        cap=[bm.verts.new((v.co.x,(YI-.5)/1000,v.co.z)) for v in G[0]]
        for k in range(nz): bm.faces.new((G[0][k],G[0][k+1],cap[k+1],cap[k]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=finish(name,bm,RED)
    n_=sum((f.normal.y if 'back' in name else -f.normal.x*(1 if 'right' in name else -1)*-1) for f in o.data.polygons) ; return o
def vent(u0,u1,z0,z1): return lambda u,z: sst(0,26,max(u0-u,u-u1,z0-z,z-z1))
wall('rock back',-XI,XI,lambda u,t,z:(u,YI-t,z),11,68,lambda u,z:vent(-545,-450,545,640)(u,z)*(.45+.55*sst(-XI,-XI+70,u)))
wall('rock right',-YI,YI,lambda u,t,z:(XI-t,u,z),31,26,vent(-190,30,250,307))

# ---- loose rock: random hull, voxel remesh, eroded
def hullrock(name,cx,cy,z0,z1,sx,sy,seed,m=SLAB,vox=4.0,rot=0,amp=1,tilt=0,drop=.10):
    if name!='pebble': cx*=FX; cy*=FY; sx*=FX; sy*=(1+FY)/2
    R=random.Random(seed); bm=bmesh.new(); n=R.randint(8,11); h=z1-z0
    for lay,(z,s) in enumerate(((0,.90),(.45,1.0),(1,1-drop))):
        for i in range(n):
            an=2*math.pi*(i+R.uniform(-.32,.32))/n; q=(abs(math.cos(an))**3.2+abs(math.sin(an))**3.2)**(-1/3.2); r_=s*R.uniform(.84,1.04)*q
            bm.verts.new(V((r_*math.cos(an)*sx/2,r_*math.sin(an)*sy/2,z*h+(R.uniform(-.06,.0)*h if lay==2 else 0)))/1000)
    res=bmesh.ops.convex_hull(bm,input=bm.verts); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    o=finish(name,bm,m); md=o.modifiers.new('r','REMESH'); md.mode='VOXEL'; md.voxel_size=vox/1000; md.use_smooth_shade=True
    s2=o.modifiers.new('s','SMOOTH'); s2.factor=.5; s2.iterations=2
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    off=V((seed*3.1,seed*1.7,0)); new=[]
    for v in me.vertices:
        p=v.co*1000; nn=v.normal; side=1-sst(.45,.85,abs(nn.z))
        lay=noise.noise(V((seed,p.x*.004,p.z*.17+p.x*.006)))*7+abs(noise.noise(V((seed+9,p.y*.003,p.z*.36))))*-5
        d=side*lay+5.0*fbm(p*.010+off,3)*(side+.35)+1.5*fbm(p*.045+off,4)+(-3*max(0,.12-abs(noise.noise(p*.012+off*2)))/.12)*(.4+side*.6)
        new.append(v.co+nn*d*amp/1000)
    for v,c in zip(me.vertices,new): v.co=c
    me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.location=(cx/1000,cy/1000,z0/1000); o.rotation_euler=(tilt,0,rot); return o
# basking outcrop: foundation stones stand on the tank floor, slabs stepped on top
hullrock('foundation',-480,20,Z_FLOOR,BASK_TOP-52,170,250,3); hullrock('foundation',-285,30,Z_FLOOR,BASK_TOP-52,150,230,4)
hullrock('lower slab',-372,-2,BASK_TOP-70,BASK_TOP-34,452,352,5,rot=.10)
hullrock('basking slab',-392,22,BASK_TOP-38,BASK_TOP,400,300,8,rot=-.06,amp=.8,drop=.04)
hullrock('step',-190,-118,Z_SUB-40,Z_SUB+26,150,120,12,rot=.5)
# cool-end cave: two boulders carry a heavy ledge
hullrock('cave left',262,120,Z_FLOOR,TERR_TOP-34,120,190,21); hullrock('cave right',560,110,Z_FLOOR,TERR_TOP-34,95,230,22); hullrock('cave rear',410,205,Z_FLOOR,TERR_TOP-34,230,60,27)
hullrock('ledge',408,108,TERR_TOP-42,TERR_TOP,412,262,24,rot=.05,drop=.05)
hullrock('ledge upper',470,170,TERR_TOP-8,TERR_TOP+34,250,130,33,rot=-.2)
# broken steps up to the ledge
hullrock('stair 1',95,60,Z_FLOOR+20,Z_SUB+34,170,150,41,rot=.4); hullrock('stair 2',172,105,Z_FLOOR,Z_SUB+76,150,170,43,rot=-.3)
for i,(x,y,s) in enumerate([(-20,-190,58),(262,-168,70),(300,-40,46),(-545,-196,66),(588,-190,54),(150,-60,44),(-250,-196,40),(-120,190,80),(560,-40,50),(-560,205,70),(70,-205,34),(330,-222,30)]):
    if globals().get('FILM') and i in(2,5): continue
    hullrock('cobble',x,y,soil_z(x,y)-s*.35,soil_z(x,y)+s*.38,s*1.25,s,60+i,SLAB if i%2 else RED,3.0,i)

# ---- deadwood
def sweep(name,pts,rad,m=WOOD,seg=60,step=4,hollow=0,seed=0,rough=1,grooves=1):
    P=[V(p) if name=='twig' else V((p[0]*FX,p[1]*FY,p[2])) for p in pts]; cr=[]
    n=len(P); ln=0
    def cat(i,t):
        a,b_,c,d=(P[max(0,min(n-1,i+k))] for k in(-1,0,1,2)); return .5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3)
    for i in range(n-1):
        m_=max(2,int((P[i+1]-P[i]).length/step))
        for k in range(m_): cr.append((cat(i,k/m_),rad[i]+(rad[i+1]-rad[i])*k/m_))
    cr.append((P[-1],rad[-1])); bm=bmesh.new(); uvl=bm.loops.layers.uv.new('UVMap'); up=V((.13,.21,1)).normalized(); rings=[[],[]]; S_=[0]
    for i,(c,r_) in enumerate(cr):
        if i: S_.append(S_[-1]+(c-cr[i-1][0]).length)
        T_=(cr[min(i+1,len(cr)-1)][0]-cr[max(i-1,0)][0]).normalized(); a=(up-T_*up.dot(T_)).normalized(); up=a; b_=T_.cross(a)
        for w in range(2 if hollow else 1):
            row=[]
            for j in range(seg):
                th=2*math.pi*j/seg; tw=th+S_[-1]*.0022*grooves; q=V((math.cos(tw),math.sin(tw),0))
                s_=S_[-1]*.001
                if w==0: k=1+rough*(.20*noise.noise(q*1.1+V((seed,0,s_*7)))+.15*noise.noise(q*2.6+V((seed,3,s_*12)))-.20*max(0,.32-abs(noise.noise(q*3.4+V((seed,7,s_*2.6)))))/.32+.05*fbm(q*7+V((seed,0,s_*40)),3))
                else: k=(1-hollow)*(1+.12*noise.noise(q*1.6+V((seed+5,0,s_*9))))
                end=0
                if hollow and i in(0,len(cr)-1): end=(-1 if i==0 else 1)*(7*noise.noise(q*1.5+V((seed,i,0)))+3*noise.noise(q*4+V((seed,i,1))))
                row.append(bm.verts.new((c+(a*math.cos(th)+b_*math.sin(th))*r_*k+T_*end)/1000))
            rings[w].append(row)
    def skin(R_,fl):
        for i in range(len(R_)-1):
            for j in range(seg):
                k=(j+1)%seg; q=[(R_[i][j],i,j),(R_[i+1][j],i+1,j),(R_[i+1][k],i+1,j+1),(R_[i][k],i,j+1)]; q=q[::-1] if fl else q
                f=bm.faces.new([v for v,_,_ in q])
                for lp,(_,ii,jj) in zip(f.loops,q): lp[uvl].uv=(S_[ii]/1000+seed,jj/seg)
    skin(rings[0],True)
    if hollow:
        skin(rings[1],False)
        for i in(0,-1):
            for j in range(seg): k=(j+1)%seg; bm.faces.new((rings[0][i][j],rings[0][i][k],rings[1][i][k],rings[1][i][j]))
    else: bm.faces.new(rings[0][0]); bm.faces.new(rings[0][-1])
    return finish(name,bm,m)
# hollow log: the warm-side hide, mouth toward the glass
sweep('hollow log',[(-118,-70,Z_SUB+36),(-92,30,Z_SUB+42),(-62,130,Z_SUB+52),(-40,205,Z_SUB+62)],[80,76,72,66],seg=110,hollow=.15,seed=2,step=3,rough=.5)
# fallen, weathered limb and its broken branches
def limb_(base,seed,sc=1):
    for pts,r_ in base: sweep('limb',pts,r_,seed=seed); seed+=1.7
limb_([([(-60,-196,Z_SUB+14),(25,-168,Z_SUB+30),(105,-120,Z_SUB+48),(180,-60,Z_SUB+78),(232,20,Z_SUB+128),(262,95,Z_SUB+176),(300,165,Z_SUB+250),(322,205,Z_SUB+318)],[25,27,25,23,20,17,12,6]),
 ([(105,-120,Z_SUB+48),(150,-140,Z_SUB+76),(215,-150,Z_SUB+92),(262,-172,Z_SUB+128)],[16,13,9,4]),
 ([(232,20,Z_SUB+128),(222,60,Z_SUB+182),(190,100,Z_SUB+232),(182,140,Z_SUB+290)],[13,11,7,3]),
 *([] if globals().get('FILM') else [([(25,-168,Z_SUB+30),(8,-130,Z_SUB+62),(12,-92,Z_SUB+92)],[14,9,4])]),
 ([(262,95,Z_SUB+176),(300,80,Z_SUB+215),(352,90,Z_SUB+240)],[9,6,2.5])],4)
limb_([([(-590,150,Z_SUB+40),(-500,196,Z_SUB+110),(-420,205,Z_SUB+150),(-330,198,Z_SUB+235)],[13,11,8,4])],14)
R=random.Random(5)
def clear(x,y): return math.hypot((x-BX)/140,(y-BY)/95)>1.0
for i in range(70):
    x,y=R.uniform(-560,560),R.uniform(-270,235)
    if not clear(x,y) or (-560<x<-170 and -180<y<215) or (x>205 and y>-5): continue
    an=R.uniform(0,6.3); l_=R.uniform(18,60); z=soil_z(x,y)+3; d=V((math.cos(an),math.sin(an),R.uniform(-.05,.18)))*l_; c=V((x,y,z))
    sweep('twig',[c-d,c+V((R.uniform(-5,5),R.uniform(-5,5),R.uniform(0,5))),c+d],[2.2,1.9,.8],seg=8,step=8,seed=i,rough=.6)

# ---- gravel and leaf litter (instances)
peb=[]
for i in range(10):
    o=hullrock('pebble',0,0,-5000,-4990,14,11,200+i,SLAB if i%3 else RED,1.2,0,.25); peb.append(o.data); bpy.data.objects.remove(o)
def inst(me,x,y,z,s,rot):
    o=bpy.data.objects.new('bit',me); C.objects.link(o); o.location=(x/1000,y/1000,z/1000); o.scale=(s,)*3; o.rotation_euler=rot; return o
for i in range(4600):
    x=R.uniform(-XI+6,XI-6); y=R.uniform(-YI+4,YI-22)
    if not clear(x,y) or noise.noise(V((x*.008,y*.008,4)))<R.uniform(-.55,.35): continue
    s=min(2.0,.16+R.expovariate(4.2)); inst(R.choice(peb),x,y,soil_z(x,y)-2.5*s,s,(R.uniform(-.5,.5),R.uniform(-.5,.5),R.uniform(0,6.3)))
def leaf(l_,w_,curl,bend,m):
    bm=bmesh.new(); rows=[]
    for i in range(9):
        t=i/8; ww=w_*math.sin(math.pi*min(1,t*.96+.02))**.8*(1-.25*t); x=(t-.45)*l_; y0=bend*(t-.5)**2*4; z=curl*(t-.5)**2*4
        rows.append([bm.verts.new(V((x,y0+s*ww,z+(abs(s)**1.5)*ww*.45))/1000) for s in(-1,-.5,0,.5,1)])
    for a,b_ in zip(rows[:-1],rows[1:]):
        for j in range(4): bm.faces.new((a[j],b_[j],b_[j+1],a[j+1]))
    o=finish('leaf',bm,m); me=o.data; bpy.data.objects.remove(o); return me
ONLOG=[]
LEAVES=[leaf(R.uniform(26,58),R.uniform(3.4,6.5),R.uniform(-2,9),R.uniform(-7,7),LV[i%6]) for i in range(24)]
dg=bpy.context.evaluated_depsgraph_get()
def ground(x,y):     # drop onto whatever is there
    h,loc,nr,_,ob,_=S.ray_cast(dg,V((x/1000,y/1000,.60)),V((0,0,-1))); return (loc.z*1000,nr,ob.name) if h else (soil_z(x,y),V((0,0,1)),'')
for i in range(2100):
    x=R.uniform(-XI+8,XI-8); y=R.uniform(-YI+5,YI-22)
    if not clear(x,y): continue
    dens=noise.noise(V((x*.006,y*.009,9)))+.35*(y/YI)
    if dens<R.uniform(-.45,.5): continue
    z,nr,on=ground(x,y)
    if 'limb' in on or 'hollow' in on and R.random()<.65 or 'basking' in on and R.random()<.93 or 'rock ' in on and nr.z<.5 or z>Z_CEIL: continue
    q=nr.to_track_quat('Z','Y').to_euler(); o_=inst(R.choice(LEAVES),x,y,z+R.uniform(1,4),R.uniform(.7,1.15),(q.x+R.uniform(-.25,.25),q.y+R.uniform(-.25,.25),R.uniform(0,6.3)))
    if 'hollow' in on: ONLOG.append(o_)

# ---- water: natural stone basin
bm=bmesh.new(); seg=96; rings=[]
prof=[(0,0),(.80,0),(1.0,14),(1.04,34),(.98,46),(.90,47),(.80,36),(.68,20),(.4,15),(0,14)]
for i,(rr,z) in enumerate(prof):
    if rr==0: rings.append([bm.verts.new((0,0,z/1000))]); continue
    row=[]
    for s in range(seg):
        a_=2*math.pi*s/seg; w=1+.13*noise.noise(V((math.cos(a_)*1.3,math.sin(a_)*1.3,2)))+.05*noise.noise(V((math.cos(a_)*4,math.sin(a_)*4,i*.6)))
        row.append(bm.verts.new((rr*w*118*math.cos(a_)/1000,rr*w*76*math.sin(a_)/1000,(z+(5*noise.noise(V((math.cos(a_)*2,math.sin(a_)*2,i))) if z>20 else 0))/1000)))
    rings.append(row)
for p,q in zip(rings[:-1],rings[1:]):
    for s in range(seg):
        t=(s+1)%seg; bm.faces.new(list(dict.fromkeys([p[s%len(p)],p[t%len(p)],q[t%len(q)],q[s%len(q)]])))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces); o=finish('water basin',bm,SLAB); o.location=(BX/1000,BY/1000,(Z_SUB-22)/1000); o.modifiers.new('s','SUBSURF').render_levels=2
w=cyl('water',0,0,0,1.5,1000,WATER,seg=96); w.scale=(.099,.063,1); w.location=(BX/1000,BY/1000,(Z_SUB+11)/1000)

# ---- plants
def keep_in(o,x,y):      # leaves press against the glass instead of passing through it
    for v in o.data.vertices:
        v.co.x=max((-XI+3-x)/1000,min((XI-3-x)/1000,v.co.x)); v.co.y=max((-YI+3-y)/1000,v.co.y)
def tussock(x,y,z,h,cnt,dry=.4,seed=0,lean=1):
    Q=random.Random(seed+int(x*7+y)); bm=bmesh.new()
    for i in range(cnt):
        an=Q.uniform(0,6.283); hh=h*Q.uniform(.45,1.12); sp=(Q.random()**.7)*.95*lean; w=Q.uniform(.55,1.25); d=V((math.cos(an),math.sin(an),0)); s=V((-d.y,d.x,0)); b0=Q.random()**.5*h*.09
        mi=Q.choice((2,3,3)) if Q.random()<dry else Q.choice((0,0,1,4)); pr=None; kink=Q.uniform(.5,1.0); sw=Q.uniform(-.2,.2)
        for k in range(9):
            t=k/8; c=d*(b0+hh*sp*(t**1.7))+s*(hh*sw*t*t)+V((0,0,hh*(t-.62*sp*kink*t**2.6))); ww=w*(1-t)**.5+.08
            q=(bm.verts.new((c-s*ww)/1000),bm.verts.new((c+s*ww)/1000))
            if pr: f=bm.faces.new((pr[0],pr[1],q[1],q[0])); f.material_index=mi
            pr=q
    o=finish('tussock',bm,GR[0]); [o.data.materials.append(m) for m in GR[1:]]; keep_in(o,x,y); o.location=(x/1000,y/1000,z/1000)
def shrub(x,y,z,h,stems,lf,seed,droop=0):
    Q=random.Random(seed); bm=bmesh.new()
    def lv(p,d,l_,mi):
        s=d.cross(V((0,0,1)));  s=s.normalized() if s.length>.01 else V((1,0,0)); n_=s.cross(d).normalized(); w=l_*Q.uniform(.17,.26)
        a_=[p,p+d*l_*.35+s*w+n_*w*.4,p+d*l_*.35,p+d*l_*.35-s*w+n_*w*.4,p+d*l_*.72+s*w*.75+n_*w*.2-V((0,0,l_*.05)),p+d*l_*.72-V((0,0,l_*.05)),p+d*l_*.72-s*w*.75+n_*w*.2-V((0,0,l_*.05)),p+d*l_-V((0,0,l_*.16))]
        b_=[bm.verts.new(v/1000) for v in a_]
        for f_ in((0,1,2),(0,2,3),(1,4,5,2),(2,5,6,3),(4,7,5),(5,7,6)): bm.faces.new([b_[i] for i in f_]).material_index=mi
    for i in range(stems):
        an=Q.uniform(0,6.283); le=Q.uniform(.25,.95); hh=h*Q.uniform(.55,1.05); d=V((math.cos(an),math.sin(an),0)); pts=[]
        for k in range(12):
            t=k/11; pts.append(d*(hh*le*t**(1.2))+V((0,0,hh*(t-(.35+droop)*le*t*t)))+V((Q.uniform(-1,1),Q.uniform(-1,1),0))*2.2*t)
        pr=None
        for k,p in enumerate(pts):
            r_=1.5*(1-k/13); q=[bm.verts.new((p+V((r_*math.cos(a_),r_*math.sin(a_),0)))/1000) for a_ in(0,2.1,4.2)]
            if pr:
                for j in range(3): bm.faces.new((pr[j],pr[(j+1)%3],q[(j+1)%3],q[j])).material_index=3
            pr=q
            if k>1:
                for _ in range(2 if k<11 else 3): 
                    a2=Q.uniform(0,6.283); dd=(V((math.cos(a2),math.sin(a2),Q.uniform(.1,.9)))+(pts[k]-pts[k-1]).normalized()*.6).normalized(); lv(p,dd,lf*Q.uniform(.6,1.15),Q.choice((0,0,1,2)))
    o=finish('shrub',bm,SHR[0]); [o.data.materials.append(m) for m in(*SHR[1:],LV[2])]; keep_in(o,x,y); o.location=(x/1000,y/1000,z/1000)
for i,(x,y,h,c,dr) in enumerate([(-585,-165,120,240,.6),(-560,150,190,320,.45),(-215,200,240,420,.35),(-165,140,130,220,.5),(28,185,260,460,.30),(105,150,180,300,.4),(-5,60,95,170,.6),(205,-15,120,220,.5),(590,-95,150,260,.45),(345,-205,75,150,.7),(-215,-205,85,170,.7),(-40,-120,60,120,.8),(585,-215,95,170,.4),(-420,-215,95,190,.6),(180,205,190,300,.3),(-90,215,150,240,.3),(150,-215,70,130,.75),(-350,205,150,240,.5),(290,-85,70,140,.7)]):
    if globals().get('FILM') and (x,y) in((205,-15),(345,-205),(-40,-120),(290,-85)): continue
    tussock(x*FX,y*FY,soil_z(x*FX,y*FY)-5,h,int(c*1.15),dr*.62,i)
def shelf(x,z):     # find a rock ledge on the back wall at about this height
    h,loc,nr,_,_,_=S.ray_cast(dg,V((x/1000,0,z/1000)),V((0,1,0)))
    y=(loc.y*1000-6) if h else YI-30
    h2,l2,n2,_,_,_=S.ray_cast(dg,V((x/1000,(y+12)/1000,(z+40)/1000)),V((0,0,-1))); return x,y+9,(l2.z*1000 if h2 and l2.z*1000>300 else z)
for i,(x,z,h,k) in enumerate([(-250,430,85,'t'),(-60,380,120,'s'),(95,500,80,'t'),(215,420,100,'s'),(400,470,110,'t'),(545,400,95,'s'),(-480,350,80,'s'),(330,560,70,'t'),(-140,540,75,'s')]):
    X_,Y_,Z_=shelf(x*FX,z)
    tussock(X_,Y_,Z_-4,h,120,.4,40+i,1.2) if k=='t' else shrub(X_,Y_,Z_-4,h,8,17,70+i,.5)
for x,y,h,n_,l_,sd in((-130,205,200,12,26,1),(150,195,230,14,28,2),(-600,40,120,9,20,3),(480,195,170,12,24,4),(600,30,150,9,22,5),(-10,-60,70,8,14,6),(250,-215,80,9,15,7),(-300,212,190,12,24,8),(60,210,170,12,22,9),(575,150,210,13,26,10),(-590,-70,110,9,18,11)):
    if globals().get('FILM') and (x,y)==(-10,-60): continue
    x*=FX; y*=FY; z,_,_=ground(x,y); shrub(x,y,min(z,TERR_TOP+36)-3,h,n_,l_,sd)

# ---- the cork log replaces its stand-in once everything has been placed
exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'cork.py'),encoding='utf8').read(),'cork.py','exec'))
