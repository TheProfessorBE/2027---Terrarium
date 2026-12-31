"""Measurements drawn on the renders, mm in tank coordinates. dim: line between two points, ext: the edges it refers to. note: label with a leader. rect: dashed outline."""
from params import *
HL,HD=L/2,D/2; A=60; Bz=125
def dim(p,q,t,*ext,side=None): return dict(k='dim',p=[p,q,*[x for e in ext for x in e]],t=t,side=side)
def note(at,to,t,al='l'): return dict(k='note',p=[at,to],t=t,al=al)
def rect(*c): return dict(k='rect',p=list(c),t='')
y=-HD-8
D=dict(
hero=[dim((-HL,-HD-28,6),(HL,-HD-28,6),'1240'),dim((-HL-32,-HD,6),(-HL-32,HD,6),'650'),dim((-HL-30,-HD-30,0),(-HL-30,-HD-30,H),'800')],
front=[dim((-HL,y,-A),(HL,y,-A),'1240',((-HL,y,0),(-HL,y,-A-15)),((HL,y,0),(HL,y,-A-15))),
 dim((-HL-140,y,0),(-HL-140,y,H),'800',((-HL,y,0),(-HL-155,y,0)),((-HL,y,H),(-HL-155,y,H))),
 dim((-HL-60,y,Z_DAM),(-HL-60,y,Z_CEIL),'423',((-HL+37,y,Z_DAM),(-HL-75,y,Z_DAM)),((-HL+37,y,Z_CEIL),(-HL-75,y,Z_CEIL))),
 dim((-XI,y,440),(XI,y,440),'glass opening 1166'),
 dim((HL+60,y,Z_CEIL),(HL+60,y,H),'150',((HL,y,Z_CEIL),(HL+75,y,Z_CEIL)),((HL,y,H),(HL+75,y,H)),side='r'),
 dim((HL+60,y,FEET),(HL+60,y,Z_DAM),'207',((HL,y,FEET),(HL+75,y,FEET)),((HL,y,Z_DAM),(HL+75,y,Z_DAM)),side='r'),
 note((HL+60,y,-35),(HL,y,10),'feet 20')],
left=[dim((-HL,HD,-A),(-HL,-HD,-A),'650',((-HL,HD,0),(-HL,HD,-A-15)),((-HL,-HD,0),(-HL,-HD,-A-15))),
 dim((-HL,HD+110,0),(-HL,HD+110,H),'800',((-HL,HD,0),(-HL,HD+125,0)),((-HL,HD,H),(-HL,HD+125,H))),
 dim((-HL,WIN_Y0,H+45),(-HL,WIN_Y1,H+45),'window 545',((-HL,WIN_Y0,Z_CEIL),(-HL,WIN_Y0,H+60)),((-HL,WIN_Y1,Z_CEIL),(-HL,WIN_Y1,H+60))),
 dim((-HL,-HD-50,Z_DAM),(-HL,-HD-50,Z_CEIL),'423',((-HL,WIN_Y0,Z_DAM),(-HL,-HD-65,Z_DAM)),((-HL,WIN_Y0,Z_CEIL),(-HL,-HD-65,Z_CEIL)),side='r'),
 note((-HL,WIN_Y1-20,120),(-HL,(HD+WIN_Y1)/2,300),'60 at the back'),note((-HL,-150,120),(-HL,(-HD+WIN_Y0)/2,300),'45 at the front','r'),
 note((-HL,-HD+90,-105),(-HL,-HD+90,-105),'FRONT','r'),note((-HL,HD-10,-105),(-HL,HD-10,-105),'BACK')],
right=[dim((HL,-HD,-A),(HL,HD,-A),'650',((HL,-HD,0),(HL,-HD,-A-15)),((HL,HD,0),(HL,HD,-A-15))),
 dim((HL,HD+110,0),(HL,HD+110,H),'800',((HL,HD,0),(HL,HD+125,0)),((HL,HD,H),(HL,HD+125,H)),side='r'),
 rect((HL,-270,259),(HL,30,259),(HL,30,319),(HL,-270,319)),rect((HL,-140,709),(HL,140,709),(HL,140,743),(HL,-140,743)),
 dim((HL,-270,360),(HL,30,360),'air inlet hole 300 × 60',((HL,-270,319),(HL,-270,375)),((HL,30,319),(HL,30,375))),
 dim((HL,-HD,205),(HL,-270,205),'55',((HL,-270,259),(HL,-270,190))),
 dim((HL,-HD-50,FEET),(HL,-HD-50,259),'239',((HL,-HD,FEET),(HL,-HD-65,FEET)),((HL,-270,259),(HL,-HD-65,259))),
 dim((HL,-140,655),(HL,140,655),'dry bay vent hole 280 × 34',((HL,-140,709),(HL,-140,640)),((HL,140,709),(HL,140,640))),
 dim((HL,-HD,655),(HL,-140,655),'185'),
 note((HL,-HD+10,-105),(HL,-HD+10,-105),'FRONT'),note((HL,HD-90,-105),(HL,HD-90,-105),'BACK','r')],
inside=[dim((-XI,y,-A),(XI,y,-A),'inside length 1166',((-XI,y,Z_FLOOR),(-XI,y,-A-15)),((XI,y,Z_FLOOR),(XI,y,-A-15))),
 dim((HL+60,y,Z_FLOOR),(HL+60,y,Z_CEIL),'593',((XI,y,Z_FLOOR),(HL+75,y,Z_FLOOR)),((XI,y,Z_CEIL),(HL+75,y,Z_CEIL)),side='r'),
 dim((HL+150,y,0),(HL+150,y,H),'800',((HL,y,0),(HL+165,y,0)),((HL,y,H),(HL+165,y,H)),side='r'),
 dim((-HL-60,y,Z_FLOOR),(-HL-60,y,Z_SUB),'140',((-XI,y,Z_FLOOR),(-HL-75,y,Z_FLOOR)),((-XI,y,Z_SUB),(-HL-75,y,Z_SUB))),
 dim((LAMP_X,y,BASK_TOP),(LAMP_X,y,610),'363'),dim((-520,y,BASK_TOP),(-520,y,689),'442',((-540,y,689),(-500,y,689)),((-540,y,BASK_TOP),(-340,y,BASK_TOP))),
 dim((-255,y,BASK_TOP),(-255,y,514),'267',((-431,y,514),(-240,y,514)),((-380,y,BASK_TOP),(-240,y,BASK_TOP)),side='r')],
top=[dim((-HL,-HD-60,H),(HL,-HD-60,H),'1240',((-HL,-HD,H),(-HL,-HD-75,H)),((HL,-HD,H),(HL,-HD-75,H))),
 dim((HL+90,-HD,H),(HL+90,HD,H),'650',((HL,-HD,H),(HL+105,-HD,H)),((HL,HD,H),(HL+105,HD,H)),side='r'),
 dim((-HL,HD+50,H),(LAMP_X,HD+50,H),'249',((-HL,HD,H),(-HL,HD+150,H)),((LAMP_X,LAMP_Y,H),(LAMP_X,HD+65,H))),
 dim((-HL,HD+130,H),(-60,HD+130,H),'560',((-60,10,H),(-60,HD+145,H))),
 dim((-HL-60,-HD,H),(-HL-60,LAMP_Y,H),'349',((-HL,-HD,H),(-HL-155,-HD,H)),((LAMP_X,LAMP_Y,H),(-HL-75,LAMP_Y,H))),
 dim((-HL-140,-HD,H),(-HL-140,UVB_Y,H),'547',((-575,UVB_Y,H),(-HL-155,UVB_Y,H))),
 dim((306,HD+50,H),(XI,HD+50,H),'dry bay 277',((306,YI,H),(306,HD+65,H)),((XI,YI,H),(XI,HD+65,H)))])
