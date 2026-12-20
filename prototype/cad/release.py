from components import *
import re
out = OUT / 'parts'
out.mkdir(parents=True, exist_ok=True)
for n,q in sheets.items():
 c.exporters.export(q,str(out/(n+'.step')));c.exporters.export(q.faces('>Z').wires().toPending(),str(out/(n+'.dxf')))
assy=c.Assembly(name='SHINOBI');groups={};bom=[]
for i,(g,n,q,col) in enumerate(parts):
 if g not in groups:groups[g]=c.Assembly(name=g)
 name=f'{g}_{i:03}_'+re.sub('[^A-Za-z0-9_-]','',n);groups[g].add(q,name=name,color=c.Color(*col));bom.append([i,g,n,len(q.Solids()),round(q.Volume(),3)])
for g,v in groups.items():assy.add(v)
with open(OUT / 'BOM.csv','w') as f:w=csv.writer(f);w.writerow(['id','group','label','solids','volume_mm3']);w.writerows(bom)
with open(OUT / 'mounts.csv','w') as f:
 w=csv.writer(f);w.writerow(['part','X','T','diameter','bottom_T','seat_height'])
 for x,t in mounts:
  z=(5-Z+t*sa)/ca;w.writerow(['carrier',x,t,3.3,round(T(t,z),3),round(-1.5-z,3)])
 for x,t in bolts:w.writerow(['case',x,t,3.6,t,''])
for g in ['BLE','dock','caps','fix']:groups[g].export(str(out / (g+'.step')))
# The standalone part is bed-oriented; the assembly retains the panel offset.
print_base = base.translate((0,0,-5))
c.exporters.export(print_base,str(out / 'chassis.step'))
print_base.val().exportStl(str(out / 'chassis.stl'),tolerance=.025,angularTolerance=.12,relative=False)
assy.export(str(OUT / 'Shinobi.step'));print('STEP written')
m=c.importers.importStep(str(OUT / 'Shinobi.step'));print(len(m.solids().vals()),sum(b[3] for b in bom),m.val().isValid());assert len(m.solids().vals())==sum(b[3] for b in bom) and m.val().isValid()
