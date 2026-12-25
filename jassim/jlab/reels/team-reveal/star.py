import cv2,numpy as np
x0,y0,w=565,1127,70
R=lambda i:cv2.imread(f'f/{i:04d}.png')
num=np.zeros((w,w));den=np.zeros((w,w))
m=np.zeros((1280,720),np.uint8); m[y0+4:y0+w-4,x0+4:x0+w-4]=255
for i in range(1,68,2):
    f=R(i); b=cv2.inpaint(f,m,5,cv2.INPAINT_TELEA)
    p=f[y0:y0+w,x0:x0+w].astype(float); q=cv2.GaussianBlur(b,(0,0),2)[y0:y0+w,x0:x0+w].astype(float)
    num+=((p-q)*(255-q)).sum(2); den+=((255-q)**2).sum(2)
a=num/den; a=cv2.GaussianBlur(a,(0,0),.6); a=(a+a[:,::-1])/2; a=(a+a[::-1])/2 if abs(a-a[::-1]).mean()<.02 else a
print('alpha max',a.max().round(3),'edge',a[:6].mean().round(3)); a=np.clip(a,0,.9)*(a>.015)
gx=np.hypot(cv2.Sobel(a,6,1,0),cv2.Sobel(a,6,0,1)); e=cv2.dilate((gx>.12).astype('u1')*255,np.ones((2,2),'u1')); em=np.zeros((1280,720),'u1'); em[y0:y0+w,x0:x0+w]=e; print('edge px',(e>0).sum())
cv2.imwrite('alpha.png',cv2.resize((a*500).clip(0,255).astype('u1'),None,fx=4,fy=4))
for i in range(1,241):
    f=R(i); p=f[y0:y0+w,x0:x0+w].astype(float)
    f[y0:y0+w,x0:x0+w]=np.clip((p-255*a[...,None])/(1-a[...,None]),0,255); f=cv2.inpaint(f,em,2,cv2.INPAINT_TELEA); cv2.imwrite(f'f2/{i:04d}.png',f)
