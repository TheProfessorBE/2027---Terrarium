"""Files for the CNC shop: two nested DXF sheets, one DXF per part, a parts list and a PDF. All sizes come from ../model/box5.py through plan5.py.
Every part is drawn 1:1 in mm with its outside face up; x to the right, y up, origin in the lower-left corner of the part."""
from plan5 import *
K,E=12,15; S1,S2=layout(K,E)
OUT=os.path.join(HERE,'cnc'); N0=Z0+T
ZS=[z+o for o in(0,ZC-N0) for z in WZ]           # walnut screws in the sides, above the panel's lower edge
holes=lambda pts:[(x,y,DH) for x,y in pts]
# number, name, file name, quantity, width, height, window (x,y,w,h,r), round openings (x,y,d), screw holes (x,y,d), how it lies
fx,fz,fd=BH[0]; FX=W_-fx
PARTS=[
(1,'Bottom','bottom',1,2*HL,2*HD,None,[],[],'Seen from below. No holes.'),
(2,'Top','top',1,2*HL,2*HD,None,[],holes(TOPH),'Seen from above. The front edge is at the bottom of the drawing.'),
(3,'Left side','left-side',1,H_,DL,(WIN[1],WIN[0],WIN[3],WIN[2],WR),[],holes([(z,a) for a in WXS for z in ZS]),'Seen from outside. The lower edge is on the left, the front edge at the bottom.'),
(4,'Right side','right-side',1,H_,DL,None,[(z,DL-a,d) for a,z,d in AH],holes([(z,DL-a) for a in WXS for z in ZS]),'Seen from outside. The lower edge is on the left, the front edge at the top.'),
(5,'Back','back',1,W_,H_,None,[(W_-x,z,d) for x,z,d in BH],holes([(FX+i*FANS,fz+j*FANS) for i in(-1,1) for j in(-1,1)]),'Seen from behind. The lower edge is at the bottom.'),
(6,'Front board','front-board',2,W_,FB,None,[],holes([(x,z) for x in WXF for z in WZ]),'Seen from the front. Both boards are the same.'),
(7,'Base, long','base-long',2,1180,100,None,[],holes(BL),'Seen from below.'),
(8,'Base, cross','base-cross',3,280,100,None,[],holes(BC),'Seen from below.'),
(9,'Glass rest','glass-rest',1,490,20,None,[],[],'Narrow: keep it on tabs, or saw it from the offcut.')]
assert sum(p[3] for p in PARTS)==sum(1 for p in P if p[0]=='betonplex')
BY={p[0]:p for p in PARTS}
B90=math.tan(math.pi/8)
def rrect(x,y,w,h,r=0):
    if not r: return [(x,y,0),(x+w,y,0),(x+w,y+h,0),(x,y+h,0)]
    return [(x+r,y,0),(x+w-r,y,B90),(x+w,y+r,0),(x+w,y+h-r,B90),(x+w-r,y+h,0),(x+r,y+h,B90),(x,y+h-r,0),(x,y+r,B90)]
LAY=[('CUT_OUTSIDE',1,'Outline of each part. Cutter outside the line, right through.','Buitenomtrek. Frees buiten de lijn, volledig door.'),('CUT_INSIDE',5,'Window and round openings. Cutter inside the line, right through.','Raam en ronde openingen. Frees binnen de lijn, volledig door.'),('DRILL_THROUGH',3,f'Ø {DH} holes, right through.',f'Gaten Ø {DH}, volledig door.'),('SHEET',8,'Edge of the sheet. Do not cut.','Plaatrand. Niet frezen.'),('LABEL',7,'Part numbers. Do not cut.','Onderdeelnummers. Niet frezen.')]
class Dxf:
    def __init__(s): s.e=[]
    def poly(s,pts,l): s.e.append(f'0\nPOLYLINE\n8\n{l}\n66\n1\n10\n0.0\n20\n0.0\n30\n0.0\n70\n1\n'+''.join(f'0\nVERTEX\n8\n{l}\n10\n{x:.4f}\n20\n{y:.4f}\n30\n0.0\n'+(f'42\n{b:.8f}\n' if b else '') for x,y,b in pts)+f'0\nSEQEND\n8\n{l}\n')
    def circ(s,x,y,d,l): s.e.append(f'0\nCIRCLE\n8\n{l}\n10\n{x:.4f}\n20\n{y:.4f}\n30\n0.0\n40\n{d/2:.4f}\n')
    def text(s,x,y,h,t): s.e.append(f'0\nTEXT\n8\nLABEL\n10\n{x:.2f}\n20\n{y:.2f}\n30\n0.0\n40\n{h}\n1\n{t}\n')
    def part(s,p,x=0,y=0):
        n,nm,_,_,w,h,win,op,scr,_=p; s.poly(rrect(x,y,w,h),'CUT_OUTSIDE')
        if win: s.poly(rrect(x+win[0],y+win[1],*win[2:]),'CUT_INSIDE')
        for a,b_,d in op: s.circ(x+a,y+b_,d,'CUT_INSIDE')
        for a,b_,d in scr: s.circ(x+a,y+b_,d,'DRILL_THROUGH')
        q=min(14,h*.5); s.text(x+w/2-60 if h>30 else x+200,y+(h/2+22 if n in(2,4,5) else h/2-q/2),q,f'{n} {nm}')
    def save(s,fn,w,h):
        lt='0\nTABLE\n2\nLTYPE\n70\n1\n0\nLTYPE\n2\nCONTINUOUS\n70\n0\n3\nSolid line\n72\n65\n73\n0\n40\n0.0\n0\nENDTAB\n'
        la=f'0\nTABLE\n2\nLAYER\n70\n{len(LAY)}\n'+''.join(f'0\nLAYER\n2\n{n}\n70\n0\n62\n{c}\n6\nCONTINUOUS\n' for n,c,_,_ in LAY)+'0\nENDTAB\n'
        open(os.path.join(OUT,fn),'w',encoding='ascii',newline='\r\n').write(f'0\nSECTION\n2\nHEADER\n9\n$ACADVER\n1\nAC1009\n9\n$INSUNITS\n70\n4\n9\n$MEASUREMENT\n70\n1\n9\n$EXTMIN\n10\n0.0\n20\n0.0\n30\n0.0\n9\n$EXTMAX\n10\n{w:.1f}\n20\n{h:.1f}\n30\n0.0\n0\nENDSEC\n0\nSECTION\n2\nTABLES\n'+lt+la+'0\nENDSEC\n0\nSECTION\n2\nENTITIES\n'+''.join(s.e)+'0\nENDSEC\n0\nEOF\n')
place=lambda rows:[(BY[int(n.split()[0])],x,1250-y-h) for n,x,y,w,h in rows]
fname=lambda p:f'part-{p[0]}-{p[2]}{"-x"+str(p[3]) if p[3]>1 else ""}.dxf'
# ---------- drawings, y up
def draw(s,p,x,y,small=False):
    """x, y = lower-left corner in a drawing whose y runs down"""
    n,nm,_,_,w,h,win,op,scr,_=p; s.rect(x,y-h,w,h,BRD,INK,1.4)
    if win: a,b_,c,d,r=win; s.rect(x+a,y-b_-d,c,d,'#fff',INK,1.4,f'rx="{r*s.k:.1f}"')
    for a,b_,d in op: s.circ(x+a,y-b_,d/2)
    for a,b_,d in scr: s.circ(x+a,y-b_,max(d/2,1.6/s.k),INK)
def sheet_(rows):
    s=Sv(2500,1250,.40); s.rect(0,0,2500,1250,'#f3eee7',INK,1.5)
    for p,x,y in place(rows):
        draw(s,p,x,1250-y); w,h=p[4],p[5]; t=f'{p[0]} {p[1]}  {f0(w)} × {f0(h)}'
        if h<30: s.text(x+w+15,1250-y-4,t,12,'start',w=600)
        elif p[0]>=6: s.text(x+w/2 if p[0]==8 else x+w*.386 if p[0]==7 else x+w*.5,1250-y-(6 if p[0]==8 else h/2-9),f'{p[0]}' if p[0]==8 else '7 Base, long' if p[0]==7 else t,12,w=600)
        else: s.text(x+(WIN[1]+WIN[3]/2 if p[0]==3 else 430 if p[0]==4 else w/2),1250-y-(h/2-12 if p[0]!=4 else h/2-90),t,13,w=600)
    return s
def ticks(s,p,x,y):
    """distances from the lower-left corner, to every distinct hole position and opening edge"""
    n,nm,_,_,w,h,win,op,scr,_=p; g=9/s.k
    X=sorted({0,w}|{a for a,_,_ in scr+op}|({win[0],win[0]+win[2]} if win else set())); Y=sorted({0,h}|{b_ for _,b_,_ in scr+op}|({win[1],win[1]+win[3]} if win else set()))
    last=-1e9; lv=0
    for v in X:
        lv=(lv+1)%3 if v-last<34/s.k else 0; last=v; q=y+g+lv*16/s.k
        s.line(x+v,y+3/s.k,x+v,q,BLUE,.8); s.text(x+v,q+13/s.k,f0(v),12,c=BLUE,w=600)
    last=-1e9; lv=0
    for v in Y:
        lv=(lv+1)%3 if v-last<14/s.k else 0; last=v; q=x-g-lv*38/s.k
        s.line(x-3/s.k,y-v,q,y-v,BLUE,.8); s.text(q-3/s.k,y-v+4/s.k,f0(v),12,'end',c=BLUE,w=600)
def one(p,k,notes=()):
    s=Sv(p[4]+190/k,p[5]+90/k,k); x,y=150/k,p[5]+12/k; draw(s,p,x,y); ticks(s,p,x,y)
    for a,b_,t in notes: s.text(x+a,y-b_,t,13,w=600)
    return s
def ppage(t,body,sub): return page(t,body,sub)
qt=lambda n:f'{n} piece'+('s' if n>1 else '')
def pdf():
    lay=table(('Layer','What to do','Wat te doen'),[(f'<b>{n}</b>',e,d) for n,_,e,d in LAY])
    lst=table(('No.','Part','Qty','Size','Openings and holes'),[(p[0],p[1],p[3],f'{f0(p[4])} × {f0(p[5])}',', '.join(filter(None,[f'window {f0(p[6][2])} × {f0(p[6][3])}'+(f', corners R {p[6][4]}' if p[6][4] else ', square corners') if p[6] else '']+[f'{n} × Ø {f0(d) if d==round(d) else d}' for d,n in sorted(collections.Counter(c[2] for c in p[7]+p[8]).items(),reverse=True)])) or 'none') for p in PARTS])
    en=['Betonplex 18 mm, black, 2 sheets of 2500 × 1250. <b>Measure the board first.</b> The parts assume 18.0. If it differs by more than 0.3, call the customer before cutting.','Every part lies with its outside, the smooth visible face, up. Do not mirror any part. Turning is fine.','Everything goes right through from one side. No pockets, no countersinks, no turning over.','The lines are the finished size, without cutter compensation. Tolerance ± 0.3 on outlines, square within 0.5 per metre. Finish the four inside corners of the window with a cutter of 6 or less, so they stay as square as possible. The customer files the rest.',f'The nesting leaves {K} between parts, for a cutter of up to 10. You may nest again.','Clean edges without chips in the black film. Keep the small parts on tabs.']
    nl=['Betonplex 18 mm, zwart, 2 platen van 2500 × 1250. <b>Meet eerste de plaatdikte.</b> De maten rekenen op 18,0. Wijkt ze meer dan 0,3 af, bel dan de klant voor het frezen.','Elk onderdeel ligt met de buitenkant (gladde zichtzijde) boven. Niet spiegelen. Draaien mag.','Alles gaat volledig door, van één kant. Geen kamers, geen verzinkingen, niet omkeren.','De lijnen zijn de eindmaat, zonder freescompensatie. Tolerantie ± 0,3 op de omtrek, haaks binnen 0,5 per meter. Werk de vier binnenhoeken van het raam af met een frees van 6 of kleiner, zodat ze zo haaks mogelijk zijn. De klant vijlt de rest bij.',f'Tussen de onderdelen is {K} vrij, voor een frees tot 10. Opnieuw nesten mag.','Zuivere randen, zonder uitbraak in de zwarte film. Kleine delen op bruggetjes laten.']
    nl[0]=nl[0].replace('Meet eerste','Meet eerst')
    ul=lambda l:'<ol>'+''.join(f'<li>{x}</li>' for x in l)+'</ol>'
    L,R=BY[3],BY[4]; o=lambda t:f'<p class="cap">{t}</p>'
    pg=[page('CNC cutting, terrarium 1300 × 600 × 800',f'<div class="two"><div><h2>For the shop</h2>{ul(en)}</div><div><h2>Voor de werkplaats</h2>{ul(nl)}</div></div><h2>Layers in the DXF files / Lagen in de DXF-bestanden</h2><div class="sm">{lay}</div>','All sizes in mm / alle maten in mm. DXF files are 1:1, R12.'),
    page('Parts',lst+o('Total: 13 pieces. Files: sheet-1.dxf and sheet-2.dxf are ready nested. The folder "parts" has one file for each part, for shops that nest themselves. The quantity is in the file name.')),
    page('Sheet 1 of 2',sheet_(S1).out(),f'2500 × 1250 × 18. {K} between parts.'),page('Sheet 2 of 2',sheet_(S2).out(),f'2500 × 1250 × 18. {K} between parts. 7 is 1180 × 100, 8 is the base cross piece of 280 × 100. The empty part at the lower right is spare.')]
    s=lambda p:f'{f0(p[4])} × {f0(p[5])}, {qt(p[3])}. {p[9]}'
    pg+=[page('2 Top',one(BY[2],.68).out(),s(BY[2]))+'',page('3 Left side, with window',one(L,.80,[(WIN[1]+WIN[3]/2,WIN[0]+WIN[2]/2+12,f'window {f0(WIN[3])} × {f0(WIN[2])}'),(WIN[1]+WIN[3]/2,WIN[0]+WIN[2]/2-20,f'all four corners R {WR}' if WR else 'square corners, see note 4')]).out(),s(L)),
    page('4 Right side, with air holes',one(R,.80,[(AH[0][1]+120,DL-AH[1][0]-6,f'3 × Ø {AIR[0][2]}')]).out(),s(R)),page('5 Back',one(BY[5],.68,[(FX-70,fz-85,f'Ø {fd}, and 4 × Ø {DH} at 71.5 apart'),(BY[5][7][1][0],BH[1][1]-60,f'2 × Ø {BH[1][2]}')]).out(),s(BY[5])),
    page('Small parts',''.join(f'<h2>{p[0]} {p[1]}</h2><p class="cap" style="margin:0 0 4px">{s(p)}</p><div class="sp" style="width:{(p[4]*.62+202)/(1244*.62+202)*100:.1f}%">{one(p,.62).out()}</div>' for p in PARTS[5:8])+f'<p><b>9 Glass rest.</b> {s(BY[9])} No holes.</p>','Blue numbers count from the lower-left corner of the part.')]
    css=CSS+'ol{margin:4px 0;padding-left:20px}ol li{margin-bottom:7px}.sp svg{max-height:none}'
    open(os.path.join(HERE,'cnc-drawings.html'),'w',encoding='utf8').write(f'<!doctype html><html lang="en"><meta charset="utf-8"><title>Terrarium CNC drawings</title><style>{css}</style><body>'+''.join(pg)+'</body></html>')
if __name__=='__main__':
    os.makedirs(os.path.join(OUT,'parts'),exist_ok=True)
    for i,rows in enumerate((S1,S2),1):
        d=Dxf(); d.poly(rrect(0,0,2500,1250),'SHEET')
        for p,x,y in place(rows): d.part(p,x,y)
        d.save(f'sheet-{i}.dxf',2500,1250)
    for p in PARTS: d=Dxf(); d.part(p); d.save('parts/'+fname(p),p[4],p[5])
    with open(os.path.join(OUT,'parts-list.csv'),'w',newline='',encoding='utf-8-sig') as fh:
        w=csv.writer(fh); w.writerow(['No','Part','Qty','Length mm','Width mm','Thickness mm','File'])
        for p in PARTS: w.writerow([p[0],p[1],p[3],f0(p[4]),f0(p[5]),T,fname(p)])
    pdf(); print('ok',[fname(p) for p in PARTS])
