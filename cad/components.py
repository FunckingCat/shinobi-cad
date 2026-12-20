from model import *
# Mechanical proxies. Keep the key stems separable.
def cross(s,b,z,h):return box(0,0,z,s,b,h).union(box(0,0,z,b,s,h))
@lru_cache(None)
def cap(w,h,off,stab):
 def taper(w,h,z,d,a,f):
  q=wp().rect(w,h).extrude(d,taper=a);return q.newObject([e for e in q.edges().vals() if e.BoundingBox().zlen>d*.9]).fillet(f).translate((0,0,z))
 q=taper(w,h,5.6,7.6,9,1.52).edges('>Z').fillet(.82)
 dish=wp('YZ').center(0,13.2+69.45).circle(70).extrude(w+4,both=True)
 q=q.cut(dish).cut(taper(w-1.6,h-1.6,5,6.45,8,.95))
 for x in ([-stab,0,stab] if stab else [0]):
  boss=pin(0,0,7,2.77,4.6).cut(cross(4.28,1.36,6.9,3.8));q=q.union(place(boss,x))
 if off:q=q.cut(pin(*off,4,4.6,11))
 return q
mx=box(0,0,-5,13.78,13.78,5,.5).union(box(0,0,0,15.55,15.55,1.1,.55)).union(wp().rect(13.45,13.45).extrude(4.65,taper=13).translate((0,0,1.1)).edges('>Z').fillet(.48)).cut(pin(0,0,.7,3.08,6)).union(pin(0,0,-7.2,1.93,2.2))
stem=pin(0,0,4.9,2.45,1.98).union(cross(4.04,1.23,6.86,3.56))
socket=box(-.6,-4,-8.5,11,5.7,1.9,.55).cut(pin(0,0,-9,2.15,3))
for dx,dt,r0 in pins[1:]:
 socket=socket.cut(pin(dx,dt,-9,.61,4));mx=mx.union(pin(dx,dt,-8.24,.39,3.3))
for i,(k,(x,t,w,h)) in enumerate(keys.items()):
 off=(round(tx-x,3),round(tt-t,3)) if k in ['G','H','B'] else None
 q=cap(w,h,off,stabs.get(k));add('caps',k,place(q,x,t),U if k=='Enter' else K)
 for group,body,col in [('MX',mx,N),('stem',stem,R),('socket',socket,K)]:add(group,k,place(body,x,t),col)
 for dx,dt in [(-6.9,-2.54),(5.7,-5.08)]:add('contact',k,box(x+dx,t+dt,-8,1.5,1.9,1.4),B)
for k,l in stabs.items():
 x,t=keys[k][:2]
 for u in (x-l,x+l):
  q=box(u,t,-5,6.45,13.8,9,.5).cut(pin(u,t,-2,2.9,7)).union(box(u,t+7.6,-4.7,2,4.6,2.7))
  for dt,r0 in [(-6.9,1.4),(8.2,1.7)]:q=q.union(pin(u,t+dt,-6.9,r0,2.3))
  q=q.cut(wp('YZ').center(-t-8.8,-3.3).circle(.83).extrude(4,both=True).translate((u,0,0)))
  add('stab',k,q,N);add('slider',k,place(stem,u,t),M)
 add('wire',k,wp('YZ').center(-t-8.8,-3.3).circle(.75).extrude(2*l+1).translate((x-l-.5,0,0)),M)
# TrackPoint, sensor board and two flex runs
add('TP','stick',pin(tx,tt,-7.9,1.48,17.4),M);add('TP','rubber',pin(tx,tt,9.5,3.65,4.25).edges('>Z').fillet(.8),R)
for i in range(-4,5):
 for j in range(-4,5):
  if i*i+j*j<=16:add('TP','dot',pin(tx+.62*i,tt+.62*j,13.75,.185,.16),R)
add('TP','bridge',box(tx,tt+2.6,-4.7,23,4,1.2,.65).cut(pin(tx,tt,-5,1.7,2)),N)
for x in [tx-9.525,tx+9.525]:add('TP','screw',pin(x,tt+2.6,-3.5,.9,3.5).union(pin(x,tt+2.6,0,1.35,.8)),M)
add('TP','sensor',box(tx,tt,-8.9,12,7,1,.6),U)
add('TP','flex',poly([(147,116),(151,116),(151,99),(227,99),(227,95),(147,95)],-9.2,.3),B)
add('TP','logic',box(230,85,-10.65,34,19,1,1),U);add('TP','FPC',box(225,94,-9.65,8,2,.45),M);add('TP','socket',box(235,78.6,-9.65,12,3,3.05),M)
add('IO','MCU',box(170.5,142.3,-8.1,7.7,7.7,1.5,.45),N)
add('IO','DIP',box(50.5,110,-10.3,9,15,3.7,.45),N)
for i in range(6):add('IO','toggle',box(50.5,104+i*2.35,-11.1,3,1.3,.8),M)
add('IO','typeC',box(42.3,27.7,-9.9,9.6,7.8,3.3,.55).cut(box(42.3,26,-9.38,8.6,7,2.26,.55)),M);add('IO','tongue',box(42.3,27,-8.5,6.5,5,.45),N)
# Cassette service face is vertical, facing +Y. Rotate the internal layout
# around X, not the mating PCB tongue. No keyboard tilt on the enclosure.
def rear_face(q):
 return q.rotate((0,0,0),(1,0,0),90).translate((0,-17.8,11.3+chassis.BLE_HEIGHT/2))
def cassette(name,q,color):
 add('BLE',name,rear_face(q),color,True)
def cut_slots(q):
 for x, sign in chassis.BLE_SIDES:
  q=q.cut(box(x, chassis.SLOT_START+10, chassis.SLOT_Z-1.05, 2.8,20,2.1))
 return q
ble=box(164,11.3,-17.8,chassis.BLE_WIDTH,chassis.BLE_HEIGHT,chassis.BLE_DEPTH,.9)
ble=ble.cut(box(130,11.3,-19,115,16.3,18.7,.8)).cut(box(229,11.3,-19,79,16,18.7,.8))
add('BLE','shell',cut_slots(rear_face(ble)),N,True)
for x in [104,156]:cassette('AA',wp('YZ').center(-11.3,-8.6).circle(7.25).extrude(50.5).translate((x-25.25,0,0)),M)
for x in [77.8,130,182.2]:cassette('contact',box(x,11.3,-14,1,9,11),B)
cassette('door',box(130,11.3,-17.8,114.5,15.9,1.3,.8),K)
cassette('radio',box(229,11.3,-12,77,14,1.2,.7),P)
cassette('panel',box(229,11.3,-17.8,78.6,15.6,1.4,.7).cut(pin(252,11,-18,2.6,2)).cut(box(238,11,-18,9,5,2,.65)),K)
cassette('on_off',box(240,11,-18.3,4,3.4,6.3),R);cassette('pair',pin(252,11,-18,2,6),N)
# Trim the inclined contact tongue at the flat front wall of the module.
tongue=tilt(box(122,22.5,-8.95,43,9,2.35,.35)).cut(box(164,chassis.BLE_DEPTH-20,0,250,40,30))
add('BLE','edge',tongue,N,True)
for i in range(20):add('BLE','pad',box(103+2*i,23.5,-6.6,1.1,4,.2),B)
print('parts',len(parts),Counter(g for g,*_ in parts))
