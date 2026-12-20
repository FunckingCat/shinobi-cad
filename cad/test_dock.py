from components import *
# Horizontal extraction (+Y): the moving slots sweep open at the front.
# Retain the rear end of each slot at its installed position.
travel = 32
h = chassis.BLE_HEIGHT
d = chassis.BLE_DEPTH
body = cut_slots(box(164,(d-travel)/2,0,chassis.BLE_WIDTH,d+travel,h))
# Sweep the inclined top face horizontally; the PCB begins at local T=27.
# Local Z falls when moving in +Y, so extend the underside downwards.
sweep = tilt(box(122,7,-10.2,43,40,3.6))
pads = tilt(box(122,5.5,-8,43,40,1.6))
tools = [('body',body),
         ('edge',sweep), ('pads',pads),
         ('door',box(130,-15,1.8,114.5,30,15.9)),
         ('controls',box(245,-15,7,21,30,6))]
for name in ('door','panel','on_off','pair'):
 b=next(q.BoundingBox() for g,n,q,_ in parts if g=='BLE' and n==name)
 assert b.ymax >= -1e-5 and b.zmin > 0, name
shell=next(q.BoundingBox() for g,n,q,_ in parts if g=='BLE' and n=='shell')
assert abs(shell.zmin)<1e-5 and abs(shell.ymax)<1e-5
problems=[]
for j,obj in tools:
 b=obj.val()
 for g,n,q,_ in parts:
  if g=='BLE' or (j in ('body','edge','pads') and g=='dock') or q.BoundingBox().ymax<-30:continue
  v=b.intersect(q).Volume()
  if v>1e-5:problems.append((j,g,n,v))
reports = OUT / 'checks'
reports.mkdir(parents=True, exist_ok=True)
print('BLE',problems);json.dump(problems,open(reports / ('slide.json'),'w'))
if problems: raise SystemExit(1)
