import cv2, numpy as np
R='/home/user/jassim-almuhanna/jassim/jlab/'; OUT='/home/user/jassim-almuhanna/jassim/jlab/miraya/img/'
import os; os.makedirs(OUT,exist_ok=True)
ss=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rd=lambda p:cv2.imread(p,cv2.IMREAD_UNCHANGED)
def poly(shape,pts,off=(0,0),blur=0):
    m=np.zeros(shape[:2],np.uint8); cv2.fillPoly(m,[(np.array(pts)-off).astype(np.int32)],255)
    m=m.astype(np.float32)/255
    return cv2.GaussianBlur(m,(0,0),blur) if blur else m
def big(a):  # keep largest blob, fill holes
    b=(a>.4).astype(np.uint8); n,l,s,_=cv2.connectedComponentsWithStats(b)
    k=1+np.argmax(s[1:,4]); b=(l==k).astype(np.uint8)
    c,_=cv2.findContours(b,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); f=np.zeros_like(b); cv2.drawContours(f,c,-1,1,-1)
    inner=cv2.erode(f,np.ones((5,5))); outer=cv2.dilate(f,np.ones((5,5)))
    return np.maximum(a*outer,inner.astype(np.float32))
def bleed(img,a):  # push solid colour outwards so edges carry no background
    solid=(a>.92).astype(np.float32); c=img*solid[...,None]; w=solid.copy()
    for s in (1.5,3,6,12):
        cb=cv2.GaussianBlur(c,(0,0),s); wb=cv2.GaussianBlur(w,(0,0),s)
        fill=cb/np.maximum(wb,1e-4)[...,None]; need=(w<.5)&(wb>1e-3)
        c[need]=fill[need]; w[need]=1
    return np.where((a>.92)[...,None],img,c)
def save(name,img,a,k):
    img=bleed(img.astype(np.float32),a); ys,xs=np.where(a>.02); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    p=img[y0:y1,x0:x1]; q=a[y0:y1,x0:x1]; sz=(int((x1-x0)*k),int((y1-y0)*k))
    p=cv2.resize(p,sz,interpolation=cv2.INTER_CUBIC); q=cv2.resize(q,sz,interpolation=cv2.INTER_CUBIC)
    if k>1.3: p=p+.6*(p-cv2.GaussianBlur(p,(0,0),1.6))
    cv2.imwrite(OUT+name+'.webp',np.dstack([np.clip(p,0,255),np.clip(q*255,0,255)]).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,90])
    print(name,sz,'origin',x0,y0,'k',k, os.path.getsize(OUT+name+'.webp'))
def orange(c):
    b,g,r=[c[...,i].astype(np.float32) for i in range(3)]; mx=np.maximum(r,1)
    return ss((r-b)/mx,.52,.74)*ss(r,60,95)
def beret(c,inner,outer):
    x=orange(c); r=c[...,2].astype(int); gm=np.full(c.shape[:2],cv2.GC_PR_BGD,np.uint8)
    out=poly(c.shape,outer,O); gm[(x>.6)&(r>120)]=cv2.GC_PR_FGD; gm[(x>.9)&(r>170)]=cv2.GC_FGD; gm[out<.5]=cv2.GC_BGD; gm[poly(c.shape,inner,O)>.5]=cv2.GC_FGD
    cv2.grabCut(c,gm,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
    a=np.isin(gm,(1,3)).astype(np.uint8); a=cv2.morphologyEx(a,cv2.MORPH_OPEN,np.ones((3,3)))
    return big(cv2.GaussianBlur(a.astype(np.float32),(0,0),1.0))
INN=[(242,265),(290,235),(400,230),(480,280),(545,370),(552,400),(525,408),(500,390),(460,368),(420,351),(380,335),(300,315),(262,308)]
OUTR=[(225,200),(460,200),(585,390),(562,425),(515,417),(495,398),(455,376),(415,358),(378,345),(300,325),(247,319),(222,285)]
abu=rd(R+'abu-khalaf/abu-khalaf-sheet.jpg')[190:620,100:640]; zat=rd(R+'zatni/zatni-sheet.jpg')[190:620,100:640]; O=(100,190)
# --- cat berets + ears
bp=[(225,205),(460,205),(580,400),(560,425),(515,416),(498,402),(440,372),(380,347),(300,330),(262,312),(225,285)]
ab=beret(abu,INN,OUTR)
f=abu.astype(np.float32); warm=cv2.GaussianBlur(ss(f[...,2]-f[...,0],2,14),(0,0),.7)*poly(abu.shape,[(150,235),(215,240),(300,300),(450,362),(500,395),(490,400),(380,365),(300,352),(240,348),(178,350),(160,330)],O,2.2)
save('abu-beret',abu,np.maximum(ab,warm),2)
zp=[(225,205),(460,205),(580,400),(560,425),(515,416),(498,402),(440,372),(380,347),(300,328),(246,318),(225,285)]
zb=beret(zat,INN,OUTR); f=zat.astype(np.float32)
ear=ss(f.min(2),85,130)*ss(f[...,2]-f[...,0],-22,-6)*poly(zat.shape,[(160,350),(200,322),(252,315),(240,332),(215,355),(192,384),(160,384)],O,.8)
M=np.float32([[1,0,30],[0,1,-8]]); hw=(zat.shape[1],zat.shape[0]); e2=cv2.warpAffine(ear,M,hw); z2=cv2.warpAffine(bleed(zat.astype(np.float32),ear).astype(np.float32),M,hw)
zc=bleed(zat.astype(np.float32),zb)*zb[...,None]+z2*(1-zb[...,None]); save('zatni-beret',zc,np.maximum(zb,e2),2)
# --- glasses (frontal pair)
K=4; h,w=160,360; o=(170,370); src=zat[370-190:370-190+h,170-100:170-100+w]
m=np.zeros((h*K,w*K),np.uint8); P=lambda x,y:(int(x*K),int(y*K))
for (cx,cy,rx,ry),(ix,iy,jx,jy) in [((91,79,63.4,60.4),(91.4,78.7,55,55)),((263.5,79,63.2,60.4),(263,78.7,55,55))]:
    cv2.ellipse(m,P(cx,cy),P(rx,ry),0,0,360,255,-1); 
for p in ([(600,235),(612,226),(650,214),(780,214),(810,226),(822,236),(803,315),(790,292),(745,268),(690,268),(645,286),(620,315)],
          [(58,224),(128,210),(160,165),(190,240),(160,330),(118,325),(100,300),(62,284)],
          [(1255,165),(1300,212),(1362,219),(1364,288),(1335,296),(1305,328),(1250,330)]):
    cv2.fillPoly(m,[np.array(p)],255)
for (ix,iy,jx,jy) in ((91.4,78.7,55,55),(263,78.7,55,55)): cv2.ellipse(m,P(ix,iy),P(jx,jy),0,0,360,0,-1)
a=cv2.resize(cv2.GaussianBlur(m,(0,0),2),(w*2,h*2),interpolation=cv2.INTER_AREA).astype(np.float32)/255
s2=cv2.resize(src,(w*2,h*2),interpolation=cv2.INTER_CUBIC); save('glasses',s2,a,1.2)
# --- muzzles
for n,im in(('abu',abu),('zatni',zat)):
    yy,xx=np.mgrid[0:im.shape[0],0:im.shape[1]].astype(np.float32); xx+=100; yy+=190
    c=lambda cx,cy,rx,ry,s:1-ss(np.hypot((xx-cx)/rx,(yy-cy)/ry),s,1)
    a=np.maximum.reduce([c(347,494,26,20,.72),c(318,521,38,25,.62),c(376,521,38,25,.62)])
    save(n+'-muzzle',im,a,2.4)
# --- Mr J beret + goatee
mj=rd(R+'mr-j/mr-j-sheet.jpg'); x0,y0=1180,1185; c=mj[y0:1420,x0:1580].copy()
gm=np.full(c.shape[:2],cv2.GC_PR_BGD,np.uint8); r=c[...,2].astype(int); s=orange(c)
top=poly(c.shape,[(1200,1190),(1440,1190),(1560,1330),(1550,1405),(1525,1408),(1480,1355),(1400,1322),(1330,1310),(1270,1325),(1230,1375),(1195,1340)],(x0,y0))
gm[(s>.9)&(r>150)&(top>.5)]=cv2.GC_FGD; gm[(s>.6)&(r>105)&(top>.5)&(gm!=1)]=cv2.GC_PR_FGD; gm[top<.5]=cv2.GC_BGD
cv2.grabCut(c,gm,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK)
a=cv2.GaussianBlur(np.isin(gm,(1,3)).astype(np.float32),(0,0),.9); save('mrj-beret',c,big(a),1.7)
g=mj[1490:1580,1280:1410]; L=g.astype(np.float32).max(2)
a=1-ss(L,62,125); t=poly(g.shape,[(1289,1502),(1300,1502),(1312,1535),(1330,1535),(1318,1500),(1362,1500),(1350,1532),(1378,1530),(1390,1492),(1401,1492),(1400,1540),(1383,1558),(1362,1570),(1340,1574),(1318,1566),(1307,1556),(1296,1535)],(1280,1490),1.6)
a=np.maximum(a,.75*cv2.GaussianBlur(a,(0,0),2.2))*t; save('mrj-goatee',g,a,3)
# --- Ms J beret + flower (alpha already there)
q=rd('msj_point.png'); q=q[:460,130:704]; al=q[...,3]/255.; f=q[...,:3].astype(np.float32)
nav=ss(f[...,2]-f[...,0],15,45); yel=nav*al
a=big(yel*poly(q.shape,[(0,0),(574,0),(574,330),(470,330),(445,302),(400,238),(330,186),(250,166),(165,168),(105,225),(70,292),(0,292)]))
save('msj-beret',q[...,:3],a.astype(np.float32),1.1)
