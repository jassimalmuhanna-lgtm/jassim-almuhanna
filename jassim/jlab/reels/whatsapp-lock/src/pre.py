import cv2,numpy as np,sys
def vid(p):
    c=cv2.VideoCapture(p);r=[]
    while 1:
        o,f=c.read()
        if not o:break
        r.append(f)
    return r,c.get(5)
def save(n,i,f):
    b=cv2.GaussianBlur(f,(0,0),2);f=cv2.addWeighted(f,1.35,b,-.35,0)
    cv2.imwrite(f"web/f/{n}_{i:03d}.jpg",f,[1,92])
def fit(f): return cv2.resize(f,(1097,1920),interpolation=cv2.INTER_LANCZOS4)[:,8:1088]
w=sys.argv[1]
if w=="clip":
    F,fps=vid("clip.mp4")
    def m(T):
        if T<.6:return .2+T/.6*.8
        if T<1.3:return 1+(T-.6)/.7*1.5
        return 3.45+(T-1.95)
    for i in range(102):
        T=i/30
        if 1.3<=T<1.95:continue
        k=min(int(m(T)*fps),len(F)-1);f=F[k].copy()
        if 1.0<=m(T)<2.3:
            # garbled white glyphs on the lit phone: fill with the screen colour around them
            Y0,Y1,X0,X1=1130,1290,80,275;c=f[Y0:Y1,X0:X1]
            b,g_,r=[c[...,k].astype(int) for k in range(3)]
            org=((r>190)&(b<110)&(g_>60)).astype(np.uint8)
            scr=cv2.morphologyEx(org,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8));scr=cv2.erode(scr,np.ones((5,5),np.uint8))
            gl=((b>70)&(r>170)).astype(np.uint8);gl=cv2.dilate(gl,np.ones((7,7),np.uint8))&scr
            f[Y0:Y1,X0:X1]=cv2.inpaint(c.copy(),gl*255,5,cv2.INPAINT_TELEA)
        save("s",i,fit(f))
else:
    img,x,y,src=sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
    base=cv2.imread(f"img/{img}.jpg");F,fps=vid(src);s=520
    m=np.zeros((s,s),np.float32);m[26:-26,26:-26]=1;m=cv2.GaussianBlur(m,(0,0),10)[...,None]
    n=int(len(F)/fps*30)
    for i in range(n):
        g=cv2.resize(F[min(int(i/30*fps),len(F)-1)],(s,s),interpolation=cv2.INTER_LANCZOS4)
        o=base.copy();r=o[y:y+s,x:x+s];o[y:y+s,x:x+s]=(r*(1-m)+g*m).astype(np.uint8)
        save(w,i,fit(o))
    print(w,n)
