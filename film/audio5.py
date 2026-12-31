"""Sound for the film of the 1300 x 600 box: audio.py with a calm evening shot in place of the ticks over the lamps. Writes mix5.wav."""
import os
HERE=os.path.dirname(os.path.abspath(__file__)); s=open(os.path.join(HERE,'audio.py'),encoding='utf8').read()
def r(a,b):
    global s; assert s.count(a)==1,a; s=s.replace(a,b)
r("enumerate((9,21,25,41,57,61,73,89,93,105,121,125,137))","enumerate(())")
r("hum(cue('canopy', 1), cue('day', 1)","S.add(cue('canopy', 14), click(1500), .16, -.2, .35); S.add(cue('canopy', 14), swish(1.6, 200, 900, .4), .03, -.1, .4)\nhum(cue('canopy', 1), cue('day', 1)")
r("save('music.wav', limit(music)); save('sfx.wav', limit(sfx)); save('mix.wav', mix)","save('mix5.wav', mix)")
exec(compile(s,os.path.join(HERE,'audio.py'),'exec'))
