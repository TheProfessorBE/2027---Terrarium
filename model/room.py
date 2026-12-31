# The user's room, exec'd inside build.py. Sized from a photo: printer 492 wide as scale, shelf 1200 above the cabinet top (given).
import numpy as np
CX0,CX1,CH=-660,1340,830          # cabinet left/right end and height (estimates)
SHELF=1200; PRX=808               # shelf underside above cabinet top; printer's left side
WY=HD+WALL_GAP                    # wall face
def paper():
    W_,H_=960,768; X,Y=np.meshgrid(np.arange(W_),np.arange(H_)); cw,ch=120,64; r=Y//ch; fx=(X%cw)/cw; fy=np.abs((Y%ch)/ch-.5)*2; tri=fy<1-fx      # triangles pointing right on white
    pal=np.array([(.33,.40,.55),(.42,.60,.56),(.80,.80,.76),(.36,.42,.58),(.50,.62,.34),(.60,.68,.74),(.74,.52,.34),(.44,.60,.58)]); c=X//cw; k=(c*3+r*5+(r//3)*2)%8
    a_=np.where(tri[...,None],pal[k],np.array((.80,.80,.77))); im=bpy.data.images.new('paper',W_,H_,float_buffer=True,is_data=True); px=np.ones((H_,W_,4),np.float32); px[...,:3]=a_; im.pixels.foreach_set(px.ravel()); im.update()
    m=mat('wallpaper',(1,1,1),.9); nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cx=nt.nodes.new('ShaderNodeCombineXYZ'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/.64,1/.54,1); t=nt.nodes.new('ShaderNodeTexImage'); t.image=im
    L_=nt.links.new; L_(tc.outputs['Object'],sx.inputs[0]); L_(sx.outputs[0],cx.inputs[0]); L_(sx.outputs[2],cx.inputs[1]); L_(cx.outputs[0],mp.inputs[0]); L_(mp.outputs[0],t.inputs[0]); L_(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); return m
def tiles():
    m=noisy('tiles',[(.3,(.30,.28,.25)),(.7,(.46,.44,.40))],7,rough=.45,bump=.1); nt=m.node_tree; b=nt.nodes['Principled BSDF']; src=b.inputs['Base Color'].links[0].from_socket
    br=nt.nodes.new('ShaderNodeTexBrick'); br.offset=0; br.inputs['Scale'].default_value=1; br.inputs['Brick Width'].default_value=.33; br.inputs['Row Height'].default_value=.33; br.inputs['Mortar Size'].default_value=.004; br.inputs['Mortar'].default_value=(.16,.15,.14,1); tc=nt.nodes.new('ShaderNodeTexCoord')
    nt.links.new(tc.outputs['Object'],br.inputs['Vector']); nt.links.new(src,br.inputs['Color1']); nt.links.new(src,br.inputs['Color2']); nt.links.new(br.outputs['Color'],b.inputs['Base Color']); return m
def room():
    zf=-CH; O_=[(.25,(.36,.215,.115)),(.5,(.47,.30,.17)),(.75,(.56,.375,.225))]
    ox=noisy('cab x',O_,9,(.35,6,6),.55,.25,.0008,distort=.4); oz=noisy('cab z',O_,9,(6,6,.35),.55,.25,.0008,distort=.4); od=noisy('cab door',[(p,tuple(v*k for v,k in zip(c,(1.08,1.0,.98)))) for p,c in O_],9,(6,6,.35),.55,.3,.0008,distort=.4); RED=noisy('window wood',[(.3,(.060,.022,.014)),(.7,(.115,.042,.026))],8,(5,5,.4),.45,.1,.0005)
    w=box('wall',-3500,1420,WY,WY+100,zf,2300,paper(),0); w.location.z=.735
    box('room floor',-3500,3500,-4500,WY,zf-50,zf,tiles(),0)
    wh=mat('ceiling',(.72,.72,.70),.8); c=box('ceiling',-3600,1600,-4500,WY+50,1960,1990,wh,0); c.rotation_euler=(0,math.radians(5.5),0)
    # cabinet: thick top, three posts, 4 drawers over 4 doors; battens carry the box behind it
    F=-HD; B=F+500; mid=(CX0+CX1)/2; P=85
    box('cab top',CX0,CX1,F,B,-75,0,ox,3)
    for x in(CX0,mid-P/2,CX1-P):
        for y0,y1 in((F,F+P),(B-P,B)): box('post',x,x+P,y0,y1,zf,-75,oz,3)
    box('carcass',CX0+15,CX1-15,F+14,B-4,-720,-75,oz,1)
    for z0,z1 in((-95,0),(-420,-325)): box('batten spacer',CX0+10,CX1-10,B+1,HD,z0,z1,PINE,1)
    for a_,b_ in((CX0+P,mid-P/2),(mid+P/2,CX1-P)):
        h_=(b_-a_)/2
        for i in(0,1):
            u,v=a_+i*h_+3,a_+(i+1)*h_-3; box('drawer',u,v,F+4,F+15,-238,-80,ox,2); box('door',u,v,F+4,F+15,-715,-244,od,2); m=(u+v)/2
            tube('handle',[(m-62,F+4,-160),(m-62,F-20,-160),(m+62,F-20,-160),(m+62,F+4,-160)],4,STEEL); hx_=v-32 if i==0 else u+32; tube('handle',[(hx_,F+4,-540),(hx_,F-20,-540),(hx_,F-20,-400),(hx_,F+4,-400)],4,STEEL)
    # wall shelf, light under it, baskets
    box('wall shelf',-760,1330,WY-280,WY,SHELF,SHELF+20,PINE,1); box('shelf light',-560,1200,WY-120,WY-85,SHELF-26,SHELF,WHITE,4)
    BK_=mat('basket',(.022,.022,.025),.55)
    for i in range(6):
        x=-105+i*237; bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts: s=1 if v.co.z>0 else .87; v.co=Vector((v.co.x*.226*s,v.co.y*.262*s,v.co.z*.215))
        me=bpy.data.meshes.new('basket'); bm.to_mesh(me); bm.free(); o=obj('basket',me,BK_); o.location=((x+113)/1000,(WY-145)/1000,(SHELF+128)/1000); b_=o.modifiers.new('b','BEVEL'); b_.width=.012; b_.segments=3
        box('basket rim',x-2,x+228,WY-279,WY-12,SHELF+226,SHELF+238,BK_,4); box('basket grip',x+75,x+151,WY-281.5,WY-277,SHELF+186,SHELF+204,mat('grip',(.24,.24,.23),.7),6)
        for r_ in range(9):
            for k in range(17): box('hole',x+20+k*11.4,x+26+k*11.4,WY-276.5+(9-r_)*1.55,WY-274+(9-r_)*1.55,SHELF+38+r_*15,SHELF+47+r_*15,mat('hole',(.004,.004,.004),1) if (r_,k,i)==(0,0,0) else bpy.data.materials['hole'],0)
    box('white box',-400,-245,WY-230,WY-70,SHELF+20,SHELF+125,WHITE,5); cyl('roll',-470,SHELF+68,WY-220,WY-120,48,WHITE,axis='y') if False else cyl('roll',-480,WY-150,SHELF+20,SHELF+120,46,WHITE)
    # 3D printer with its filament unit, moved to the right-hand end
    G=mat('printer grey',(.50,.51,.53),.35,.4); K_=mat('printer black',(.012,.012,.014),.18); x0,x1,y0,y1=PRX,PRX+492,-300,214
    box('printer',x0+14,x1-14,y0+8,y1,8,626,mat('printer body',(.05,.05,.055),.5),6)
    for u,v in((x0,x0+36),(x1-36,x1)): box('printer pillar',u,v,y0,y1-6,6,622,G,14)
    box('printer front',x0+37,x1-37,y0+2,y0+10,20,528,K_,4); box('printer head',x0+37,x1-37,y0+1,y0+10,532,616,mat('printer panel',(.03,.03,.034),.4),3); box('printer window',x0+62,x1-62,y0+.6,y0+2.2,290,500,mat('window glow',(.045,.05,.055),.12),6)
    box('plate',x0+75,x1-75,y0-.6,y0+.8,322,330,mat('plate',(.30,.30,.30),.4),1); box('printer light',x0+75,x1-75,y0-.4,y0+.8,484,488,emit('printer led',(.85,.93,1),1.6),0)
    a0,a1=x0+60,x1-60; box('spool unit',a0,a1,-170,110,630,745,mat('ams',(.045,.045,.05),.45),12); box('spool lid',a0+6,a1-6,-164,104,746,850,mat('smoke',(.035,.037,.04),.12),22)
    for k in range(4): box('spool slot',a0+34+k*80,a0+66+k*80,-176,-169,655,725,mat('slot',(.22,.23,.24),.4),5)
    # window side: dark red timber, daylight, blind
    out=emit('outside',(.78,.87,1),1.1)
    for y0,y1 in((WY-110,WY),(-560,-470),(-1500,-1410),(-2500,-2410)): box('window post',1400,1480,y0,y1,zf,1700,RED,3)
    box('sill wall',1410,1480,-2500,WY,zf,-60,RED,2); box('window head',1396,1480,-2500,WY,1230,1700,RED,3)
    for o in(box('outside',1500,1510,-2500,WY,-60,1240,out,0),box('blind',1385,1390,-1400,-480,420,1250,mat('blind',(.74,.72,.66),.9),0)): o.visible_glossy=False
