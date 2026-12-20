from components import *
import vtk as v
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
from PIL import Image,ImageDraw,ImageFont
from vtk.util.numpy_support import vtk_to_numpy
ren=v.vtkRenderer();ren.SetBackground(.91,.935,.96);win=v.vtkRenderWindow();win.SetOffScreenRendering(1);win.AddRenderer(ren);win.SetSize(2200,1700);win.SetMultiSamples(4)
views = OUT / 'views'
views.mkdir(parents=True, exist_ok=True)
actors=[]
for i,(g,n,q,col) in enumerate(parts):
 mesh=q.toVtkPolyData(.045,.23,True);mp=v.vtkPolyDataMapper();mp.SetInputData(mesh);mp.ScalarVisibilityOff();act=v.vtkActor();act.SetMapper(mp);p=act.GetProperty();p.SetColor(*((.19,.21,.25) if g=='caps' and n!='Enter' else col[:3]));p.SetAmbient(.35);p.SetDiffuse(.8);p.SetSpecular(.28);p.SetSpecularPower(23);p.SetOpacity(.32 if len(col)>3 else 1);ren.AddActor(act);actors.append((g,act))
cam=ren.GetActiveCamera();cam.ParallelProjectionOn();ren.AutomaticLightCreationOff()
for pos,k in [((-180,-350,500),.8),((120,320,160),.58),((400,-300,-500),.75)]:
 l=v.vtkLight();l.SetPosition(*pos);l.SetFocalPoint(164,-126,0);l.SetIntensity(k);ren.AddLight(l)
for title,vec,z,scale,show in [('assembled',(180,-580,625),22,160,None),('inside',(85,-320,750),20,160,'MX stem plate pcb TP stab slider wire IO dock BLE rails base fix'),('exploded',(265,-690,500),110,212,None),('under',(-90,-250,-750),15,156,'pcb socket contact TP IO BLE dock stab MX plate'),('plate',(0,0,800),15,141,'plate'),('rear',(165,760,-310),15,171,'rails base top BLE dock plate IO pcb fix')]:
 for g,act in actors:
  act.SetVisibility(show is None or g in show.split());act.SetPosition(0,0,({'caps':174,'stem':136,'MX':136,'top':104,'plate':78,'pcb':45,'stab':78,'wire':78,'slider':78,'TP':45,'IO':45,'socket':45,'contact':45,'rails':21,'BLE':21,'dock':21}.get(g,0)) if title=='exploded' else 0)
 cam.SetFocalPoint(164,-126,z);cam.SetPosition(164+vec[0],-126+vec[1],z+vec[2]);cam.SetViewUp(0,1,0);cam.SetParallelScale(scale);ren.ResetCameraClippingRange();win.Render();w=v.vtkWindowToImageFilter();w.SetInput(win);w.ReadFrontBufferOff();w.Update();im=Image.fromarray(vtk_to_numpy(w.GetOutput().GetPointData().GetScalars()).reshape(1700,2200,3)[::-1]);
 if title in ('assembled','exploded'):
  def project(x,t):
   ren.SetWorldPoint(x,-t*ca-12.8*sa,Z-t*sa+12.8*ca+(174 if title=='exploded' else 0),1);ren.WorldToDisplay();u,vv,_=ren.GetDisplayPoint();return (u,1700-vv)
  layer=Image.new('RGBA',(3280,2520));d=ImageDraw.Draw(layer)
  for k,(x,t,b,h) in keys.items():
   label={'Space':'','ShiftL':'Shift','ShiftR':'Shift','CtrlL':'Ctrl','CtrlR':'Ctrl','AltL':'Alt','AltR':'Alt','BS':chr(92),'quote':chr(39),'Prev':'<','Next':'>','Left':'←','Right':'→','Up':'↑','Down':'↓'}.get(k,k)
   d.text((x*10,t*10),label,font=ImageFont.truetype(FONT,min(44,int((b-4)*14/max(1,len(label))))),fill='#edf2fb',anchor='mm')
  mat=cv2.getAffineTransform(np.float32([(0,0),(3280,0),(0,2520)]),np.float32([project(0,0),project(328,0),project(0,252)]));lay=Image.fromarray(cv2.warpAffine(np.array(layer),mat,im.size));im.paste(lay,(0,0),lay)
 im.save(views / (title+'.png'));im.thumbnail((750,580));im.save(views / (title+'-s.jpg'));print(title)
