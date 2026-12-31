"""blender -b -P measured.py -- FOLDER samples scale% [views]   Renders for measured pictures, geometry as in build plan version 3.
Then: python measured_labels.py FOLDER OUTDIR"""
import sys,os
HERE=os.path.dirname(os.path.abspath(__file__)); B=sys.argv[sys.argv.index('--')+1:]
OUT_,SMP_,SCL_=os.path.abspath(B[0]),int(B[1]),int(B[2]); VIEWS=B[3:] or ['hero','front','left','right','inside','top']; os.makedirs(OUT_,exist_ok=True)
sys.argv=['x','--','glide',OUT_,str(SMP_),str(SCL_)]
f=open(os.path.join(HERE,'film.py'),encoding='utf8').read(); f=f[:f.index('# ---------------------------------------------------------------- thermal look')]
PATCH='''
R_("from params import *","from params import *\\nLAMP_FACE=610; UVB_Z=701")
R_("(1,-190,30,250,307)","(1,-280,40,249,329)")
R_("-545,-450,545,640","-547,-447,526,626")
R_("Z_DAM+4,Z_CEIL-3,GLASSM","Z_DAM+4,Z_CEIL-11,GLASSM")
R_("Z_FLOOR-LIN,Z_DAM,PIR,.4,e(FR,1.4))","Z_FLOOR-LIN,Z_DAM-30,PIR,.4,e(FR,1.4)); box('dam batten',-XI,XI,-HD+PLY,-HD+PLY+INS,Z_DAM-30,Z_DAM,PINE,.4,e(FR,1.4))")
R_("for x in(-HL+70,0,HL-70):\\n    for y in(-HD+70,HD-70)","for x in(-560,-295,0,295,560):\\n    for y in(-265,0,265)")
R_("box('lamp rail',x-12,x+12,-YI,YI,Z_CAV-6,Z_CAV-3,ALU,.3,lam)","rail(x)")
R_("LAMPS=[(LAMP_X,LAMP_Y)]","""LAMPS=[(LAMP_X,LAMP_Y)]
def rail(x):
    box('lamp rail',x-12.5,x+12.5,-284,284,734,737,ALU,.3,lam); box('lamp rail',x-12.5,x-9.5,-284,284,737,759,ALU,.3,lam)
    for s in(-1,1):
        a,b=sorted((s*287,s*285)); box('bracket',x-10,x+10,a,b,659,734,STEEL,.3,lam); a,b=sorted((s*287,s*247)); box('bracket',x-10,x+10,a,b,732,734,STEEL,.3,lam)
def cage(x,y):
    for i in range(20):
        t=2*math.pi*i/20; c,s=60*math.cos(t),60*math.sin(t); tube('guard',[(x+c,y+s,734),(x+c,y+s,514),(x,y,514)] if i%2 else [(x+c,y+s,734),(x+c,y+s,514)],.9,STEEL)
    for r,z in((60,514),(60,560),(60,606),(60,652),(60,698),(60,732),(38,514),(19,514)): tube('guard',[(x+r*math.cos(2*math.pi*k/48),y+r*math.sin(2*math.pi*k/48),z) for k in range(49)],.9,STEEL)
""")
R_("socket',x,y,z,Z_CAV-6,21","socket',x,y,684,734,23")
R_("guard(LAMP_X-70,LAMP_X+70,LAMP_Y-70,LAMP_Y+70,Z_CEIL+14,608); guard(hx-68,hx+68,hy-68,hy+68,Z_CEIL+14,608)","cage(LAMP_X,LAMP_Y); cage(hx,hy)")
R_("LAMP_FACE+5,LAMP_FACE+55,52","629,677,37"); R_("math",  "math") if False else None
R_("LAMP_FACE+55,LAMP_FACE+85,18","677,690,13")
R_("-575,15,UVB_Y-34,UVB_Y+34,UVB_Z+12,UVB_Z+40","-575,-5,UVB_Y-30,UVB_Y+30,UVB_Z+9,734")
R_("-555,-6,8,emit('uvb'","-565,-15,8,emit('uvb'")
R_("-570,280,-215,-185,UVB_Z+22,UVB_Z+40","-285,285,-225,-175,704,734")
R_("-565,275,-209,-191,UVB_Z+20,UVB_Z+22","-275,275,-218,-182,702,704")
R_("light('AREA',-145,-200,UVB_Z+16,4.6,(1,.96,.90),.88,.03)","light('AREA',0,-200,699,4.6,(1,.96,.90),.55,.03)")
R_("if CAN or EX:\\n    box('mains box'","if True:\\n    box('mains box'")
R_("    room(); bg.inputs","    _b=set(C.objects); room(); ROOM=[o for o in C.objects if o not in _b]; bg.inputs")
'''
k="__file__=os.path.join(HERE,'build.py')"; assert f.count(k)==1
exec(compile(f.replace(k,PATCH+k),'film.py','exec'))
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=SMP_; cy.use_denoising=True; cy.max_bounces=9; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
cy.device='GPU'; cy.denoiser='OPENIMAGEDENOISE'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
from bpy_extras.object_utils import world_to_camera_view as w2c
sit(1); c.dof.use_dof=False; cam.rotation_mode='QUATERNION'
sys.path.insert(0,HERE); import measured_dims as MD
ORT=dict(front=((0,-5000,390),1.72),left=((-5000,0,390),1.30),right=((5000,0,390),1.30),inside=((0,-5000,415),1.72),top=((0,0,5000),1.72))
FRONT=('dam','fascia','slat','track','pane','finger','lock','front post')
sun=light('AREA',-2200,-3200,2600,0,(1,.98,.95),2.2,2.2); sun.rotation_euler=(V3((0,0,350))-V3((-2200,-3200,2600))).to_track_quat('-Z','Y').to_euler()
sun2=light('AREA',2600,-2600,2400,0,(1,.98,.95),2.2,2.2); sun2.rotation_euler=(V3((0,0,350))-V3((2600,-2600,2400))).to_track_quat('-Z','Y').to_euler()
hm=bpy.data.materials.new('holdout'); hm.use_nodes=True; hm.node_tree.nodes.clear(); _o=hm.node_tree.nodes.new('ShaderNodeOutputMaterial'); _h=hm.node_tree.nodes.new('ShaderNodeHoldout'); hm.node_tree.links.new(_h.outputs[0],_o.inputs[0])
HO=box('hold',-900,900,HD+8,HD+420,20,1100,hm,0)          # wall plants are drawn into the back wall; hide what sticks out behind
HO.visible_diffuse=HO.visible_glossy=HO.visible_shadow=HO.visible_transmission=False
for v in VIEWS:
    for o in C.objects: o.hide_render=False
    HO.hide_render=v not in('left','right','top')
    st=v!='hero'
    for o in ROOM: o.hide_render=st
    S.render.film_transparent=st
    S.render.resolution_x,S.render.resolution_y=(3200,2000) if v=='hero' else (3200,2200) if v in('front','inside','top') else (2600,2200); S.render.resolution_percentage=SCL_
    if not st:
        lamps(room=.62,world=.7); sun.data.energy=sun2.data.energy=0; S.view_settings.exposure=.5; c.type='PERSP'; look((-1480,-2560,1010),(40,0,395),40,16); c.dof.use_dof=False
    else:
        lamps(room=0,world=0); bg.inputs[0].default_value=(.95,.97,1,1); bg.inputs[1].default_value=.55; sun.data.energy=60 if v!='right' else 15; sun2.data.energy=25 if v!='right' else 70; S.view_settings.exposure=.25
        if v=='inside':
            sun.data.energy,sun2.data.energy=14,8; bg.inputs[1].default_value=.35
            for o in C.objects:
                if o.name.startswith(FRONT): o.hide_render=True
        if v=='top':
            for o in C.objects:
                if o.name.startswith(('lid ply','lid liner')): o.hide_render=True
        loc,sc=ORT[v]; c.type='ORTHO'; c.ortho_scale=sc; cam.location=V3(loc)/1000
        cam.rotation_quaternion=V3((0,0,-1)).to_track_quat('-Z','Y') if v=='top' else (V3((0,0,loc[2]))-V3(loc)).to_track_quat('-Z','Y')
    bpy.context.view_layer.update(); W_,H_=S.render.resolution_x,S.render.resolution_y; pts={}
    for d in MD.D[v]:
        for p in d['p']: q=w2c(S,cam,V3(p)/1000); pts[repr(tuple(p))]=(q.x*W_*SCL_/100,(1-q.y)*H_*SCL_/100)
    json.dump(pts,open(os.path.join(OUT_,v+'.json'),'w')); S.render.filepath=os.path.join(OUT_,v+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED',v,flush=True)
