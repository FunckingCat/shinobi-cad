from components import *
# Sliding path along local +Y with retaining tabs off. Conservative rectangular swept volumes.
tools=[box(164,-4,-17.8,214,50.1,19),box(122,-3,-8.95,43,60,2.55),box(240,-6,-18.3,4,38,1),box(252,-6,-18,4,38,1)]
problems=[]
for j,obj in enumerate(tools):
 b=tilt(obj).val()
 for g,n,q,_ in parts:
  if g=='BLE' or (g=='dock' and n in ['keeper','M2']) or q.BoundingBox().ymax<-30:continue
  v=b.intersect(q).Volume()
  if v>1e-5:problems.append((j,g,n,v))
reports = OUT / 'checks'
reports.mkdir(parents=True, exist_ok=True)
print('BLE',problems);json.dump(problems,open(reports / ('slide.json'),'w'))
if problems: raise SystemExit(1)
