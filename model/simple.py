"""blender -b -P simple.py -- FOLDER samples scale% [hero vents parts]   Simple version: single skin of 18 mm board, no battens, no lamp box, no side window.
Outside 1240 x 650 x 780, standing flat on the cabinet. Scene z = 39 is the underside of the box."""
import os,sys
HERE_=os.path.dirname(os.path.abspath(__file__)); src=open(os.path.join(HERE_,'measured.py'),encoding='utf8').read()
src=src[:src.index('for v in VIEWS:')]
src=src.replace('UVB_Z=701")','UVB_Z=701; WALL=20; XI,YI=602,307")',1); assert 'XI,YI=602,307' in src
VW=sys.argv[sys.argv.index('--')+4:] or ['hero','vents','parts']; sys.argv=sys.argv[:sys.argv.index('--')+4]
exec(compile(src,os.path.join(HERE_,'measured.py'),'exec'))
Z0,T,ZT=39,18,39+780
KILL=('side ply','batten','insulation','side liner','front post','floor ply','floor liner','back ply','back liner','back lamp','dam ','fascia','slat','track','pane','finger','lock','lid ','bay ','mains box','controller','limit stat','dimmer','foot','lamp rail','bracket','lamp box','glass stop','side pane')
LAMP=('socket','PAR30','neck','lens','ceramic heater','cer neck','UVB','LED','guard')
room_=set(ROOM); HAB=[]; LMP=[]
for o in list(C.objects):
    if o in room_: 
        if o.parent is None: o.location.z+=Z0/1000
        continue
    n=o.name
    if n.startswith(KILL) or (n.startswith(('vent plate','fin')) and o.location.x>(HL-8)/1000): bpy.data.objects.remove(o); continue
    if n.startswith(LAMP): o.location.z+=.060; LMP.append(o)
    elif o.type=='LIGHT':
        if abs(o.location.x)<.6 and abs(o.location.y)<.33 and o.location.z>.55: o.location.z+=.060
    elif o.type!='CAMERA' and o is not HO: HAB.append(o)
PAN={}
def P_(k,*a,off=(0,0,0)): PAN[k]=[panel(k+' ply',*a,None,1.0)]; PAN[k][0]['off']=off
P_('bottom',-HL,HL,-HD,HD,Z0,Z0+T,off=(0,0,-170)); P_('top',-HL,HL,-HD,HD,ZT-T,ZT,off=(0,0,300))
P_('left',-HL,-HL+T,-HD,HD,Z0+T,ZT-T,off=(-330,0,0)); P_('right',HL-T,HL,-HD,HD,Z0+T,ZT-T,off=(330,0,0))
P_('back',-HL+T,HL-T,HD-T,HD,Z0+T,ZT-T,off=(0,330,0))
P_('front low',-HL+T,HL-T,-HD,-HD+T,Z0+T,Z_DAM,off=(0,-330,0)); P_('front high',-HL+T,HL-T,-HD,-HD+T,Z_CEIL,ZT-T,off=(0,-330,0))
gl=[]; tr=[box('track',-HL+T,HL-T,-HD,-HD+23,Z_DAM,Z_DAM+9,BLK,.5),box('track',-HL+T,HL-T,-HD,-HD+23,Z_CEIL-15,Z_CEIL,BLK,.5)]
for x0,x1,y in((-HL+T,20,-HD+3),(-20,HL-T,-HD+14)):
    gl.append(box('pane',x0,x1,y,y+6,Z_DAM+3,Z_CEIL-7,GLASSM,0)); e0=x1-1 if x0<-100 else x0; gl.append(box('pane edge',e0,e0+1,y,y+6,Z_DAM+9,Z_CEIL-15,GEDGE,0))
for x,y in((-45,-HD+.5),(HL-T-60,-HD+11.5)): gl.append(cyl('finger pull',x,430,y,y+2.5,15,STEEL,axis='y'))
for o in tr+gl: o['off']=(0,-700,0) if o in gl else (0,-330,0)
rv=[]
HOLE=mat('hole',(.004,.004,.004),.9)
for y in(-248,-163,-78,7):
    rv+=[cyl('ring',y,289,HL-1,HL+3,44,BLK,axis='x'),cyl('hole',y,289,HL+2.4,HL+3.4,37,HOLE,axis='x')]
    for i in range(-3,4):
        for j in range(-3,4):
            if i*i+j*j<11: rv.append(cyl('dot',y+i*9.5,289+j*9.5,HL+3,HL+3.7,2.6,STEEL,seg=12,axis='x'))
for o in rv: o['off']=(330,0,0)
plate=box('lamp plate',-HL+T,300,-YI,HD-T,ZT-T-6,ZT-T,CALM,.4); plate['off']=(0,0,150)
from mathutils import Vector as Vc
sun.visible_glossy=sun2.visible_glossy=False
for v in VW:
    parts=v=='parts'
    for o in C.objects: o.hide_render=False
    HO.hide_render=True
    for o in ROOM: o.hide_render=v!='hero'
    S.render.film_transparent=v!='hero'; S.render.resolution_x,S.render.resolution_y=3200,2000; S.render.resolution_percentage=SCL_
    if parts:
        for o in HAB+LMP: o.hide_render=True
        for o in C.objects:
            if o.name.startswith(('vent plate','fin')): o.hide_render=True
            if 'off' in o: o.location+=Vc(o['off'])/1000
    c.type='PERSP'; c.dof.use_dof=False
    if v=='hero': lamps(room=.62,world=.7); sun.data.energy=sun2.data.energy=0; S.view_settings.exposure=.5; look((-1480,-2560,1049),(40,0,434),40,16)
    elif v=='vents': lamps(room=0,world=0); bg.inputs[0].default_value=(.95,.97,1,1); bg.inputs[1].default_value=.55; sun.data.energy=45; sun2.data.energy=70; S.view_settings.exposure=.3; look((2150,-2750,1150),(0,0,405),52,16)
    else: lamps(sp=0,uv=0,led=0,room=0,world=0); bg.inputs[0].default_value=(.95,.97,1,1); bg.inputs[1].default_value=.9; sun.data.energy=110; sun2.data.energy=140; S.view_settings.exposure=.55; look((2500,-3700,2250),(0,-90,450),50,16)
    c.dof.use_dof=False; bpy.context.view_layer.update()
    pts={}
    for k,p in dict(top=(300,-200,ZT+300),bottom=(560,-320,Z0-161),left=(-HL-330,0,600),right=(HL+330,200,560),back=(-250,HD+312,720),low=(350,-HD-330,140),high=(-420,-HD-330,730),glass=(-330,-HD-700,430),vents=(HL+333,-163,289),plate=(-300,-300,ZT-T-6+150)).items():
        q=w2c(S,cam,Vc(p)/1000); pts[k]=(q.x*3200,(1-q.y)*2000)
    json.dump(pts,open(os.path.join(OUT_,'s-'+v+'.json'),'w')); S.render.filepath=os.path.join(OUT_,'s-'+v+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED',v,flush=True)
    if parts:
        for o in C.objects:
            if 'off' in o: o.location-=Vc(o['off'])/1000
