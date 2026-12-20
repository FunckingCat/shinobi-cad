# CadQuery 2.8.0. Layout study only; not production geometry.
from pathlib import Path
import math,csv,os
import cadquery as c
out = Path(__file__).resolve().parents[1] / 'exports'
(out / 'parts').mkdir(parents=True, exist_ok=True)
os.chdir(out)
W,D=313,235
ANGLE=3.0 # placeholder, measure with feet folded
base,top,front=5,3,14
A=math.radians(ANGLE);L=D/math.cos(A)
# TEX guide image 00, resampled to 1100 px. Approximate, no lens correction.
s=19.05/49
X=lambda x:W/2+(x-567)*s
Y=lambda y:L-((y-72)*s)
a=c.Assembly(name='Shinobi_ANSI_study')
def put(name,obj,color,tilt=True):
 if tilt:obj=obj.rotate((0,0,0),(1,0,0),ANGLE).translate((0,0,front))
 a.add(obj,name=name,color=c.Color(*color))
def box(w,d,h,x,y,z):return c.Workplane('XY').box(w,d,h,centered=(False,False,False)).translate((x,y,z))
glass=(.56,.81,.9,.42);dark=(.09,.10,.12);gray=(.23,.25,.29)
put('Bottom',box(W,D,base,0,0,0),glass,False)
# Separate rails leave the rear open for the real BLE cassette.
for x in [0,W-4]:
 rail=c.Workplane('YZ').polyline([(0,base),(D,base),(D,front+D*math.tan(A)),(0,front)]).close().extrude(4).translate((x,0,0))
 put('Rail_'+str(x),rail,dark,False)
outline=[(193,103),(410,103),(410,148),(611,148),(611,100),(940,100),(940,482),(803,482),(803,447),(193,447)]
cut=c.Workplane('XY').polyline([(X(x),Y(y)) for x,y in outline]).close().extrude(8).translate((0,0,-1))
lid=box(W,L,top,0,0,0).cut(cut)
put('Top',lid,glass);c.exporters.export(lid.faces('>Z').wires().toPending(),'parts/03_acrylic.dxf')
put('PCB_envelope',box(298,152,1.6,7.5,L-160,-7.6),(.07,.22,.19))
put('Plate_envelope',box(298,152,1.5,7.5,L-160,-1.5),gray)
keys=[]
def row(y,xs,h=17,w=17):
 for x in xs:
  px,b=x if isinstance(x,tuple) else (x,w);keys.append((X(px),Y(y),b,h))
row(149,[220,823],30,13);row(128,[296,339,382,638,680,722,766,870,913],14,14)
row(171,[275,318,361,404,456,499,542,585,638,680,723,767,870,913],14,14)
row(222,[219+49*i for i in range(13)]+[(886,34)])
row(272,[(231,26)]+[293+49*i for i in range(12)]+[(898,26)])
row(321,[(238,30)]+[306+49*i for i in range(11)]+[(880,40)])
row(371,[(250,39)]+[330+49*i for i in range(10)]+[(869,46)])
row(420,[220,(274,21),330,(385,21),(527,81),(670,21),725,(775,19)])
for y in [419,459]:row(y,[828,871,914],13,14)
tx,ty=X(526),Y(339)
cap=c.Workplane('XY').center(tx,ty).circle(4.9).extrude(18)
put('TrackPoint',c.Workplane('XY').center(tx,ty).circle(4).extrude(13),(.86,.03,.04))
with open('caps.csv','w') as f:
 writer=csv.writer(f);writer.writerow(['id','x_mm','y_mm','width_mm','depth_mm'])
 for i,(x,y,w,h) in enumerate(keys):
  b=box(w,h,8,x-w/2,y-h/2,4).edges('|Z').fillet(1.5).edges('>Z').fillet(.8)
  if abs(x-tx)<16 and abs(y-ty)<15:b=b.cut(cap)
  put('Cap_'+str(i),b,dark if w!=40 else (.07,.24,.49));writer.writerow([i,*[round(q,2) for q in (x,y,w,h)]])
a.export('Shinobi.step');m=c.importers.importStep('Shinobi.step');sol=m.solids().vals();print(len(keys),len(sol),m.val().isValid());assert len(sol)==len(keys)+7 and m.val().isValid()
bounds=[v.BoundingBox() for v in sol]
for i,b in enumerate(sol):
 for j,d in enumerate(sol[:i]):
  if any(min(getattr(bounds[k],q+'max') for k in (i,j))-max(getattr(bounds[k],q+'min') for k in (i,j))<.00001 for q in 'xyz'):continue
  if b.intersect(d).Volume()>1e-4:print('overlap',i,j)