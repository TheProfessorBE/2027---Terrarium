from params import *
Rs=0.26                                   # both air films, still indoor air (m2K/W)
lam=dict(ply=.13,pir=.023,wool=.036,pvc=.08,cal=.17,pine=.13,glass=1.0)
def U(layers,bridge=None):
    u=lambda ls:1/(Rs+sum(t/1000/lam[m] for m,t in ls))
    if not bridge:return u(layers)
    b=[('pine',t) if m in('pir','wool') else (m,t) for m,t in layers]
    return (1-bridge)*u(layers)+bridge*u(b)
Uw=U([('ply',PLY),('pir',INS),('pvc',LIN)],.15); Ul=U([('ply',PLY),('wool',INS),('cal',CAL)],.15)
Up=U([('ply',18)]); Ug=U([('glass',GLASS)])
lx,ly=2*XI/1000,2*YI/1000; hi=(Z_CEIL-Z_FLOOR)/1000; hc=(Z_CAV-Z_CEIL)/1000
floor=lx*ly; glass=lx*(Z_CEIL-Z_DAM)/1000; dam=lx*(Z_DAM-Z_FLOOR)/1000
win=(WIN_Y1-WIN_Y0)*(Z_CEIL-Z_DAM)/1e6; glass+=win
walls=lx*hi+2*ly*hi-win+dam; canopy=floor+2*(lx+ly)*hc
UAi=(floor+walls)*Uw+canopy*Ul+glass*Ug; UAp=(floor+walls+canopy)*Up+glass*Ug
vol=floor*(Z_CAV-Z_SUB)/1000
rho=1.2*1005
leak=vol*1.5/3600*rho                     # 1.5 air changes/h with the fan off
print(f"inside {2*XI:.0f} x {2*YI:.0f} mm, floor {floor:.3f} m2, air volume {vol*1000:.0f} L, soil {floor*(SUB-DRAIN):.0f} L, clay pebbles {floor*DRAIN:.0f} L")
print(f"U wall {Uw:.2f}  lid {Ul:.2f}  bare 18mm ply {Up:.2f}  glass {Ug:.2f} W/m2K")
print(f"UA insulated {UAi:.2f} (glass {glass*Ug:.2f}), bare ply {UAp:.2f}, leakage {leak:.2f} W/K")
for tgt in(20,21,24): print(f"night {tgt}C at room 15C: insulated {(UAi+leak)*(tgt-15):.0f} W, bare ply {(UAp+leak)*(tgt-15):.0f} W")
P=dict(halogen=75,uvb=24,led=25); Pt=sum(P.values())
for room in(15,20,25):
  for q in(0,3,5,10):
    g=UAi+leak+q/1000*rho
    print(f"day {Pt} W, room {room}C, fan {q} L/s: mean air {room+Pt/g:.0f}C (rise {Pt/g:.0f} K)")
print("lamp face->slab",LAMP_FACE-BASK_TOP,"| UVB->skink back",round(((UVB_Z-BASK_TOP-SKINK)**2+(UVB_Y-LAMP_Y)**2)**.5))
ply=[(L,D),(768,D),(768,D),(L-24,D-12),(L-24,756),(L-24,207),(L-24,138),(283,2*YI),(112,2*YI)]
m_ply=sum(a*b for a,b in ply)*1e-6*.012*680
m_glass=(2*(XI+20)*(Z_CEIL-Z_DAM-7)+569*447)*1e-6*.006*2500; m_pvc=2.2*.005*550; m_sub=floor*((SUB-DRAIN)*1.15+DRAIN*.45)
print(f"mass ply {m_ply:.0f}, glass {m_glass:.0f}, pvc {m_pvc:.0f}, substrate {m_sub:.0f}, rocks, wood, insulation, lamps ~45 => total ~{m_ply+m_glass+m_pvc+m_sub+45:.0f} kg")
