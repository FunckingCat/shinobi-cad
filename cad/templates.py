from layout import *
import pymupdf as pdf
import ezdxf
from ezdxf.path import make_path
M=72/25.4
font=FONT
doc=pdf.open();small=pdf.open();ink=(.06,.12,.19);red=(.84,.12,.15);blue=(0,.36,.55)
def pt(x,y):return pdf.Point((x+46)*M,(y+23)*M)
def text(x,y,t,f=10,col=ink):p.insert_text(pt(x,y),t,fontname='arial',fontfile=font,fontsize=f,color=col)
def line(x,y,a,b,col=ink,w=.45):p.draw_line(pt(x,y),pt(a,b),color=col,width=w)
mount=list(csv.DictReader(open(OUT / 'mounts.csv')))
for i,(file,title,desc) in enumerate([('01_carrier','Металлический плейт','1,50 мм   /   MX 14,05   /   6 опор'),('02_board','Печатная плата • габарит','1,60 мм   /   вид сверху   /   не разводка'),('03_acrylic','Верхняя панель','ПММА 3 мм   /   единое окно'),('04_base','Основание','ПММА 5 мм   /   BLE и DIP'),('05_keys','Проверка кейкапов','Габариты TEX ANSI   /   вид сверху')]):
 p=doc.new_page(width=420*M,height=297*M);text(-35,-9,'SHINOBI     +     '+title,15);text(130,-9,desc,11,blue);text(278,-9,'A3    1:1     /     0'+str(i+1)+'    •    ММ',11)
 text(0,-3,'ЗАДНЯЯ КРОМКА     /     X →',8,blue);text(255,259,'ПЕРЕДНЯЯ КРОМКА',8,blue)
 if i<4:
  d=ezdxf.readfile(OUT / 'parts' / (file+'.dxf'));assert not d.audit().errors
  sh=p.new_shape()
  for e in d.modelspace():
   if e.dxftype()=='CIRCLE':sh.draw_circle(pt(e.dxf.center.x,-e.dxf.center.y),M*e.dxf.radius)
   else:sh.draw_polyline([pt(v.x,-v.y) for v in make_path(e).flattening(.01)])
  sh.finish(color=ink,width=.42,closePath=False);sh.commit()
 if i in (0,1,4):
  for k,(x,y,w,h) in keys.items():
   if i==4:
    p.draw_rect(pdf.Rect(pt(x-w/2,y-h/2),pt(x+w/2,y+h/2)),width=.5,color=ink);text(x-len(k)*.68,y+1,k,7)
   else:line(x-1,y,x+1,y,blue);line(x,y-1,x,y+1,blue)
  p.draw_circle(pt(*tp),3.65*M,color=red,width=1)
 if i in (0,3):
  for j,m in enumerate(mount[:6]):
   x,y=float(m['X']),float(m['T' if i==0 else 'bottom_T']);p.draw_circle(pt(x,y),2.6*M,color=red,width=.65);text(x+3,y+1,'P'+str(j+1),8,red)
 for x in (154,174):
  for y in (-2,255):line(x-1.6,y,x+1.6,y);line(x,y-1.6,x,y+1.6)
 line(0,262,100,262);line(0,260,0,264);line(100,260,100,264);text(36,260,'100,00 мм',9);text(114,264,'Печать 100 % без подгонки.   Реконструкция для сверки, не в производство.',10,red)
doc=pdf.open(stream=doc.tobytes(),filetype='pdf')
for i in range(len(doc)):
 for j,x0 in enumerate([24,186]):
  t=small.new_page(width=210*M,height=297*M);t.show_pdf_page(pdf.Rect(0,21*M,210*M,281*M),doc,i,clip=pdf.Rect(x0*M,21*M,(x0+210)*M,281*M));t.insert_text((11*M,14*M),f'SHINOBI       +       {i+1}      '+('LEFT' if not j else 'RIGHT')+'     /     1:1      /     100%     /     FIT CHECK ONLY',fontsize=10)
  t.draw_line((22*M,287*M),(122*M,287*M),width=.45);t.insert_text((125*M,288*M),'100 mm',fontsize=9)
for d,n in [(doc,'A3'),(small,'A4')]:
 d.subset_fonts();d.save(OUT / ('Fit-'+n+'.pdf'),garbage=4,deflate=True);test=pdf.open(OUT / ('Fit-'+n+'.pdf'));print(n,len(test));
 for i,page in enumerate(test):page.get_pixmap(matrix=pdf.Matrix(.55,.55)).save(OUT / f'{n}-{i}.png')
