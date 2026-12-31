"""blender -b -P film5.py -- SHOT FOLDER samples scale% first last step     Film shots of the 1300 x 600 box: film.py with the box of box5.py.
The shot called 'canopy' is now the evening shot with the LED glow."""
import os,re,sys
H5=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H5)
def film_text():
    m=open(os.path.join(H5,'measured.py'),encoding='utf8').read(); P_=eval("'''"+m.split("PATCH='''",1)[1].split("'''",1)[0]+"'''")
    f=open(os.path.join(H5,'film.py'),encoding='utf8').read()
    def r(t,a,b): assert t.count(a)==1,(t.count(a),a); return t.replace(a,b)
    P_=r(P_,'LAMP_FACE=610; UVB_Z=701','LAMP_FACE=610; UVB_Z=701; L,D=1300,600; WALL=18; XI,YI=622,276; WIN_Y0,WIN_Y1=-225,235; WALL_GAP=100')
    # rock wall up to the top strips, thin where the UVB kit hangs
    P_+="\nR_(\"read(),'habitat.py'\",\"read().replace('z1=648','z1=774').replace('            if mask: t*=','            t=11+(t-11)*(1-.88*sst(650,700,z))\\\\n            if mask: t*='),'habitat.py'\")\n"
    P_+="\nR_(\"read(),'room.py'\",\"read().replace('PRX=808','PRX=838'),'room.py'\")\n"          # H2S, 492 wide, 10 from the right end of the 2000 cabinet
    k="__file__=os.path.join(HERE,'build.py')"; f=r(f,k,P_+k)
    assert f.count('(-150,-275,660)')==1 and f.count('-150,-275,660')==2; f=f.replace('-150,-275,660','-150,-232,618'); f=r(f,'(V3((0,60,230))-V3((-150,-232,618)))','(V3((-150,60,230))-V3((-150,-232,618)))')   # square to the front, so it cannot graze the frame
    f=r(f,'import skink_v3 as SR\n',"exec(compile(open(os.path.join(HERE,'shell5.py'),encoding='utf8').read(),'shell5.py','exec'))\nimport skink_v3 as SR\n")
    f=r(f,"{'explode':'exploded','canopy':'canopy'}","{'explode':'exploded'}"); f=r(f,"explode=-.1,canopy=0)","explode=.05,canopy=.55)")
    # first and last picture show the whole 2 m cabinet, floor to shelf
    f=r(f,"(-1500,-2850,960),(-1180,-1900,720),(150,0,390),(-10,0,350),38,40,9","(-560,-3750,860),(-1080,-2050,720),(330,0,190),(20,0,350),33,38,9")
    f=r(f,"(-1500,-2900,980),(0,0,340),(300,0,400),38,36,9","(-560,-3750,860),(0,0,340),(330,0,190),38,33,9")
    f=r(f,"startswith('foot')","startswith('base')"); f=r(f,"GR.location.z=GZ+.4+min","GR.location.z=GZ+.4+.021+min")
    f=r(f,"lamps(k3,k2,k,.20,.22","halo(34*ss(10,40,f)); lamps(k3,k2,k,.20,.22")
    f=r(f,"elif SHOT=='canopy':\n",'''elif SHOT=='canopy':
    soft=light('AREA',-2200,-3200,2600,0,(1,.88,.74),2.2,2.2); soft.rotation_euler=(V3((0,0,350))-V3((-2200,-3200,2600))).to_track_quat('-Z','Y').to_euler(); soft.visible_glossy=False
    def upd(f):
        sit(f); soft.data.energy=20; halo(34*ss(16,58,f)); lamps(sp=1.7,uv=1.1,led=1.25,room=.07,world=.10,out=.10,outc=(.35,.48,.85),roomc=(.62,.74,1),ledc=(1,.86,.68))
        move(f,(-1500,-1350,520),(-330,-2050,640),(-250,-60,400),(40,0,430),40,36,11)
elif SHOT=='canopy_old':
''')
    f=r(f,"M('ABSOLUTE',X_),.5815)","M('ABSOLUTE',X_),.632)"); f=r(f,"Y_,-.313)","Y_,-.272)"); f=r(f,"M('LESS_THAN',Y_,.30)","M('LESS_THAN',Y_,.283)")
    return f
if __name__=='__main__': exec(compile(film_text(),os.path.join(H5,'film.py'),'exec'))
