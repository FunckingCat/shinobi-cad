"""Optional recalibration using the two local reference files listed in README."""
import pymupdf as pdf, numpy as np, cv2, csv, math
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parents[1] / 'data')
W,D=328,252
page=pdf.open('ANSI.pdf')[0]; ds=page.get_drawings();s=25.4/72
r=lambda i:ds[i]['rect']
def ctr(i):return (r(i).tl+r(i).br)/2
ref=ctr(78);xy=lambda i: (round(W/2+(ctr(i).x-ref.x)*s,3),round(72+(ctr(i).y-ref.y)*s,3))
keys={};tp=xy(182)
rows=['Mute Vol- Vol+ PrtSc ScrLk Pause Ins Home PgUp','Esc Del','F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12 End PgDn','` 1 2 3 4 5 6 7 8 9 0 - = Back','Tab Q W E R T Y U I O P [ ] BS','Caps A S D F G H J K L ; quote Enter','ShiftL Z X C V B N M , . / ShiftR','Prev Up Next','Fn CtrlL Win AltL Space AltR Menu CtrlR','Left Down Right']
for j,y in enumerate([82,105,129,185,239,293,347,398,401,445]):
 ids=sorted([i for i in range(len(ds)) if min(r(i).width,r(i).height)>40 and abs(ctr(i).y-y)<1],key=lambda i:ctr(i).x)
 for k,i in zip(rows[j].split(),ids,strict=True):keys[k]=(*xy(i),round(r(i).width*s,3),round(r(i).height*s,3))
meas={}
def pts(names,xs,ys):
 for k,x,y in zip(names.split(),xs,ys,strict=True):meas[k]=(x,y)
pts(rows[0],[190,248,308,659,717,775,834,970,1028],[133,133,134,138,139,140,140,141,142]);pts(rows[1],[82,908],[162,170]);pts(rows[2],[158,217,277,338,409,469,528,587,659,717,775,834,970,1027],[192,192,193,194,194,195,195,196,197,197,198,198,199,200]);pts(rows[3][:-5],[81,149,217,285,353,421,488,556,624,691,758,824,890],[263,263,264,264,264,265,265,266,267,267,268,268,269]);pts('Tab Q W E R T Y U I O P [ ]',[97,182,251,319,387,455,522,590,657,724,791,858,925],[331,332,333,333,333,333,334,334,335,335,335,335,336]);pts('A S D F G H J K L ; quote',[199,268,335,403,471,539,606,674,741,807,874],[400,400,400,400,401,401,402,402,402,403,403]);pts('Z X C V B N M , . /',[234,302,370,437,505,573,640,707,774,841],[466,467,467,467,468,468,468,469,469,470]);pts('Fn CtrlL Win AltL Space AltR Menu CtrlR Prev Up Next Left Down Right',[80,156,232,307,505,700,774,840,910,967,1024,910,967,1024],[535,535,535,536,536,536,535,535,532,532,532,590,590,590]);
P=np.array(list(meas.values()),float);Q=np.array([keys[k][:2] for k in meas]);H,_=cv2.findHomography(P,Q,0);tr=lambda pts: cv2.perspectiveTransform(np.array([pts],float),H)[0];err=np.linalg.norm(tr(P)-Q,axis=1)
with open('keymap.csv','w') as f:
 w=csv.writer(f);w.writerow(['key','X','T','width','depth','photo_px','photo_py','residual_mm']);
 for k,v in keys.items():w.writerow([k,*v,*meas.get(k,('','')),round(err[list(meas).index(k)],3) if k in meas else ''])
im=cv2.warpPerspective(cv2.imread('front.png'),np.diag([5.,5.,1.])@H,(W*5,210*5));
for k,(x,y,_,_) in keys.items():cv2.drawMarker(im,(round(x*5),round(y*5)),(40,245,245),cv2.MARKER_CROSS,24,2)
cv2.imwrite('alignment.jpg',im)
if __name__=='__main__':
 print(len(keys),len(P),err.mean(),np.quantile(err,.95),err.max(),tp);print([(k,keys[k]) for k in 'Esc F1 F4 F5 F8 F9 7 Caps ShiftL ShiftR Enter CtrlR Left Right Space Back G H B'.split()]);print(tr([(48,101),(1054,110),(1049,648),(46,647),(123,107),(408,105),(301,596),(706,596),(305,647),(800,647),(505,605),(151,400),(808,290),(578,515),(506,417),(505,444),(188,228),(438,230),(687,232),(924,234),(301,537),(701,537)]).round(2))
