from PIL import Image,ImageFilter,ImageDraw
import numpy as np
LG=Image.open('logo/jlab-logo-main.png').convert('RGBA')
from PIL import ImageFont
Mi=Image.new('L',(900,420),0); dd=ImageDraw.Draw(Mi)
dd.polygon([(640,60),(890,210),(640,360)],outline=255,width=30)
f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',230)
dd.text((320,215),"JLab",font=f,fill=255,anchor='mm')
M=Mi
def brand(img,cx,cy,w,squash=.38,skew=.12,strength=.8):
    im=img.convert('RGB'); W_,H_=M.size; h=int(w*H_/W_*squash)
    mm=M.resize((w,h),Image.LANCZOS)
    # trapezoid (far edge narrower)
    mm=mm.transform((w,h),Image.QUAD,(int(-w*skew),0,0,h,w,h,int(w*(1+skew)),0),Image.BICUBIC)
    core=np.asarray(mm.filter(ImageFilter.GaussianBlur(1.2))).astype(float)/255
    halo=np.asarray(mm.filter(ImageFilter.GaussianBlur(6))).astype(float)/255
    A=np.asarray(im).astype(float); x0=cx-w//2; y0=cy-h//2
    reg=A[y0:y0+h,x0:x0+w]
    char=np.array([38,20,10.])
    k=(core*strength)[...,None]; hk=(halo*.35)[...,None]
    reg=reg*(1-hk)+reg*hk*.55
    reg=reg*(1-k)+reg*k*np.array([.33,.22,.15])
    # tiny highlight rim (grill sheen)
    A[y0:y0+h,x0:x0+w]=reg
    return Image.fromarray(A.clip(0,255).astype('uint8'))
def neon(img,cx,cy,d):
    im=img.convert('RGBA'); lg=LG.resize((d,d),Image.LANCZOS)
    glow=Image.new('RGBA',im.size,(0,0,0,0)); g=Image.new('RGBA',(d,d),(255,122,26,0))
    al=lg.split()[3].filter(ImageFilter.GaussianBlur(d*.12)); g.putalpha(al.point(lambda v:int(v*.8)))
    glow.paste(g,(cx-d//2,cy-d//2),g); glow=glow.filter(ImageFilter.GaussianBlur(d*.15))
    im.alpha_composite(glow); im.alpha_composite(glow)
    # pole
    dr=ImageDraw.Draw(im); dr.rectangle((cx-2,cy+d//2-4,cx+2,cy+d//2+30),fill=(60,60,65,255))
    im.alpha_composite(lg,(cx-d//2,cy-d//2))
    return im.convert('RGB')
u1=brand(Image.open("img/u1.jpg"),215,1222,190,squash=.6,skew=.08,strength=1.0)
u1.save('img/u1_logo.jpg',quality=95)
s8=Image.open('img/msj8_fix.jpg')
s8=neon(s8,565,425,110)
pass
s8.save('img/msj8_logo.jpg',quality=95)
for n in ['u1_logo','msj8_logo']:
    Image.open(f'img/{n}.jpg').crop((200,300,768,1344)).resize((284,522)).save(f'img/prev_{n}.jpg')
