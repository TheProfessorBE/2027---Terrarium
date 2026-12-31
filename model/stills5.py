"""blender -b -P stills5.py -- FOLDER samples scale% [evening front day side corner parts frame step1..step8]     Pictures of the 1300 x 600 box.
parts = every panel pulled apart, frame = the inside strips on the bottom, back and right side."""
import os,sys
H5=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H5)
A5=sys.argv[sys.argv.index('--')+1:]; OUT5=os.path.abspath(A5[0]); V5=A5[3:]; os.makedirs(OUT5,exist_ok=True)
import film5
if 'WR' in os.environ: import box5; box5.WR=int(os.environ['WR'])
EXP=any(v[:4] in('part','fram','step') for v in V5); sys.argv=['x','--','explode' if EXP else 'glide',OUT5,A5[1],A5[2]]
f=film5.film_text(); f=f[:f.index('# ---------------------------------------------------------------- thermal look')]
exec(compile(f,os.path.join(H5,'film.py'),'exec'))
S.render.engine='CYCLES'; cy=S.cycles; cy.samples=int(A5[1]); cy.use_denoising=True; cy.max_bounces=9; cy.transparent_max_bounces=24; cy.sample_clamp_indirect=4; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.015
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=d.type=='OPTIX'
cy.device='GPU'; cy.denoiser='OPENIMAGEDENOISE'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.image_settings.file_format='PNG'
S.render.resolution_x,S.render.resolution_y=3200,2000; S.render.resolution_percentage=int(A5[2])
from bpy_extras.object_utils import world_to_camera_view as w2c
if V5==['sizes']:                            # real sizes in the scene, mm
    bpy.context.view_layer.update()
    def bb(*n):
        q=[o.matrix_world@Vector(c_) for o in C.objects if o.name.startswith(n) and o.type=='MESH' for c_ in o.bound_box]; return [(round(min(v[i] for v in q)*1000),round(max(v[i] for v in q)*1000)) for i in range(3)]
    for n in(('cab top',),('post','cab top'),('carcass',),('batten spacer',),('shell','base','walnut strip'),('printer pillar','printer front','printer window','printer'),('wall shelf',),('wall',)): r=bb(*n); print('SIZE',n[0],[b-a for a,b in r],r)
    sys.exit()
if not EXP:
    sit(1); sun=light('AREA',-2200,-3200,2600,0,(1,.88,.74),2.2,2.2); sun.rotation_euler=(V3((0,0,350))-V3((-2200,-3200,2600))).to_track_quat('-Z','Y').to_euler(); sun.visible_glossy=False
for v in V5:
    if v in('side','corner'):           # the side window; set WR=60 in the environment to see it with rounded corners
        sun.data.energy=0; lamps(room=.62,world=.7); halo(14); S.view_settings.exposure=.5; look((-2750,-420,620),(-450,-10,400),46,16) if v=='side' else look((-1900,-1500,700),(-330,-20,390),40,16)
    elif v in('day','front'): sun.data.energy=0; lamps(room=.62,world=.7); halo(10); S.view_settings.exposure=.5; look((340,-3700,560),(340,0,150),40,16) if v=='front' else look((-1300,-2700,900),(230,0,300),37,16)
    elif v=='evening':
        lamps(sp=1.7,uv=1.1,led=1.25,room=.07,world=.10,out=.10,outc=(.35,.48,.85),roomc=(.62,.74,1),ledc=(1,.86,.68)); halo(34); sun.data.energy=20; S.view_settings.exposure=.55
        look((-1020,-2350,760),(210,0,330),34,16)
    else:
        upd(1); S.view_settings.exposure=.05; look((2350,-3900,2150),(20,-80,455),46,16)
        if v[:4]=='step':            # the box growing part by part; what is new in a step hangs a little away from its place
            STEPS=[('shell Bottom','base','inside strip floor'),('shell Back','fan','inside strip upright Back'),('shell Left','walnut strip left','walnut strip right','shell Right','ring','hole','shell Glass','inside strip upright Front'),('shell Front','walnut strip front'),('inside strip top',),('side pane','track','pane','finger'),('shell Top','heat plate','spacer',*LAMP)]
            k_=int(v[4:]); old=sum(STEPS[:k_-1],()); new=STEPS[k_-1]; HB=set(HAB5) if k_>=7 else set()
            for o,off,l0 in OB: o.location=l0-off*(.45 if k_==7 else .62) if o.name.startswith(new) else l0-off
            for o,l0 in GU: o.location=l0-lamv
            for o in C.objects: o.hide_render=o.type!='LIGHT' and not o.name.startswith(('ground',*old,*new)) and o not in HB
            bpy.context.view_layer.update()
            for o in C.objects:
                if o.name.startswith('hole') and abs(o.location.x)<.6: o.hide_render=True
            GR.location.z=GZ+.421-(.33*.38 if k_==1 else 0); S.view_settings.exposure=.15; look((-1650,-2850,1650),(0,0,430),50,16)
        if v=='frame':
            for o in C.objects: o.hide_render=o.type!='LIGHT' and not o.name.startswith(('inside strip','shell Bottom','shell Back','shell Right','ground','base'))
            bpy.context.view_layer.update()
            for o,off,l0 in OB:
                if not o.hide_render: o.location=l0-off
            GR.location.z=GZ+.421; look((-1500,-2500,1500),(20,0,400),44,16)
    c.dof.use_dof=False; bpy.context.view_layer.update()
    if EXP:
        q=[]
        for m_,n,g,k,off in BX5.P: a=w2c(S,cam,V3([(k[2*i]+k[2*i+1])/2+(off[i] if v=='parts' else 0) for i in range(3)])/1000); q.append((m_,n,g,round(a.x,4),round(1-a.y,4)))
        json.dump(q,open(os.path.join(OUT5,v+'.json'),'w'))
    S.render.filepath=os.path.join(OUT5,v+'.png'); bpy.ops.render.render(write_still=True); print('RENDERED',v,flush=True)
