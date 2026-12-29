import cv2,numpy as np
W,H=1080,1920
R=lambda p:cv2.resize(cv2.imread(p),(W,H),interpolation=cv2.INTER_LANCZOS4)
h,e=R('img/h2.jpg'),R('img/e1.jpg')
k=1.875
poly=(np.array([(222,385),(300,366),(420,368),(470,420),(520,440),(576,450),(576,625),(500,618),(478,570),(400,556),(300,556),(222,520)])*k).astype(np.int32)
m=np.full((H,W),cv2.GC_BGD,np.uint8); pr=np.zeros((H,W),np.uint8); cv2.fillPoly(pr,[poly],1); m[pr>0]=cv2.GC_PR_BGD
d=np.abs(cv2.GaussianBlur(h,(0,0),2).astype(int)-cv2.GaussianBlur(e,(0,0),2)).max(2)
m[(pr>0)&(d>28)]=cv2.GC_PR_FGD; m[(pr>0)&(d>90)]=cv2.GC_FGD
cv2.fillPoly(m,[(np.array([(515,452),(576,455),(576,600),(515,590)])*k).astype(np.int32)],cv2.GC_FGD)
cv2.grabCut(h,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK)
a=((m==1)|(m==3)).astype(np.uint8)*255
n,l,s,_=cv2.connectedComponentsWithStats(a); a=np.where(l==1+np.argmax(s[1:,4]),255,0).astype(np.uint8)
cv2.imwrite('hm.png',a)
g=np.full_like(h,(60,160,60)); A=cv2.GaussianBlur(a,(0,0),1.2)[...,None]/255
v=(h*A+g*(1-A)).astype(np.uint8)[640:1200,380:1080]
cv2.imwrite('hv.png',cv2.resize(np.hstack([h[640:1200,380:1080],v]),None,fx=1.4,fy=1.4))
