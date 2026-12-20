import os
import numpy as np, subprocess, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
OW,OH,FPS=1080,1920,30
def L(p): return Image.open('img/'+p).convert('RGB')
def ease(t): return t*t*(3-2*t)
def eio(t): return 0.5-0.5*math.cos(math.pi*min(max(t,0),1))
FA=ImageFont.truetype('BalooBhaijaan2.ttf',64)
FB=ImageFont.truetype('BalooBhaijaan2.ttf',150)
FC=ImageFont.truetype('BalooBhaijaan2.ttf',58)
FS=ImageFont.truetype('BalooBhaijaan2.ttf',52)
FD=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',48)
for _f in (FA,FB,FC,FS): _f.set_variation_by_name('ExtraBold')
def view(img,cx,cy,z,rot=0):
    w,h=img.size; vh=h/z; vw=vh*OW/OH
    if vw>w/z*1.0001: vw=w/z; vh=vw*OH/OW
    cx=min(max(cx*w,vw/2),w-vw/2); cy=min(max(cy*h,vh/2),h-vh/2)
    if rot:
        big=img.crop((int(cx-vw*0.75),int(cy-vh*0.75),int(cx+vw*0.75),int(cy+vh*0.75))) if False else None
        im=img.rotate(rot,resample=Image.BICUBIC,center=(cx,cy))
    else: im=img
    return im.transform((OW,OH),Image.EXTENT,(cx-vw/2,cy-vh/2,cx+vw/2,cy+vh/2),Image.BICUBIC)

def depthmap(img):
    g=np.asarray(img.convert('L').resize((img.size[0]//4,img.size[1]//4))).astype(np.float32)
    lap=np.abs(4*g[1:-1,1:-1]-g[:-2,1:-1]-g[2:,1:-1]-g[1:-1,:-2]-g[1:-1,2:]); lap=np.pad(lap,1,mode='edge')
    sh=np.asarray(Image.fromarray(np.clip(lap*6,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(12))).astype(np.float32)/255
    sh=(sh-sh.min())/(np.ptp(sh)+1e-6)
    yy=np.linspace(0,1,g.shape[0])[:,None]*np.ones_like(g)
    d=.55*yy+.45*sh
    d=np.asarray(Image.fromarray((d*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(10)).resize(img.size,Image.BILINEAR)).astype(np.float32)/255
    return d
GY,GX=np.mgrid[0:OH,0:OW].astype(np.float32); VX=(GX-OW/2)/OH; VY=(GY-OH/2)/OH
def bil(a,x,y):
    h,w=a.shape[:2]; x=np.clip(x,0,w-1.001); y=np.clip(y,0,h-1.001); x0=x.astype(np.int32); y0=y.astype(np.int32); fx=(x-x0)[...,None] if a.ndim==3 else x-x0; fy=(y-y0)[...,None] if a.ndim==3 else y-y0
    return (a[y0,x0]*(1-fx)*(1-fy)+a[y0,x0+1]*fx*(1-fy)+a[y0+1,x0]*(1-fx)*fy+a[y0+1,x0+1]*fx*fy)
CACHE={}
def drone(img,cx,cy,z,push=0.0,lat=0.0,roll=0.0):
    key=id(img)
    if key not in CACHE: CACHE[key]=(np.asarray(img).astype(np.float32),depthmap(img))
    A,D=CACHE[key]; h,w=A.shape[:2]
    Hv=h/z; Hv=min(Hv,w/z*OH/OW) if w/h<OW/OH else Hv
    Hv=min(Hv, w*OH/OW/1.0)
    mg=1+abs(math.radians(roll))*1.9+abs(lat)*1.2
    Hv=min(Hv,h/mg,w/mg*OH/OW)
    hx=Hv*OW/OH/2*mg/w; hy=Hv/2*mg/h
    cx=min(max(cx,hx),1-hx); cy=min(max(cy,hy),1-hy)
    c,s_=math.cos(math.radians(roll)),math.sin(math.radians(roll))
    rx=VX*c-VY*s_; ry=VX*s_+VY*c
    bx=cx*w+rx*Hv; by=cy*h+ry*Hv
    d=bil(D,bx,by)
    sc=1+push*d
    sx=cx*w+rx*Hv/sc+lat*d*Hv; sy=cy*h+ry*Hv/sc
    return Image.fromarray(bil(A,sx,sy).clip(0,255).astype(np.uint8))
# real dinner: crop to hide can
rd=L('real-dinner.jpg').crop((389,260,1125,1569))
S1,S2,S3,S4,S5,S6,S8=L('u1.jpg'),L('u2.jpg'),L('u3.jpg'),L('u4.jpg'),L('s5b.png'),L('mj6b.jpg'),L('msj8_fix.jpg')
SF=L('storefront.jpg')
# end-card background
bg=SF.resize((int(SF.size[0]*OH/SF.size[1]),OH)); bx=(bg.size[0]-OW)//2
endbg=ImageEnhance.Brightness(bg.crop((bx,0,bx+OW,OH)).filter(ImageFilter.GaussianBlur(28))).enhance(.45)
card=SF.resize((980,int(980*SF.size[1]/SF.size[0])))
m=Image.new('L',card.size,0); ImageDraw.Draw(m).rounded_rectangle((0,0,card.size[0]-1,card.size[1]-1),36,fill=255)
F1,F2=L('f1.png'),L('f2.jpg')
F1,F2=L('f1.png'),L('f2.jpg')
S1=L('u1_logo.jpg'); S8=L('msj8_logo.jpg')
NAVY=(10,22,51)
ANIM=[Image.open('logo/anim/%03d.png'%n).convert('RGB') for n in range(1,91)]
yy_,xx_=np.mgrid[0:OH,0:OW]; rr=np.hypot(xx_-OW/2,yy_-760)/900
LOGOBG=Image.fromarray((np.array(NAVY)[None,None,:]*(1-np.clip(1-rr,0,1)[...,None]*.0)+np.array([255,122,26])[None,None,:]*(np.clip(1-rr,0,1)**2.2*.45)[...,None]).clip(0,255).astype(np.uint8))
cm=Image.new('L',(820,820),0); ImageDraw.Draw(cm).ellipse((0,0,819,819),fill=255); cm=cm.filter(ImageFilter.GaussianBlur(2))
SFB=SF.crop((0,16,1125,704)); SFB=SFB.resize((SFB.size[0]*2,SFB.size[1]*2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,90,2))
SFBG=ImageEnhance.Brightness(SFB.resize((int(SFB.size[0]*OH/SFB.size[1]),OH)).filter(ImageFilter.GaussianBlur(40))).enhance(.5)
def opener(t):
    u=eio(t/2.6); W,H=SFB.size
    s0=OW/W; s1=OH/H*1.08; s=s0*(s1/s0)**u
    tx=W*(.50+.04*u); ty=H*(.52-.20*u)
    bgx=(SFBG.size[0]-OW)//2+int(-60*u); f=SFBG.crop((bgx,0,bgx+OW,OH))
    nw,nh=int(W*s),int(H*s); im=SFB.resize((nw,nh),Image.BICUBIC)
    ox=OW/2-tx*s; oy=OH/2-ty*s
    ox=min(0,max(OW-nw,ox)) if nw>=OW else (OW-nw)/2
    oy=min(0,max(OH-nh,oy)) if nh>=OH else (OH-nh)/2
    f.paste(im,(int(ox),int(oy)))
    if t>2.25: k=(t-2.25)/.35; f=Image.blend(f,Image.new('RGB',f.size,(255,200,140)),min(1,k)*.8)
    return f
def shot(t):
    if t<2.6: return opener(t)
    if t<5.6: u=eio((t-2.6)/3.0); return drone(S8,.5+.08*u,.62-.18*u,1.1+.3*u,push=.4*u,lat=-.04*u,roll=1.5-2*u)
    if t<10.6:  u=eio((t-5.6)/5.0); return drone(S1,.47+.05*u,.74-.24*u,1.2+.3*u,push=.4*u,lat=-.05*u,roll=-1.5+2.5*u)
    if t<15.0:
        u=eio((t-10.6)/4.4); f=drone(S3,.45,.58-.1*u,1.15+.3*u,push=.35*u,lat=-.05*u,roll=-1+1.8*u)
        fl=1+.07*math.sin(t*23)+.05*math.sin(t*37); return ImageEnhance.Brightness(f).enhance(fl)
    if t<18.0:
        r=(t-15.0)/3.0; u=eio(r); z=1.15+.15*u
        if r>.8: z+=2.6*((r-.8)/.2)**2
        return drone(S4,.6,.62,z,push=.3*u,lat=.04*u,roll=.8*u)
    if t<24.3: u=(t-18.0)/6.3; return drone(S5,.5,.55-.1*u,1.2+.75*eio(u),push=.5*u,roll=-7*u)
    if t<27.8: u=eio((t-24.3)/3.5); return drone(F2,.55,.62-.1*u,1.15+.35*u,push=.35*u,lat=-.05*u,roll=1-2*u)
    if t<30.4: u=eio((t-27.8)/2.6); return drone(F1,.5,.52,1.6+.45*u,push=.3*u,lat=.04*u,roll=-1+1.5*u)
    if t<32.1: u=eio((t-30.4)/1.7); return drone(S6,.5,.6+.15*u,1.15+.25*u,push=.3*u,roll=1.2*u)
    if t<35.4: u=eio((t-32.1)/3.3); return drone(rd,.5,.28-.06*u,1.05+.2*u,push=.25*u,lat=.05*u,roll=-1+1*u)
    if t<38.8: u=eio((t-35.4)/3.4); return drone(S2,.45,.66-.24*u,1.2+.18*u,push=.3*u,lat=.06*u,roll=1-2*u)
    if t<40.6:
        u=(t-38.8); f=endbg.copy(); k=min(1,u/0.35); cy=470+int((1-ease(k))*80)
        f.paste(card,((OW-card.size[0])//2,cy),m); return f
    u=t-40.6; f=LOGOBG.copy(); fr=ANIM[min(89,int(u*30))].resize((820,820),Image.LANCZOS)
    f.paste(fr,((OW-820)//2,300),cm); return f
import kinetic as K
import json as _j; _d=_j.load(open('vo/durs.json'))
_st=[.3,2.8,5.8,10.8,15.2,18.2,24.5,28.0,30.6,32.3,35.6,40.9]
LINES=[("أمس…",[("جدعلي","pin",.85,None)]),
("فريق جي لاب كان في",[("مهمة","stamp",1.85,None)]),
("نعاين تكة روب صبر أيوب…",[("من الداخل","dive",3.1,None)]),
("كل سيخ ياخذ وقته بصبر",[("على الفحم","ember",.0,None)]),
("بس الحرارة… ما كانت هي",[("السر","whisper",1.75,None)]),
("دخلنا بين الأنسجة… ألياف",[("طرية","squish",2.5,4.2),("بعصارتها","drip",4.2,None)]),
("كل شعرة لحم",[("تتفكك","tear",1.1,None)]),
("شغل يدوي… ما",[("يستعجل","slow",1.0,None)]),
("",[("والنتيجة؟","question",0,None)]),
("تستاهل الصبر",[("تكة روب","skewer",0,None)]),
("وفريق جي لاب",[("يوصي فيها","seal",.95,None)])]
DIVE=18.0
TOTAL=44.7
END=38.8
WM=Image.open('logo/jlab-logo-main.png').convert('RGBA').resize((120,120),Image.LANCZOS)
WM.putalpha(WM.split()[3].point(lambda v:int(v*.85)))
def overlay(f,t):
    if t<END:
        f=f.convert('RGBA'); f.alpha_composite(WM,(OW-120-44,64)); f=f.convert('RGB')
    if t<38.8:
        f=f.convert('RGBA')
        for (a,dur),(ctx,hs) in zip(zip(_st,_d),LINES): K.draw_line(f,t,a,dur,ctx,hs)
        f=f.convert('RGB')
    d=ImageDraw.Draw(f,'RGBA')
    if t>=40.6:
        u=t-40.6; f=f.convert('RGBA')
        if u>=.3: K.draw_line(f,t,40.9,3,"مع جي لاب… أكلك",[("أحلى","sweet",.9,None)],cy_ctx=1200,cy_hero=1370,hold=1)
        f=f.convert('RGB'); d=ImageDraw.Draw(f,'RGBA')
        kk=min(1,max(0,(u-1.6)/.4))
        d.rounded_rectangle((OW//2-210,1560,OW//2+210,1650),45,fill=(255,122,26,int(255*kk)))
        d.text((OW//2,1605),"@jlab.bh",font=FD,fill=(10,22,51,int(255*kk)),anchor='mm')
        k5=min(1,max(0,(u-2.0)/.4))
        d.text((OW//2,1740),"احفظه لعشاكم الجاي",font=FS,fill=(255,255,255,int(220*k5)),anchor='mm',direction='rtl',language='ar')
    if END<=t<40.6:
        u=t-END; k=min(1,max(0,(u-.15)/.35))
        d.text((OW//2,1230+int((1-k)*30)),"صبر أيوب",font=FB,fill=(255,255,255,int(255*k)),anchor='mm',direction='rtl',language='ar')
        k2=min(1,max(0,(u-.35)/.35))
        d.text((OW//2,1380),"جدعلي، البحرين",font=FC,fill=(255,255,255,int(230*k2)),anchor='mm',direction='rtl',language='ar')
        k4=min(1,max(0,(u-.5)/.35))
        d.text((OW//2,1505),"توصية فريق جي لاب: تكة روب",font=FS,fill=(255,170,110,int(255*k4)),anchor='mm',direction='rtl',language='ar')
        k3=min(1,max(0,(u-.6)/.35))
        d.rounded_rectangle((OW//2-210,1600,OW//2+210,1690),45,fill=(255,122,26,int(255*k3)))
        d.text((OW//2,1645),"@jlab.bh",font=FD,fill=(10,22,51,int(255*k3)),anchor='mm')
    return f
def zblur(f,a):
    if a<=0.003: return f
    acc=np.asarray(f).astype(np.float32)
    for k in (1,2,3):
        z=1+a*k/3; w,h=f.size; c=f.crop((int(w*(1-1/z)/2),int(h*(1-1/z)/2),int(w*(1+1/z)/2),int(h*(1+1/z)/2))).resize((w,h),Image.BILINEAR)
        acc+=np.asarray(c)
    return Image.fromarray((acc/4).astype(np.uint8))
yy,xx=np.mgrid[0:OH,0:OW]; vig=1-.35*(((xx-OW/2)/(OW/2))**2+((yy-OH/2)/(OH/2))**2)/2; vig=vig[...,None]
rng=np.random.default_rng(1)
cuts=[2.6,5.6,10.6,15.0,24.3,27.8,30.4,32.1,35.4,38.8,40.6]
PREV=os.environ.get('PREV')
if PREV:
    for tt in map(float,PREV.split(',')):
        f=overlay(shot(tt),tt); f.save('prev/%05.1f.jpg'%tt)
    raise SystemExit
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{OW}x{OH}','-r',str(FPS),'-i','-','-vf','scale=2160:3840:flags=lanczos,unsharp=5:5:0.5','-c:v','libx264','-preset','medium','-crf','20','-profile:v','high','-level','5.2','-pix_fmt','yuv420p',os.environ.get('OUT','video3.mp4')],stdin=subprocess.PIPE)
import os
START=float(os.environ.get('START','0'))
N=int(TOTAL*FPS)
for i in range(int(START*FPS),N):
    t=i/FPS; f=shot(t)
    # crossfades
    for c in cuts+[DIVE]:
        dt=t-c
        if -0.12<=dt<0:
            k=(dt+0.12)/0.12; f=zblur(f,0.06*k)
        if 0<=dt<0.2:
            g=zblur(shot(c-0.001),0.06); f=Image.blend(g,zblur(f,0.05*(1-dt/0.2)),ease(dt/0.2))
    if DIVE-0.05<=t<DIVE+0.25:  # flash of warm light on dive
        k=1-abs(t-DIVE-0.05)/0.3; f=Image.blend(f,Image.new('RGB',f.size,(255,190,120)),max(0,k)*.35)
    f=overlay(f,t)
    a=np.asarray(f).astype(np.float32)*vig + rng.normal(0,3,(OH,OW,1))
    p.stdin.write(a.clip(0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('video ok')
