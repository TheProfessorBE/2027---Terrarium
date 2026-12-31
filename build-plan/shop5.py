"""One page for the wood shop: the pieces and a layout on the sheets. Straight cuts only; the window and holes are made at home."""
from plan5 import *
NL={1:('Bodem','Bottom'),2:('Bovenkant','Top'),3:('Linkerzijde','Left side'),4:('Rechterzijde','Right side'),5:('Achterwand','Back'),6:('Frontplank','Front board'),7:('Voet, lang','Base, long'),8:('Voet, kort','Base, short'),9:('Glassteun','Glass rest')}
num=lambda r:int(r[0].split()[0])
def lay(rows):
    s=Sv(2500,1250,.24); s.rect(0,0,2500,1250,'#fff',INK,1.6)
    for r in rows:
        _,x,y,w,h=r; n=num(r); s.rect(x,y,w,h,BRD,INK,1.1); t=f'{f0(w)} × {f0(h)}'
        if h<30: s.text(x+w+25,y+h+22,f'9:  {t}',13,'start')
        elif w<400: s.text(x+w/2,y+h/2+20,str(n),14,w=700)
        elif h<=180: s.text(x+w/2,y+h/2+19,f'{n}:  {t}',14,w=600)
        else: s.text(x+w/2,y+h/2-15,str(n),24,w=700); s.text(x+w/2,y+h/2+70,t,15)
    return s.out(3)
c=collections.Counter(); size={}
for i,rows in enumerate((S1,S2),1):
    for r in rows: c[num(r)]+=1; size[num(r)]=(i,max(r[3:]),min(r[3:]))
assert sum(c.values())==sum(1 for p in P if p[0]=='betonplex')
for n,(i,a,b_) in size.items(): assert sum(1 for p in P if p[0]=='betonplex' and sorted(dims(p))[1:]==sorted((a,b_)))>=c[n]
tb=table(('Nr.','Stuk','Aantal','Maat'),[(f'<b>{n}</b>',NL[n][0],c[n],f'<b>{f0(size[n][1])} × {f0(size[n][2])}</b>') for n in sorted(c)])
body=f'''<div class="two"><div><h2>Plaat 1</h2>{lay(S1)}</div><div><h2>Plaat 2</h2>{lay(S2)}</div></div>
<div style="margin-top:14px;width:60%">{tb}</div><p>Maten zijn eindmaten. De indeling is een voorstel.</p>'''
open(os.path.join(HERE,'shop-cut-list.html'),'w',encoding='utf8').write(f'<!doctype html><html lang="nl"><meta charset="utf-8"><title>Zaaglijst betonplex</title><style>{CSS}</style><body>'+page('Zaaglijst betonplex zwart 18 mm',body,'2 platen van 2500 × 1250. Alle maten in mm.')+'</body></html>')
print(dict(c),size)
