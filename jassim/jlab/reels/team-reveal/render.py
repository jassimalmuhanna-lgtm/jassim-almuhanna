import cv2,numpy as np,subprocess,sys
from multiprocessing import Pool
SRC=sys.argv[1]; OUT=sys.argv[2]; only=[int(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else None
FPS=24; A=38; B=12; C=240; H=40; N=A+B+C+H
path=np.load('path.npy')
L=cv2.imread('L_brand_jlab-logo-profile.png').astype(np.float32)/255
yy,xx=np.mgrid[:1080,:1080]; rr=np.hypot(xx-540,yy-540)
L=np.clip((L-.07)/.93,0,1)*np.clip((432-rr)/14,0,1)[...,None]
mk=np.zeros((1080,1080),np.uint8); cv2.fillPoly(mk,[np.array([[372,215],[470,205],[950,540],[425,838],[350,812]])],255); cv2.rectangle(mk,(126,418),(775,662),255,-1)
L*=cv2.GaussianBlur(cv2.dilate(mk,np.ones((9,9))),(0,0),4)[...,None]/255.
L=L[190:850,100:960]; LG=cv2.GaussianBlur(L,(0,0),38)
T={k:cv2.imread(f't/{k}.png',-1).astype(np.float32)/255 for k in 'h1 h2 p1 n1 n2 o1 a1 c1 c2'.split()}
def power(c):           # sign: dim, then flickers on when the whole team is in
    seq={196:.9,197:.2,198:.2,199:1,200:.35}
    if c in seq: return seq[c]
    return .42 if c<196 else 1.05+.06*np.sin(c/5)
def sign(im,c):
    s,x,y=path[min(c,240)-1]; y-=16*s; w=218*s/860
    if y+120*s<0: return im
    M=np.float32([[w,0,x-430*w],[0,w,y-330*w]]); p=power(c)
    a=cv2.warpAffine(L,M,(720,1280),flags=cv2.INTER_AREA); g=cv2.warpAffine(LG,M,(720,1280))
    f=im.astype(np.float32)/255; b,gr,r=cv2.split(f)
    fg=np.clip((np.maximum(np.max(f,2)-.36,(r-b)*1.6-.12))/.12,0,1); fg=cv2.GaussianBlur(fg,(0,0),.8)
    if c<150: fg*=0     # nobody stands before the sign in the first half
    add=(a*p*.95+g*max(p-.4,0)*.9)*(1-fg[...,None])
    return (np.clip(1-(1-f)*(1-np.clip(add,0,1)),0,1)*255).astype(np.uint8)
def src(c): return sign(cv2.imread(f'{SRC}/{c:04d}.png'),c)
def crop(im,z,cx,cy,fy=.5):
    w,h=720/z,1280/z; x=np.clip(cx-w/2,0,720-w); y=np.clip(cy-h*fy,0,1280-h)
    M=np.float32([[1080/w,0,-x*1080/w],[0,1920/h,-y*1920/h]])
    o=cv2.warpAffine(im,M,(1080,1920),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    return cv2.addWeighted(o,1.35,cv2.GaussianBlur(o,(0,0),1.6),-.35,0)
def put(im,k,x,y,t,life):   # t frames since start
    if t<0 or t>=life: return im
    u=min(t/6,1); s=1+(-.45)*(1-u)**2+.14*np.sin(u*np.pi); al=min((t+1)/3,1,(life-t)/4)
    P=T[k]; M=np.float32([[s,0,x-540*s],[0,s,y-210*s]])
    q=cv2.warpAffine(P,M,(1080,1920)); a=q[...,3:]*al
    return (im*(1-a)+q[...,:3]*255*a).astype(np.uint8)
def frame(n):
    if n<A:
        c=126+n; u=n/(A-1); e=u*u*(3-2*u)
        im=crop(cv2.imread(f'{SRC}/{c:04d}.png'),1.06+.3*e,505,480,.5)
        im=put(im,'h1',540,290,n+5,99); im=put(im,'h2',540,455,n-13,99); return im
    n-=A
    if n<B:
        c=int(round(160-159*((n+1)/B)**1.4)); c=max(c,1); im=crop(src(c),1.02,360,640)
        im=cv2.blur(im,(1,61)); s=im.copy(); s[:,:-14,2]=im[:,14:,2]; s[:,14:,0]=im[:,:-14,0]
        return s
    n-=B; c=min(n+1,240)
    z=1+ (0.05*np.clip((n-240)/H,0,1)**.8 if n>=240 else 0)
    im=crop(src(n+1 if n>=240 else c),z,360,520) if n<240 else crop(sign(cv2.imread(f'{SRC}/0240.png'),n+1),z,360,620)
    im=put(im,'p1',540,430,n-1,38)
    im=put(im,'n1',345,535,n-44,26); im=put(im,'n2',735,535,n-49,21)
    im=put(im,'o1',540,262,n-118,44)
    im=put(im,'a1',540,1500,n-198,42)
    im=put(im,'c1',540,1455,n-240,99); im=put(im,'c2',540,1590,n-247,99)
    return im
if __name__=='__main__':
    cv2.setNumThreads(1)
    if only:
        with Pool(4) as p: fr=p.map(frame,only)
        cv2.imwrite(OUT,np.hstack([cv2.resize(f,(400,711),interpolation=cv2.INTER_AREA) for f in fr])); sys.exit()
    ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r {FPS} -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {OUT}'.split(),stdin=subprocess.PIPE)
    with Pool(4) as p:
        for f in p.imap(frame,range(N),4): ff.stdin.write(f.tobytes())
    ff.stdin.close(); ff.wait()
