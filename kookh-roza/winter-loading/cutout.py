# Cut the 4 pieces: rembg alpha (+ colour key) restricted by hand polygons, cleaned, feathered, upscaled.
import numpy as np, sys
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from skimage.color import rgb2hsv
S=sys.argv[1]; K=3; rng=np.random.default_rng(1)
def load(f): return np.asarray(Image.open(f'{S}/up/{f}.png').convert('RGB')).astype(np.float32)/255
def rb(f): return np.asarray(Image.open(f'{S}/rb/{f}.png'))[...,3]/255.
def crop_rb(name,x,y,w,h,shape):
    a=np.zeros(shape); al=np.asarray(Image.open(f'{S}/cr_rb/{name}.png'))[...,3]/255.; a[y*K:y*K+al.shape[0],x*K:x*K+al.shape[1]]=al; return a
def poly(pts,shape):
    im=Image.new('L',(shape[1],shape[0]),0); ImageDraw.Draw(im).polygon([(x*K,y*K) for x,y in pts],fill=255); return np.asarray(im)>0
def fabric(img,smax):
    h=rgb2hsv(nd.gaussian_filter(img,(1.5,1.5,0))); return (h[...,1]<smax)&(h[...,2]>.5)
def clean(m,close=6,open_=4):
    m=nd.binary_closing(m,structure=np.ones((3,3)),iterations=close); m=nd.binary_fill_holes(m)
    m=nd.binary_opening(m,structure=np.ones((3,3)),iterations=open_)
    lab,n=nd.label(m); 
    if n>1: sz=nd.sum(m,lab,range(1,n+1)); m=lab==(1+np.argmax(sz))
    return m
def fill_from(img,known,target,it=400):
    # normalized-convolution diffusion: fill target pixels from known pixels only
    out=img.copy(); w=known.astype(np.float32); acc=img*w[...,None]
    for s in [2,4,8,16,32,48]:
        num=nd.gaussian_filter(acc,(s,s,0)); den=nd.gaussian_filter(w,s)[...,None]+1e-6
        est=num/den; need=target&(w<0.5)
        out[need]=est[need]
    return out
def save(name,img,m,feather=1.6,erode=2):
    m=nd.binary_erosion(m,iterations=erode)
    a=np.asarray(Image.fromarray((m*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(feather))).astype(np.float32)/255
    # de-fringe: pull edge colours from the inside (no wood tint, no halo)
    inner=nd.binary_erosion(m,iterations=4)
    col=fill_from(img,inner,(a>0)&~inner)
    ys,xs=np.where(a>0.02); y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    rgba=np.dstack([col,a])[y0:y1,x0:x1]
    im=Image.fromarray((np.clip(rgba,0,1)*255).astype(np.uint8),'RGBA')
    im=im.resize((im.width*2,im.height*2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,40,2))
    im.save(f'{S}/cut/{name}.png'); print(name,im.size,'origin_src',x0/K,y0/K)
    Image.fromarray((nd.binary_dilation(a>0.3,iterations=6)*255).astype(np.uint8)).crop((x0,y0,x1,y1)).resize(im.size).save(f'{S}/cut/{name}_ghost.png')
A=load('f002'); B=load('f239'); sh=A.shape[:2]
# BODY (f002)
ONLY=sys.argv[2:]
pb=poly([(8,250),(40,195),(95,160),(140,140),(250,138),(300,158),(330,215),(340,265),(338,300),(322,318),(300,345),(270,380),(245,410),(200,432),(150,445),(105,440),(80,400),(40,370),(15,320)],sh)
mitt_m=crop_rb('mitt',115,415,150,170,sh)>.5
mb=clean(((rb('f002')>.4)|(crop_rb('body',0,125,352,330,sh)>.4)|fabric(A,.3))&pb&~nd.binary_dilation(mitt_m,iterations=3))
(not ONLY) and save('body',A,mb)
# MITTENS
mm=clean(mitt_m|(fabric(A,.3)&nd.binary_dilation(mitt_m,iterations=2)),2,2); (not ONLY) and save('mitt',A,mm)
# HAT
hat_m=crop_rb('hat',145,200,205,190,sh)>.5; mh=clean(hat_m,2,2); (not ONLY) and save('hat',B,mh)
if ONLY: save('hat',B,clean(hat_m,2,2))
# PANTS (f239): accurate hand outline, edges refined by colour key; hat area + clipped left hip + sleeve filled from pants fabric
if 'pants' in sys.argv[2:] or len(sys.argv)==2:
  pad=24; Bp=np.pad(B,((0,0),(pad,0),(0,0)),mode='edge'); shp=Bp.shape[:2]; o=pad/K
  OUT=[(-6,247),(45,222),(95,187),(108,196),(150,232),(293,350),(318,395),(340,440),(336,470),(323,481),(283,476),(223,436),(148,411),(141,416),(168,525),(193,575),(190,605),(178,620),(140,618),(110,578),(105,530),(48,500),(0,412),(-6,380)]
  pol=poly([(x+o,y) for x,y in OUT],shp)
  hatP=np.pad(nd.binary_dilation(hat_m,iterations=9),((0,0),(pad,0)))
  fab=np.pad(fabric(B,.28),((0,0),(pad,0)))
  band_in=nd.binary_erosion(pol,iterations=20); band_out=nd.binary_dilation(pol,iterations=10)
  m=band_in|(band_out&fab&~hatP)|(pol&hatP)
  m=clean(m,3,3)
  unk0=hatP|poly([(x+o,y) for x,y in [(-8,205),(50,215),(50,282),(-8,290)]],shp); unk0[:, :pad+3]=True
  m&=~((rgb2hsv(nd.gaussian_filter(Bp,(2,2,0)))[...,1]>.33)&~unk0); m=clean(m,2,3)
  unk=hatP.copy(); unk|=poly([(x+o,y) for x,y in [(-8,205),(50,215),(50,282),(-8,290)]],shp); unk[:, :pad+3]=True
  known=m&~unk
  hsv=rgb2hsv(Bp); good=known&(hsv[...,2]>.74)&(hsv[...,1]<.3)
  base=np.median(Bp[good],0); col=Bp.copy(); w=nd.binary_erosion(good,iterations=3).astype(np.float32)
  num=nd.gaussian_filter(Bp*w[...,None],(40,40,0)); den=nd.gaussian_filter(w,40)[...,None]
  est=(num+base*0.02)/(den+0.02); col[m&~known]=est[m&~known]
  g=nd.gaussian_filter(rng.standard_normal(shp),1.0)[...,None]*.012; col=np.where((m&~known)[...,None],col+g,col)
  save('pants',col,m,erode=6)
