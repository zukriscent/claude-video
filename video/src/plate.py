import cv2,numpy as np
U="/root/.claude/uploads/343bf81d-c755-56fd-9f92-4692479cd93c/"
im=cv2.imread("src.png");g=np.load("mask.npy")
cv2.fillPoly(g,[np.array([(818,665),(850,632),(900,625),(900,905),(843,908),(828,770)])],1)
np.save("mask2.npy",g)
H=cv2.dilate(g,np.ones((27,27)))
H[1700:1775,650:1290]=np.maximum(H[1700:1775,650:1290],cv2.dilate(g,np.ones((61,61)))[1700:1775,650:1290])
out=im.copy().astype(np.float32)
# upper cubby: smooth fill
up=cv2.inpaint(cv2.resize(im,(375,500)),cv2.resize(H,(375,500),interpolation=cv2.INTER_NEAREST)*255,9,cv2.INPAINT_TELEA)
up=cv2.GaussianBlur(cv2.resize(up,(1500,2000),interpolation=cv2.INTER_CUBIC),(0,0),6).astype(np.float32)
fill=up.copy()
# lower cubby from left cubby
ly=np.arange(2000)[:,None]*np.ones((1,1500));lx=np.arange(1500)[None]*np.ones((2000,1))
def clone(dx,dy): 
    M=np.float32([[1,0,dx],[0,1,dy]]);return cv2.warpAffine(im,M,(1500,2000),borderMode=cv2.BORDER_REFLECT).astype(np.float32)
low=clone(590,30)
edge=np.interp(lx,[0,680,900,1240,1500],[1415,1360,1350,1440,1560])
sh0=np.interp(lx,[680,1235],[1157,1130]); 
soft=lambda d,w:np.clip(d/w+.5,0,1)[...,None]
fill=fill*(1-soft(ly-sh0,5))+low*soft(ly-sh0,5)
# right upright board
kb=soft(lx-1212,5)*(1-soft(lx-1240,5))*(1-soft(ly-edge,5));fill=fill*(1-kb)+im[700:1000,1205:1222].mean((0,1)).astype(np.float32)*kb
wood=clone(600,25);
ref=cv2.GaussianBlur(im,(0,0),25).astype(np.float32)[1650:1750,1300:1400].mean((0,1));src=wood[1650:1750,1000:1200].mean((0,1))
wood*=(1+(ref/src-1)*np.clip((lx-650)/600,0,1)[...,None])
kt=soft(ly-edge,5);fill=fill*(1-kt)+wood*kt
a=cv2.GaussianBlur(H.astype(np.float32),(0,0),7)[...,None];a=np.maximum(a,cv2.dilate(g,np.ones((9,9)))[...,None])
out=im*(1-a)+fill*a
o=cv2.imread(U+"f7bf86c5-image.jpg");h,w=o.shape[:2];s=w/1500
X0,Y0,W=440,60,1060;Hh=W*16/9
def crop(i,inter=cv2.INTER_AREA):
    k=i.shape[1]/1500;M=np.float32([[1080/(W*k),0,-X0*1080/W],[0,1080/(W*k),-Y0*1080/W]])
    return cv2.warpAffine(i,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
import os;os.makedirs("a",exist_ok=True)
pho=crop(o);cl=crop(np.clip(out,0,255).astype(np.uint8))
al=crop(cv2.GaussianBlur(g.astype(np.float32),(0,0),2.2));al=np.clip((al-.45)/.4,0,1)
cv2.imwrite("a/photo.png",pho)
# keep photo pixels identical outside the hole
ah=crop(a[...,0].astype(np.float32))[...,None];cl=pho*(1-ah)+cl*ah
cv2.imwrite("a/clean.png",cl)
b=cv2.GaussianBlur(cl.astype(np.float32),(0,0),14);cv2.imwrite("a/blur.png",b)
b=cv2.GaussianBlur(cl.astype(np.float32),(0,0),5);cv2.imwrite("a/blur1.png",b)
cv2.imwrite("a/cut.png",np.dstack([pho,(al*255).astype(np.uint8)]))
# contact shadow layer handled in renderer. plate label
k=s;q=np.float32([(764,1331),(1133,1343),(1137,1570),(768,1555)])*k
T=cv2.getPerspectiveTransform(q,np.float32([(0,0),(1000,0),(1000,615),(0,615)]))
pl=cv2.warpPerspective(o,T,(1000,615),flags=cv2.INTER_CUBIC);cv2.imwrite("a/plate.png",pl)
# logo heightmap
L=cv2.imread(U+"74342ab6-image.jpg",0);print(L.shape);kk=L.shape[1]/923
c=L[int(655*kk):int(705*kk),int(650*kk):int(792*kk)]
c=255-cv2.resize(c,None,fx=8,fy=8,interpolation=cv2.INTER_CUBIC);c=cv2.GaussianBlur(c,(0,0),4);cv2.imwrite("a/logo.png",c);print(c.shape)
v=np.hstack([cv2.resize(x.astype(np.uint8),(540,960)) for x in (pho,cl,b)]);cv2.imwrite("chk.png",v)
cv2.imwrite("chk2.png",np.vstack([cv2.resize(pl,(1000,615)),cv2.cvtColor(cv2.resize(c,(1000,int(1000*c.shape[0]/c.shape[1]))),cv2.COLOR_GRAY2BGR)]))
