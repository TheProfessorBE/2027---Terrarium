"""blender -b -P measured5.py -- FOLDER samples scale% [hero front left right back inside]   Renders of the 1300 x 600 x 800 box for measured pictures.
Then: python measured5_labels.py FOLDER OUTDIR"""
import os,sys
H5=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H5)
A5=sys.argv[sys.argv.index('--')+1:]; OUT5=os.path.abspath(A5[0]); V5=A5[3:] or ['hero','front','left','right','back','inside']; os.makedirs(OUT5,exist_ok=True)
import film5
sys.argv=['x','--','glide',OUT5,A5[1],A5[2]]
f=film5.film_text(); f=f[:f.index('# ---------------------------------------------------------------- thermal look')]
exec(compile(f,os.path.join(H5,'film.py'),'exec'))
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=int(A5[1]); cy.use_denoising=True; cy.max_bounces=9; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
cy.device='GPU'; cy.denoiser='OPENIMAGEDENOISE'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'
from bpy_extras.object_utils import world_to_camera_view as w2c
import measured5_dims as MD
sit(1); c.dof.use_dof=False
def sl(x,y,z): a=light('AREA',x,y,z,0,(1,.98,.95),2.2,2.2); a.rotation_euler=(V3((0,0,350))-V3((x,y,z))).to_track_quat('-Z','Y').to_euler(); return a
SL=[sl(-2200,-3200,2600),sl(2600,-2600,2400),sl(900,3400,2400)]
hm=bpy.data.materials.new('holdout'); hm.use_nodes=True; hm.node_tree.nodes.clear(); _o=hm.node_tree.nodes.new('ShaderNodeOutputMaterial'); _h=hm.node_tree.nodes.new('ShaderNodeHoldout'); hm.node_tree.links.new(_h.outputs[0],_o.inputs[0])
HO=box('hold',-900,900,301,720,10,1100,hm,0); HO.visible_diffuse=HO.visible_glossy=HO.visible_shadow=HO.visible_transmission=False     # hides plants that stick out behind
ORT=dict(front=((0,-5000,405),1.78),inside=((0,-5000,405),1.78),back=((0,5000,420),1.78),left=((-5000,0,410),1.32),right=((5000,0,410),1.32))
OFF=dict(inside=('shell Front','walnut','track','pane','finger','inside strip upright Front'))
for v in V5:
    st=v!='hero'
    for o in C.objects: o.hide_render=False
    for o in ROOM: o.hide_render=st
    HO.hide_render=v not in('left','right')
    S.render.film_transparent=st; S.render.resolution_x,S.render.resolution_y=(3200,2000) if not st else (2600,2200) if v in('left','right') else (3200,2200); S.render.resolution_percentage=int(A5[2])
    if not st:
        for a in SL: a.data.energy=0
        lamps(room=.62,world=.7); halo(10); S.view_settings.exposure=.5; c.type='PERSP'; look((-1420,-2950,940),(20,0,940),42,16); c.shift_y=-.175       # level camera with a shifted lens keeps the uprights upright
    else:
        for o in C.objects:
            if o.name.startswith(('halo','base glow',*OFF.get(v,()))) or v=='back' and o.type!='LIGHT' and not o.name.startswith(('shell','walnut','base')): o.hide_render=True
        lamps(room=0,world=0); bg.inputs[0].default_value=(.95,.97,1,1); bg.inputs[1].default_value=.35 if v=='inside' else .55
        for a,e in zip(SL,dict(front=(60,25,0),left=(70,10,20),right=(10,70,20),back=(0,10,90),inside=(14,8,0))[v]): a.data.energy=e
        S.view_settings.exposure=.25; loc,sc=ORT[v]; c.shift_y=0; c.type='ORTHO'; c.ortho_scale=sc; cam.location=V3(loc)/1000; cam.rotation_mode='QUATERNION'; cam.rotation_quaternion=(V3((0,0,loc[2]))-V3(loc)).to_track_quat('-Z','Y')
    c.dof.use_dof=False; bpy.context.view_layer.update(); W_,H_=S.render.resolution_x,S.render.resolution_y; k_=int(A5[2])/100; pts={}
    for d in MD.D[v]:
        for p in d['p']: q=w2c(S,cam,V3(p)/1000); pts[repr(tuple(p))]=(q.x*W_*k_,(1-q.y)*H_*k_)
    json.dump(pts,open(os.path.join(OUT5,v+'.json'),'w')); S.render.filepath=os.path.join(OUT5,v+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED',v,flush=True)
