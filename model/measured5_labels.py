"""python measured5_labels.py FOLDER OUTDIR   Draws the measurements of measured5_dims.py on the renders of measured5.py."""
import sys,os,json,math
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import measured5_dims as MD
IN,OUT=sys.argv[1:3]; os.makedirs(OUT,exist_ok=True)
T=dict(hero='Outside',front='Front',left='Left side, with the window',right='Right side, air holes',back='Back, seen from behind',inside='Inside, front taken off')
SUB=dict(hero='',front='800 is with the 18 base.',left='Seen from outside. 800 and 206 are with the 18 base.',right='Seen from outside, to the middle of each hole. Heights from the cabinet top.',back='To the middle of each hole. Heights from the cabinet top.',inside='From board to board. Depth inside: 554.')
for i,v in enumerate(['hero','front','left','right','back','inside'],1):
    fn=os.path.join(IN,v+'.png')
    if not os.path.exists(fn): continue
    im=Image.open(fn).convert('RGBA'); W,H=im.size; u=W/3200; P={k:tuple(q) for k,q in json.load(open(os.path.join(IN,v+'.json'))).items()}
    dark=v!='hero'; col=(22,68,160,255) if dark else (255,255,255,255)
    if dark: bg=Image.new('RGBA',im.size,(243,243,240,255)); bg.alpha_composite(im); im=bg
    F=lambda s,b='seguisb.ttf': ImageFont.truetype('C:/Windows/Fonts/'+b,int(s*u)); f=F(46); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); g=lambda p:P[repr(tuple(p))]; w=max(1,round(5*u)); lab=[]
    for m in MD.D[v]:
        q=[g(p) for p in m['p']]
        if m['k']=='rect':
            for a,b in zip(q,q[1:]+q[:1]):
                n=max(1,round(math.dist(a,b)/(22*u)))
                for j in range(0,n,2): d.line([tuple(a[c]+(b[c]-a[c])*j/n for c in(0,1)),tuple(a[c]+(b[c]-a[c])*min(1,(j+1)/n) for c in(0,1))],fill=(255,190,60,255),width=w)
            continue
        if m['k']=='circ':
            (x,y),e=q; rr=math.dist(q[0],e); Y=(255,190,60,255); d.ellipse([x-rr,y-rr,x+rr,y+rr],outline=Y,width=w); d.line([x-9*u,y,x+9*u,y],fill=Y,width=w); d.line([x,y-9*u,x,y+9*u],fill=Y,width=w); continue
        if m['k']=='note':
            a,b=q
            if math.dist(a,b)>5*u: d.line([a,b],fill=col,width=max(1,round(3*u))); d.ellipse([b[0]-8*u,b[1]-8*u,b[0]+8*u,b[1]+8*u],fill=col)
            tw=d.textlength(m['t'],font=f); lab.append((a[0]+(tw/2 if m['al']=='l' else -tw/2),a[1]+(0 if math.dist(a,b)<=5*u else 24*u),m['t'])); continue
        a,b=q[:2]
        for e,h in zip(q[2::2],q[3::2]): d.line([e,h],fill=col[:3]+(150,),width=max(1,round(2.5*u)))
        d.line([a,b],fill=col,width=w); t=math.atan2(b[1]-a[1],b[0]-a[0]); s=(26 if math.dist(a,b)>130*u else 15)*u
        for p,k in((a,1),(b,-1)): d.polygon([p,(p[0]+k*s*math.cos(t+.35),p[1]+k*s*math.sin(t+.35)),(p[0]+k*s*math.cos(t-.35),p[1]+k*s*math.sin(t-.35))],fill=col)
        lab.append(((a[0]+b[0])/2,(a[1]+b[1])/2,m['t'],math.dist(a,b),abs(math.cos(t))))
    if not dark:
        sh=Image.new('RGBA',im.size,(0,0,0,0)); sh.putalpha(ov.getchannel('A').filter(ImageFilter.GaussianBlur(6*u)).point(lambda x:min(255,int(x*1.3)))); im.alpha_composite(sh)
    else:
        sh=Image.new('RGBA',im.size,(243,243,240,0)); sh.putalpha(ov.getchannel('A').filter(ImageFilter.MaxFilter(2*round(3*u)+1))); im.alpha_composite(sh)
    im.alpha_composite(ov); d=ImageDraw.Draw(im)
    for l in lab:
        x,y,t=l[:3]; tw=d.textlength(t,font=f); hh=32*u
        if len(l)>3 and l[4]>.9 and tw+40*u>l[3]-60*u: y-=62*u       # too short a line: number goes above it
        d.rounded_rectangle([x-tw/2-14*u,y-hh,x+tw/2+14*u,y+hh],10*u,fill=(243,243,240,255) if dark else (20,20,20,235)); d.text((x,y),t,font=f,fill=col,anchor='mm')
    fg=(25,25,25,255) if dark else (255,255,255,255); d.text((60*u,72*u),T[v],font=F(64),fill=fg,anchor='lm'); d.text((60*u,H-52*u),(SUB[v]+'  ' if SUB[v] else '')+'All sizes in mm.',font=F(38,'segoeui.ttf'),fill=fg,anchor='lm')
    im.convert('RGB').save(os.path.join(OUT,f'{i}-{v}.jpg'),quality=93,subsampling=0)
