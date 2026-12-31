"""Edit and motion graphics for the terrarium film: rendered frames + sound -> finished film.

  python edit.py FRAMES_DIR OUT.mp4 [--audio mix.wav] [--strict] [--frames a-b] [--still N out.png] [--height 540]

FRAMES_DIR/<shot>/0001.png ...   'heat' also has t0020.png onward; FRAMES_DIR/<shot>.json holds label positions.
--frames a-b   global frames, 0-based, inclusive (sound is cut to match)
--still N PNG  one graded, titled frame; N is a global 0-based frame or shot:local, e.g. heat:90
--height       scale the video down for a preview
--strict       refuse to run when any frame or label file is missing or cut short
Without --strict a missing frame is replaced by the nearest earlier one, else the nearest later one.
Facts in the titles come from DESIGN.md. Shot lengths come from TIMELINE.md.
"""
import argparse, functools, json, math, multiprocessing as mp, os, subprocess, sys
from collections import deque
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 24
SHOTS = [('room',128),('glide',96),('explode',160),('canopy',144),('day',224),('heat',224),('air',128),('wake',128),
         ('walk1',128),('walk2',128),('eat',208),('drink',112),('final',176)]
LEN = dict(SHOTS); START = {}; TOTAL = 0
for _s, _n in SHOTS: START[_s] = TOTAL; TOTAL += _n
assert TOTAL == 1984
LABELS = {'canopy': ('halogen','uvb','heater','led','ctrl'), 'heat': ('bask','cool','heater'), 'air': ('in','out')}
DISSOLVE = {'day': 6, 'wake': 6, 'final': 6}   # incoming shot: frames mixed with the held last frame before it (eat to drink is a cut: two heads would show)
T_FIRST = 20                                               # first heat-map frame
MX, MY = 104, 76                                           # safe margins, px
WHITE, INK, BLACK = (247,247,244), (24,26,29), (0,0,0)

# ------------------------------------------------------------------ helpers
def ss(a, b, x):
    t = min(1., max(0., (x-a)/(b-a))); return t*t*(3-2*t)
def lerp(a, b, t): return a+(b-a)*t
def life(f, a, b, n=10): return ss(a, a+n, f)*(1-ss(b-n, b, f))       # fade in from a, gone at b
def curve(K, f):
    for (a, u), (b, v) in zip(K, K[1:]):
        if f <= b: return lerp(u, v, min(1, max(0, (f-a)/(b-a))))
    return K[-1][1]
FONTS = {'light': 'segoeuil.ttf', 'semi': 'segoeuisl.ttf', 'reg': 'segoeui.ttf'}      # one family: Segoe UI
@functools.lru_cache(None)
def font(w, size): return ImageFont.truetype(os.path.join(os.environ.get('WINDIR', 'C:/Windows'), 'Fonts', FONTS[w]), size)
def width(s, w, size): return font(w, size).getlength(s)

# ------------------------------------------------------------------ drawing on a float32 RGB frame (0-255)
def blend(im, mask, x, y, col, a):
    """mask: float 0-1 array, placed with its top left at integer x, y"""
    h, w = mask.shape; x0, y0, x1, y1 = max(0,x), max(0,y), min(W,x+w), min(H,y+h)
    if x1 <= x0 or y1 <= y0 or a <= 0: return
    m = mask[y0-y:y1-y, x0-x:x1-x, None]*a; r = im[y0:y1, x0:x1]; r += (np.asarray(col, np.float32)-r)*m

@functools.lru_cache(400)
def text_mask(s, w, size, fx, fy, blur):
    p = 6+3*blur; f = font(w, size); m = Image.new('L', (int(f.getlength(s))+2*p+4, int(size*1.6)+2*p), 0)
    ImageDraw.Draw(m).text((p+fx/4, p+size*1.15+fy/4), s, fill=255, font=f, anchor='ls')
    if blur: m = m.filter(ImageFilter.GaussianBlur(blur))
    return np.asarray(m, np.float32)/255, p

def text(im, s, x, y, w, size, a, col=WHITE, shadow=.5, align='l'):
    """baseline at y; quarter-pixel placement keeps moving text smooth"""
    if a <= 0: return
    if align != 'l': x -= width(s, w, size)*(1 if align == 'r' else .5)
    qx, qy = round(x*4), round(y*4); ix, fx, iy, fy = qx//4, qx%4, qy//4, qy%4
    def put(blur, c, k):
        m, p = text_mask(s, w, size, fx, fy, blur); blend(im, m if blur < 9 else np.minimum(1, m*1.6), ix-p, iy-p-int(size*1.15), c, k)
    if shadow: put(14, BLACK, a*shadow); put(3, BLACK, a*shadow*.7)
    put(0, col, a)

def stroke(im, pts, a, col=WHITE, wd=1.8, adapt=False, shadow=.35):
    """thin antialiased polyline; adapt: dark on bright ground, light on dark ground"""
    if a <= 0 or len(pts) < 2: return
    P = np.asarray(pts, np.float32); p = 7; x0, y0 = np.floor(P.min(0)).astype(int)-p; x1, y1 = np.ceil(P.max(0)).astype(int)+p
    x0, y0, x1, y1 = max(0,x0), max(0,y0), min(W,x1), min(H,y1)
    if x1 <= x0 or y1 <= y0: return
    Y, X = np.mgrid[y0:y1, x0:x1].astype(np.float32); D = np.full(X.shape, 1e9, np.float32)
    for (ax, ay), (bx, by) in zip(P, P[1:]):
        dx, dy = bx-ax, by-ay; q = np.clip(((X-ax)*dx+(Y-ay)*dy)/max(dx*dx+dy*dy, 1e-6), 0, 1); D = np.minimum(D, np.hypot(X-ax-q*dx, Y-ay-q*dy))
    m = np.clip(wd/2+.5-D, 0, 1)
    if adapt:
        r = im[y0:y1, x0:x1]; L = Image.fromarray(np.clip(r.mean(2), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5))
        k = np.clip((np.asarray(L, np.float32)-85)/45, 0, 1)[..., None]; c = np.asarray(WHITE, np.float32)*(1-k)+np.asarray(INK, np.float32)*k
        r += (c-r)*(m*a)[..., None]
    else:
        if shadow: blend(im, np.clip(1-(D-wd/2)/5, 0, 1)**2, x0, y0, BLACK, a*shadow)
        blend(im, m, x0, y0, col, a)

def dot(im, x, y, r, a, col=WHITE, ring=False, adapt=False):
    t = np.linspace(0, 2*math.pi, 25) if ring else [0, 1]
    stroke(im, [(x+r*math.cos(q), y+r*math.sin(q)) for q in t] if ring else [(x, y), (x+.01, y)], a, col, 1.8 if ring else 2*r, adapt)

def part(pts, t):
    """the first fraction t of a polyline, so leaders can draw on"""
    d = [math.dist(p, q) for p, q in zip(pts, pts[1:])]; L = sum(d)*t; out = [pts[0]]
    for p, q, n in zip(pts, pts[1:], d):
        if L >= n: out.append(q); L -= n
        else:
            if n: out.append((lerp(p[0], q[0], L/n), lerp(p[1], q[1], L/n)))
            break
    return out

def callout(im, f, a, b, pts, big, small, tx, ty, align='l', col=WHITE, adapt=False, shadow=.5, size=(40,25)):
    """dot, then leader from the part to the text, then a large line and a small line (ty: baseline of the large line)"""
    k = life(f, a, b)
    if k <= 0: return
    dot(im, *pts[0], 4.5, k, col, adapt=adapt); stroke(im, part(pts, ss(a+2, a+14, f)), k, col, adapt=adapt)
    k = life(f, a+7, b); text(im, big, tx, ty, 'semi', size[0], k, col, shadow, align)
    text(im, small, tx, ty+size[1]*1.42, 'reg', size[1], k*.94, col, shadow, align)

@functools.lru_cache(None)
def ramp_down(h0): return (np.clip((np.arange(H, dtype=np.float32)-h0)/(H-h0), 0, 1)**1.3)[:, None]
def scrim(im, k, h0=700):
    """soft darkening towards the bottom edge, under text"""
    if k > 0: im *= (1-k*ramp_down(h0))[..., None]

# ------------------------------------------------------------------ graphics per shot; f is the local frame, 1-based
def px(p): return p[0]*W, (1-p[1])*H

def g_room(im, f, L):
    k = life(f, 70, 200, 12); scrim(im, .55*k)
    text(im, 'Blue-tongue skink terrarium', MX, H-MY-58, 'light', 76, k); text(im, '124 × 65 × 80 cm', MX+4, H-MY-4, 'reg', 32, life(f, 78, 200, 12)*.95)

def g_glide(im, f, L):
    k = life(f, 14, 88); scrim(im, .5*k, 760); text(im, 'Glass on two sides', W-MX, H-MY-6, 'semi', 44, k, align='r')      # right: the skink's head passes bottom left

def explode_point(p, off, f):
    """Projects a point of the exploded box, following the assembly and camera move of film.py ('explode').
    The points in explode.json stay put while the panels move, so they are not used."""
    d = .28*math.hypot(*off)/442.; t = min(1, max(0, (f-44)/84)); q = 1-(1-ss(d, .72+d, t))**1.4; P = np.array(p, float)+np.array(off)*(1-q)
    a = lerp(-1.02, -.72, ss(1, 160, f)); s = ss(20, 140, f); r = lerp(4650, 3150, s)
    C = np.array([r*math.cos(a)+20, r*math.sin(a), lerp(2150, 1420, s)]); T = np.array([20, -40, lerp(430, 400, s)])
    z = (T-C)/np.linalg.norm(T-C); x = np.cross(z, (0,0,1)); x /= np.linalg.norm(x); y = np.cross(x, z); v = P-C; k = 45/36*W/(v@z)
    return W/2+k*(v@x), H/2-k*(v@y)

def g_explode(im, f, L):
    X = 1560; o = dict(col=INK, adapt=True, shadow=0)
    p = explode_point((598,250,788), (195,0,0), f); y = 262
    callout(im, f, 8, 106, [p, (max(p[0]+24, X-90), y), (X-18, y)], '20 mm', 'Insulation', X, y+14, **o)
    p = explode_point((620,300,430), (338,0,0), f); y = 560
    callout(im, f, 16, 106, [p, (max(p[0]+24, X-60), y), (X-18, y)], '12 mm', 'Betonplex shell', X, y+14, **o)
    p = explode_point((588,-274,120), (65,0,0), f); y = 930
    callout(im, f, 24, 106, [p, (p[0]+70, y), (X-18, y)], '5 mm', 'Waterproof liner', X, y+14, **o)

CANOPY = [  # label, large, small, in, out, text centre at mid time
    ('halogen','75 W','Basking bulb',6,60,.17), ('uvb','12 %','UVB tube',24,80,.335), ('heater','100 W','Ceramic heater',44,100,.50),
    ('led','6500 K','LED bar',62,118,.66), ('ctrl','Controller','In a dry bay',84,138,.83)]
def g_canopy(im, f, L):
    scrim(im, .62*ss(8, 22, f)*(1-ss(128, 142, f)), 760)
    scrim(im, .62*life(f, 1, 142, 12), 640); y = H-MY-46
    for key, big, small, a, b, xm in CANOPY:
        if not a <= f <= b: continue
        ax, ay = px(L[f][key]); mid = px(L[(a+b)//2][key])[0]; w = max(width(big,'semi',40), width(small,'reg',25))/2
        x = min(W-MX-w, max(MX+w, xm*W+.45*(ax-mid)))
        callout(im, f, a, b, [(min(W-24, ax), ay), (x, y-84), (x, y-46)], big, small, x, y, 'c')

HOUR = [(1,4.6),(12,5.4),(60,7.6),(84,9.6),(109,12.5),(134,15.6),(168,19.0),(200,21.2),(224,22.8)]
def g_day(im, f, L):
    k = ss(4, 16, f); h = curve(HOUR, f); n = int(h*12)*5; X0, X1, YH = 700, W-MX, H-92
    text(im, f'{n//60:02d}:{n%60:02d}', MX, H-MY-14, 'light', 84, k)
    names = [('Night',-9,18),('Dawn',18,78),('Day',78,140),('Dusk',140,196),('Night',196,999)]
    for s, a, b in names: text(im, s, MX+262, H-MY-14, 'reg', 30, k*ss(a, a+8, f)*(1-ss(b-8, b, f))*.9)
    sx = lambda q: lerp(X0, X1, (q-4)/20); sy = lambda q: YH-88*(math.cos((q-13)/12*math.pi)+.2588)/1.2588
    pts = [(sx(q), sy(q)) for q in np.linspace(4, 24, 90)]; t = ss(4, 40, f)
    stroke(im, part([(X0, YH), (X1, YH)], t), k*.32, wd=1.4, shadow=0); stroke(im, part(pts, t), k*.42, wd=1.6, shadow=0)
    done = [p for p, q in zip(pts, np.linspace(4, 24, 90)) if q < h]+[(sx(h), sy(h))]; stroke(im, done, k, wd=2.2, shadow=0)
    for s, q in (('06',6),('13',13),('20',20)): stroke(im, [(sx(q), YH-5), (sx(q), YH+5)], k*.5, wd=1.4, shadow=0); text(im, s, sx(q), YH+42, 'reg', 22, k*.72, align='c', shadow=0)
    up = ss(5.6, 7, h)*(1-ss(19, 20.4, h)); sun = tuple(lerp(c, d, up) for c, d in zip((150,170,215), (255,214,140)))
    dot(im, sx(h), sy(h), 20, k*.16, sun); dot(im, sx(h), sy(h), 8, k, sun)

RAMP = [(0,(.010,.004,.05)),(.16,(.055,.012,.22)),(.33,(.24,.018,.30)),(.50,(.62,.06,.13)),(.66,(.93,.22,.025)),(.82,(1,.58,.03)),(1,(1,.96,.62))]  # film.py, thermal look, scene-linear
def heat_bar(w):
    t = np.linspace(0, 1, w); c = np.stack([np.interp(t, [r[0] for r in RAMP], [r[1][i] for r in RAMP]) for i in range(3)], 1)
    return (np.where(c <= .0031308, c*12.92, 1.055*np.power(c, 1/2.4)-.055)*255).astype(np.float32)
def g_heat(im, f, L):
    k = ss(52, 64, f)*(1-ss(214, 224, f)); bw, bh, x, y = 520, 12, MX, H-MY-62
    if k > 0:
        r = im[y:y+bh, x:x+bw]; r += (heat_bar(bw)[None]-r)*k; stroke(im, [(x,y),(x+bw,y),(x+bw,y+bh),(x,y+bh),(x,y)], k*.45, wd=1.2, shadow=0)
        for v in (15,25,35,45): q = x+bw*(v-15)/30; text(im, f'{v} °C' if v == 45 else str(v), q, y+bh+34, 'reg', 24, k*.92, align='l' if v == 15 else 'r' if v == 45 else 'c', shadow=.3)
        text(im, 'Design targets, Northern type', W-MX, y+14, 'reg', 25, k*.95, align='r', shadow=.3); text(im, 'Illustration, not a measurement', W-MX, y+bh+34, 'reg', 22, k*.72, align='r', shadow=.3)
    b, c, h = (px(L[f][q]) for q in ('bask','cool','heater'))
    callout(im, f, 58, 136, [b, (b[0]-40, 612), (b[0]-40, 580)], '40–46 °C', 'Basking surface, target', MX, 520, size=(48,25), shadow=.85)
    xr = W-MX; lx = min(c[0], xr-20); a = 66; k = life(f, a, 222); p = [c, (lx, c[1]-60), (lx, 560)]
    dot(im, *c, 4.5, k); stroke(im, part(p, ss(a+2, a+14, f)), k)
    for s, t, k in (('21–29 °C', 'Cool end target, day', life(f, a+7, 138)), ('18–24 °C', 'Cool end target, night', life(f, 142, 222))):
        text(im, s, xr, 500, 'semi', 48, k, align='r'); text(im, t, xr, 535, 'reg', 25, k*.94, align='r')
    callout(im, f, 152, 222, [(h[0]+58, h[1]), (h[0]+150, h[1])], 'Ceramic heater only', 'At night', h[0]+172, h[1]+6, size=(38,25))

def g_air(im, f, L):
    o = px(L[f]['out']); callout(im, f, 14, 122, [o, (o[0]+70, o[1]-18), (o[0]+118, o[1]-18)], 'Warm air out', 'High, at the fan', o[0]+132, o[1]-8, size=(34,24), shadow=1.)
    i = px(L[f]['in']); x = min(i[0], W-34); callout(im, f, 22, 122, [(x, i[1]), (x, H-MY-44), (W-MX+4, H-MY-44)], 'Fresh air in', 'Low, on the right side', W-MX-14, H-MY-32, 'r')

def g_final(im, f, L):
    k = ss(84, 96, f); scrim(im, .74*k, 600)
    text(im, 'Blue-tongue skink terrarium', MX, H-MY-58, 'light', 76, k); text(im, 'From two sheets of betonplex', MX+4, H-MY-4, 'reg', 32, ss(94, 106, f)*.95)
    if f > 156: im *= 1-ss(156, 176, f)
GFX = {n[2:]: g for n, g in list(globals().items()) if n.startswith('g_')}

# ------------------------------------------------------------------ frames and grade
def whole(p):
    """a finished PNG (a frame still being written has no end chunk)"""
    try:
        with open(p, 'rb') as h: h.seek(-12, 2); return h.read(8)[4:] == b'IEND'
    except OSError: return False
def scan(root):
    idx = {}; bad = []
    for s, n in SHOTS:
        for pre, a in [('', 1)]+([('t', T_FIRST)] if s == 'heat' else []):
            have = [f for f in range(a, n+1) if whole(os.path.join(root, s, f'{pre}{f:04d}.png'))]; idx[pre+s] = have; miss = sorted(set(range(a, n+1))-set(have))
            if miss:
                runs = []
                for f in miss:
                    if runs and f == runs[-1][1]+1: runs[-1][1] = f
                    else: runs.append([f, f])
                t = ', '.join(f'{a}-{b}' if a != b else str(a) for a, b in runs[:12])+(f' ... ({len(runs)} gaps)' if len(runs) > 12 else ''); bad.append(f"{s}{' heat map' if pre else ''}: {len(miss)} of {n-a+1} missing: {t}")
    lab = {}
    for s, keys in LABELS.items():
        try: d = {int(k): v for k, v in json.load(open(os.path.join(root, s+'.json'))).items()}; assert all(k in d.get(f, ()) for f in range(1, LEN[s]+1) for k in keys); lab[s] = d
        except (OSError, ValueError, AssertionError): bad.append(f'{s}.json: missing or incomplete, no titles in this shot')
    return idx, lab, bad

def init(root, idx, lab):
    global ROOT, IDX, LAB, LUT, VIG, GRAIN
    ROOT, IDX, LAB = root, idx, lab; x = np.arange(256)/255.
    LUT = ((x+.22*x*(1-x)*(x-.40))*255).astype(np.float32)                                        # gentle S, black and white stay put
    Y, X = np.mgrid[0:H, 0:W]; r = np.hypot((X-W/2)/(W/2), (Y-H/2)/(H/2))/math.sqrt(2); VIG = (1-.10*np.clip((r-.35)/.65, 0, 1)**2).astype(np.float32)[..., None]
    n = np.random.default_rng(4).normal(0, 1, (H+128, W+128)); GRAIN = (n*1.5).astype(np.float32)[..., None]

def load(key, f):
    have = IDX[key]
    if not have: return np.zeros((H, W, 3), np.uint8)
    g = max((q for q in have if q <= f), default=have[0]); im = Image.open(os.path.join(ROOT, key.replace('theat', 'heat'), f"{'t' if key == 'theat' else ''}{g:04d}.png")).convert('RGB')
    return np.asarray(im if im.size == (W, H) else im.resize((W, H), Image.LANCZOS))

def picture(s, f, seed):
    """graded frame without titles"""
    x0 = lerp(-20, W+20, ss(24, 60, f)) if s == 'heat' else -20
    if x0 >= W+20: return load('theat', f).astype(np.float32)                                      # heat colours are left alone
    im = LUT[load(s, f)]*VIG
    if s == 'day': im[:40] *= 1-(1-ss(64, 88, f))*(1-np.clip((np.arange(40, dtype=np.float32)-18)/16, 0, 1))[:, None, None]*.93   # moonlit slat ends at the top edge
    r = np.random.default_rng(seed); a, b = r.integers(0, 128, 2); g = GRAIN[a:a+H, b:b+W]
    im += g*(.45+.55*np.minimum(1, im[..., 1:2]/70))
    if x0 > -20:
        x = np.arange(W, dtype=np.float32); m = np.clip(x0-x+.5, 0, 1)[None, :, None]; im += (load('theat', f)-im)*m
        glow = (.95*np.exp(-((x-x0)/1.6)**2)+.22*np.exp(-np.abs(x-x0)/16))[None, :, None]; im += (np.array((255,246,228), np.float32)-im)*glow
    return im

def frame(n):
    s = next(q for q, _ in reversed(SHOTS) if START[q] <= n); f = n-START[s]+1; im = picture(s, f, n); d = DISSOLVE.get(s, 0)
    if f <= d:
        i = [q for q, _ in SHOTS].index(s); p, m = SHOTS[i-1]; k = ss(0, d+1, f); im = picture(p, m, n)*(1-k)+im*k
    if s in GFX and (s not in LABELS or s in LAB): GFX[s](im, f, LAB.get(s))
    return np.clip(im+.5, 0, 255).astype(np.uint8)
def work(n): return frame(n).tobytes()

# ------------------------------------------------------------------ main
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('frames_dir'); ap.add_argument('out', nargs='?'); ap.add_argument('--audio'); ap.add_argument('--strict', action='store_true')
    ap.add_argument('--frames'); ap.add_argument('--still', nargs=2, metavar=('N', 'PNG'), action='append'); ap.add_argument('--height', type=int, default=H); ap.add_argument('--workers', type=int, default=6)
    A = ap.parse_args(); idx, lab, bad = scan(A.frames_dir)
    if bad: print(('ERROR' if A.strict else 'WARNING')+': incomplete frames'+('' if A.strict else ', nearest available ones are used')+'\n  '+'\n  '.join(bad), flush=True)
    if bad and A.strict: sys.exit(2)
    if A.audio and not os.path.isfile(A.audio): sys.exit('audio file not found: '+A.audio)
    if A.still:
        init(A.frames_dir, idx, lab)
        for n, png in A.still:
            if ':' in n: s, f = n.split(':'); n = START[s]+int(f)-1
            if not 0 <= int(n) < TOTAL: sys.exit(f'frame {n} is outside 0-{TOTAL-1}')
            Image.fromarray(frame(int(n))).save(png)
        return
    if not A.out: ap.error('OUT.mp4 is needed')
    a, b = map(int, A.frames.split('-')) if A.frames else (0, TOTAL-1)
    if not 0 <= a <= b < TOTAL: sys.exit(f'--frames must lie in 0-{TOTAL-1}')
    N = b-a+1; tmp = os.path.splitext(A.out)[0]+'.part.mp4'
    cmd = ['ffmpeg','-y','-hide_banner','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-']
    if A.audio: cmd += ['-ss',f'{a/FPS:.6f}','-i',A.audio,'-map','0:v','-map','1:a','-af','apad','-c:a','aac','-b:a','256k','-ar','48000']
    cmd += ['-vf',f'scale=-2:{A.height}:out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','slow' if A.height == H else 'veryfast','-crf','17','-pix_fmt','yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-t',f'{N/FPS:.6f}','-movflags','+faststart',tmp]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    try:
        with mp.Pool(max(1, min(6, A.workers)), init, (A.frames_dir, idx, lab)) as pool:
            q = deque(); nxt = a                                     # a short queue, so finished frames do not pile up in memory
            for i in range(a, b+1):
                while nxt <= b and len(q) < 14: q.append(pool.apply_async(work, (nxt,))); nxt += 1
                ff.stdin.write(q.popleft().get())
                if (i-a) % 240 == 239: print(f'{i-a+1}/{N}', flush=True)
        ff.stdin.close()
    except BrokenPipeError: pass
    except BaseException: ff.kill(); raise
    if ff.wait(): sys.exit('ffmpeg failed')
    os.replace(tmp, A.out); print(f'{A.out}: {N} frames, {N/FPS:.3f} s')

if __name__ == '__main__': main()
