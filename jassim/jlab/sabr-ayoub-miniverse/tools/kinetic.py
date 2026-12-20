import math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
OW,OH=1080,1920
def F(sz,w='ExtraBold'):
    f=ImageFont.truetype('BalooBhaijaan2.ttf',sz); f.set_variation_by_name(w); return f
FCTX=F(56); FH=F(138); FHs=F(140)
def clamp(x): return min(1,max(0,x))
def eob(t,s=1.70158): t-=1; return t*t*((s+1)*t+s)+1
def eio(t): t=clamp(t); return .5-.5*math.cos(math.pi*t)
MEAT=Image.open('img/s5b.png').convert('RGB').resize((1080,1920))
def mask_of(text,font,pad=60):
    d0=ImageDraw.Draw(Image.new('L',(1,1)))
    b=d0.textbbox((0,0),text,font=font,anchor='lt',direction='rtl',language='ar')
    w,h=b[2]-b[0]+pad*2,b[3]-b[1]+pad*2
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).text((pad-b[0],pad-b[1]),text,font=font,fill=255,anchor='lt',direction='rtl',language='ar')
    return m
def fill(m,kind,t=0):
    w,h=m.size
    if kind=='white': col=Image.new('RGB',(w,h),(255,255,255))
    elif kind=='orange': col=Image.new('RGB',(w,h),(255,122,26))
    elif kind=='gold':
        g=np.linspace(0,1,h)[:,None]*np.ones((1,w)); a=np.stack([255-30*g,200-60*g,90-70*g],2); col=Image.fromarray(a.clip(0,255).astype('uint8'))
    elif kind=='ember':
        yy=np.linspace(0,1,h)[:,None]*np.ones((1,w)); xx=np.linspace(0,1,w)[None,:]*np.ones((h,1))
        n=.5+.5*np.sin(xx*18+t*9)*np.sin(yy*11-t*7)
        r=255*np.ones_like(yy); g=60+150*(1-yy)*n+40*n; b=20+60*(1-yy)*n
        col=Image.fromarray(np.stack([r,g,b],2).clip(0,255).astype('uint8'))
    elif kind=='meat':
        yy,xx=np.mgrid[0:h,0:w].astype(float); g=yy/h
        base=np.stack([226-70*g,128-60*g,58-30*g],2)
        tex=np.asarray(MEAT.resize((max(w,2),max(h,2))).convert('L')).astype(float)/255
        base*= (0.82+0.3*tex[...,None])
        st=((xx+yy*0.9)%64)<11; base[st]*=.55
        hl=np.clip(1-np.abs(g-.22)*7,0,1)[...,None]*50; base+=hl
        col=Image.fromarray(base.clip(0,255).astype('uint8'))
    out=Image.new('RGBA',(w,h),(0,0,0,0)); out.paste(col,(0,0),m); return out
def stroke(m,px,color):
    s=m.filter(ImageFilter.MaxFilter(px*2+1)); o=Image.new('RGBA',m.size,color+(0,)); o.putalpha(s); return o
def shadow(m,blur=10,alpha=170):
    s=m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:int(v*alpha/255)); o=Image.new('RGBA',m.size,(0,0,0,0)); o.putalpha(s); return o
def place(f,img,cx,cy,scale=1,rot=0,alpha=1,sx=1,sy=1):
    if alpha<=0: return
    w,h=img.size; nw,nh=max(1,int(w*scale*sx)),max(1,int(h*scale*sy))
    im=img.resize((nw,nh),Image.BICUBIC)
    if rot: im=im.rotate(rot,Image.BICUBIC,expand=True)
    if alpha<1:
        a=im.split()[3].point(lambda v:int(v*alpha)); im.putalpha(a)
    f.alpha_composite(im,(int(cx-im.size[0]/2),int(cy-im.size[1]/2)))
def compose(m,kind,t=0,strokecol=(10,22,51),sw=7):
    base=Image.new('RGBA',m.size,(0,0,0,0))
    base.alpha_composite(shadow(m,14,190)); base.alpha_composite(stroke(m,sw+4,strokecol))
    if kind=='meat': base.alpha_composite(stroke(m,5,(255,236,210)))
    else: base.alpha_composite(stroke(m,sw,strokecol))
    base.alpha_composite(fill(m,kind,t)); return base
CACHE={}
def hero_img(text,kind,t=0,font=None):
    key=(text,kind,int(t*15) if kind=='ember' else 0)
    if key not in CACHE:
        m=mask_of(text,font or FH); CACHE[key]=(compose(m,kind,t),m)
    return CACHE[key]
rng=np.random.default_rng(5)
SPARKS=[(rng.uniform(-1,1),rng.uniform(0,1),rng.uniform(.6,1.4)) for _ in range(28)]
def draw_hero(f,text,eff,u,cy,T):
    """u = seconds since hero start"""
    d=ImageDraw.Draw(f,'RGBA'); cx=OW//2
    k=clamp(u/0.5)
    if eff=='pin':
        img,_=hero_img(text,'white'); y=cy-300*(1-eob(k)) ; place(f,img,cx,y,alpha=clamp(u/.15))
        px=cx-img.size[0]/2-10; py=y+10-60*abs(math.sin(min(u,1)*7))*(1-clamp(u))
        d.ellipse((px-34,py-80,px+34,py-12),fill=(255,122,26,255)); d.polygon([(px-27,py-38),(px+27,py-38),(px,py+12)],fill=(255,122,26,255)); d.ellipse((px-12,py-58,px+12,py-34),fill=(10,22,51,255))
    elif eff=='stamp':
        img,m=hero_img(text,'orange'); s=1+1.3*(1-eob(k,3)); place(f,img,cx,cy,scale=s,rot=-6,alpha=clamp(u/.12))
        if u>0.25:
            w,h=img.size; a=int(255*clamp((u-.25)/.1)); r=Image.new('RGBA',(w+20,h-40),(0,0,0,0)); ImageDraw.Draw(r).rounded_rectangle((4,4,w+14,h-46),18,outline=(255,122,26,a),width=9)
            place(f,r,cx,cy,rot=-6)
    elif eff=='dive':
        img,_=hero_img(text,'white'); s=.6+.4*eob(k)
        if u>T-0.5: z=(u-(T-0.5))/0.5; s*=1+4*z*z; al=1-z
        else: al=clamp(u/.15)
        place(f,img,cx,cy,scale=s,alpha=al)
    elif eff=='ember':
        img,_=hero_img(text,'ember',u); gl=img.filter(ImageFilter.GaussianBlur(18))
        fl=.8+.2*math.sin(u*31)*math.sin(u*17); place(f,gl,cx,cy,scale=1.05,alpha=clamp(u/.3)*fl); place(f,img,cx,cy,scale=.9+.1*eob(k),alpha=clamp(u/.2))
        for (sx,sy,sp) in SPARKS:
            ph=(u*sp*0.6+sy)%1; x=cx+sx*img.size[0]/2.2+12*math.sin(ph*9+sx*5); y=cy+60-ph*420
            r=int(3+4*(1-ph)); d.ellipse((x-r,y-r,x+r,y+r),fill=(255,int(140+100*(1-ph)),40,int(255*(1-ph)*clamp(u/.3))))
    elif eff=='whisper':
        img,_=hero_img(text,'white'); b=int(22*(1-clamp(u/.6)))
        im=img.filter(ImageFilter.GaussianBlur(b)) if b>0 else img
        place(f,im,cx,cy,scale=1.15-.15*eio(u/.6),alpha=clamp(u/.3))
    elif eff=='squish':
        img,_=hero_img(text,'meat'); dmp=math.exp(-u*5); sx=1+.28*math.sin(u*22)*dmp; sy=1-.24*math.sin(u*22)*dmp
        if u<.12: sx,sy=1.35,.55
        place(f,img,cx,cy+ (1-sy)*60,sx=sx,sy=sy,alpha=clamp(u/.1))
    elif eff=='drip':
        img,m=hero_img(text,'gold'); place(f,img,cx,cy,scale=.85+.15*eob(k),alpha=clamp(u/.15))
        w,h=img.size; rs=np.random.default_rng(len(text))
        for i in range(7):
            x=cx-w*.38+i*w*.76/6+rs.uniform(-20,20); L=clamp((u-.2-i*.05)/.9)*(140+rs.uniform(0,120)); y0=cy+20
            if L>0:
                d.rounded_rectangle((x-6,y0,x+6,y0+L),6,fill=(235,170,60,235)); d.ellipse((x-13,y0+L-10,x+13,y0+L+16),fill=(240,180,70,240))
    elif eff=='tear':
        img,_=hero_img(text,'meat'); w,h=img.size; n=6; gap=clamp((u-.15)/.6)
        gap=eio(gap)*30
        for i in range(n):
            sl=img.crop((i*w//n,0,(i+1)*w//n,h)); off=(i-(n-1)/2)*gap
            f.alpha_composite(sl,(int(cx-w/2+i*w//n+off),int(cy-h/2+ (3*math.sin(i*2.1))*gap/26)))
            if i<n-1 and gap>2:
                xa=cx-w/2+(i+1)*w//n+off; xb=xa+gap
                for j in range(5):
                    yj=cy-40+j*22; d.line((xa,yj,xb,yj+ (j-2)*2),fill=(200,110,90,170),width=2)
    elif eff=='slow':
        img,_=hero_img(text,'white'); w,h=img.size; r=eio(u/1.4)
        cut=img.crop((int(w*(1-r)),0,w,h)); f.alpha_composite(cut,(int(cx+w/2-cut.size[0]),int(cy-h/2)))
    elif eff=='question':
        img,_=hero_img(text,'orange'); sh=8*math.sin(u*60)*(1-clamp(u/.5)); place(f,img,cx+sh,cy,scale=.9+.1*eob(k),alpha=clamp(u/.1))
    elif eff=='skewer':
        img,_=hero_img(text,'meat'); w,h=img.size; place(f,img,cx,cy,scale=.8+.2*eob(k),alpha=clamp(u/.15))
        p=eio(u/.5); x1=cx-w/2-60; x2=x1+(w+160)*p
        d.line((x1,cy+8,x2,cy+8),fill=(190,195,200,255),width=10); d.line((x1,cy+4,x2,cy+4),fill=(240,240,245,255),width=3)
        if p>.98: d.polygon([(x2,cy-4),(x2+26,cy+8),(x2,cy+20)],fill=(200,205,210,255)); d.ellipse((x1-26,cy-10,x1+10,cy+26),outline=(190,195,200,255),width=8)
    elif eff=='seal':
        img,_=hero_img(text,'white'); place(f,img,cx+60,cy,scale=.9+.1*eob(k),alpha=clamp(u/.15))
        if u>.3:
            s=1.8-0.8*eob(clamp((u-.3)/.3),3); R=int(70*s); x=cx-img.size[0]/2-20; a=int(255*clamp((u-.3)/.1))
            d.ellipse((x-R,cy-R,x+R,cy+R),fill=(255,122,26,a)); d.line((x-R*.45,cy,x-R*.1,cy+R*.38,x+R*.5,cy-R*.35),fill=(10,22,51,a),width=max(3,int(R*.18)),joint='curve')
    elif eff=='sweet':
        img,_=hero_img(text,'orange'); place(f,img.filter(ImageFilter.GaussianBlur(20)),cx,cy,scale=1.1,alpha=.7*clamp(u/.4)); place(f,img,cx,cy,scale=.9+.1*eob(k),alpha=clamp(u/.2))
        for i in range(6):
            ph=(u*1.3+i/6)%1; x=cx+math.cos(i*1.9)*img.size[0]*.42; y=cy+math.sin(i*2.7)*90; r=26*math.sin(math.pi*ph)
            if r>1: d.polygon([(x,y-r),(x+r*.25,y-r*.25),(x+r,y),(x+r*.25,y+r*.25),(x,y+r),(x-r*.25,y+r*.25),(x-r,y),(x-r*.25,y-r*.25)],fill=(255,240,200,230))
    else:
        img,_=hero_img(text,'white'); place(f,img,cx,cy,scale=.9+.1*eob(k),alpha=clamp(u/.15))
GRAD=None
def blink(p):
    # quick flicker-out: p 0..1 -> alpha
    if p<=0: return 1
    if p>=1: return 0
    return (1-p)*(0.55+0.45*math.cos(p*3*math.pi))
def draw_line(f,t,a,dur,ctx,heroes,cy_ctx=1455,cy_hero=1590,hold=0,life=1.25):
    global GRAD
    end=a+dur+.35+hold
    if not (a<=t<end): return
    u=t-a
    if GRAD is None:
        g=np.zeros((OH,OW,4),np.uint8); yy=np.linspace(0,1,OH)[:,None]; al=np.clip((yy-.70)/.30,0,1)**1.6*120; g[...,3]=al; GRAD=Image.fromarray(g)
    # lifetime: ctx until first hero has done its move; each hero ~life s then blinks out
    h0=heroes[0][2] if heroes else 0
    ctx_end=max(1.3,h0+life) if not hold else 1e9
    last=max((hend if hend else hs+life) for (_,_,hs,hend) in heroes) if heroes and not hold else 1e9
    vis=max(ctx_end,last)
    if u>vis+.3: return
    lay=Image.new('RGBA',f.size,(0,0,0,0))
    ga=blink((u-vis)/.3) if not hold else 1
    gl=GRAD.copy(); gl.putalpha(gl.split()[3].point(lambda v:int(v*ga))); lay.alpha_composite(gl)
    if ctx:
        al=clamp(u/.12)*blink((u-ctx_end)/.3)
        if al>0:
            m=mask_of(ctx,FCTX,30); img=compose(m,'white',sw=5); place(lay,img,OW//2,cy_ctx+int(18*(1-eob(clamp(u/.25)))),alpha=al)
    for (hero,eff,hoff,hend) in heroes:
        he=hend if hend else (1e9 if hold else hoff+life)
        if hoff<=u<he+.3:
            sub=Image.new('RGBA',f.size,(0,0,0,0)); draw_hero(sub,hero,eff,u-hoff,cy_hero,he-hoff)
            al=blink((u-he)/.3) if u>he else 1
            if u-hoff<.08: al*=0.4+7*(u-hoff)   # flash-in
            if al<1: sub.putalpha(sub.split()[3].point(lambda v:int(v*al)))
            lay.alpha_composite(sub)
    f.alpha_composite(lay)
