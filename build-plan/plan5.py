"""Build plan for the 1300 x 600 x 800 box: HTML for the PDF and a cut list. The files for the CNC shop come from cnc5.py. All sizes come from ../model/box5.py."""
import sys,os,csv,html,math,collections
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','model')); sys.dont_write_bytecode=True
from box5 import *
assert not check(),check()
K,E,KS=4,5,4; INK,RUST,BLUE,WOOD,PINE_,BRD='#1d1a17','#a8431f','#1f4fc4','#b9814c','#e2bf8c','#d9cdbd'; f0=lambda v:f'{v:g}' if abs(v-round(v))>.05 else f'{round(v)}'
D=lambda m,n,g=None:next(dims(p) for p in P if p[0]==m and p[1]==n and (g is None or p[2]==g))
H_=ZT-2*T-Z0; W_=XR-XL; DL=HD-YF
# ---------- sheets
def layout(K,E):
    """both sheets, with K between the parts and E along the edges: 4 and 5 for a saw, 12 and 15 for a CNC cutter"""
    s1=[('1 Bottom',E,E,2*HL,2*HD),('2 Top',E,E+2*HD+K,2*HL,2*HD),('3 Left side',E+2*HL+K,E,H_,DL),('4 Right side',E+2*HL+K,E+DL+K,H_,DL)]; xr=E+W_+K
    return s1,[('5 Back',E,E,W_,H_),('6 Front board',E,E+H_+K,W_,FB),('6 Front board',E,E+H_+FB+2*K,W_,FB),('7 Base',xr,E,1180,100),('7 Base',xr,E+100+K,1180,100)]+[('8 Base',xr+i*(280+K),E+2*(100+K),280,100) for i in range(3)]+[('9 Glass rest',xr,E+3*(100+K),490,20)]
S1,S2=layout(K,E); xr=E+W_+K; k2=K/2
# saw cuts in order: number, x0, y0, x1, y1 on the sheet
X1=E+2*HL+k2; X2=X1+k2+H_+k2; Y1=E+2*HD+k2; Y2=Y1+K+2*HD; Y3=E+DL+k2; Y4=Y3+K+DL
CUT1=[(X1,0,X1,1250),(0,Y1,X1,Y1),(0,Y2,X1,Y2),(X2,0,X2,1250),(X1,Y3,X2,Y3),(X1,Y4,X2,Y4)]
x1=xr-k2; x2=xr+1180+k2; ya=E+H_+k2; yb=ya+K+FB; yc=yb+K+FB; y1=E+100+k2; y2=y1+K+100; y3=y2+K+100; y4=y3+K+20; q1=xr+280+k2; q2=q1+K+280; q3=q2+K+280
CUT2=[(x1,0,x1,1250),(0,ya,x1,ya),(0,yb,x1,yb),(0,yc,x1,yc),(x2,0,x2,1250),(x1,y1,x2,y1),(x1,y2,x2,y2),(x1,y3,x2,y3),(x1,y4,x2,y4),(q1,y2,q1,y3),(q2,y2,q2,y3),(q3,y2,q3,y3),(xr+490+k2,y3,xr+490+k2,y4)]
for rows in(S1,S2):
    for i,p in enumerate(rows):
        assert p[1]+p[3]<=2500-E and p[2]+p[4]<=1250-E,p
        for q in rows[i+1:]: assert p[1]+p[3]+K<=q[1]+.01 or q[1]+q[3]+K<=p[1]+.01 or p[2]+p[4]+K<=q[2]+.01 or q[2]+q[4]+K<=p[2]+.01,(p,q)
c1=collections.Counter(tuple(sorted((p[3],p[4]))) for p in S1+S2); c2=collections.Counter(tuple(sorted(dims(p))[1:]) for p in P if p[0]=='betonplex'); assert c1==c2,(c1,c2)
WIN=(WY0-YF,ZD-Z0-T,WY1-WY0,ZC-ZD)               # from the front edge, from the panel's lower edge, width, height
WL=DL-WIN[0]-WIN[2]                             # on the sheet the left side lies outside up, front edge down
AH=[(y-YF,z-Z0-T,d) for y,z,d in AIR]; BH=[(x-XL,z-Z0-T,d) for x,z,d in(FAN,*CABLE)]     # back: from the tank's left end
strips=[dims(p) for p in P if p[0]=='strip 27']; bars=[]
for l in sorted((round(max(d)) for d in strips),reverse=True):
    for r in bars:
        if sum(r)+len(r)*KS+l<=2400: r.append(l); break
    else: bars.append([l])
# ---------- drawing
class Sv:
    def __init__(s,w,h,k): s.w,s.h,s.k,s.b=w,h,k,[]
    def rect(s,x,y,w,h,fill='none',st=INK,sw=1,ex=''): s.b.append(f'<rect x="{x*s.k:.1f}" y="{y*s.k:.1f}" width="{w*s.k:.1f}" height="{h*s.k:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {ex}/>')
    def circ(s,x,y,r,fill='#fff'): s.b.append(f'<circle cx="{x*s.k:.1f}" cy="{y*s.k:.1f}" r="{r*s.k:.1f}" fill="{fill}" stroke="{INK}" stroke-width="1.2"/>')
    def line(s,x0,y0,x1,y1,c=INK,w=1,d=''): s.b.append(f'<line x1="{x0*s.k:.1f}" y1="{y0*s.k:.1f}" x2="{x1*s.k:.1f}" y2="{y1*s.k:.1f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
    def text(s,x,y,t,sz=13,a='middle',c=INK,w=400,rot=0):
        X,Y=x*s.k,y*s.k; s.b.append(f'<text x="{X:.1f}" y="{Y:.1f}" font-size="{sz}" text-anchor="{a}" fill="{c}" font-weight="{w}"'+(f' transform="rotate({rot} {X:.1f} {Y:.1f})"' if rot else '')+f'>{html.escape(t)}</text>')
    def dimh(s,x0,x1,y,t=None):
        s.line(x0,y,x1,y,BLUE); q=5/s.k
        for x in(x0,x1): s.line(x,y-q,x,y+q,BLUE)
        s.text((x0+x1)/2,y-5/s.k,t or f0(x1-x0),13,c=BLUE,w=600)
    def dimv(s,x,y0,y1,t=None):
        s.line(x,y0,x,y1,BLUE); q=5/s.k
        for y in(y0,y1): s.line(x-q,y,x+q,y,BLUE)
        s.text(x-5/s.k,(y0+y1)/2,t or f0(y1-y0),13,c=BLUE,w=600,rot=-90)
    def out(s,p=6): return f'<svg viewBox="{-p} {-p} {s.w*s.k+2*p:.0f} {s.h*s.k+2*p:.0f}">'+''.join(s.b)+'</svg>'
def sheet(rows,cuts=()):
    s=Sv(2500,1300,.40); s.rect(0,0,2500,1250,'#f3eee7',INK,1.5)
    for n,x,y,w,h in rows:
        s.rect(x,y,w,h,BRD,INK,1.2); t=f'{f0(w)} × {f0(h)}'; cx,cy=x+w/2,y+h/2
        if 'Left' in n: s.rect(x+WIN[1],y+WL,WIN[3],WIN[2],'#f3eee7',INK,1.2,f'rx="{WR*s.k:.1f}"'); s.text(x+WIN[1]+WIN[3]/2,y+WL+WIN[2]/2,f'window {f0(WIN[3])} × {f0(WIN[2])}',14); s.text(x+90,cy,f'{n}  {t}',14,rot=-90,w=600); continue
        if 'Right' in n:
            for a,b_,d in AH: s.circ(x+b_,y+a,d/2,'#f3eee7')
            cx+=70
        if 'Back' in n:
            for a,b_,d in BH: s.circ(x+W_-a,y+H_-b_,d/2,'#f3eee7')
        if h<30: s.text(x+w+55,cy+62,f'{n}  {t}',12,'start',w=600)
        elif h<=180: s.text(cx,cy+12,n.split()[0] if w<400 else f'{n}  {t}',14,w=600)
        else: s.text(cx,cy-5,n,16,w=700); s.text(cx,cy+42,t,14)
    for i,(a,b_,c,d) in enumerate(cuts,1):
        s.line(a,b_,c,d,RUST,1.8,'9 5'); v=a==c; m=(a,d-45 if d>=1240 else (b_+d)/2) if v else ((c-45 if a<10 else a+w0(a,c)),b_)
        s.b.append(f'<circle cx="{m[0]*s.k:.1f}" cy="{m[1]*s.k:.1f}" r="10" fill="{RUST}"/>'); s.text(m[0],m[1]+11,str(i),12,c='#fff',w=700)
    return s
w0=lambda a,c:(c-a)*.93
A=sheet(S1,CUT1); Bz=sheet(S2,CUT2)
def panel(w,h,k,t): s=Sv(w+230,h+190,k); s.rect(120,60,w,h,BRD,INK,1.5); s.text(120+w/2,30,t,15,w=700); return s
def lft():
    w,h=DL,H_; s=panel(w,h,.44,'3 Left side, seen from outside'); X=120+w-WIN[0]-WIN[2]; Y=60+h-WIN[1]-WIN[3]; s.rect(X,Y,WIN[2],WIN[3],'#fff',INK,1.4,f'rx="{WR*s.k:.1f}"'); s.text(X+WIN[2]/2,Y+WIN[3]/2,'window' if not WR else f'window, corners R {WR}',14,w=600)
    s.dimh(X,X+WIN[2],Y-16); s.dimh(X+WIN[2],120+w,Y+WIN[3]+60); s.dimh(120,X,Y+WIN[3]+60); s.dimv(104,60,Y); s.dimv(104,Y,Y+WIN[3]); s.dimv(104,Y+WIN[3],60+h); s.text(120+w,60+h+62,'front edge →',13,'end',c=RUST,w=700); return s
def rgt():
    w,h=DL,H_; s=panel(w,h,.44,'4 Right side, seen from outside'); x0=120
    for i,(a,b_,d) in enumerate(AH):
        s.circ(120+a,60+h-b_,d/2); s.dimh(x0,120+a,60+h-b_+90); x0=120+a
    s.dimv(104,60+h-AH[0][1],60+h); s.text(120+AH[1][0],60+h-AH[0][1]-62,f'3 holes Ø {AIR[0][2]}',13,w=600); s.text(120,60+h+62,'← front edge',13,'start',c=RUST,w=700); return s
def bck():
    w,h=W_,H_; s=panel(w,h,.44,'5 Back, seen from behind'); a,b_,d=BH[0]; X=120+w-a; Y=60+h-b_; s.circ(X,Y,d/2); s.text(X-60,Y-50,f'fan Ø {d}',13,w=600); s.dimh(X,120+w,Y+90); s.dimv(120+w-20,Y,60+h)
    x0=120
    for a,b_,d in reversed(BH[1:]): s.circ(120+w-a,60+h-b_,d/2); s.dimh(x0,120+w-a,60+h-b_+80); x0=120+w-a
    s.text(x0+40,60+h-b_+12,f'cables, 2 × Ø {BH[1][2]}',13,'start',w=600); s.dimv(104,60+h-b_,60+h); s.text(120+w,60+h+62,"tank's left end →",13,'end',c=RUST,w=700); return s
COL={'betonplex':'#5a4d43','strip 27':PINE_,'walnut':WOOD,'calcium silicate':'#e6e4dc','track':'#222','glass':'#9fd3c7'}
def cut(axis,at,k,pad,clip=None):
    """section through every part: axis 0 = seen from the right end (y across, z up)"""
    s=Sv(0,0,k); ox,oy=pad
    for p in P:
        q=p[3]
        if axis==0 and q[0]<=at<=q[1]: a=(q[2]+HD,ZT-q[5],q[3]-q[2],q[5]-q[4])
        elif axis==2 and q[4]<=at<=q[5]: a=(q[0]+HL,HD-q[3],q[1]-q[0],q[3]-q[2])
        else: continue
        s.rect(ox+a[0],oy+a[1],a[2],a[3],COL[p[0]],INK,.8)
    return s
def side():
    s=cut(0,100,.62,(150,40)); s.w,s.h=1210,840; X,Y=150,40
    s.dimh(X,X+600,Y-14); s.dimv(X-74,Y,Y+800,'800, with base'); s.dimv(X-30,Y,Y+18+FB,'188'); s.dimv(X-30,Y+18+FB,Y+ZT-ZD,f0(ZC-ZD)); s.dimv(X-30,Y+ZT-ZD,Y+800,f0(ZD-CAB)); s.dimh(X+28,X+582,Y+400,'554 inside')
    zs=ZT-(Z0+T+140); s.rect(X+28,Y+zs,554,140,'#b98c64',INK,.4,'opacity=".45"'); s.text(X+300,Y+zs+60,'about 30 clay pebbles + 110 soil',13)
    s.line(X-20,Y+800,X+640,Y+800,INK,1.5); s.text(X+300,Y+826,'cabinet top',12)
    for y,t,(px,py) in((60,'Top, screwed from above, comes off',(560,9)),(110,'Heat plate 6, above the lamps',(480,21)),(170,'Inside strip 27 × 27',(568,32)),(300,'Back 18',(591,300)),(560,'Rock wall and plants stand here',(520,560)),(735,'Bottom 18',(560,773)),(775,'Base, 60 in from the edge',(500,791))): s.line(X+px,Y+py,X+640,Y+y,INK,.8); s.text(X+648,Y+y+5,t,13,'start')
    return s
def front():
    k=1.55; s=Sv(330,262,k); y0=-HD; z1=ZD+34; ox,oy=20,14
    for p in P:
        q=p[3]
        if q[0]<=-100<=q[1] or p[1]=='Front pane':
            a,b_,c,d=q[2],min(q[3],-HD+86),q[4],min(q[5],z1)
            if a<b_ and c<d: s.rect(ox+a-y0,oy+z1-d,b_-a,d-c,COL[p[0]],INK,.8)
    f=lambda y,z:(ox+y+HD,oy+z1-z)
    for (y,z),ty,t in(((-HD+20,ZD+25),14,'2 sliding panes, 6 tempered'),((YF+12,ZD+5),40,'Track, 2 lanes, on the front board'),((-HD+5,Z0+T+145),70,'Walnut strip 30 × 10, flush with the bottom board'),((YF+9,Z0+T+100),100,'Front board 18, set 10 back'),((-HD+5,Z0+T+45),130,'10 between the strips'),((YA+13,Z0+T+13),165,'Inside strip 27 × 27, screwed both ways'),((-HD+60,Z0+9),200,'Bottom 18'),((-HD+66,CAB+9),230,'Base, with the LED strip on its front')):
        x,Y=f(y,z); s.line(x,Y,118,ty+3); s.text(121,ty+6,t,14,'start')
    return s
def plan():
    s=cut(2,Z0+T+100,.50,(80,60)); s.w,s.h=1480,730; s.dimh(80,1380,44); s.dimv(62,60,660); s.dimh(80+XL+HL,80+XR+HL,400,f'{f0(W_)} inside'); s.text(730,700,'front',13,c=RUST,w=700); return s
def frontv():
    s=Sv(1420,900,.50); X,Y=90,40
    for p in P:
        q=p[3]
        if p[2]=='front' or p[1] in('Top','Bottom','Left side','Right side') or p[1]=='Front pane' or p[2]=='base' and q[2]<-200: s.rect(X+q[0]+HL,Y+ZT-q[5],q[1]-q[0],q[5]-q[4],'#cfe6df' if p[0]=='glass' else COL[p[0]],INK,.7,'opacity=".9"')
    s.dimh(X,X+1300,Y-14); s.dimv(X-40,Y,Y+800); return s
def corner():
    k=3.0; s=Sv(150,74,k); s.b.append(f'<g transform="translate(20,8)">'); T_=lambda pts,c:s.b.append('<polygon points="'+' '.join(f'{x*k:.1f},{y*k:.1f}' for x,y in pts)+f'" fill="{c}" stroke="{INK}"/>')
    T_([(10,0),(28,0),(28,50),(10,50)],COL['betonplex']); T_([(28,32),(70,32),(70,50),(28,50)],COL['betonplex']); T_([(28,5),(55,5),(55,32),(28,32)],PINE_); T_([(0,0),(10,0),(10,50),(0,60)],WOOD); T_([(0,60),(10,50),(70,50),(70,60)],WOOD)
    s.b.append('</g>'); s.text(97,16,'side 18',13,'start'); s.line(26,13,95,14); s.text(97,30,'inside strip 27',13,'start'); s.line(49,21,95,28); s.text(97,52,'front board 18',13,'start'); s.line(67,44,95,50); s.text(97,66,'walnut, 45° corner',13,'start'); s.line(37,58,95,64); return s
def nest():
    s=Sv(2470,len(bars)*110,.27)
    for i,r in enumerate(bars):
        x=50; s.text(0,i*110+55,str(i+1),12,'start',w=700); s.rect(x,i*110,2400,80,'#f3eee7')
        for l in r: s.rect(x,i*110,l,80,PINE_); s.text(x+l/2,i*110+55,f0(l),12); x+=l+KS
    return s
table=lambda h,rows:'<table><thead><tr>'+''.join(f'<th>{c}</th>' for c in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
page=lambda t,b_,sub='':f'<section><header><h1>{t}</h1><p>{sub}</p></header>{b_}</section>'
cap=lambda t:f'<p class="cap">{t}</p>'
pn,fp=D('glass','Left pane'),D('glass','Front pane')
bp=[('1','Bottom',1,'1300 × 600'),('2','Top, comes off',1,'1300 × 600'),('3','Left side, with window',1,f'{f0(H_)} × {f0(DL)}'),('4','Right side, 3 air holes',1,f'{f0(H_)} × {f0(DL)}'),('5','Back, fan and cable holes',1,f'{f0(W_)} × {f0(H_)}'),('6','Front boards, low and high',2,f'{f0(W_)} × {FB}'),('7','Base, front and back',2,'1180 × 100'),('8','Base, across',3,'280 × 100'),('9','Rest for the left pane',1,'490 × 20')]
sc=collections.Counter((p[1],p[2],round(max(dims(p)))) for p in P if p[0]=='strip 27'); WH={('Long','floor'):'Bottom, along front and back',('Short','floor'):'Bottom, along the sides',('Long','top'):'Under the top, along front and back',('Short','top'):'Under the top, along the sides',('Back corner','upright'):'Upright, back corners',('Front corner','upright'):'Upright, behind the front boards'}
srow=[(WH[a,b_],n,l) for (a,b_,l),n in sc.items()]
gls=[('Front, sliding',2,f'{f0(fp[0])} × about 340 to 380','Polished edges. Overlap 40 in the middle. The track kit sets the height'),('Left, fixed',1,f'{f0(pn[1])} × {f0(pn[2])}',f'Overlaps the window by {LAP} all round')]
hw=[('Sliding track kit with wheels, 6 mm glass',f'rails {f0(W_)} long in one piece, up to 23 deep. See glass-track-spec.md'),('Screws 4 × 40, stainless, countersunk','about 150: strips to panels, and the top'),('Screws 4 × 30','about 20: base to bottom'),('Screws 3.5 × 25','about 100: walnut strips, from behind'),('Wood glue D4, edge sealer, black','all strips, every cut edge and hole'),('Aquarium silicone, black','3 tubes'),('EPDM pond liner','one piece of about 1.7 × 1.0 m'),('Calcium silicate board 6','×'.join(f0(v) for v in dims(next(p for p in P if p[1]=='Heat plate'))[:2]).replace('×',' × ')),('Fan 80 mm, quiet, with 2 grilles','back, high on the left'),('Round grilles for Ø 80 holes','3 outside, and fine steel mesh inside'),('Cable glands M25, long thread','2, in the back. The thread must pass through 18'),('LED strip 24 V, warm white, IP65 or better','about 4.5 m: 2.5 m on the back, 1.7 m on the base'),('Lock for sliding glass','1')]
IMG=lambda n:f'<img src="pictures/{n}">'
pages=[f'''<section class="cover"><header><h1>Bearded dragon terrarium</h1><p>Build plan 5. Outside 1300 × 600 × 800 mm, base included. All sizes in mm. The picture still shows a skink.</p></header><div class="two w64"><figure>{IMG('evening.jpg')}</figure><div>{table(('Material','What you need'),[('Betonplex 18, black','2 sheets of 2500 × 1250'),('Inside strips','Planed pine 27 × 27, '+str(len(bars))+' lengths of 2400'),('Walnut strips, 30 × 10','8 of 1300 for the front<br>16 of 600 for the sides'),('Glass, 6 tempered','3 panes, ordered last'),('Lamps and wiring','see the build guide')])}
<div class="note"><b>Before you cut</b><ul><li><b>Measure the depth of the cabinet.</b> The width is 2000, but the depth of 500 was only estimated from a photo. With the tank flush at the front, the back of the base ends 540 from the front edge. The whole base must stand on solid wood, so fill the space behind the cabinet top to there. The fan needs 50 free behind the tank.</li><li><b>Measure the board.</b> If it is not 18.0 thick, the back, front boards, sides and strips change. Do this before the first cut.</li><li>Nothing here has been built yet. Put the box together dry before you glue.</li></ul></div></div></div></section>''',
page('The whole box',f'<div class="two w64"><div>{side().out()}</div><div>{frontv().out()}{plan().out()}</div></div>'+cap('Left: cut through the middle, seen from the right end. Right: front view, and a cut from above, 100 over the bottom board.')),
page('Betonplex, sheet 1 of 2',A.out()+cap('Saw in the order of the red numbers. The saw plan has the settings for each cut. Every panel is drawn with its outside, the smooth face, up. Both sides lie with their lower edge to the left. The front edge of the left side is at the bottom of its panel, that of the right side at the top.'),f'2500 × 1250 × 18. {K} between the parts, for the saw.'),
page('Betonplex, sheet 2 of 2',Bz.out()+cap('Saw in the order of the red numbers. The panels are drawn with their outside up, so the back is seen from behind. Number 8 is 280 × 100. The empty part at the lower right is spare.'),f'2500 × 1250 × 18. {K} between the parts, for the saw.'),
page('Openings',f'<div class="open"><div>{lft().out()}</div><div>{rgt().out()}</div><div>{bck().out()}</div></div>'+cap('Distances go to the middle of each hole. The screw holes are in the saw plan. Have the fan, grilles and glands in your hands before you drill, so they fit.')),
page('Parts and inside strips',f'<div class="two"><div><h2>Betonplex 18</h2>{table(("No.","Part","Qty","Size"),bp)}</div><div><h2>Pine 27 × 27, inside the corners</h2>{table(("Where","Qty","Length"),srow)}<div style="margin-top:10px">{nest().out()}</div></div></div>'+cap('Seal the strips on all sides and paint them black before you mount them. The strips along the bottom end up behind the pond liner.')),
page('The front in detail',f'<div class="two w64"><div>{front().out()}</div><div><h2>Walnut strips</h2><p>Four strips on each front board, and the same four low and four high on both sides, at the same heights. So the lines run round the corners.</p><p>Cut both ends of the front strips at 45°, and the front end of every side strip. Lengths are measured over the long, outer face: 1300 and 600.</p><p> Leave 10 free below the first strip, 10 between the strips and 10 above the last: 4 × 30 + 5 × 10 = 170.</p><p>Screw them on from behind through the board with 3.5 × 25 screws, six per long strip and three per short one. Glue holds badly on the smooth film. Drill the holes in the boards 4.5 and countersink them on the inside. The saw plan has the places. Drill the walnut too: the screw goes only 7 into it.</p><h2>Height of the lip</h2><p>The glass starts {f0(ZD-CAB)} above the cabinet. Inside, the front board stands {FB} above the bottom, so about 30 stays free above the soil.</p>{corner().out()}</div></div>'),
page('Glass and hardware',f'<h2>Glass, 6 mm tempered</h2>{table(("Pane","Qty","Size","Note"),gls)}{cap("The drawings show a plain track; a kit with wheels takes more height. Order the front panes after the track is in, from sizes you measure yourself. Tempered glass cannot be trimmed. A front pane is lifted into the top track and lowered into the bottom one. Test that with a strip of board first.")}<h2>Hardware</h2><div class="sm">{table(("Item","How many, where"),hw)}</div>')]
CSS='''@page{size:A4 landscape;margin:0}*{box-sizing:border-box}body{margin:0;font:13.5px/1.45 "Segoe UI",Arial,sans-serif;color:#1d1a17}section{width:297mm;height:209.5mm;padding:12mm 14mm 10mm;page-break-after:always;overflow:hidden}section:last-child{page-break-after:auto}
header{display:flex;align-items:baseline;gap:18px;margin-bottom:12px}h1{font-size:25px;font-weight:600;margin:0;white-space:nowrap}header p{margin:0;font-size:14px}h2{font-size:15px;margin:8px 0 5px}svg{display:block;width:100%;height:auto;max-height:152mm}svg text{font-family:"Segoe UI",Arial,sans-serif}
.two{display:grid;grid-template-columns:1fr 1fr;gap:22px;align-items:start}.w64{grid-template-columns:minmax(0,56fr) minmax(0,44fr)}figure{margin:0}img{width:100%;display:block}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:4px 10px 4px 0;border-bottom:1px solid #d8d0c5;vertical-align:top}th{font-weight:600}
.cap{margin:10px 0 0;max-width:235mm}.note{margin-top:14px}ul{margin:4px 0;padding-left:18px}li{margin-bottom:3px}.sm td,.sm th{padding:2.5px 8px 2.5px 0;font-size:12.5px}.open{display:grid;grid-template-columns:1fr 1fr;gap:4px 24px}.open svg{height:80mm}.open>div:last-child{grid-column:1/3}a{color:#1f4fc4}'''
if __name__=='__main__':
    open(os.path.join(HERE,'build-plan-v5.html'),'w',encoding='utf8').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Terrarium build plan 5</title><style>{CSS}</style><body>'+''.join(pages)+'</body></html>')
    with open(os.path.join(HERE,'v5-cut-list.csv'),'w',newline='',encoding='utf-8-sig') as fh:
        w=csv.writer(fh); w.writerow(['Material','Part','Where','Qty','Length mm','Width mm','Thickness mm'])
        for k_,n in collections.Counter((p[0],p[1],p[2],*sorted(map(f0,dims(p)),key=float,reverse=True)) for p in P if p[0]!='track').items(): w.writerow([*k_[:3],n,*k_[3:]])
    print('bars',bars,'| strip m',sum(max(d) for d in strips)/1000)
