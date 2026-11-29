# v2 cut-out at 4x: colour from Real-ESRGAN/real-pixel blend, alpha from AI model (birefnet/isnet) + hand outlines,
# overlaps removed, edges eroded + decontaminated (no wood tint), soft alpha, natural colour grade, no sharpening.
import numpy as np, sys
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from skimage.color import rgb2hsv, hsv2rgb
S=sys.argv[1]; MODEL=sys.argv[2]; OUTD=sys.argv[3]; K=4; rng=np.random.default_rng(1)
def it(n): return max(1,int(round(n*4/3)))   # old 3x iteration counts -> 4x
def blend(f):
    e=np.asarray(Image.open(f'{S}/esrg_{f}.png')).astype(np.float32)
    l=np.asarray(Image.open(f'{S}/frames/{f}.png').resize((e.shape[1],e.shape[0]),Image.LANCZOS)).astype(np.float32)
    g=l.mean(2); hp=g-nd.gaussian_filter(g,3); tex=np.sqrt(nd.gaussian_filter(hp**2,6))
    t=np.clip((tex-2.0)/4.0,0,1); w=(0.85-0.6*t)[...,None]
    return np.clip(e*w+l*(1-w),0,255)/255.
def up3(a,shape): return np.asarray(Image.fromarray((a*255).astype(np.uint8)).resize((shape[1],shape[0]),Image.BILINEAR))/255.
def old_rb(f,shape): return up3(np.asarray(Image.open(f'{S}/rb/{f}.png'))[...,3]/255.,shape)
def old_crop(name,x,y,shape):
    al=np.asarray(Image.open(f'{S}/cr_rb/{name}.png'))[...,3]/255.; al=np.asarray(Image.fromarray((al*255).astype(np.uint8)).resize((round(al.shape[1]*4/3),round(al.shape[0]*4/3)),Image.BILINEAR))/255.
    a=np.zeros(shape); a[y*K:y*K+al.shape[0],x*K:x*K+al.shape[1]]=al[:shape[0]-y*K,:shape[1]-x*K]; return a
def new_al(name,x,y,shape):
    al=np.asarray(Image.open(f'{S}/{MODEL}/{name}.png'))[...,3]/255.; a=np.zeros(shape); a[y*K:y*K+al.shape[0],x*K:x*K+al.shape[1]]=al; return a
def poly(pts,shape):
    im=Image.new('L',(shape[1],shape[0]),0); ImageDraw.Draw(im).polygon([(x*K,y*K) for x,y in pts],fill=255); return np.asarray(im)>0
def fabric(img,smax):
    h=rgb2hsv(nd.gaussian_filter(img,(2,2,0))); return (h[...,1]<smax)&(h[...,2]>.5)
def clean(m,close=6,open_=4):
    m=nd.binary_closing(m,structure=np.ones((3,3)),iterations=it(close)); m=nd.binary_fill_holes(m)
    m=nd.binary_opening(m,structure=np.ones((3,3)),iterations=it(open_))
    lab,n=nd.label(m)
    if n>1: sz=nd.sum(m,lab,range(1,n+1)); m=lab==(1+np.argmax(sz))
    return m
def fill_from(img,known,target):
    out=img.copy(); w=known.astype(np.float32); acc=img*w[...,None]
    for s in [2,4,8,16,32,48]:
        num=nd.gaussian_filter(acc,(s,s,0)); den=nd.gaussian_filter(w,s)[...,None]+1e-6
        est=num/den; need=target&(w<0.5); out[need]=est[need]
    return out
def save(name,img,m,erode=2,band=12):
    m=nd.binary_erosion(m,iterations=erode)                       # eat 2 px of the wood-touching rim
    a=nd.gaussian_filter(m.astype(np.float32),1.4); a=np.clip((a-0.12)/0.76,0,1); a=a*a*(3-2*a)   # smooth, not mushy
    inner=nd.binary_erosion(m,iterations=band)
    d=nd.distance_transform_edt(m); wt=np.clip(1-(d-1)/band,0,1)[...,None]   # 1 at rim -> 0 inside
    est=fill_from(img,inner,(a>0)&~inner)
    col=img*(1-wt*.85)+est*(wt*.85)                               # decontaminate: rim colour pulled from clean fabric
    hsv=rgb2hsv(np.clip(col,0,1)); warm=((hsv[...,0]>0.02)&(hsv[...,0]<0.19)).astype(np.float32)
    hsv[...,1]*=1-0.85*wt[...,0]*warm                             # kill any yellow/brown left on the rim
    hsv[...,1]=np.minimum(hsv[...,1],0.08+0.92*(1-wt[...,0]))   # rim can never be strongly coloured
    col=hsv2rgb(hsv)
    # natural grade: neutral-warm white point, gentle lift, no sharpening
    sel=m&(col.mean(2)>np.percentile(col[m].mean(1),90))
    wp=col[sel].mean(0); target=np.array([0.975,0.965,0.945])*wp.mean()/np.array([0.975,0.965,0.945]).mean()
    col=np.clip(col*(target/wp),0,1); col=np.clip(col**0.93,0,1)
    lum=col.mean(2,keepdims=True); col=np.clip(lum+(col-lum)*0.72,0,1)   # calmer, less peach
    ys,xs=np.where(a>0.01); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgba=np.dstack([col,a])[y0:y1,x0:x1]
    im=Image.fromarray((np.clip(rgba,0,1)*255+.5).astype(np.uint8),'RGBA')
    im=im.resize((round(im.width*1.5),round(im.height*1.5)),Image.LANCZOS)   # 4x -> 6x (same size the layout uses)
    im.save(f'{OUTD}/{name}.png'); print(name,im.size,'origin_src',x0/K,y0/K)
    g=nd.binary_dilation(a>0.3,iterations=8)[y0:y1,x0:x1]
    gi=Image.fromarray((g*255).astype(np.uint8)).resize(im.size)
    c=(191,227,224) if name=='hat' else (169,217,214); gr=Image.new('RGBA',im.size,c+(0,)); gr.putalpha(gi); gr.save(f'{OUTD}/{name}_ghost.png')
A=blend('f002'); B=blend('f239'); sh=A.shape[:2]
# JARAB (mittens) - on top of everything in f002
jm=clean((new_al('jarab',115,415,sh)>.5)|(old_crop('mitt',115,415,sh)>.6)&(new_al('jarab',115,415,sh)>.2),2,2)
# BODY
pb=poly([(8,250),(40,195),(95,160),(140,140),(250,138),(300,158),(330,215),(340,265),(338,300),(322,318),(300,345),(270,380),(245,410),(200,432),(150,445),(105,440),(80,400),(40,370),(15,320)],sh)
mb=clean(((new_al('body',0,125,sh)>.4)|(old_rb('f002',sh)>.4)|fabric(A,.3))&pb&~nd.binary_dilation(jm,iterations=4))
save('body',A,mb); save('mitt',A,jm)
# HAT
hold=nd.binary_dilation(old_crop('hat',145,200,sh)>.5,iterations=6); hold[:, :150*K]|=poly([(118,200),(150,200),(150,400),(118,400)],sh)[:, :150*K]
hm=clean((new_al('hat',120,195,sh)>.5)&hold,2,2); save('hat',B,hm)
# PANTS
pad=32; Bp=np.pad(B,((0,0),(pad,0),(0,0)),mode='edge'); shp=Bp.shape[:2]; o=pad/K
OUT=[(-6,247),(45,222),(95,187),(108,196),(150,232),(293,350),(318,395),(340,440),(336,470),(323,481),(283,476),(223,436),(148,411),(141,416),(168,525),(193,575),(190,605),(178,620),(140,618),(110,578),(105,530),(48,500),(0,412),(-6,380)]
pol=poly([(x+o,y) for x,y in OUT],shp)
P=lambda a:np.pad(a,((0,0),(pad,0)))
hatP=P(nd.binary_dilation(hm,iterations=12))
ai=P(new_al('pants',0,175,sh)>.5)
fab=P(fabric(B,.28))
band_in=nd.binary_erosion(pol,iterations=it(20)); band_out=nd.binary_dilation(pol,iterations=it(10))
m=band_in|(band_out&(fab|ai)&~hatP)|(pol&hatP)
m=clean(m,3,3)
unk=hatP|poly([(x+o,y) for x,y in [(-8,205),(50,215),(50,282),(-8,290)]],shp); unk[:, :pad+4]=True
m&=~((rgb2hsv(nd.gaussian_filter(Bp,(2,2,0)))[...,1]>.33)&~unk); m=clean(m,2,3)
known=m&~unk
hsv=rgb2hsv(Bp); good=known&(hsv[...,2]>.74)&(hsv[...,1]<.3)
base=np.median(Bp[good],0); col=Bp.copy(); w=nd.binary_erosion(good,iterations=4).astype(np.float32)
num=nd.gaussian_filter(Bp*w[...,None],(52,52,0)); den=nd.gaussian_filter(w,52)[...,None]
est=(num+base*0.02)/(den+0.02); col[m&~known]=est[m&~known]
gn=nd.gaussian_filter(rng.standard_normal(shp),1.2)[...,None]*.012; col=np.where((m&~known)[...,None],col+gn,col)
save('pants',col,m,erode=3)
