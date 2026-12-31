# Executed inside build.py's namespace (see film5.py, stills5.py): takes the old shell out of the scene and puts the box of box5.py in.
import box5 as BX5
assert not BX5.check(),BX5.check()
X5=EX; ROOM=globals().get('ROOM',[]); _T,_Z0,_ZT=BX5.T,BX5.Z0,BX5.ZT
KILL=('side ply','batten','insulation','side liner','front post','floor ply','floor liner','back ply','back liner','back lamp','dam ','fascia','slat','track','pane','finger','lock','lid ','bay ','mains box','controller','limit stat','dimmer','foot','lamp rail','bracket','lamp box','glass stop','side pane')
LAMP=('socket','PAR30','neck','lens','ceramic heater','cer neck','UVB','LED','guard'); HAB5=[]
_room=set(ROOM)
for o in list(C.objects):
    if o in _room:
        if o.parent is None: o.location.z+=BX5.CAB/1000
        continue
    n=o.name
    if n.startswith(KILL) or (n.startswith(('vent plate','fin')) and (o.location.x>.64 or X5 and o.location.y>.32)): bpy.data.objects.remove(o); continue
    up=.020 if n.startswith('UVB') else .060
    if n.startswith(LAMP): o.location.z+=up+(lam[2]/1000 if n.startswith('guard') else 0)
    elif o.type=='LIGHT':
        if abs(o.location.x)<.6 and abs(o.location.y)<.33 and o.location.z>.55: o.location.z+=.020 if o.location.y>.15 else .060
    elif o.type!='CAMERA' and not n.startswith(('ground','hold')) and o.parent is None: o.location.y+=.006; HAB5.append(o)
SEAL=mat('edge seal',(.012,.011,.010),.5); HOLE5=mat('hole5',(.004,.004,.004),.9)
WAL=noisy('walnut',[(.22,(.14,.066,.032)),(.45,(.28,.148,.074)),(.62,(.39,.222,.118)),(.80,(.50,.31,.175))],5,(.30,5,7),.40,.10,.0005,distort=1.1)
WALY=noisy('walnut y',[(.22,(.14,.066,.032)),(.45,(.28,.148,.074)),(.62,(.39,.222,.118)),(.80,(.50,.31,.175))],5,(5,.30,7),.40,.10,.0005,distort=1.1)
_O=lambda p:p if X5 else (0,0,0)
def fillets(name,x0,x1,y0,y1,z0,z1,r,off):     # rounds the four corners of the window in the left side
    for cy_,cz,sy,sz in((y0,z0,1,1),(y1,z0,-1,1),(y1,z1,-1,-1),(y0,z1,1,-1)):
        pr=[(cy_,cz)]+[(cy_+sy*r*(1-math.sin(t)),cz+sz*r*(1-math.cos(t))) for t in[math.pi/2*i/20 for i in range(21)]]; n=len(pr)
        vs=[((x+off[0])/1000,(a+off[1])/1000,(b+off[2])/1000) for x in(x0,x1) for a,b in pr]
        fs=[(j,i,i+1) for j in(0,) for i in range(1,n-1)]+[(n,n+i+1,n+i) for i in range(1,n-1)]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
        me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        o=obj(name,me,FILM); o['off']=[float(v) for v in off]; o.data.materials.append(SEAL)
        for f in o.data.polygons:
            if abs(f.normal[0])<.5: f.material_index=1
def board(name,k,off,bev=1.0,hole=None):
    ks=[k]
    if hole: y0,y1,z0,z1=hole; ks=[(*k[:2],k[2],k[3],k[4],z0),(*k[:2],k[2],k[3],z1,k[5]),(*k[:2],k[2],y0,z0,z1),(*k[:2],y1,k[3],z0,z1)]; bev=0
    for q in ks:
        o=box(name,*q,FILM,bev,off); o.data.materials.append(SEAL); ex=[q[1]-q[0],q[3]-q[2],q[5]-q[4]] if not hole else [1,9,9]; ax=ex.index(min(ex))
        for f in o.data.polygons:
            if abs(f.normal[ax])<.5: f.material_index=1
for m_,n,g,k,off in BX5.P:
    off=_O(off)
    if n=='Left side' and BX5.WR: fillets('shell '+n,k[0],k[1],BX5.WY0,BX5.WY1,BX5.ZD,BX5.ZC,BX5.WR,off)
    if m_=='betonplex': board('base' if g=='base' else 'shell '+n,k,off,.5 if g=='base' else 1.0,(BX5.WY0,BX5.WY1,BX5.ZD,BX5.ZC) if n=='Left side' else None)
    elif m_=='strip 27': box('inside strip '+g+' '+n,*k,PINE if X5 else SEAL,.6,off)
    elif m_=='walnut':                       # 45 degree cuts at the front corners
        o=box('walnut strip '+g,*k,WAL if g=='front' else WALY,.6,off)
        for w in o.data.vertices:
            if g=='front':
                if w.co.y>0: w.co.x-=math.copysign(BX5.STR/1000,w.co.x)
            elif (w.co.x>0)==(g=='left') and w.co.y<0: w.co.y+=BX5.STR/1000
    elif m_=='calcium silicate': box('heat plate',*k,CALM,.4,off)
    elif m_=='track': box('track',*k,BLK,.5,off)
    elif n=='Left pane': box('side pane',*k,GLASSM,0,off)
    else:
        box('pane',*k,GLASSM,0,off); e0=k[1]-1 if k[0]<-100 else k[0]; box('pane edge',e0,e0+1,k[2],k[3],BX5.ZD+9,BX5.ZC-15,GEDGE,0,off)
for x,y in((-45,BX5.YF+.5),(BX5.XR-60,BX5.YF+11.5)): cyl('finger pull',x,430,y,y+2.5,15,STEEL,axis='y',off=_O((0,-640,0)))
for y,z,d in BX5.AIR: cyl('ring',y,z,BX5.HL-11,BX5.HL-7,d/2+8,BLK,axis='x',off=_O((430,0,0))); cyl('hole',y,z,BX5.HL-7.6,BX5.HL-6.6,d/2-1,HOLE5,axis='x',off=_O((430,0,0)))
for x in(-540,-40): box('spacer',x-15,x+15,UVB_Y-20,UVB_Y+20,BX5.ZT-_T-49,BX5.ZT-_T-6,ALU,.5,lam)
if X5:                                       # fan on the back board
    _f=BX5.FAN; box('fan',_f[0]-40,_f[0]+40,BX5.HD,BX5.HD+25,_f[1]-40,_f[1]+40,BLK,2,(0,390,0))
GLOW2=emit('halo',(1,.60,.27),10); GLOW3=emit('base glow',(1,.60,.27),10)
if not X5:
    for a in((-605,605,_ZT-50,_ZT-40),(-610,-600,_Z0+60,_ZT-45),(600,610,_Z0+60,_ZT-45)): box('halo',a[0],a[1],BX5.HD+1,BX5.HD+5,a[2],a[3],GLOW2,0)
    box('base glow',-585,585,-244,-240.5,_Z0-9,_Z0-3,GLOW3,0); box('base glow',-594,-590.5,-235,235,_Z0-9,_Z0-3,GLOW3,0)
def halo(v): GLOW2.node_tree.nodes['Emission'].inputs[1].default_value=v; GLOW3.node_tree.nodes['Emission'].inputs[1].default_value=v*.6
for i,(x,z,h,st) in enumerate([(310,600,170,9),(410,585,230,11),(500,600,190,10),(585,575,240,11)]): shrub(x,YI-46,z,h,st,24,140+i,1.55)
for i,(y,z,h) in enumerate([(140,590,200),(50,600,170)]): shrub(XI-50,y,z,h,9,22,160+i,1.55)
bpy.context.view_layer.update()
