import cv2,numpy as np
U="/root/.claude/uploads/343bf81d-c755-56fd-9f92-4692479cd93c/"
im=cv2.imread(U+"f7bf86c5-image.jpg");print(im.shape)
s=im.shape[1]/1500
im=cv2.resize(im,(1500,2000),interpolation=cv2.INTER_AREA) if s!=1 else im
poly=np.array([(818,660),(850,630),(930,620),(1005,628),(1036,655),(1024,905),(1010,912),(1015,950),(1060,1010),(1120,1040),(1218,1056),(1232,1270),(1240,1640),(1262,1690),(1255,1735),(1160,1748),(1000,1742),(800,1722),(690,1690),(673,1655),(676,1625),(690,1610),(680,1260),(678,1068),(780,1040),(840,990),(860,945),(858,915),(843,905)])
m=np.full(im.shape[:2],cv2.GC_BGD,np.uint8)
f=np.zeros_like(m);cv2.fillPoly(f,[poly],1)
m[cv2.dilate(f,np.ones((25,25)))>0]=cv2.GC_PR_BGD
m[f>0]=cv2.GC_PR_FGD;m[cv2.erode(f,np.ones((21,21)))>0]=cv2.GC_FGD
cv2.grabCut(im,m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
g=((m==1)|(m==3)).astype(np.uint8)
g=cv2.morphologyEx(cv2.morphologyEx(g,cv2.MORPH_OPEN,np.ones((9,9))),cv2.MORPH_CLOSE,np.ones((15,15)))
np.save("mask.npy",g);cv2.imwrite("src.png",im)
o=im.copy();c,_=cv2.findContours(g,0,2);cv2.drawContours(o,c,-1,(0,255,0),2);cv2.polylines(o,[poly],True,(0,0,255),1)
cv2.imwrite("mask_chk.png",o[560:1800,560:1360])
for y in range(620,1760,40):
  x=np.where(g[y])[0]; print(y,x[0] if len(x) else 0,x[-1] if len(x) else 0,end=' | ')
