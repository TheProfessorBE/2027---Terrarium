"""blender -b -P epic.py -- FOLDER samples scale% [evening front day]   Same panels as simple.py, dressed up:
front strips in oiled walnut, edges sealed black, LED strips on the back and under the box, glass side window, hidden base 18 high, trailing plants on the cool side."""
import os,sys
H_=os.path.dirname(os.path.abspath(__file__)); s_=open(os.path.join(H_,'simple.py'),encoding='utf8').read(); s_=s_[:s_.index('from mathutils import Vector as Vc')]
exec(compile(s_,os.path.join(H_,'simple.py'),'exec'))
from mathutils import Vector as Vc
VW=VW if VW!=['hero','vents','parts'] else ['evening','front','day']
WAL=noisy('walnut',[(.22,(.12,.055,.026)),(.45,(.27,.135,.065)),(.62,(.38,.205,.105)),(.80,(.50,.30,.165))],5,(.30,5,7),.36,.10,.0005,distort=1.1)
SEAL=mat('edge seal',(.012,.011,.010),.5)
for k,(o,) in PAN.items():
    if k.startswith('front'): o.data.materials[0]=WAL; o.data.materials[1]=WAL
    else: o.data.materials[1]=SEAL
# side window: one opening in the left panel, pane fixed behind it. Drawn as four flush strips
bpy.data.objects.remove(PAN.pop('left')[0])
for a in((-HD,HD,Z0+T,Z_DAM),(-HD,HD,Z_CEIL,ZT-T),(-HD,WIN_Y0,Z_DAM,Z_CEIL),(WIN_Y1,HD,Z_DAM,Z_CEIL)):
    o=box('side strip',-HL,-HL+T,*a,FILM,0); o.data.materials.append(SEAL)
    for f in o.data.polygons:
        if abs(f.normal.x)<.5: f.material_index=1
box('side pane',-HL+T,-HL+T+6,WIN_Y0-15,WIN_Y1+15,Z_DAM-15,Z_CEIL+15,GLASSM,0)
# hidden base: offcuts of the same board laid flat, 60 back from the edges, LED strip stuck on its front and left
GLOW3=emit('base glow',(1,.60,.27),20)
for a in((-560,560,-265,-165),(-560,560,165,265),(-560,-460,-165,165),(-50,50,-165,165),(460,560,-165,165)): box('base',*a,Z0-T,Z0,SEAL,.4)
box('base glow',-555,555,-269,-265.5,Z0-9,Z0-3,GLOW3,0); box('base glow',-564,-560.5,-260,260,Z0-9,Z0-3,GLOW3,0)
# control box on top, back right, above the cool side: 350 x 240 x 100 from offcuts, lid lifts off, air slots in its right end
bx=(250,600,60,300,ZT,ZT+100)
for n,a in(('front',(bx[0],bx[1],bx[2],bx[2]+T,ZT,ZT+82)),('back',(bx[0],bx[1],bx[3]-T,bx[3],ZT,ZT+82)),('l',(bx[0],bx[0]+T,bx[2]+T,bx[3]-T,ZT,ZT+82)),('r',(bx[1]-T,bx[1],bx[2]+T,bx[3]-T,ZT,ZT+82)),('lid',(bx[0],bx[1],bx[2],bx[3],ZT+82,ZT+100))):
    o=panel('ctl '+n,*a,None,.8)
    o.data.materials[1]=SEAL
    if n=='front': o.data.materials[0]=WAL; o.data.materials[1]=WAL
for i in range(5): box('ctl slot',bx[1]-1,bx[1]+1,110,250,ZT+20+i*11,ZT+25+i*11,HOLE,0)
cyl('ctl led',560,ZT+41,59,60.5,3,emit('ctl led',(.35,1,.45),3),axis='y')
for o in ROOM:
    if o.parent is None: o.location.z-=T/1000
for i,(x,z,h,st) in enumerate([(300,600,170,9),(395,585,230,11),(480,600,190,10),(560,575,240,11)]): shrub(x,YI-52,z,h,st,24,140+i,1.55)
for i,(y,z,h) in enumerate([(150,590,200),(60,600,170)]): shrub(XI-50,y,z,h,9,22,160+i,1.55)
GLOW2=emit('halo',(1,.60,.27),34); hal=[]
for a in((-HL+45,HL-45,ZT-50,ZT-40),(-HL+40,-HL+50,Z0+60,ZT-45),(HL-50,HL-40,Z0+60,ZT-45)): hal.append(box('halo',a[0],a[1],HD+1,HD+5,a[2],a[3],GLOW2,0))
HO.hide_render=True; sun.data.energy=sun2.data.energy=0; S.render.film_transparent=False; c.type='PERSP'
for v in VW:
    S.render.resolution_x,S.render.resolution_y=3200,2000; S.render.resolution_percentage=SCL_
    if v=='day': sun.data.energy=0; lamps(room=.62,world=.7); GLOW2.node_tree.nodes['Emission'].inputs[1].default_value=10; S.view_settings.exposure=.5; look((-1480,-2560,1049),(40,0,434),40,16)
    else:
        lamps(sp=1.7,uv=1.1,led=1.25,room=.07,world=.10,out=.10,outc=(.35,.48,.85),roomc=(.62,.74,1),ledc=(1,.86,.68)); GLOW2.node_tree.nodes['Emission'].inputs[1].default_value=34; S.view_settings.exposure=.55
        sun.data.energy=16; sun.data.color=(1,.88,.74); sun.visible_glossy=False
        if v=='evening': look((-1180,-1950,700),(45,0,432),39,16)
        else: look((-40,-1750,470),(-10,0,430),39,16)
    c.dof.use_dof=False; bpy.context.view_layer.update(); S.render.filepath=os.path.join(OUT_,'e-'+v+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED',v,flush=True)
