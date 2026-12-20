from layout import *
import cadquery as c, functools,json,sys
from math import sin,cos,tan,radians
from collections import Counter
from functools import lru_cache
A=2.;a=radians(A);ca=cos(a);sa=sin(a);Z=15.0+D*sa
# Local X right, Y negative toward user, Z up. Datum: rear edge, plate upper face.
wp=c.Workplane
G=(.53,.81,.88,.36);K=(.095,.116,.15);N=(.16,.19,.235);R=(.84,.045,.055);P=(.035,.225,.208);M=(.65,.71,.75);B=(.84,.55,.18);U=(.065,.27,.54)
parts=[];sheets={}
def box(x,t,z,w,h,d,f=0):
 q=wp().box(w,h,d,centered=(True,True,False));q=q.edges('|Z').fillet(f) if f else q;return q.translate((x,-t,z))
def pin(x,t,z,r,h):return wp().circle(r).extrude(h).translate((x,-t,z))
def poly(points,z,h):return wp().polyline([(x,-t) for x,t in points]).close().extrude(h).translate((0,0,z))
def cut(b,tools):return b.cut(c.Compound.makeCompound([u.val() for u in tools]),clean=False)
def place(b,x=0,t=0,z=0):return b.translate((x,-t,z))
def tilt(q):return q.rotate((0,0,0),(1,0,0),A).translate((0,0,Z))
def add(group,n,q,col=K,flat=False):
 if not flat:q=tilt(q)
 parts.append((group,n,q.val(),col))
def sheet(n,q):
 assert q.val().isValid() and len(q.solids().vals())==1,n
 sheets[n]=q
mounts=[(16,27),(312,27),(94,180),(234,180),(23.5,216),(304.5,216)]
bolts=[(x,t) for x in [6,322] for t in (10,87,166,245)]+[(x,245) for x in (94,234)]
stabs={'Back':11.94,'ShiftL':11.94,'Enter':11.94,'ShiftR':11.94,'Space':28.1}
st=[(keys[k][0]+sg*l,keys[k][1]) for k,l in stabs.items() for sg in (-1,1)]
tx,tt=tp
# Frame plate with the factory wrist extension, defunct buttons blanked.
plate=poly([(12,22),(316,22),(316,31),(311,31),(311,233),(17,233),(17,31),(12,31)],-1.5,1.5)
plate=plate.cut(box(150,202,-3,226,40,5,2));plate=plate.cut(box(277,202,-3,7,7,5,.6))
ph=[box(x,t,-2,14.05,14.05,3,.2) for x,t,*_ in keys.values()]+[box(x,t,-2,6.8,14.4,3,.3) for x,t in st]+[pin(x,t,-2,1.65,3) for x,t in mounts]
ph.extend([pin(x,229,-2,3.2,3) for x in [24,117,211,304]]+[pin(x,165.3,-2,1.75,3) for x in [92.6,207]]+[pin(x,202,-2,1,3) for x in [269,285]])
plate=cut(plate,ph);plate=plate.cut(pin(tx,tt,-2,4.35,3)).cut(box(tx,tt-8,-2,4.5,12,3))
for x in [tx-9.525,tx+9.525]:plate=plate.cut(pin(x,tt+2.6,-2,1,3))
plate=plate.cut(poly([(144,30),(146,32),(153,32),(155,30),(156,31),(154,35),(156,39),(154,39),(152,37),(147,37),(145,39),(143,39),(145,35),(143,31)],-2,3))
sheet('01_carrier',plate);add('plate','carrier',plate,N);print('plate ok')
pcb=box(164,103.5,-6.6,284,153,1.6)
for x,r0 in [(22,8),(94,8),(234,8),(306,8)]:pcb=pcb.cut(pin(x,180,-7,r0,3))
pcb=pcb.cut(box(150,99,-7,14,10,3,1)).cut(pin(tx,tt,-7,3.55,3)).cut(box(150,121.9,-7,22,4.2,3,.7))
pins=[(0,0,2.05),(-3.81,-2.54,1.54),(2.54,-5.08,1.54)]
for dx,dt,rad in pins:pcb=cut(pcb,[pin(x+dx,t+dt,-7,rad,3) for x,t,*_ in keys.values()])
for dx in [-5.08,5.08]:pcb=cut(pcb,[pin(x+dx,t,-7,.88,3) for x,t,*_ in keys.values()])
for x,t in st:
 for dy,r0 in [(-6.9,1.55),(8.2,1.95)]:pcb=pcb.cut(pin(x,t+dy,-7,r0,3))
for x in [125.8,149.8,173.8]:
 for dx,dy,rad in [(0,0,3.2),(0,-6,1.1),(-4,-3.6,1.05)]:pcb=pcb.cut(pin(x+dx,167.6+dy,-7,rad,3))
for x,t in [(60.5,62),(130.4,62),(200.9,62),(269,62),(172.8,153.1),(92.6,165.3),(207,165.3)]:pcb=pcb.cut(pin(x,t,-7,5 if t>160 else 1.4,3))
sheet('02_board',pcb);add('pcb','FR4',pcb,P);print('pcb ok')
# Shell, independent fastening from both faces
lid=box(164,126,2.25,W,D,3,4)
window=[(20,26),(112,26),(112,42.7),(182.7,42.7),(182.7,26),(308,26),(308,173),(255.6,173),(255.6,158.8),(20,158.8)]
lid=lid.cut(poly(window,1,6).edges('|Z').fillet(1.05));lid=cut(lid,[pin(x,t,1,1.8,6) for x,t in bolts]);sheet('03_acrylic',lid);add('top','PMMA',lid,G)
# In bottom coordinates the local inclined screw axes are shifted by z*sin(a).
T=lambda t,z:t*ca+z*sa
bot=box(164,D*ca/2,0,W,D*ca,5,4)
import chassis
# U-notch, open through the back edge. The cassette replaces the sheet here.
notch = chassis.BLE_DEPTH + chassis.BLE_GAP
bot=bot.cut(box(164,notch/2-2,-1,chassis.BLE_WIDTH+2*chassis.BLE_GAP,notch+4,7,.6)).cut(box(50.5,T(110,-10),-1,13,20,7,1))
bot=cut(bot,[pin(x,t,-1,1.8,7) for x,t in bolts]);sheet('04_base',bot);add('bottom','PMMA',bot,G,True)
base = chassis.build(box,pin,poly,tilt,mounts,bolts,W,D*ca)
add('base','chassis',base,(.14,.19,.24),True)
# Smooth screw cores only; threads mate with tapped holes in the base.
for u,offset in [(52.65,4.5),(278,-5)]:
 def axial(y,r,h):return wp('XZ').center(u,14).circle(r).extrude(h).translate((0,y,0))
 tab=box(u+offset,-.9,10.5,15,1.8,7).cut(axial(2,1.18,5))
 add('dock','keeper',tab,N,True)
 add('dock','M2',axial(1.8,.77,7).union(axial(3.15,1.92,1.35)),M,True)
for i,(x,t) in enumerate(bolts):
 for flat,z in [(False,5.25),(True,0)]:
  d=1 if flat else -1;z0=z if flat else z-7.5
  screw=pin(x,t,z0,1.21,7.5).union(pin(x,t,z-1.55 if flat else z,2.85,1.55))
  screw=screw.cut(wp().center(x,-t).polygon(6,2.35).extrude(1.2).translate((0,0,z-1.7 if flat else z+.55)))
  add('fix','M3',screw,M,flat)
for x,t in mounts:
 add('fix','M2.5-top',pin(x,t,-6.4,.99,6.4).union(pin(x,t,0,2.5,1.25)),M)
for x in (25,303):
 for t in (33,230):add('feet','pad',box(x,t,-2,19,8,2,3.8),K,True)
print('frame ok')
