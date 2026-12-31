"""Virgin cork bark tube: thick wall, deep branching fissures between raised plates, crumbly cut ends.
Executed inside habitat.py's namespace, after everything is scattered. The simple 'hollow log' of habitat.py only serves
as the stand-in that leaves and plants are placed against, so the rest of the scene does not move; it is removed here."""
from mathutils.bvhtree import BVHTree
def cork_mat():
    m=mat('cork bark',(1,1,1),.93); nt=m.node_tree; N=nt.nodes.new; lk=nt.links.new; b=nt.nodes['Principled BSDF']; tc=N('ShaderNodeTexCoord').outputs['Object']
    def ns(scale,detail=8,rough=.6,dist=0):
        n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail; n.inputs['Roughness'].default_value=rough; n.inputs['Distortion'].default_value=dist; lk(tc,n.inputs['Vector']); return n.outputs['Fac']
    def at(name): a=N('ShaderNodeAttribute'); a.attribute_name=name; return a.outputs['Fac']
    def mixc(f,a,c,mode='MIX'):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode
        if hasattr(f,'node'): lk(f,x.inputs[0])
        else: x.inputs[0].default_value=f
        for i,v in((6,a),(7,c)):
            if hasattr(v,'node'): lk(v,x.inputs[i])
            else: x.inputs[i].default_value=(*v,1)
        return x.outputs[2]
    top=ramp(nt,ns(26,10,.68,.4),[(.30,(.085,.050,.030)),(.46,(.165,.108,.068)),(.60,(.255,.185,.128)),(.76,(.36,.295,.225))])
    top=mixc(ramp(nt,ns(14,6),[(.56,(0,0,0)),(.72,(.30,)*3)]),top,(.20,.225,.14))                                    # a little dry lichen
    deep=ramp(nt,ns(60,6),[(.35,(.022,.010,.006)),(.65,(.085,.038,.018))])
    col=mixc(ramp(nt,at('cav'),[(.10,(0,0,0)),(.62,(1,1,1))]),top,deep)
    cork=ramp(nt,ns(95,10,.7,.6),[(.30,(.10,.046,.021)),(.45,(.215,.112,.055)),(.68,(.34,.195,.102))])                  # freshly broken cork
    pores=ramp(nt,ns(260,3,.6,1.0),[(.33,(.28,.20,.16)),(.44,(1,1,1))]); cork=mixc(.9,cork,pores,'MULTIPLY')
    inner=ramp(nt,ns(48,9,.65,.8),[(.32,(.075,.034,.017)),(.55,(.20,.10,.052)),(.74,(.33,.19,.105))])
    col=mixc(at('inn'),col,inner); col=mixc(at('cut'),col,cork)
    g=N('ShaderNodeNewGeometry'); col=mixc(.8,col,ramp(nt,g.outputs['Pointiness'],[(.43,(.55,.50,.47)),(.50,(.97,.97,.97)),(.60,(1.12,1.10,1.06))]),'MULTIPLY')
    lk(col,b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value=.22
    b1=N('ShaderNodeBump'); b1.inputs['Strength'].default_value=.8; b1.inputs['Distance'].default_value=.0011; lk(ns(170,8,.72,.5),b1.inputs['Height'])
    b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.55; b2.inputs['Distance'].default_value=.0004; lk(ns(620,4,.7),b2.inputs['Height']); lk(b1.outputs[0],b2.inputs['Normal']); lk(b2.outputs[0],b.inputs['Normal']); return m
def cork_tube(pts,rad,seed,rough,leaves):
    P=[V((p[0]*FX,p[1]*FY,p[2])) for p in pts]; n=len(P); cr=[]; ds=1.15; seg=440; nz=noise.noise
    def cat(i,t):
        a,b_,c,d=(P[max(0,min(n-1,i+k))] for k in(-1,0,1,2)); return .5*((2*b_)+(c-a)*t+(2*a-5*b_+4*c-d)*t*t+(3*b_-a-3*c+d)*t**3)
    for i in range(n-1):
        m_=max(2,int((P[i+1]-P[i]).length/ds))
        for k in range(m_): cr.append((cat(i,k/m_),rad[i]+(rad[i+1]-rad[i])*k/m_))
    cr.append((P[-1],rad[-1])); up=V((.13,.21,1)).normalized(); FR_=[]; s=0
    for i,(c,r_) in enumerate(cr):
        if i: s+=(c-cr[i-1][0]).length
        T_=(cr[min(i+1,len(cr)-1)][0]-cr[max(i-1,0)][0]).normalized(); a=(up-T_*up.dot(T_)).normalized(); up=a; FR_.append((c,r_,T_,a,T_.cross(a),s))
    L=s
    def shape(tw,s,r_):          # outer radius, groove depth 0..1, wall thickness
        q=V((math.cos(tw),math.sin(tw),0)); s_=s*.001
        k=1+rough*(.20*nz(q*1.1+V((seed,0,s_*7)))+.15*nz(q*2.6+V((seed,3,s_*12)))); k0=k; k-=rough*(.13*max(0,.32-abs(nz(q*3.4+V((seed,7,s_*2.6)))))/.32)
        p=q*r_; w=V((nz(p*.045+V((3,0,s*.02))),nz(p*.045+V((9,4,s*.02))),0))*7+V((nz(p*.13+V((1,7,s*.05))),nz(p*.13+V((5,2,s*.05))),0))*2.2
        c1=V(((p.x+w.x)/19,(p.y+w.y)/19,(s+w.x*2.6)/82+seed)); d,pt=noise.voronoi(c1); e1=d[1]-d[0]; wd=.12+.07*nz(p*.03+V((0,8,s*.012)))
        g1=1-sst(0,max(.06,wd)*1.5,e1); cell=nz(V(pt[0])*3.7)
        d2,_=noise.voronoi(V(((p.x+w.y*1.5)/7.5,(p.y+w.x*1.5)/8.5,s/30+seed*2))); g2=1-sst(0,.15,d2[1]-d2[0])
        f=fbm(V((p.x,p.y,s*.55))*.11+V((seed,0,0)),4); fine=fbm(V((p.x,p.y,s*.8))*.42,3)
        z_=sst(0,15,min(s,L-s)); e_=.34+.5*max(0,nz(q*3.1+V((seed,6,s*.02))))*(1-z_)+.66*z_      # calmer towards the cut ends, with only a few real notches
        g=min(1,g1*(.78+.3*f)); hgt=1.5*cell*e_+1.1*f+.55*fine-7.5*max(0,g)*min(1,e_)-1.3*g2*(1-g1)*z_
        return r_*k-1.2+hgt,max(0,min(1,g+.42*g2*(1-g))),18.0+4.0*nz(q*1.7+V((seed+5,2,s_*8))),r_*k0
    bm=bmesh.new(); lay=[bm.verts.layers.float.new(x) for x in('cav','cut','inn')]; EN={}
    def chip(end,j,th): # irregular broken outline of each mouth
        if (end,j) not in EN:
            q=V((math.cos(th),math.sin(th),0)); a=6*nz(q*1.6+V((seed,end*9,0)))+4.5*nz(q*4.2+V((seed,end*9,1)))+1.3*nz(q*11+V((seed,end*9,2)))+.35*nz(q*27+V((seed,end*9,3)))
            EN[end,j]=a-5*max(0,nz(q*6+V((seed,end*9,5)))-.25)/.5
        return EN[end,j]
    def vert(fr,j,rr,off,vals):
        c,r_,T_,a,b_,s=fr; th=2*math.pi*j/seg; v=bm.verts.new((c+(a*math.cos(th)+b_*math.sin(th))*rr+T_*off)/1000)
        for l,x in zip(lay,vals): v[l]=x
        return v
    def slide(s,j,th): return -chip(0,j,th)*(1-sst(0,16,s))+chip(1,j,th)*(1-sst(0,16,L-s))
    SH=[[shape(2*math.pi*j/seg+fr[5]*.0022,fr[5],fr[1]) for j in range(seg)] for fr in FR_]
    def inner(i,j):
        fr=FR_[i]; ro,g,t,base=SH[i][j]; th=2*math.pi*j/seg; q=V((math.cos(th),math.sin(th),0))*fr[1]; return min(base-t+1.1*fbm(V((q.x*.09,q.y*.09,fr[5]*.014)),3)+.4*nz(V((q.x*.5,q.y*.5,fr[5]*.05))),ro-2.0)
    rows=[]; last=len(FR_)-1
    for i in range(last,-1,-2): rows.append([vert(FR_[i],j,inner(i,j),slide(FR_[i][5],j,2*math.pi*j/seg),(.25,0,1)) for j in range(seg)])
    if last%2: rows.append([vert(FR_[0],j,inner(0,j),slide(0,j,2*math.pi*j/seg),(.25,0,1)) for j in range(seg)])
    def face_rows(i,end,rev):
        K=13; out=[]; sg=-1 if end==0 else 1
        for k in range(1,K):
            t=k/K; row=[]
            for j in range(seg):
                ro=SH[i][j][0]; ri=inner(i,j); th=2*math.pi*j/seg; rr=ri+(ro-ri)*t; q=V((math.cos(th)*rr,math.sin(th)*rr,end*50+seed))
                crumb=1.7*fbm(q*.10,3)+.75*nz(q*.42)+.55*nz(q*1.2); lip=-2.6*(1-min(1,t/.2))**2-2.4*(1-min(1,(1-t)/.2))**2+1.0*math.sin(math.pi*t)
                w=min(1,t/.12,(1-t)/.12); row.append(vert(FR_[i],j,rr+w*.7*nz(q*.8+V((4,4,4))),slide(FR_[i][5],j,th)+sg*(lip+w*crumb+2.4*min(1,w*2)),(.2,min(1,w*1.25),0)))
            out.append(row)
        return out[::-1] if rev else out
    rows+=face_rows(0,0,False)
    rows+=[[vert(FR_[i],j,SH[i][j][0],slide(FR_[i][5],j,2*math.pi*j/seg),(SH[i][j][1],0,0)) for j in range(seg)] for i in range(last+1)]
    rows+=face_rows(last,1,True)
    for A,B in zip(rows,rows[1:]+rows[:1]):
        for j in range(seg): k=(j+1)%seg; bm.faces.new((A[j],A[k],B[k],B[j]))
    for v in bm.verts:           # the corner of the mouth that the skink walks past is worn back, so it brushes along the bark instead of cutting into it
        d_=math.sqrt(((v.co.x*1000+177)/1.0)**2+((v.co.y*1000+67)/1.0)**2+((v.co.z*1000-257)/1.25)**2); w_=1-sst(15,46,d_); v.co+=V((9.5,10.5,0))*w_/1000
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bv=BVHTree.FromBMesh(bm)
    for o in leaves:             # lay the leaves that rested on the stand-in onto the bark
        h=bv.ray_cast(V((o.location.x,o.location.y,.6)),V((0,0,-1)))
        if h[0]: o.location.z=h[0].z+.0022
    print('CORK',len(bm.verts),'leaves',len(leaves)); return finish('cork log',bm,cork_mat())
_old=bpy.data.objects['hollow log']; cork_tube([(-118,-70,Z_SUB+36),(-92,30,Z_SUB+42),(-62,130,Z_SUB+52),(-40,205,Z_SUB+62)],[80,76,72,66],2,.5,ONLOG); bpy.data.objects.remove(_old)
