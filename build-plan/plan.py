"""Build plan: cut layouts, lists and steps as HTML/PDF, sheet layouts as DXF, cut list as CSV. All sizes come from parts.py."""
import collections,csv,html,os,subprocess
from parts import *
HERE=os.path.dirname(os.path.abspath(__file__)); assert not check(),check()
K=4; INK,RUST,BLUE='#1d1a17','#a8431f','#1f4fc4'; f0=lambda v:f'{v:g}' if abs(v-round(v))>.05 else f'{round(v)}'
by=lambda m:[p for p in P if p[0]==m]
def size(m,n): return next(dims(p) for p in P if p[0]==m and p[1]==n)
# ---------- sheets: name, x, y, width, height (saw kerf K between parts)
def layout(W,Hh,rows,trim=0):
    for i,p in enumerate(rows):
        assert p[1]>=0 and p[2]>=0 and p[1]+p[3]<=W-trim+.01 and p[2]+p[4]<=Hh-trim+.01,(p,W,Hh)
        for q in rows[i+1:]: assert p[1]+p[3]+K<=q[1]+.01 or q[1]+q[3]+K<=p[1]+.01 or p[2]+p[4]+K<=q[2]+.01 or q[2]+q[4]+K<=p[2]+.01,(p,q)
    return rows
T=5; l_=L-2*PLY
bf,bd=size(B,'Dry-bay floor'),size(B,'Dry-bay divider'); cr=size(B,'Canopy rail')
x1=T; x2=x1+D+K; x3=x2+D-PLY+K; x4=x3+756+K; x5=x4+bf[1]+K; x6=x5+bd[1]+K
S1=layout(2500,1250,[('1 Lid',x1,T,D,L),('2 Floor',x2,T,D-PLY,l_),('3 Back',x3,T,756,l_),('4 Bay floor',x4,T,bf[1],bf[2]),('5 Divider',x5,T,bd[1],bd[2])])
y2=T+D+K; y3=y2+207+K; y4=y3+138+K; y5=y4+30+K
S2=layout(2500,1250,[('6 Left side',T,T,768,D),('7 Right side',T+768+K,T,768,D),('8 Front board',T,y2,l_,207),('9 Canopy front',T,y3,l_,138),('10 Rail',T,y4,cr[2],30),('10 Rail',T,y5,cr[2],30),('11 Post',T+2*(768+K),T,25,423),('11 Post',T+2*(768+K)+25+K,T,25,423)])
used=sum(p[3]*p[4] for s in(S1,S2) for p in s)/(2*2500*1250)
pv={p[1]:dims(p) for p in by(V)}; g=lambda n:pv[n][1:]
xa=T+1176+K
S3=layout(2440,1220,[('Floor',T,T,1176,586),('Back',T,T+586+K,1176,593),('Front, low',xa,T,1176,170),('Right',xa,T+174,576,593),('Left, low',xa+576+K,T+174,576,158),('Under dry bay',xa+576+K,T+174+162,574,277),('Strip',xa+576+K,T+174+162+281,435,11)])
S4=layout(2500,1200,[('Lid lining',T,T,919,568),('Back',T+923,T,1176,112),('Front',T+923,T+116,1176,112),('Divider face',T+923,T+232,574,112),('Left',T+923,T+348,574,100),('Right',T+923,T+452,574,75)])
# ---------- lists
def cnt(ps): return sorted(collections.Counter((p[2],*sorted((round(v,1) for v in dims(p)),reverse=True)) for p in ps).items(),key=lambda t:(t[0][0],-t[0][1]))
def fields(m): return collections.Counter((p[2],tuple(sorted((round(v) for v in dims(p)),reverse=True))) for p in by(m))
bats=[]
for p in by('batten'): d=dims(p); bats.append((p[2],round(d[2]),round(d[1]),round(d[0])))
std=sorted([b for b in bats if b[2]==30],key=lambda b:-b[1]); STOCK=2400; bins=[]
for b in std:
    for k in bins:
        if sum(q[1]+K for q in k)+b[1]<=STOCK-10: k.append(b); break
    else: bins.append([b])
odd=[b for b in bats if b[2]!=30]
# ---------- drawing helpers
class Sv:
    def __init__(s,w,h,k): s.w,s.h,s.k,s.b=w,h,k,[]
    def rect(s,x,y,w,h,fill='none',st=INK,sw=1,extra=''): s.b.append(f'<rect x="{x*s.k:.1f}" y="{y*s.k:.1f}" width="{w*s.k:.1f}" height="{h*s.k:.1f}" fill="{fill}" stroke="{st}" stroke-width="{sw}" {extra}/>')
    def line(s,x0,y0,x1,y1,c=INK,w=1,d=''): s.b.append(f'<line x1="{x0*s.k:.1f}" y1="{y0*s.k:.1f}" x2="{x1*s.k:.1f}" y2="{y1*s.k:.1f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{d}"' if d else '')+'/>')
    def text(s,x,y,t,sz=13,a='middle',c=INK,w=400,rot=0):
        X,Y=x*s.k,y*s.k; s.b.append(f'<text x="{X:.1f}" y="{Y:.1f}" font-size="{sz}" text-anchor="{a}" fill="{c}" font-weight="{w}"'+(f' transform="rotate({rot} {X:.1f} {Y:.1f})"' if rot else '')+f'>{html.escape(t)}</text>')
    def dimh(s,x0,x1,y,t=None,c=BLUE):
        s.line(x0,y,x1,y,c); q=5/s.k
        for x in(x0,x1): s.line(x,y-q,x,y+q,c)
        s.text((x0+x1)/2,y-5/s.k,t or f0(x1-x0),13,c=c,w=600)
    def dimv(s,x,y0,y1,t=None,c=BLUE):
        s.line(x,y0,x,y1,c); q=5/s.k
        for y in(y0,y1): s.line(x-q,y,x+q,y,c)
        s.text(x-5/s.k,(y0+y1)/2,t or f0(y1-y0),13,c=c,w=600,rot=-90)
    def out(s,pad=6): return f'<svg viewBox="{-pad} {-pad} {s.w*s.k+2*pad:.0f} {s.h*s.k+2*pad:.0f}" role="img">'+''.join(s.b)+'</svg>'
WIN=(WIN_Y0+HD,Z_DAM-FEET,WIN_Y1-WIN_Y0,Z_CEIL-Z_DAM)     # from front, from bottom, width, height
def sheet(W,Hh,rows,fill,k,opening=False):
    s=Sv(W,Hh,k); s.rect(0,0,W,Hh,'#f3eee7',INK,1.5)
    for n,x,y,w,h in rows:
        s.rect(x,y,w,h,fill,INK,1.2); cx,cy=x+w/2,y+h/2; sm=min(w,h)*k; t=f'{f0(w)} × {f0(h)}'
        if opening and 'Left side' in n:   # panel lies with its bottom edge to the left, front edge up
            s.rect(x+WIN[1],y+WIN[0],WIN[3],WIN[2],'#f3eee7',INK,1.2,'stroke-dasharray="6 4"'); s.text(x+WIN[1]+WIN[3]/2,y+WIN[0]+WIN[2]/2,f'window {f0(WIN[3])} × {f0(WIN[2])}',14); s.text(x+WIN[1]/2+8,cy,f'{n}  {t}',14,rot=-90,w=600); continue
        if sm<34:
            if w>=h: s.text(cx,cy+4/k,f'{n}  {t}',10.5 if sm<15 else 13,w=600)
            elif 'Post' in n: pass
            else: s.text(cx+4/k,cy,f'{n}  {t}',13,rot=-90,w=600)
        elif h>1.6*w and w*k<110: s.text(cx+4/k,cy,f'{n}  {t}',14,rot=-90,w=600)
        else: s.text(cx,cy-2/k,n,15,w=700); s.text(cx,cy+16/k,t,14)
    return s
KB=.40
A=sheet(2500,1250,S1,'#d9cdbd',KB); 
for i,x in enumerate((x2-K/2,x3-K/2,x4-K/2)): A.line(x,-8,x,1258,RUST,1.8,'10 5'); A.text(x,1250+34,f'cut {i+1}',12,c=RUST,w=700)
A.text(x4+215,900,'offcut, about 435 × 660',13); A.h+=45
Bz=sheet(2500,1250,S2,'#d9cdbd',KB,True)
for i,y in enumerate((y2-K/2,y3-K/2,y4-K/2,y5-K/2,y5+30+K/2)): Bz.line(-8,y,2508,y,RUST,1.8,'10 5'); Bz.text(2500+14,y+(-4,4,-6,6,18)[i]/KB,f'cut {i+1}',12,'start',c=RUST,w=700)
px=T+2*(768+K); Bz.line(px+50,200,px+110,200); Bz.text(px+118,205,'11 Posts, 2 × 25 × 423',13,'start',w=600); Bz.text(2090,400,'offcut, about 890 × 650',13); Bz.text(1900,955,'offcut, about 1270 × 590',13); Bz.w+=130
# ---------- panel drawings with openings, seen from OUTSIDE
def panel(w,h,k,t): s=Sv(w+260,h+190,k); s.rect(130,60,w,h,'#d9cdbd',INK,1.5); s.text(130+w/2,30,t,15,w=700); return s
def opening(s,x,y,w,h,H_,lab,circ=False):  # x from the drawing's left edge, y from the panel's bottom
    X,Y=130+x,60+H_-y-h; s.rect(X,Y,w,h,'#fff',INK,1.4); s.text(X+w/2,Y+h/2+5/s.k,lab,12.5,w=600)
def lft():
    w,h=650,768; s=panel(w,h,.44,'6 Left side, seen from outside'); X=w-WIN[0]-WIN[2]    # front edge is on the right when you look at the left side
    opening(s,X,WIN[1],WIN[2],WIN[3],h,'window'); y=60+h
    s.text(130+w-4,60+h+28/.42,'front edge →',12,'end',c=RUST,w=700)
    s.dimh(130+X,130+X+WIN[2],60+h-WIN[1]-WIN[3]-14); s.dimh(130+X+WIN[2],130+w,60+h-WIN[1]+60,f0(WIN[0])); s.dimh(130,130+X,60+h-WIN[1]+60,f0(X))
    s.dimv(112,60,60+h-WIN[1]-WIN[3],f0(h-WIN[1]-WIN[3])); s.dimv(112,60+h-WIN[1]-WIN[3],60+h-WIN[1]); s.dimv(112,60+h-WIN[1],60+h); return s
def rgt():
    w,h=650,768; s=panel(w,h,.44,'7 Right side, seen from outside'); a=(INL[0]+HD,INL[2]-FEET,INL[1]-INL[0],INL[3]-INL[2]); b=(BV[0]+HD,BV[2]-FEET,BV[1]-BV[0],BV[3]-BV[2])
    opening(s,*a,h,'air inlet'); opening(s,*b,h,'dry-bay vent'); s.text(134,60+h+28/.42,'← front edge',12,'start',c=RUST,w=700)
    for o,dy in((a,50),(b,50)): Y=60+h-o[1]+dy; s.dimh(130,130+o[0],Y); s.dimh(130+o[0],130+o[0]+o[2],Y); 
    s.dimv(112,60+h-a[1],60+h); s.dimv(112,60+h-a[1]-a[3],60+h-a[1]); X=130+w+42; s.dimv(X,60+h-b[1],60+h); s.dimv(X,60+h-b[1]-b[3],60+h-b[1]); return s
def bck():
    w,h=1216,756; s=panel(w,h,.44,'3 Back, seen from behind'); z=FEET+PLY; ew=EX[1]-EX[0]; X=HL-PLY-EX[1]*-1 if 0 else (HL-PLY)-EX[1]   # from behind, the left end of the tank is on the right
    opening(s,X,EX[2]-z,ew,EX[3]-EX[2],h,'fan'); cx,cy=(HL-PLY)-GL_[0],GL_[1]-z; s.b.append(f'<circle cx="{(130+cx)*s.k:.1f}" cy="{(60+h-cy)*s.k:.1f}" r="7" fill="#fff" stroke="{INK}" stroke-width="1.4"/>'); s.text(130+cx+30,60+h-cy+12,'cable hole Ø 25',12.5,'start',w=600)
    s.text(130+w-4,60+h+28/.42,'tank left end →',12,'end',c=RUST,w=700); Y=60+h-(EX[2]-z)+50
    s.dimh(130+X,130+X+ew,Y); s.dimh(130+X+ew,130+w,Y); s.dimv(130+w+42,60+h-(EX[2]-z),60+h); s.dimv(130+w+42,60+h-(EX[3]-z),60+h-(EX[2]-z)); s.dimh(130,130+cx,60+h-cy+60); s.dimv(112,60+h-cy,60+h); return s
# ---------- where the battens go, seen from INSIDE (front of the tank noted per panel)
def fr(title,W,H_,groups,fx,k,edge,win=False):
    ox,oy=150,84; s=Sv(W+190,H_+190,k); s.rect(ox,oy,W,H_,'#d9cdbd',INK,1.4); s.text(ox+W/2,24,title,14.5,w=700); R_=[]
    for p in P:
        if p[0]=='batten' and p[2] in groups: x,y,w,h=fx(p); R_.append((x,y,w,h)); s.rect(ox+x,oy+y,w,h,'#dcb887',INK,1)
    if win: s.rect(ox+WIN[0],oy+H_-WIN[1]-WIN[3],WIN[2],WIN[3],'#fff',INK,1.2,'stroke-dasharray="6 4"'); s.text(ox+WIN[0]+WIN[2]/2,oy+H_-WIN[1]-WIN[3]/2,'window',13)
    def spread(v,gap):          # keep the numbers apart; the leaders still start at the true position
        o=[]
        for q in v: o.append(max(q,o[-1]+gap) if o else q)
        return o
    X=sorted({round(r[0],1) for r in R_ if r[3]>r[2] or r[3]>25 and r[2]<=40}); X=[x for x in X if x>0]
    for x,q in zip(X,spread(X,75)):
        s.line(ox+x,oy+H_,ox+x,oy+H_+14,BLUE); s.line(ox+x,oy+H_+14,ox+q,oy+H_+34,BLUE); s.text(ox+q,oy+H_+72,f0(x),13,c=BLUE,w=600)
    Y=sorted({round(H_-r[1]-r[3],1) for r in R_ if r[2]>r[3]*3}); Y=[y for y in Y if y>0]
    for y,q in zip(Y,spread(Y,42)):
        s.line(ox,oy+H_-y,ox-14,oy+H_-y,BLUE); s.line(ox-14,oy+H_-y,ox-34,oy+H_-q,BLUE); s.text(ox-42,oy+H_-q+12,f0(y),13,'end',c=BLUE,w=600)
    s.text(ox+(W if edge[0]=='r' else 0),oy-12,edge[1],12,'end' if edge[0]=='r' else 'start',c=RUST,w=700); return s
zz=lambda p,z0,H_: (z0+H_-p[8])
FR=[fr('Back, seen from the front',1216,756,('back','back, canopy'),lambda p:(p[3]+608,788-p[8],p[4]-p[3],p[8]-p[7]),.37,('l','')),
    fr('Floor, seen from above',1216,638,('floor',),lambda p:(p[3]+608,325-p[6],p[4]-p[3],p[6]-p[5]),.37,('l','')),
    fr('Left side, seen from inside',650,768,('left','left, canopy'),lambda p:(p[5]+HD,788-p[8],p[6]-p[5],p[8]-p[7]),.37,('l','← front edge'),True),
    fr('Right side, seen from inside',650,768,('right','right, canopy'),lambda p:(HD-p[6],788-p[8],p[6]-p[5],p[8]-p[7]),.37,('r','front edge →'))]
# ---------- wall sections
def section():
    s=Sv(430,190,2.05); s.text(95,8,'Wall, floor and back, below the canopy',14,w=700); s.text(325,8,'Around the lamps',14,w=700)
    for x,ls in((30,(('Betonplex 12',12,'#4a3f37'),('PIR 20 between battens',20,'#ecd27e'),('PVC foam 5',5,'#b7a894'))),(260,(('Betonplex 12',12,'#4a3f37'),('Mineral wool 20 between battens',20,'#c9b58c'),('Calcium silicate 6',6,'#e6e4dc')))):
        X=x
        for i,(n,t,c) in enumerate(ls):
            s.rect(X,20,t,130,c,INK,1); 
            if i==1:
                for y0 in(20,135): s.rect(X,y0,t,15,'#c99a5e',INK,1)
            y=40+i*28; s.line(X+t/2,y,x+52,y,INK,1); s.text(x+55,y+2,n+' mm' if n[-1].isdigit() else n.replace(' between',' mm, between'),13,'start'); X+=t
        s.text(x+55,135,'pine batten 20 × 30',13,'start'); s.line(x+22,143-10,x+52,143-10); s.text(x-6,90,'outside',12,rot=-90,c=RUST,w=700); s.text(x+55,152,'inside →' if 0 else '',12,'start')
        s.dimh(x,X,162,f'{f0(X-x)}')
    return s
# ---------- html
def table(h,rows,al=''): return f'<table class="{al}"><thead><tr>'+''.join(f'<th>{c}</th>' for c in h)+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{c}</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table>'
def page(t,body,sub=''): return f'<section><header><h1>{t}</h1><p>{sub}</p></header>{body}</section>'
def cap(t): return f'<p class="cap">{t}</p>'
bp=[('1','Lid',1,'1240 × 650'),('2','Floor',1,'1216 × 638'),('3','Back',1,'1216 × 756'),('4','Dry-bay floor',1,f'{f0(bf[2])} × {f0(bf[1])}'),('5','Dry-bay divider',1,f'{f0(bd[2])} × {f0(bd[1])}'),('6','Left side, with window',1,'768 × 650'),('7','Right side',1,'768 × 650'),('8','Front board',1,'1216 × 207'),('9','Canopy front',1,'1216 × 138'),('10','Canopy rails',2,'1176 × 30'),('11','Front posts',2,'423 × 25')]
GN={'back':'Back','back, canopy':'Back, canopy','bay':'Dry bay','floor':'Floor','left':'Left','left, canopy':'Left, canopy','right':'Right','right, canopy':'Right, canopy','lid':'Lid','front':'Front board','canopy':'Canopy front'}
bt=collections.Counter(bats); brow=[(GN[g_],n,f'{ln} × {w} × {t}') for (g_,ln,w,t),n in sorted(bt.items(),key=lambda q:(q[0][0],-q[0][1]))]
def nest():
    s=Sv(STOCK+60,len(bins)*62+10,.40)
    for i,b in enumerate(bins):
        y=i*62; s.text(-2,y+32,str(i+1),12,'start',w=700); s.rect(50,y,STOCK,44,'#f3eee7',INK,1); x=50
        for g_,ln,_,_ in b: s.rect(x,y,ln,44,'#dcb887',INK,1); s.text(x+ln/2,y+33,f0(ln),12.5) if ln>75 else None; x+=ln+K
    return s
def frow(m): return [(GN[g_],n,f'{d[0]} × {d[1]} × {d[2]}') for (g_,d),n in sorted(fields(m).items(),key=lambda q:(q[0][0],-q[0][1][0]))]
area=lambda m:sum(dims(p)[1]*dims(p)[2] for p in by(m))/1e6
IMG='exploded.jpg'
pages=[]
pages.append(f'''<section class="cover"><header><h1>Blue-tongue skink terrarium</h1><p>Build plan. Outside 1240 × 650 × 800 mm, lamps and 20 mm feet included. All sizes in mm.</p></header>
<div class="two w64"><figure><img src="{IMG}" alt="Exploded view of the panels"></figure><div>{table(('Layer','What you need'),[('Shell','2 sheets betonplex 2500 × 1250 × 12'),('Frame',f'{len(bins)} pine battens 20 × 30, 2400 long'),('Insulation',f'PIR 20: {area("pir")*1.1:.1f} m²<br>Mineral wool board 20: {area("wool")*1.1:.1f} m²'),('Lining','1 sheet PVC foam 2440 × 1220 × 5<br>1 sheet calcium silicate 2500 × 1200 × 6'),('Glass','3 panes, 6 tempered: order last')])}
<div class="note"><b>Before you cut</b><ul><li><b>Measure the cabinet’s depth and width.</b> Both were only estimated from a photo. The feet reach 612 back from the front edge, and the fan needs 50 behind the tank. If the rear row of feet would stand on the battens behind the cabinet, those must be strong enough for it. Don’t start until every foot has solid support.</li><li>Check the real board thickness. If it isn’t 12.0, the parts between the sides change.</li><li>Nothing here has been built yet. Dry-fit the shell before you glue.</li></ul></div></div></div></section>''')
pages.append(page('Betonplex, sheet 1 of 2',A.out()+cap('Make the numbered cuts first, over the full height of the sheet. Then cut each strip to length. The lid needs 1240 out of 1250, so the shop has only 10 mm for trimming and saw cuts there.'),'2500 × 1250 × 12. Saw cut 4 mm, edges trimmed 5 mm.'))
pages.append(page('Betonplex, sheet 2 of 2',Bz.out()+cap(f'Make the numbered cuts first, over the full length. Cut the window with a plunge saw or have the shop do it; its corners may stay slightly round. Both sheets together: {used*100:.0f} % used.'),'2500 × 1250 × 12. Saw cut 4 mm, edges trimmed 5 mm.'))
pages.append(page('Betonplex: parts and wall build-up',f'<div class="two w37"><div>{table(("No.","Part","Qty","Size"),bp)}</div><div>{section().out()}</div></div>'+cap('Put the smooth side of the board outwards. A different real thickness than 12.0 changes parts 2 to 5, 8, 9 and 10.')))
pages.append(page('Betonplex: openings',f'<div class="open"><div>{lft().out()}</div><div>{rgt().out()}</div><div>{bck().out()}</div></div>'+cap('Cut the vents only when the fan and grilles are in your hands: the fan opening is for an 80 mm fan, and the grilles must overlap the holes. The openings miss every batten. They also go through the insulation and lining.')))
o_=''.join(f'<li>{n} of {ln} × {w} × {t}: rip from a wider batten ({GN[g_]}, beside the window)</li>' for (g_,ln,w,t),n in bt.items() if w!=30)
pages.append(page('Pine battens',f'<div class="two w37"><div class="sm">{table(("Where","Qty","Size"),brow)}</div><div>{nest().out()}<ul>{o_}</ul></div></div>'+cap('Each frame has two long battens with the cross battens between them. Lay every frame flat on its panel with the 30 side down. The next page shows where.'),f'{len(bins)} lengths of 2400, 20 thick and 30 wide'))
pages.append(page('Where the battens go','<div class="fr">'+''.join(f'<div>{x.out()}</div>' for x in FR)+'</div>'+cap('Distances run from the panel’s left and lower edges to each batten’s near side. The lid frame, 1166 × 576, sits centred under the lid, 37 mm in from every edge.')))
pages.append(page('Insulation',f'<div class="two"><div><h2>PIR 20, below the canopy only</h2>{table(("Where","Qty","Size"),frow("pir"))}</div><div><h2>Mineral wool board 20, around the lamps</h2>{table(("Where","Qty","Size"),frow("wool"))}</div></div>'+cap('Cut the pieces 1 to 2 mm oversize so they clamp between the battens. PIR must not be used around the lamps. Behind the canopy front there is only 12 mm of room, so use a thinner layer of wool there.')))
pages.append(page('Lining',f'<div class="lin"><h2>PVC foam 5, one sheet of 2440 × 1220</h2>{sheet(2440,1220,S3,"#d8cfc2",.30).out()}<h2>Calcium silicate 6, one sheet of 2500 × 1200</h2>{sheet(2500,1200,[r for r in S4],"#e9e7e0",.30).out()}</div>'+cap('Fit the PVC floor first; the walls stand on it. The back and front go in before the left and right, so the side pieces close the corners. Seal every joint with aquarium silicone.')))
gl=[('Front, sliding',2,'about 603 × 408','Polished edges, finger pull. Must lift in, see below'),('Left, fixed',1,'about 569 × 447','Overlaps the window by 12 all round')]
hw=[('Glass track, 2-lane for 6 mm glass','1 top and 1 bottom, 1166 long'),('Black strip 12 × 12, clamps the left pane','2 × 569 and 2 × 423'),('Oak slats 13 × 8, 138 long','64, one every 19 mm'),('Aluminium angle 25 × 25 × 3, 568 long','4, across the lamp box'),('Steel bracket 75 × 40, 20 wide, 2 thick','8, two per bar, each with one M4 bolt, washers and lock nut'),('Feet, 20 high','15: 5 across by 3 deep'),('Screws 4 × 30, countersunk','about 150, panel to batten'),('Screws 4 × 40','about 60, panel into the battens of the next panel'),('Screws 4 × 20 and 3 × 16','canopy rails, slats'),('80 mm quiet fan, 2 grilles, no backdraft flap','back wall, high on the left. Runs slowly day and night'),('Grilles for the air inlet and dry bay','over 300 × 60 and 280 × 34, as open as you can find'),('Sliding-glass lock','1, between the two front panes'),('Fine steel mesh','behind both habitat openings'),('Edge sealer, polyurethane glue, aquarium silicone','every cut edge and joint')]
pages.append(page('Glass and hardware',f'<h2>Glass, 6 mm tempered</h2>{table(("Pane","Qty","Size","Note"),gl)}{cap("Order the glass only after the box stands and the tracks are in, from sizes you measure yourself. Tempered glass cannot be trimmed. A front pane goes in by lifting it into the top track and then lowering it into the bottom one, so it must be about 15 lower than the opening of 423. Test with a strip of board first.")}<h2>Hardware</h2>{table(("Item","How many, where"),hw)}'))
D_='https://www.dekammieshop.nl/'
lk=lambda t,u:f'<a href="{u if u.startswith("http") else D_+u}">{t}</a>'
li=[('Basking lamp',lk('Arcadia halogen basking spot 75 W','en/arcadia-halogen-basing-spot-75w'),1,18.99,'25° beam, hot patch about 26 cm across. Ask for the wide PAR30 version'),
('Floodlight to try',lk('Arcadia Solar Basking Floodlight 75 W','en/arcadia-solar-basking-floodlight-75w'),1,5.79,'64 × 148. Try both and keep the more even one'),
('UVB',lk('Arcadia ProT5 kit, 24 W, 12 %','arcadia-24w-pro-t5-uvb-kit-12percent-uv-lamp'),1,89.98,'About 570 long, with reflector and tube'),
('Daylight',lk('Arcadia Jungle Dawn LED bar, 34 W','arcadia-jungle-dawn-led-bar-570mm-34-watt'),1,112.49,'570 long, 6200 K, for the plants'),
('Night heat',lk('Arcadia ceramic heater 100 W','en/arcadia-ceramic-heater-100w'),1,18.99,'E27, gives no light'),
('Lamp fitting',lk('Arcadia Ceramic Lamp Holder Plus Bracket Pro','en/arcadia-ceramic-lamp-holder-plus-bracket-pro'),2,24.99,'E27, up to 250 W, screws to the lamp bars'),
('Guard',lk('Arcadia Heat Lamp Cage','arcadia-heat-lamp-cage'),2,21.69,'120 × 220, for lamps up to 150 W'),
('Basking control',lk('GiganTerra dimmable thermostat','en/giganterra-dimmable-thermostat'),1,74.99,'0 to 50 °C, with alarm. Dims the basking lamp'),
('Heater control',lk('Exo Terra thermostat 300 W','en/exo-terra-thermostat-300w'),1,35.95,'20 to 35 °C, on and off. Set to 21 to 24')]
tot=sum(r[2]*r[3] for r in li)
ot=[('Over-temperature cut-out',lk('Belimo STB, 50 to 80 °C, manual reset','https://tameson.co.uk/products/safety-temperature-limiter-stb-1m-50-80-122-176-manual-reset-m27t2'),'about £69 without VAT. Set to 50 and wire it to cut both the lamp and the heater'),('Animal alarm','Thermometer with a high-temperature alarm','separate from the thermostats'),('Fan',lk('Noctua NF-A8 PWM','https://noctua.at/en/nf-a8-pwm/specification'),'80 mm, 12 V, up to 55 m³/h, 17.7 dB(A). Needs a 12 V supply and a 4-pin fan controller with probe'),('Timer','Plug-in timer','for the UVB and LED, 10 to 12 hours a day')]
pages.append(page('Lamps, fittings and controls',f'<div class="sm">{table(("For","Product","Qty","Each","Note"),[(a,b,c,f"€ {d:.2f}",e) for a,b,c,d,e in li])}<h2>Together about € {tot:.0f} at dekammieshop.nl, prices seen 30 December 2026</h2>{table(("Also needed","Product","Note"),ot)}</div>'+cap('Check stock before you order. The shop doesn’t give sizes for the fittings, so hold a bracket, lamp and cage together before you drill the lamp bars. The last page has the wiring, sensor and clearance rules.')))
st=['<b>Seal.</b> Sand all cut edges and seal them twice. Cut the vents, fan opening and cable hole while the panels lie flat, and seal those edges too.','<b>Frames on panels.</b> Lay floor, back and both sides with the outside down. Glue and screw their battens on, flush as drawn: the page “Where the battens go” has the distances.','<b>Shell.</b> Stand the back on the floor’s rear edge. Set the sides against the floor and back. Screw through the back, and from below through the floor, into the side battens. Check that both diagonals are equal.','<b>Front.</b> Screw a batten behind the top edge of the front board, to carry the bottom track. Fit the board, then the two posts. Screw the 64 slats to the canopy front from behind, because glue holds poorly on the film. Add its two rails, then mount it 8 mm back from the front edge. Use 30 mm screws beside the window.','<b>Feet.</b> Fit the 15 feet: 60, 325, 620, 915 and 1180 from the left end; 60, 325 and 590 from the front. Put the box on the cabinet, level, with every foot touching.','<b>Tracks and glass.</b> Fit the tracks, measure and order the panes. Bed the left pane in silicone from the inside and clamp it with the black strips.','<b>Insulation.</b> PIR below the canopy, mineral wool above it. Tape the joints on the inside.','<b>Lining.</b> PVC floor, then walls, with aquarium silicone. After curing, leak-test with 5 cm of water for a day.','<b>Lamp box.</b> Line it with calcium silicate, so no wood, wool or PIR is exposed. Hang the four aluminium angles on the steel brackets, 75 leg down, centres 75, 249, 560 and 875 from the tank’s left end. Screw each bracket with two 4 × 30 screws, 16 and 24 above the lining’s lower edge, into the lower batten at the back and the lower rail at the front. All lamps hang from these, so the lid lifts off free.','<b>Dry bay.</b> Screw the two ledgers on, then the floor and the divider with its lining. Bring cables through sealed holes. When you place the rocks later, keep the ledge at least 30 mm clear of the air inlet.','<b>Lid.</b> Fix battens, wool and lining under it. It locates itself between the walls and rests on the panel edges.','<b>Electrics.</b> An electrician wires and tests everything on mains voltage, before first use. Fit both cages. Then run the tank empty for several days, and prove that the cut-out trips. See the last page.']
pages.append(page('Building it, step by step','<ol class="steps">'+''.join(f'<li>{x}</li>' for x in st)+'</ol>'+cap('The finished tank weighs roughly 190 to 215 kg. Build the inside in place, make sure the cabinet top carries all 15 feet, and fix it with two steel brackets, from its rear battens to the cabinet. The cabinet itself must be fixed to the wall. Keep 50 mm free behind the box for the fan.')))
saf=[('Wiring, for the electrician',['30 mA residual-current protection and a correct fuse on the whole tank.','Connections in a closed box, with strain relief on every cable and heat-resistant cable at the lamps.','Earth all metal in the lamp box: bars, brackets, cages and lamp holders.','Leave a drip loop in every cable. Nothing electrical lies under the tank or on the floor.','The dry bay is small, about 277 × 574. Lay out the real devices before you mount any. Put what doesn’t fit beside the tank, off the floor.']),
('Sensors, each fixed with a metal clip',['<b>Cut-out:</b> high in the lamp box, between the bulb and the heater. Not touching either, and out of the fan’s air stream.','<b>Lamp thermostat:</b> beside the basking slab, where the skink can’t move it.','<b>Heater thermostat:</b> on the back wall near the middle, about 100 above the soil, away from the lamp’s beam.','A probe that comes loose can leave a lamp or the heater fully on. Pull on each one after fixing it.','Prove that the cut-out switches both off during the empty test. If normal use trips it, move the sensor. Don’t turn it up.','The cut-out guards against fire, not overheating of the animal. Add a separate temperature alarm for the skink.']),
('Heat',['Keep plants, wood and bark at least 300 from both cages, or the lamp maker’s distance if that is larger. The 300 is an estimate.','Only bare stone goes under the basking lamp. As drawn, the slab is 267 below the cage and 363 below the bulb. Check this against the lamp maker’s minimum, and lower the slab if needed.','Trim the plants every month.','Switch the lamps off and let them cool before you reach in.']),
('Air',['Keep the 3D printer well away from the right side: the air inlet and the dry bay vent are there. Its fumes and heat must not be drawn in.','Never cover the inlet, the vent or the fan grille.']),
('Building and lifting',['Calcium silicate: saw outdoors or with extraction, and wear an FFP3 mask. Wear a mask and gloves for mineral wool, and a mask when you cut PIR.','Carry the glass with two people and wear cut-resistant gloves.','The lid weighs about 11 kg. Lift it with two people and the power off, and screw it down afterwards.','Fit a lock on the sliding glass, so that children can’t reach the lamps and the skink stays in.'])]
SAFCSS='.saf{columns:2;column-gap:10mm}.saf>div{break-inside:avoid;margin-bottom:4mm}.saf ul{margin:1mm 0 0;padding-left:5mm}.saf li{margin-bottom:1mm}'
pages.append(page('Safety','<div class="saf">'+''.join(f'<div><h2>{h}</h2><ul>'+''.join(f'<li>{x}</li>' for x in l)+'</ul></div>' for h,l in saf)+'</div>'+cap('This list can miss things. Have someone qualified look over the design as well as the wiring.')))
CSS='''@page{size:A4 landscape;margin:0}*{box-sizing:border-box}body{margin:0;font:13px/1.42 "Segoe UI",Arial,sans-serif;color:#1d1a17}section{width:297mm;height:209.5mm;padding:12mm 14mm 10mm;page-break-after:always;overflow:hidden;position:relative}section:last-child{page-break-after:auto}
header{display:flex;align-items:baseline;gap:18px;margin-bottom:12px}h1{font-size:25px;font-weight:600;margin:0;white-space:nowrap}header p{margin:0;font-size:14px}h2{font-size:15px;margin:8px 0 5px}svg{display:block;width:100%;height:auto;max-height:150mm}svg text{font-family:"Segoe UI",Arial,sans-serif}
.two{display:grid;grid-template-columns:1fr 1fr;gap:20px;align-items:start}.w37{grid-template-columns:minmax(0,37fr) minmax(0,63fr)}.w64{grid-template-columns:minmax(0,54fr) minmax(0,46fr)}figure{margin:0}img{width:100%;display:block}table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:4px 10px 4px 0;border-bottom:1px solid #d8d0c5;vertical-align:top}th{font-weight:600}
.cap{margin:10px 0 0;max-width:235mm}a{color:#1f4fc4}.note{margin-top:12px}.note ul,ul{margin:4px 0;padding-left:18px}.cover>svg{margin-top:12px;max-height:72mm}.sm td,.sm th{padding:2px 8px 2px 0;font-size:12px}.steps{columns:2;column-gap:28px;padding-left:22px;margin:0;font-size:14px}.steps li{break-inside:avoid;margin-bottom:9px;padding-left:4px}.open{display:grid;grid-template-columns:1fr 1fr;gap:4px 24px;justify-items:center}.open>div{width:100%}.open svg{height:82mm;max-height:none}.open>div:last-child{grid-column:1/3}.open>div:last-child svg{height:76mm}.fr{display:grid;grid-template-columns:3fr 2fr;gap:2px 16px}.fr>div:nth-child(2){order:3}.fr svg{height:80mm}.lin svg{height:74mm;max-height:none}.lin h2{margin:4px 0 2px}'''
open(os.path.join(HERE,'build-plan.html'),'w',encoding='utf8').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Terrarium build plan</title><style>{CSS}{SAFCSS}</style><body>'+''.join(pages)+'</body></html>')
# ---------- DXF for the panel saw or CNC, one file per sheet (mm, R12)
def dxf(fn,W,Hh,rows,extra=()):
    e=[]
    def ln(x0,y0,x1,y1,lay): e.append(f'0\nLINE\n8\n{lay}\n10\n{x0:.2f}\n20\n{y0:.2f}\n11\n{x1:.2f}\n21\n{y1:.2f}\n')
    def rc(x,y,w,h,lay):
        for a in((x,y,x+w,y),(x+w,y,x+w,y+h),(x+w,y+h,x,y+h),(x,y+h,x,y)): ln(*a,lay)
    rc(0,0,W,Hh,'SHEET')
    for n,x,y,w,h in rows: Y=Hh-y-h; rc(x,Y,w,h,'CUT'); e.append(f'0\nTEXT\n8\nLABEL\n10\n{x+4:.2f}\n20\n{Y+h/2:.2f}\n40\n{min(18,min(w,h)*.5):.1f}\n1\n{n} {f0(w)}x{f0(h)}\n')
    for x,y,w,h in extra: rc(x,Hh-y-h,w,h,'OPENING')
    open(os.path.join(HERE,fn),'w',encoding='ascii',newline='\r\n').write('0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n0\nENDSEC\n0\nSECTION\n2\nENTITIES\n'+''.join(e)+'0\nENDSEC\n0\nEOF\n')
dxf('betonplex-sheet-1.dxf',2500,1250,S1); dxf('betonplex-sheet-2.dxf',2500,1250,S2,[(T+WIN[1],T+WIN[0],WIN[3],WIN[2])])
with open(os.path.join(HERE,'cut-list.csv'),'w',newline='',encoding='utf-8-sig') as fh:
    w=csv.writer(fh); w.writerow(['Material','Part','Where','Qty','Length mm','Width mm','Thickness mm'])
    c=collections.Counter((p[0],p[1],p[2],*sorted((round(v,1) for v in dims(p)),reverse=True)) for p in P)
    for k_,n in c.items(): w.writerow([k_[0],k_[1],k_[2],n,*k_[3:]])
print('battens',len(bins),'x 2400,',round(sum(b[1] for b in std)/1000,1),'m; odd',odd,'| betonplex used',round(used,2),'| pir',round(area('pir'),2),'wool',round(area('wool'),2))