from components import *
from itertools import combinations
if 'press' in sys.argv:
 parts=[(g,n,q.translate((0,4*sa,-4*ca)) if g in ('caps','stem','slider') else q,col) for g,n,q,col in parts]
bb=[];seen={};errs=[];count=0
for i,(g,n,q,col) in enumerate(parts):
 b=q.BoundingBox();bb.append(np.array([[b.xmin,b.ymin,b.zmin],[b.xmax,b.ymax,b.zmax]]));assert q.isValid(),(i,g,n)
print('valid');bb=np.array(bb);print(bb[:,0].min(0),bb[:,1].max(0))
for i,(g,n,q,_) in enumerate(parts):
 candidates=np.where(np.min(np.minimum(bb[i,1],bb[:i,1])-np.maximum(bb[i,0],bb[:i,0]),axis=1)>.0001)[0]
 for j in candidates:
  h,m,r,_=parts[j]
  if 'press' in sys.argv and not {g,h}.intersection(['caps','stem','slider']):continue
  count+=1
  # Reuse booleans only for identical translated switch modules
  common=('MX','stem','socket','contact','caps');key=None
  if g in common and h in common and n not in ['B','G','H'] and m not in ['B','G','H']:key=(g,h,*np.round((bb[[i,j]]-bb[i,0]).flatten(),5))
  if key is not None and key in seen:v=seen[key]
  else:
   v=q.intersect(r).Volume();seen[key]=v
  if v>1e-5:
   if sum(1 for e in errs if e[:2]==[g,h])<4:print(i,g,n,j,h,m,round(v,5))
   errs.append([g,h,n,m,i,int(j),v])
 if i%100==0:print('checked',i)
reports = OUT / 'checks'
reports.mkdir(parents=True, exist_ok=True)
print(count,len(errs),Counter((e[0],e[1]) for e in errs));json.dump(dict(objects=len(parts),pairs=count,collisions=errs),open(reports / ('press.json' if 'press' in sys.argv else 'clash.json'),'w'))
if errs: raise SystemExit(1)
