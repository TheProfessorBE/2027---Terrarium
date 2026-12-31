"""Soundtrack for the terrarium film. Everything is synthesised here (numpy + scipy), fixed seeds.
Writes music.wav, sfx.wav, mix.wav: 48 kHz stereo 24-bit, 1984 frames x 2000 samples.
music.wav is un-ducked; mix = ducked music + sfx, then limiter."""
import json, os, wave, zlib
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve, resample_poly
from scipy.ndimage import minimum_filter1d, uniform_filter1d
HERE = os.path.dirname(os.path.abspath(__file__))
SR, SPF, NF = 48000, 2000, 1984
N, BEAT, PADN = SPF*NF, 32000, SR*6
TOT = N + PADN
START = dict(room=0, glide=128, explode=224, canopy=384, day=528, heat=752, air=976, wake=1104,
             walk1=1232, walk2=1360, eat=1488, drink=1696, final=1808)
def rng(name): return np.random.default_rng(zlib.crc32(name.encode()))
def cue(shot, f): return int(round((START[shot] + f - 1)*SPF))           # sample of a local frame
def hz(m): return 440.*2**((m-69)/12)
def db(x): return 10**(x/20)
def filt(x, lo=None, hi=None, order=2):
    if lo and hi: s = butter(order, [lo, hi], 'band', fs=SR, output='sos')
    elif lo: s = butter(order, lo, 'high', fs=SR, output='sos')
    else: s = butter(order, hi, 'low', fs=SR, output='sos')
    return sosfilt(s, x)
def tt(d): return np.arange(int(d*SR))/SR
def edge(x, a=.002, r=.01):                                              # no clicks at the ends
    a, r = max(1, int(a*SR)), max(1, int(r*SR)); x = x.copy()
    x[:a] *= .5-.5*np.cos(np.pi*np.arange(a)/a); x[-r:] *= .5+.5*np.cos(np.pi*np.arange(r)/r); return x
def norm(x): return x/(np.abs(x).max()+1e-12)

class Bus:
    def __init__(s): s.dry = np.zeros((2, TOT)); s.wet = np.zeros((2, TOT))
    def add(s, at, x, g=1., pan=0., send=0.):
        at = int(at)
        if at < 0: x = x[..., -at:]; at = 0
        n = min(x.shape[-1], TOT-at)
        if n <= 0: return
        if x.ndim == 1:
            th = (np.clip(pan, -1, 1)+1)*np.pi/4; x = np.stack((x*np.cos(th), x*np.sin(th)))*1.19
        s.dry[:, at:at+n] += g*x[:, :n]
        if send: s.wet[:, at:at+n] += g*send*x[:, :n]
def reverb_ir(T, seed, bright=6500, pre=.018):
    r = rng(seed); n = int(T*1.25*SR); t = np.arange(n)/SR; out = np.zeros((2, n))
    for lo, hi, k in ((120, 500, 1.), (500, 1800, .9), (1800, 4500, .6), (4500, bright*1.6, .34)):
        for c in (0, 1): out[c] += filt(r.standard_normal(n), lo, hi)*np.exp(-6.9*t/(T*k))*(1-np.exp(-t/.03))*(1 if hi < 4500 else .6)
    for _ in range(14): out[r.integers(2), int(r.uniform(.004, .06)*SR)] += r.uniform(-.5, .5)*3
    out = np.pad(out, ((0, 0), (int(pre*SR), 0))); return out/np.sqrt((out**2).sum(1).mean())
def verb(x, ir): return np.stack([fftconvolve(x[c], ir[c])[:TOT] for c in (0, 1)])

# ------------------------------------------------------------------ music
M = Bus(); R = rng('music')
TAB = 4096
def table(fc, p=1.15):
    h = np.arange(1, 40); a = h**-p/np.sqrt(1+(h/fc)**6); ph = rng('tab').uniform(0, 6.28, len(h))
    return norm((a[:, None]*np.sin(2*np.pi*h[:, None]*np.arange(TAB)/TAB + ph[:, None])).sum(0))
TABS = [table(k) for k in (2.5, 5., 9., 15.)]
def osc(tab, f, n, ph):
    x = (ph + f*np.arange(n)/SR)*TAB; i = x.astype(np.int64); fr = x-i
    return tab[i % TAB]*(1-fr) + tab[(i+1) % TAB]*fr
def pad(b0, b1, notes, g, bright, att=.7, rel=1.1):
    n = int((b1-b0)*BEAT + rel*SR); t = np.arange(n)/SR; hold = (b1-b0)*BEAT/SR
    env = np.minimum(1, t/att); env = env*env*(3-2*env); q = np.clip((t-hold)/rel, 0, 1); env *= .5+.5*np.cos(np.pi*q)
    for m in notes:
        k = min(2, bright); sw = .5-.5*np.cos(2*np.pi*np.clip(t/(hold+rel), 0, 1))
        for c, p in ((-7, -.8), (6, .8), (1.5, -.25), (-2, .3)):
            f, ph = hz(m+c/100), R.uniform()
            x = osc(TABS[k], f, n, ph)*(1-.6*sw) + osc(TABS[k+1], f, n, ph)*.6*sw
            M.add(b0*BEAT, x*env*(1+.08*np.sin(2*np.pi*R.uniform(.12, .3)*t+R.uniform(0, 6))), g*db(-.10*(m-55))*.34, p, .5)
def sub(b0, b1, m, g):
    if m < 33: m += 12 if m < 28 else 0
    n = int((b1-b0)*BEAT+.12*SR); t = np.arange(n)/SR; f = hz(m)
    x = np.sin(2*np.pi*f*t) + .28*np.sin(4*np.pi*f*t+.5) + .09*np.sin(6*np.pi*f*t)
    M.add(b0*BEAT, edge(x, .06, .22)*(.65+.35*np.exp(-t/.8)), .62*g)
def modal(m, d, parts, noise=0., nb=(600, 3000), att=.0015):
    t = tt(d); f = hz(m); x = np.zeros_like(t)
    for r_, a, dec in parts:
        if f*r_ < 15000: x += a*np.exp(-t/dec)*np.sin(2*np.pi*f*r_*t + R.uniform(0, .4))
    if noise: k = int(.03*SR); x[:k] += noise*filt(R.standard_normal(k), *nb)*np.exp(-t[:k]/.005)
    return edge(x, att, .05)
def pluck(m, v): k = (72-m)/40; return modal(m, 1.8, [(1, 1, .55+k*.3), (2.001, .55*v, .36), (3.004, .38*v, .24), (4.01, .26*v, .16), (5.02, .17*v, .11), (6.03, .10*v, .08), (8.05, .05*v, .05)], .10*v, att=.003)
def marimba(m, v): return modal(m, 1.3, [(1, 1, .34+(76-m)*.012), (3.93, .22*v, .07), (9.6, .05*v, .02)], .22*v, (400, 2200))
def kalimba(m, v): return modal(m, 2.2, [(1, 1, .75), (2.0, .10, .4), (5.42, .20*v, .14), (6.3, .10*v, .08)], .14*v, (900, 4000))
def felt(m, v): return modal(m, 4., [(i*np.sqrt(1+.0004*i*i), v**(.2*i)*i**-1.35, 1.7/i**.7) for i in range(1, 8)], .06*v, (200, 1200), .005)
def glass(m, v): # soft two-operator FM bell for the thermal / air shots
    t = tt(1.6); f = hz(m); return edge(np.exp(-t/.38)*np.sin(2*np.pi*f*t + .9*v*np.exp(-t/.12)*np.sin(2*np.pi*2*f*t)), .004, .1)
def note(ins, b, m, v=.7, g=.16, pan=0., send=.4, human=.007, echo=0.):
    at = b*BEAT + R.normal(0, human)*SR; x = ins(m, v)*v
    M.add(max(0, at), x, g, pan, send)
    for k in range(1, 4 if echo else 1): M.add(at+k*.75*BEAT, filt(x, 200, 2600, 1), g*echo**k, (-1)**k*.75, send)

CH = [(0,35,(54,59,61,66)),(4,31,(54,59,62,66)),(8,38,(54,57,62,64)),(11,37,(52,57,61,64)),(14,35,(50,57,61,66)),(18,31,(50,57,59,66)),
 (20,33,(52,57,62,64)),(22,38,(54,57,62,66)),(24,31,(54,57,59,62)),(27,33,(52,57,61,64)),(30,35,(54,57,62,66)),
 (33,35,(50,54,61,66)),(35,31,(50,59,66,69)),(38,30,(57,62,66,69,74)),(41,28,(55,62,66,71)),(44,31,(55,62,64,70)),
 (47,38,(53,60,64,69)),(51,34,(53,60,62,69)),(54.5,29,(55,57,60,64)),(58,36,(52,57,62,67)),
 (61,34,(53,60,62,69)),(65,36,(55,62,64,67)),(67,33,(55,62,64,69)),(69,38,(54,59,64,69)),(73,31,(54,59,62,69)),
 (77,38,(54,57,64,69)),(79,37,(52,57,64,69)),(81,35,(54,57,62,69)),(83,31,(55,59,62,69)),
 (85,28,(55,59,62,67)),(87,30,(54,57,62,69)),(89,31,(55,59,62,71)),(91,33,(52,57,62,69)),
 (93,35,(54,57,62,66)),(97,31,(55,59,62,66)),(100,28,(55,59,62,66)),(103,33,(52,57,62,64)),
 (106,31,(54,57,59,62)),(109,30,(54,57,62,66)),(111,33,(55,59,62,64)),
 (113,38,(50,57,62,66,69)),(115,31,(50,59,62,66,71)),(117,33,(52,57,62,64,69)),(119,38,(50,57,62,64,66)),(122,0,())]
def chord(b): return [c for c in CH if c[0] <= b+1e-6][-1]
def sect(b, tab): return [v for s, v in tab if s <= b][-1]
PADG = [(0,.034),(4,.046),(8,.040),(14,.042),(22,.050),(24,.040),(33,.044),(38,.060),(44,.046),(47,.040),(61,.052),(69,.034),(77,.026),(93,.030),(106,.040),(113,.046)]
PADB = [(0,0),(4,1),(14,1),(33,0),(35,1),(38,2),(44,1),(47,1),(61,2),(69,1),(77,0),(106,1),(113,2)]
SUBG = [(0,.05),(4,.09),(8,.11),(22,.13),(33,.07),(38,.13),(44,.09),(47,.12),(61,.08),(69,.07),(77,.08),(93,.09),(106,.07),(113,.10)]
for (b, bs, v), nx in zip(CH[:-1], CH[1:]):
    e = nx[0]; pad(b, e, v, sect(b, PADG), sect(b, PADB), 1.6 if b == 0 else (.12 if b in (22, 113) else .5), 2.2 if b == 119 else 1.)
    sub(b, e, bs, sect(b, SUBG))
def arp(b0, b1, step, ins, pat, g, v=.6, octv=12, width=.5, echo=0., send=.35, acc=4):
    i = 0; b = b0
    while b < b1-1e-6:
        p = pat[i % len(pat)]
        if p is not None:
            c = chord(b)[2]; m = c[p % len(c)] + 12*(p//len(c)) + octv
            note(ins, b, m, v*(1.18 if i % acc == 0 else .85)*R.uniform(.88, 1.08), g, width*np.sin(i*2.4), send, echo=echo)
        i += 1; b += step
# room: single notes; three of them sit on the lamps (frames 26, 40, 56)
for b, m, v in ((0,66,.35),(1.625,73,.4),(2.5,74,.5),(3.5,78,.6),(4,59,.6),(4.5,81,.5),(5.5,78,.45),(6.5,74,.45),(7.25,76,.5)): note(felt, b, m, v, .26, .3*np.sin(b*3), .6, .003)
# glide / explode / canopy
arp(8, 14, .5, pluck, (0,2,1,3,2,4,3,1), .15, .55)
arp(14, 20, .5, pluck, (0,2,1,3,2,4,3,1), .15, .55); arp(20, 22, .25, pluck, (0,1,2,3,1,2,3,4), .13, .6)
for i, m in enumerate((50,57,62,66,74)): note(pluck, 22, m+12, .8, .13, -.6+.3*i, .6, .002); note(felt, 22, m, .7, .16, -.4+.2*i, .5, .002)
arp(24, 33, .25, pluck, (0,None,2,3,None,1,4,None,2,3,None,5,1,None,4,2), .13, .55, echo=.35)
for b, m in ((25,78),(26.5,76),(27,73),(28.5,76),(30,78),(31.5,81),(32.5,76)): note(kalimba, b, m, .5, .15, .25, .6)
# day: dawn, noon, dusk
for b, m in ((34,69),(35,74),(36,78),(37,81)): note(felt, b, m, .5, .24, -.2, .7)
arp(35, 38, .5, kalimba, (0,2,3,1), .08, .45, send=.6)
arp(38, 44, .25, pluck, (0,2,4,1,3,5,2,4), .105, .6, width=.8, echo=.3)
for b, m in ((38,86),(39.5,85),(40,81),(41,83),(42.5,81),(43,78)): note(felt, b, m, .6, .2, .15, .7)
for b, m in ((44,79),(45,76),(46,74)): note(felt, b, m, .4, .24, -.1, .8)
# heat / air: cooler, electronic
arp(47, 54.5, .25, glass, (0,3,1,4,2,3,1,None), .068, .6, width=.8, echo=.4, acc=8)
arp(54.5, 61, .5, glass, (0,3,1,4,2,5), .07, .5, width=.8, echo=.45, acc=6)
arp(61, 69, .5, glass, (4,2,5,3,6,3,5,2), .055, .45, width=.9, echo=.5, send=.8)
for b, m in ((62,81),(64,77),(65,79),(67,76),(68,74)): note(felt, b, m, .4, .17, .2, .8)
# skink: little motif, kalimba lead and marimba answers
MOT = [(69.5,74),(70.5,78),(71,81),(72,76),(73.5,83),(74,81),(75,78),(75.5,76),(76.5,74)]
for b, m in MOT: note(kalimba, b, m, .6, .2, .1, .45)
for b0, ln in ((77,((0,74),(.5,78),(1.5,81),(2,76),(2.5,73),(3.5,76),(4,74),(4.5,78),(5.5,83),(6,81),(7,78),(7.5,76))),
               (85,((0,79),(.5,76),(1.5,83),(2,81),(2.5,78),(3.5,74),(4,79),(4.5,83),(5.5,86),(6,81),(7,76),(7.5,73))),
               (93,((0,74),(.75,78),(1.5,81),(3.0,78),(4,83),(5.5,79),(7,78),(8,76),(9,74),(10,76),(10.5,78),(11.5,81),(12.5,76)))):
    for o, m in ln: note(kalimba, b0+o, m, .6, .165, .15, .4)
arp(77, 93, .5, marimba, (0,None,2,1,None,3,1,None), .17, .6, octv=0, width=.4, send=.2)
arp(93, 106, .5, marimba, (0,None,None,2,None,1,None,None), .17, .6, octv=0, width=.4, send=.2)
for i, m in enumerate((55,62,67,71)): note(marimba, 97, m, .75, .12, -.4+.25*i, .4, .002)
for b, m in ((106,81),(107,78),(108,74),(109,81),(110,78),(111,76),(112,74),(112.5,73)): note(kalimba, b, m, .5, .18, -.1, .7)
arp(106.5, 113, 1, marimba, (0,2,1,3), .11, .45, octv=0, send=.4)
# final: full resolution
for b in (113, 115, 117, 119):
    for i, m in enumerate(chord(b)[2]): note(felt, b+.012*i, m, .7, .10, -.5+.25*i, .55, .002)
arp(113.5, 119, .5, pluck, (0,2,4,1,3,5), .11, .55, width=.7, send=.5)
for b, m in ((113,78),(114,81),(115,83),(116,86),(117,85),(118,81),(119,86)): note(felt, b, m, .75, .24, .1, .7)
for b, m in ((119.5,81),(120,78)): note(kalimba, b, m, .35, .15, -.2, .9)
# percussion (bars restart on each cut)
def kick(): t = tt(.32); return edge(np.sin(2*np.pi*(47*t + 46*.032*(1-np.exp(-t/.032))))*np.exp(-t/.11), .002, .06)
def shaker(v): t = tt(.09); return edge(filt(R.standard_normal(len(t)), 4200, 8500)*np.exp(-t/.022)*np.minimum(1, t/.010), .002, .02)*v
def rim(): t = tt(.12); return edge((np.sin(2*np.pi*810*t)+.5*np.sin(2*np.pi*1290*t))*np.exp(-t/.016) + .3*filt(R.standard_normal(len(t)), 700, 2600)*np.exp(-t/.008), .001, .03)
def beat(b0, b1, k=0., s=0., r=0., kp=(0, 2.5), rp=(3,)):
    for i in range(int((b1-b0)*4)):
        b = b0+i/4; q = (i/4) % 4; j = R.normal(0, .004)*SR
        if k and q in kp: M.add(b*BEAT, kick(), k, 0, .03)
        if s and (i % 2 == 0 or R.uniform() < .3): M.add(max(0, b*BEAT+j), shaker(R.uniform(.5, 1)*(1 if i % 4 == 2 else .55)), s, .35, .15)
        if r and q in rp: M.add(b*BEAT+j, rim(), r, -.3, .4)
beat(8, 14, .16, .075); beat(14, 22, .17, .080, .05); beat(24, 33, .19, .085, .06)
beat(38, 44, .20, .085, .06); beat(47, 54.5, .18, .045, .045, (0, 1.5, 2.5)); beat(54.5, 61, .15)
beat(77, 93, .14, 0, .035, (0, 2), (1, 3)); beat(93, 106, .12, 0, .03, (0,), (3,)); beat(113, 119, .15, .05)
for b, g in ((22,.3),(38,.2),(113,.3)): M.add(b*BEAT, kick(), g, 0, .3)
# breaths that lead into cuts
def swell(b, d, g, lo=500, hi=3600):
    n = int(d*BEAT); e = (np.arange(n)/n)**3
    for p in (-.8, .8): M.add(b*BEAT-n, edge(filt(R.standard_normal(n), lo, hi, 1)*e, .01, .025), g, p, .6)
for b, d, g in ((8,2,.03),(14,1,.018),(22,3,.034),(33,1.5,.018),(38,3,.03),(47,1,.022),(61,2,.028),(69,1.5,.014),(113,3,.04)): swell(b, d, g)
music = filt(M.dry, 28) + .33*verb(filt(M.wet, 170), reverb_ir(2.7, 'hall'))
music = music[:, :N] + .8*filt(music, 1400, order=1)[:, :N]                # gentle air shelf

# ------------------------------------------------------------------ sound effects
S = Bus(); Q = rng('sfx')
walk = {s: json.load(open(os.path.join(HERE, s+'_events.json'))) for s in ('walk1', 'walk2')}
# bank of dry-leaf grains: short filtered noise ticks of many colours
def grain():
    kind = Q.uniform(); d = np.exp(Q.uniform(np.log(.0006), np.log(.007))); n = int(min(.04, d*7)*SR)+48; t = np.arange(n)/SR
    fc = np.exp(Q.uniform(np.log(1700), np.log(8200))); bw = Q.uniform(.25, .8)
    x = filt(Q.standard_normal(n+200), fc*(1-bw/2), min(15000, fc*(1+bw/2)), 1)[200:]*np.exp(-t/d)
    if kind < .22: x = norm(x) + .7*np.exp(-t/(d*.7))*np.sin(2*np.pi*fc*t)       # curled leaf snapping
    return edge(norm(x), .0003, .001)
BANK = [grain() for _ in range(500)]
def crackle(at, count, spread, g, pan, width=.35, shape='exp', send=.10):
    off = Q.exponential(spread, count) if shape == 'exp' else Q.uniform(0, spread, count)
    for o in off:
        a = np.exp(Q.normal(-1.3, .75)); S.add(at+o*SR, BANK[Q.integers(500)], g*min(a, 1.3)*np.exp(-.5*o/spread if shape == 'exp' else 0), pan+Q.uniform(-width, width), send)
def swish(d, lo, hi, peak=.3):                                            # a grass blade / leaf sliding
    n = int(d*SR); t = np.arange(n)/n; e = np.where(t < peak, t/peak, (1-t)/(1-peak))**1.6
    m = np.interp(np.arange(n), np.arange(0, n+400, 400), Q.uniform(.25, 1, len(np.arange(0, n+400, 400))))
    return edge(norm(filt(Q.standard_normal(n), lo, hi, 1)*e*m), .003, .01)
def thud(f=78, d=.045): t = tt(.2); return edge(norm(np.sin(2*np.pi*(f*t+20*.02*(1-np.exp(-t/.02))))*np.exp(-t/d) + .5*norm(filt(Q.standard_normal(len(t)), 90, 420))*np.exp(-t/.025)), .002, .04)
def claw(): f = Q.uniform(2300, 4300); t = tt(.03); return edge(norm(np.exp(-t/.0035)*np.sin(2*np.pi*f*t) + .5*np.exp(-t/.0018)*np.sin(2*np.pi*f*2.32*t) + .3*np.exp(-t/.001)*Q.standard_normal(len(t))), .0002, .004)
STEP, THUD, CLAW, BED = .15, .04, .05, .62                                 # a skink hardly makes a sound: steps are a soft rustle, no footfall
for shot, ev in walk.items():
    close = shot == 'walk2'; sp = np.array(ev['speed']); smax = 2.33
    for k, (f, foot) in enumerate(ev['footfalls']):
        at = cue(shot, f); front = foot < 2; side = -1 if foot % 2 == 0 else 1; prog = f/128
        pan = (.10+.05*side if front else -.10+.05*side) if close else (-.18+.34*prog + (.14 if front else -.16))
        stone = shot == 'walk1' and k < 4; lvl = (.8+.4*prog if close else .95)*Q.uniform(.85, 1.15)*(1. if front else .9)
        S.add(at, thud(Q.uniform(66, 92), Q.uniform(.035, .055)), .17*lvl*THUD, pan*.5, .05)
        if stone:
            for j in range(4): S.add(at+j*Q.uniform(.007, .015)*SR, claw(), (.16 if j == 0 else Q.uniform(.06, .13))*CLAW, pan+Q.uniform(-.1, .1), .18)
        c = .5 if stone else 1.
        crackle(at, int(30*c), .008, .38*lvl*STEP*.6, pan, .2)                    # contact
        crackle(at, int(Q.integers(75, 125)*c), Q.uniform(.045, .085), .24*lvl*STEP, pan)     # leaves giving way
        crackle(at+.10*SR, int(Q.integers(12, 30)*c), .11, .11*lvl*STEP*1.6, pan, .5)             # settling
        S.add(at, swish(Q.uniform(.16, .30), 1500, 6500, .12), .085*lvl*STEP*1.5, pan, .1)
        if not stone: S.add(at+Q.uniform(.12, .22)*SR, swish(Q.uniform(.18, .34), 3000, 9500, .45), .05*lvl*STEP*2, pan+.25*side, .12)
    # rustle and belly drag that follow the speed
    n = 128*SPF; env = np.interp(np.arange(n)/SPF, np.arange(128), sp/smax)
    gait = .55+.45*np.sin(2*np.pi*np.arange(n)/(20.5*SPF)+(1. if close else 2.))
    fade = np.minimum(1, np.minimum(np.arange(n), n-np.arange(n))/(.05*SR))
    for c, p in ((0, -.45), (1, .45)):
        drag = filt(Q.standard_normal(n), 260, 1500, 1); rough = np.interp(np.arange(n), np.arange(0, n+900, 900), Q.uniform(.3, 1, n//900+2))
        hiss = filt(Q.standard_normal(n), 2400, 7000, 1)*rough**2
        S.add(cue(shot, 1), (drag*.030*rough + hiss*.026)*env*gait*fade*(1.15 if close else 1)*BED, 1, p, .05)
    for f in range(128):
        for _ in range(Q.poisson(6*env[f*SPF]*gait[f*SPF])):
            S.add(cue(shot, f+1)+Q.integers(SPF), BANK[Q.integers(500)], .055*BED*np.exp(Q.normal(-.4, .5)), Q.uniform(-.6, .6), .1)
# tongue flicks: tiny soft wet flutter
def flick(at, g=.05, pan=0.):
    n = int(.26*SR); t = np.arange(n)/SR; e = np.sin(np.pi*np.clip(t/.26, 0, 1))**1.5*(.55+.45*np.sin(2*np.pi*17*t-1))
    S.add(at, edge(norm(filt(Q.standard_normal(n), 1100, 3600, 1)*e), .004, .02), g, pan, .12)
    for _ in range(3): S.add(at+Q.uniform(.03, .2)*SR, drop(Q.uniform(900, 1500), .012), g*.5, pan, .1)
def drop(f, d, up=.6): # bubble: rising damped sine
    t = tt(d*7); return edge(np.sin(2*np.pi*f*(t+up*t*t/(d*7)))*np.exp(-t/d), .001, .004)
for s, fs, p in (('wake',(76,98),.15),('walk1',(88,),.25),('walk2',(34,92),.05),('eat',(12,150,168),.05)):
    for f in fs: flick(cue(s, f), .055 if s != 'eat' else .06, p)
# wake: scales on stone as the head lifts
S.add(cue('wake', 34), swish(1.1, 700, 3200, .4), .022, .05, .2); crackle(cue('wake', 36), 14, .9, .035, .0, .3, 'uni')
# room: relay click, lamp hums
def click(f=1500, g=1.):
    t = tt(.09); x = np.exp(-t/.004)*np.sin(2*np.pi*f*t)+.7*np.exp(-t/.012)*np.sin(2*np.pi*f*.37*t)+.35*np.exp(-t/.0015)*Q.standard_normal(len(t)); return edge(norm(x), .0004, .02)*g
def hum(a, b, parts, g, pan, fin=.25, fout=.5):
    n = b-a; t = np.arange(n)/SR; x = sum(w*np.sin(2*np.pi*f*t+i) for i, (f, w) in enumerate(parts)); S.add(a, edge(norm(x), fin, fout), g, pan, .1)
for f, fr, p in ((26,1700,.2),(40,1350,-.25),(56,950,-.1)): S.add(cue('room', f), click(fr), .20, p, .35); S.add(cue('room', f)+.028*SR, click(fr*1.25), .06, p, .3)
end = cue('glide', 1)+int(.4*SR)
hum(cue('room', 40), end, ((100,1),(200,.6),(300,.25),(400,.12)), .012, -.2); hum(cue('room', 56), end, ((50,.8),(100,1),(150,.4),(250,.2)), .016, -.05)
S.add(cue('room', 56), swish(1.2, 200, 900, .25), .03, -.1, .4)           # filament warming
# whooshes
def whoosh(at, d, g, f0, f1, p0, p1, peak=.6, send=.25):
    n = int(d*SR); t = np.arange(n)/n; src = Q.standard_normal(n); cs = np.geomspace(150, 9000, 14); u = np.log(f0)+(np.log(f1)-np.log(f0))*t
    x = sum(filt(src, c*.8, c*1.25, 1)*np.exp(-.5*((np.log(c)-u)/.38)**2) for c in cs)
    e = np.where(t < peak, t/peak, (1-t)/(1-peak)); e = e*e*(3-2*e); x = norm(x*e); th = ((p0+(p1-p0)*t)+1)*np.pi/4
    S.add(at, np.stack((edge(x*np.cos(th)), edge(x*np.sin(th)))), g, 0, send)
whoosh(cue('glide', 1)-6000, 2.6, .035, 300, 1100, -.6, .6, .35)
for f, d, g, a, b, p in ((40,1.6,.085,260,1300,(-.7,.3)),(62,1.5,.085,320,1700,(.7,-.3)),(80,1.5,.095,380,2200,(-.5,.5)),(100,1.2,.10,420,2500,(.5,-.1))): whoosh(cue('explode', f), d, g, a, b, *p, .7)
def wood(f): t = tt(.16); x = sum(a*np.exp(-t/d)*np.sin(2*np.pi*f*r*t) for r, a, d in ((1,1,.022),(2.57,.45,.011),(4.6,.2,.006)))+.35*norm(filt(Q.standard_normal(len(t)), 300, 2400))*np.exp(-t/.006); return edge(norm(x), .0006, .04)
for i, (f, fr, g) in enumerate(((104,520,.07),(107,610,.06),(110,430,.08),(114,560,.075),(118,390,.12),(121,470,.09),(124,350,.13),(128,290,.18))):
    S.add(cue('explode', f), wood(fr), g, .6*(-1)**i*(1-i/9), .3); S.add(cue('explode', f), thud(95, .03), g*.6, 0, .1)
# canopy: small tech ticks on the 16th grid, moving left to right
for i, f in enumerate((9,21,25,41,57,61,73,89,93,105,121,125,137)):
    t = tt(.05); fr = (2600, 3400, 2100)[i % 3]; S.add(cue('canopy', f), edge(np.exp(-t/.006)*np.sin(2*np.pi*fr*t), .0008, .01), .035, -.7+1.4*f/144, .35)
hum(cue('canopy', 1), cue('day', 1), ((100,1),(200,.5),(300,.2)), .007, 0, .4, .3); whoosh(cue('canopy', 1), 5.4, .02, 500, 900, -.8, .8, .5)
# day / heat ambience
def bird(at, g, pan, base):
    k = Q.integers(2, 6); o = 0
    for _ in range(k):
        d = Q.uniform(.05, .13); t = tt(d); f = base*Q.uniform(.9, 1.15); sw = Q.uniform(-.25, .3)
        S.add(at+o*SR, edge(np.sin(2*np.pi*(f*t+f*sw*t*t/(2*d)+14*np.sin(2*np.pi*28*t)/28))*np.sin(np.pi*t/d)**2, .004, .006), g*Q.uniform(.5, 1), pan, 1.2); o += d+Q.uniform(.03, .12)
for f, g, p, b in ((26,.010,-.6,3300),(40,.015,.5,2700),(52,.020,-.3,3900),(64,.020,.7,3100),(78,.024,-.7,2800),(92,.022,.2,3600),(104,.018,.6,4100),(118,.020,-.5,2900),(136,.014,.4,3300),(150,.010,-.2,2600)): bird(cue('day', f), g, p, b)
def crickets(a, b, g, pan, f, rate, fin, fout):
    n = b-a; t = np.arange(n)/SR; ph = (t*rate) % 1; tr = np.where(ph < .45, np.sin(np.pi*3*ph/.45)**2, 0.); S.add(a, edge(np.sin(2*np.pi*f*t)*tr, fin, fout), g, pan, .8)
for p, f, r_ in ((-.7,4150,1.9),(.6,4420,2.3)):
    crickets(cue('day', 1), cue('day', 44), .011, p, f, r_, .3, .9); crickets(cue('day', 160), cue('day', 224), .013, p, f, r_, 1.4, .1); crickets(cue('heat', 140), cue('air', 1), .009, p, f, r_, 1., .3)
whoosh(cue('heat', 22), 1.9, .12, 350, 3800, -.85, .85, .55, .4)          # heat wipe 24-60
n = int(1.9*SR); t = np.arange(n)/SR; S.add(cue('heat', 22), edge(np.sin(2*np.pi*(110*t+60*t*t))*np.sin(np.pi*t/1.9)**2, .01, .01), .03, 0, .4)
S.add(cue('heat', 122), click(900), .06, .2, .35); S.add(cue('heat', 130), click(700), .06, -.1, .35); hum(cue('heat', 130), cue('air', 1), ((60,1),(120,.7),(180,.2)), .013, 0, .8, .3)
# air: flow from right to left, with the fan
n = 128*SPF; t = np.arange(n)/n; e = np.clip((t*128-5)/28, 0, 1)*np.clip((1-t)/.05, 0, 1)
for lo, hi, g, ph in ((300,800,.020,0),(700,1800,.016,2),(1600,4200,.009,4)):
    x = filt(Q.standard_normal(n), lo, hi, 1)*e*(.6+.4*np.sin(2*np.pi*t*(3+ph/2)+ph)); th = (.7-1.4*t+.25*np.sin(9*t+ph)+1)*np.pi/4; S.add(cue('air', 1), np.stack((x*np.cos(th), x*np.sin(th))), g*1.6, 0, .25)
hum(cue('air', 6), cue('wake', 1), ((92,1),(184,.6),(276,.3),(644,.08)), .011, -.5, 1., .3)
# eat: reach through leaves, shell, crunches
for f in (28,31,35,39,44,48): crackle(cue('eat', f), 16, .06, .11, .1*Q.uniform(-1, 1), .4)
S.add(cue('eat', 28), swish(.8, 1800, 6500, .4), .045, .05, .15); S.add(cue('eat', 51), thud(110, .03), .09, 0, .1); S.add(cue('eat', 51), swish(.14, 700, 2600, .2), .05, 0, .1)
def crunch(at, g, bits, body):
    g *= .7
    S.add(at, claw(), g*.6, 0, .08); S.add(at, thud(body, .03), g*.45, 0, .08)
    for o in np.sort(np.r_[0, 0, .002, Q.exponential(.035, bits)]):
        fr = np.exp(Q.uniform(np.log(700), np.log(4200))); d = Q.uniform(.0015, .006); t = tt(d*8)
        x = np.exp(-t/d)*(np.sin(2*np.pi*fr*t)*.7+filt(Q.standard_normal(len(t)), 500, 6500, 1)); S.add(at+o*SR, edge(norm(x), .0003, .002), g*Q.uniform(.25, .7)*np.exp(-o/.09), Q.uniform(-.25, .25), .10)
    S.add(at+.03*SR, swish(.20, 450, 1700, .3), g*.30, 0, .08)              # wet
    for _ in range(3): S.add(at+Q.uniform(.03, .2)*SR, drop(Q.uniform(420, 900), .010), g*.18, 0, .08)
crunch(cue('eat', 64), .36, 34, 120); S.add(cue('eat', 64), wood(1150), .14, 0, .15)
for f, g in ((82,.24),(101,.22),(118,.18),(135,.15)): crunch(cue('eat', f), g, 24, Q.uniform(95, 125))
S.add(cue('eat', 145), swish(.28, 220, 900, .5), .06, 0, .08); S.add(cue('eat', 147), drop(210, .035, .9), .08, 0, .08)
# drink: laps, drips
for i, f in enumerate((23,37,51,65,79,93)):
    a = cue('drink', f); S.add(a, swish(.09, 900, 4200, .12), .075, .05, .2); S.add(a, drop(Q.uniform(560, 760), .020), .10, .05, .3)
    for _ in range(4): S.add(a+Q.uniform(.02, .20)*SR, drop(Q.uniform(700, 1900), Q.uniform(.006, .016)), Q.uniform(.02, .055), Q.uniform(-.35, .4), .35)
for f in (30, 58, 86, 101): S.add(cue('drink', f), drop(Q.uniform(1100, 1500), .024, .35), .035, Q.uniform(-.5, .5), .8)
whoosh(cue('final', 1), 4.5, .028, 700, 260, -.3, .3, .3)
# quiet room tone throughout
for p in (-.8, .8): S.add(0, edge(filt(Q.standard_normal(N), 70, 420, 1)*.0035 + filt(Q.standard_normal(N), 800, 3500, 1)*.0009, 1., 2.5), 1, p)
sfx = filt(S.dry, 30) + .30*verb(filt(S.wet, 200), reverb_ir(.9, 'small', pre=.008))
sfx = filt(sfx[:, :N], hi=11500)                                          # no brittle top

# ------------------------------------------------------------------ mix and master
def kweight(x):
    from scipy.signal import lfilter
    x = lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x)
    return lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], x)
def lufs(x):
    k = kweight(x)**2; h = 4800; c = np.concatenate((np.zeros((2, 1)), np.cumsum(k, 1)), 1); i = np.arange(0, x.shape[1]-4*h+1, h)
    z = ((c[:, i+4*h]-c[:, i])/(4*h)).sum(0); L = -.691+10*np.log10(z+1e-15); a = L > -70; r = -.691+10*np.log10(z[a].mean())-10
    return -.691+10*np.log10(z[a & (L > r)].mean())
def limit(x, ceil=db(-1.6)):
    pk = np.abs(resample_poly(x, 4, 1, axis=1)).max(0)[:4*x.shape[1]].reshape(-1, 4).max(1); w = 240
    g = np.minimum(1, ceil/(pk+1e-9)); g = minimum_filter1d(g, 2*w+1); g = uniform_filter1d(g, w); return x*uniform_filter1d(g, w)
end = np.ones(N); k = int(1.6*SR); end[-k:] = (.5+.5*np.cos(np.pi*np.arange(k)/k)); end[-SPF:] = 0.; start = np.minimum(1, np.arange(N)/480.)
trim = np.ones(N)                                                         # level ride between shots
for k_, v in dict(day=.88, heat=1.2, air=1.15, wake=1., drink=1.1, final=.64).items(): trim[START[k_]*SPF:] = v
music *= uniform_filter1d(trim, 4800)
music *= end*start; sfx *= end*start
music *= db(-17.5-lufs(music)); 
LVL = dict(room=1.6, glide=1.8, explode=1.2, canopy=2., day=1.9, heat=1.2, air=1.4, wake=1.8, walk1=1.6, walk2=1.5, eat=1.4, drink=2., final=1.5)
lv = np.zeros(N)
for k_, v in LVL.items(): lv[START[k_]*SPF:] = v
sfx *= 1.45*uniform_filter1d(lv, 960); sfx = .5*np.tanh(sfx/.5)              # denser rustle, fewer needle peaks
# sidechain: music gives way under rustling and crunches, plus a slow dip in the skink shots
e = np.abs(filt(sfx, 1000, 9000)).max(0); b, = (np.exp(-1/(.09*SR)),); from_scipy = sosfilt([[1-b, 0, 0, 1, -b, 0]], e)
fr = np.zeros(N); fr[cue('walk1', 14):cue('eat', 150)] = 1; fr = uniform_filter1d(fr, 24000)
duck = db(-(1.5*fr + 4.5*fr*np.clip(from_scipy/.03, 0, 1))); duck = uniform_filter1d(duck, 1200)
mix = music*duck + sfx
for _ in range(3): mix = limit(mix*db(-16-lufs(mix)))
def save(name, x):
    x = x - x.mean(1, keepdims=True)*(np.abs(end) > 0); d = rng(name).triangular(-1, 0, 1, x.shape)*(end > 0)
    q = np.clip(np.round(x.T*8388607 + d.T), -8388608, 8388607).astype('<i4')
    with wave.open(os.path.join(HERE, name), 'wb') as w:
        w.setnchannels(2); w.setsampwidth(3); w.setframerate(SR); w.writeframes(np.ascontiguousarray(q).view(np.uint8).reshape(-1, 2, 4)[:, :, :3].tobytes())
    print(f'{name}: {x.shape[1]} samples, {lufs(x):.2f} LUFS, sample peak {20*np.log10(np.abs(x).max()):.2f} dBFS')
save('music.wav', limit(music)); save('sfx.wav', limit(sfx)); save('mix.wav', mix)
