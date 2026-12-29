import cv2,numpy as np,sys,os,math
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1080,1920,24
def rd(p): return cv2.imread(p)
ss=lambda x:(lambda u:u*u*(3-2*u))(np.clip(x,0,1))
RX=[0,40,90,150,210,255]
ramp=np.zeros((256,1,3),np.float32)
for c,ys in enumerate([[3,9,20,46,115,195],[7,30,68,122,186,238],[18,72,142,202,242,255]]): ramp[:,0,c]=np.interp(np.arange(256),RX,ys)
def tea(img): 
    g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY); return ramp[g,0]
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); yn=yy/H; xn=xx/W
P0=np.array([(.21,.60),(.51,.58),(.48,.74),(.45,.77),(.445,.815),(.40,.826),(.31,.818),(.30,.803),(.145,.803),(.145,.775),(.26,.742),(.215,.72)])
SH=np.array([-.05,.036])
def shotB(i):
    im=rd(f'f2/{i:04d}.jpg'); t=(i-60)/50
    m=ss((yn-(.660+.132*xn+.0*t)-.012*t)/.012)
    pr=np.zeros((H,W),np.uint8); cv2.fillPoly(pr,[((P0+SH*t)*[W,H]).astype(np.int32)],255)
    pr=cv2.GaussianBlur(pr,(0,0),6)/255.
    m=(m*(1-pr))[...,None]*.92
    return (im*(1-m)+tea(im)*m).clip(0,255).astype(np.uint8)
def grade1(im):
    f=im.astype(np.float32); m=((f[...,2]-f[...,0])/(f[...,2]+1)>.24).astype(np.float32)
    m*=ss((yn-.62)/.10)*ss((f.mean(2)-62)/40); m=cv2.GaussianBlur(m,(0,0),4)[...,None]*.8
    return f*(1-m)+tea(im)*m
def shotD(ts):
    x=ts*FPS+1; a=int(x); k=x-a
    A=rd(f'f1/{a:04d}.jpg').astype(np.float32)
    if k>.02: A=A*(1-k)+rd(f'f1/{a+1:04d}.jpg')*k
    A=cv2.resize(A.clip(0,255).astype(np.uint8),(W,H),interpolation=cv2.INTER_LANCZOS4)
    b=cv2.GaussianBlur(A,(0,0),2); A=cv2.addWeighted(A,1.45,b,-.45,0)
    return grade1(A).clip(0,255).astype(np.uint8)
plate=cv2.resize(rd('img/p1.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4)
b=cv2.GaussianBlur(plate,(0,0),2); plate=cv2.addWeighted(plate,1.5,b,-.5,0)
# glass interior polygon in plate px (from 720x1280 view *1.5)
G=np.array([(286,762),(436,762),(431,800),(425,835),(429,875),(435,910),(434,942),(424,954),(300,954),(287,942),(286,910),(292,870),(296,835),(292,800)])*1.5
gm=np.zeros((H,W),np.uint8); cv2.fillPoly(gm,[G.astype(np.int32)],255); gm=cv2.GaussianBlur(gm,(0,0),2.5)
GC=(541.,1290.)
# paper text layer
F='/home/user/jassim-almuhanna/tools/fonts/BalooBhaijaan2.ttf'
def font(p,s,w=800):
    f=ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
    try:f.set_variation_by_axes([w])
    except Exception:pass
    return f
def layer(items):
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    for tx,y,f,col in items: d.text((540,y),tx,font=f,fill=col,anchor='mm',direction='rtl',language='ar')
    return np.array(L)
ink=(74,34,14,255); org=(200,72,8,255)
T1=layer([('أفكارنا في ٢٠٢٧؟',575,font('ruqaa.ttf',80),ink)])
T2=layer([('غير!',705,font('ruqaa.ttf',185),org)])
T3=layer([('وكل عام وأنتم بخير',865,font('ruqaa.ttf',72),ink)])
C=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(C); f=font(F,62)
dd.text((510,1610),'تابع عشان تشوف ٢٠٢٧',font=f,fill=(255,244,228,255),anchor='mm',direction='rtl',language='ar')
bb=dd.textbbox((510,1610),'تابع عشان تشوف ٢٠٢٧',font=f,anchor='mm',direction='rtl',language='ar')
lg=Image.open('logop.png').convert('RGBA').resize((130,130),Image.LANCZOS); C.alpha_composite(lg,(bb[2]+22,1545)); C=np.array(C)
def over(im,L,a,mult=False):
    al=(L[...,3:4]/255.)*a; return im*(1-al)+L[...,2::-1]*al
def wipe(L,p): # ink written right->left
    m=ss((xn-(1-p*1.25+.05*0))/.08) if p<1 else np.ones((H,W)); 
    x0,x1=310/W,770/W; e=x1-(x1-x0+.1)*p; M=L.copy().astype(np.float32); M[...,3]*=ss((xn-e)/.06); return M
D0=2+3+2.95; D1=D0+4.0; END=D1+9.0
def tD(u): return float(np.interp(u,[0,1.5,2.15,4.0],[2.0,3.5,5.5,7.33]))
LT=4.6
h2=cv2.resize(rd('img/h2.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4); empty=cv2.resize(rd('img/e1.jpg'),(W,H),interpolation=cv2.INTER_LANCZOS4)
ha=cv2.imread('hm.png',0)
V=lambda p:(np.array(p)/1.4+[380,640]).astype(np.int32)
def pm(p,b=1.5):
    m=np.zeros((H,W),np.uint8);cv2.fillPoly(m,[V(p)],255);return cv2.GaussianBlur(m,(0,0),b) if b else m
HULL=[(74,86),(120,75),(240,71),(360,75),(403,87),(388,150),(374,230),(382,310),(398,390),(397,470),(385,515),(378,540),(320,549),(170,549),(105,540),(92,500),(80,470),(84,400),(103,300),(106,230),(92,150)]
INN=[(84,102),(150,108),(240,109),(330,108),(395,100),(380,160),(366,232),(374,312),(389,390),(385,455),(340,470),(240,475),(140,472),(93,458),(92,400),(111,302),(113,230),(100,160)]
TH=[(312,205),(316,180),(335,167),(365,168),(395,160),(440,146),(500,150),(500,285),(440,272),(400,276),(355,268),(328,248)]
hull0=pm(HULL,0); hullm=pm(HULL); innm=pm(INN,2.); thm=np.minimum(pm(TH),255)
back=pm([(62,185),(110,165),(180,135),(300,108),(420,85),(420,510),(300,480),(62,450)],0)
ba=cv2.GaussianBlur(np.where(hull0>0,back,ha).astype(np.uint8),(0,0),1.2)
y0,y1,x0,x1=640,1130,380,900
hb=h2.copy(); hk=cv2.dilate(hull0,np.ones((9,9)));hk[thm>128]=255
hb[y0:y1,x0:x1]=cv2.inpaint(cv2.resize(h2[y0:y1,x0:x1],None,fx=.25,fy=.25),(cv2.resize(hk[y0:y1,x0:x1],None,fx=.25,fy=.25)>60).astype(np.uint8),5,cv2.INPAINT_TELEA).repeat(4,0).repeat(4,1)[:y1-y0,:x1-x0] if False else cv2.resize(cv2.inpaint(cv2.resize(h2[y0:y1,x0:x1],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA),(cv2.resize(hk[y0:y1,x0:x1],None,fx=.25,fy=.25)>60).astype(np.uint8),5,cv2.INPAINT_TELEA),(x1-x0,y1-y0),interpolation=cv2.INTER_CUBIC)
keep=(hk==0)[...,None]; hb=np.where(keep,h2,hb)
A3=lambda m:np.float32([[m[0][0],m[0][1],m[0][2]],[m[1][0],m[1][1],m[1][2]],[0,0,1]])
Tr=lambda x,y:np.float32([[1,0,x],[0,1,y],[0,0,1]])
def RS(s,a): c,q=math.cos(math.radians(a))*s,math.sin(math.radians(a))*s; return np.float32([[c,-q,0],[q,c,0],[0,0,1]])
paper_done=None
def lift(u):
    global paper_done
    v=u-LT
    if paper_done is None:
        b=plate.astype(np.float32)
        for L in (T1,T2,T3): b=over(b,L,.92 if L is not T2 else 1.)
        paper_done=b
    q=float(ss(v/.95)); z0=1.045; z=math.exp(math.log(z0)*(1-q)+math.log(2.3)*q)
    up=float(ss((v-1.75)/1.35)); dy=-400*up
    cx=540*(1-q)+545*q; cy=960*(1-q)+1500*q; cy=cy*(1-up)+(1301-400+95)*up
    z*=1+.16*up+.05*ss((v-3.1)/1.4)
    vw,vh=W/z,H/z; cx=np.clip(cx,vw/2,W-vw/2); cy=np.clip(cy,vh/2,H-vh/2)
    M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z],[0,0,1]])
    def wp(im,X,fl=cv2.INTER_CUBIC,bm=cv2.BORDER_CONSTANT): return cv2.warpAffine(im,X[:2],(W,H),flags=fl,borderMode=bm)
    sw=float(ss((v-.95)/.3)); b=paper_done*(1-sw)+empty.astype(np.float32)*sw if sw<1 else empty.astype(np.float32)
    out=wp(b,M,bm=cv2.BORDER_REPLICATE).clip(0,255)
    if up>0: out=cv2.GaussianBlur(out,(0,0),.1+5*up)
    # group motion about the glass
    wob=0 if v<1.75 else 3.2*math.sin((v-1.75)*4.2)*math.exp(-(v-1.75)*.9)
    G0=Tr(541,1301+dy)@RS(1,wob*.8-2.5*up)
    S=G0@RS(1.03,0)@Tr(-550.5,-862)      # held sprite -> plate
    D=G0@Tr(-541,-1301)                   # desk glass -> plate
    sl=1-float(ss((v-.85)/.6)); 
    HS=M@Tr(620*sl,40*sl)@S
    def comp(out,im,al): al=al[...,None]; return out*(1-al)+im*al
    if v>.8:
        im,al=wp(hb,HS).astype(np.float32),wp(ba,HS,cv2.INTER_LINEAR)/255.
        if .02<sl<.98:
            kk=max(3,int(90*math.sin(math.pi*sl)))|1; al2=cv2.blur(al,(kk,1)); im=cv2.blur(im*al[...,None],(kk,1))/np.maximum(al2,1e-3)[...,None]; al=al2
        out=comp(out,im,al)
    held=float(ss((v-1.4)/.15))
    # desk glass
    if held<1: out=comp(out,wp(plate,M@D).astype(np.float32),wp(DH,M@D,cv2.INTER_LINEAR)/255.)
    if held>0: out=comp(out,wp(h2,M@S).astype(np.float32),wp(hullm,M@S,cv2.INTER_LINEAR)/255.*held)
    # world inside, water keeps swaying against the glass
    a0=6.98+.35*math.cos(u*2.2); a1=7.17+.16*math.cos(u*3.1); w=shotD(a0*(1-ss((v-1.2)/.6))+a1*ss((v-1.2)/.6)).astype(np.float32)
    w=w*.78+tea(w.astype(np.uint8))*.22; w=w*(1.12+.12*up)
    s0=216*1.12/W; WM=M@G0@Tr(0,-11)@RS(s0,-wob*1.5)@Tr(-W/2,-H/2)
    ww=cv2.warpAffine(w,WM[:2],(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE).clip(0,255)
    gd=wp(gm,M@D,cv2.INTER_LINEAR)/255.; gh=wp(innm,M@S,cv2.INTER_LINEAR)/255.
    g=gd*(1-held)+gh*held; out=comp(out,ww,g)
    # glass shine
    if held>0: out+=wp(SH2,M@S,cv2.INTER_LINEAR)[...,None]*held*.32
    if v>1.3: out=comp(out,wp(h2,HS).astype(np.float32),wp(thm,HS,cv2.INTER_LINEAR)/255.*float(ss((v-1.3)/.15)))
    if v>2.75:
        k=ss((v-2.75)/.35); sh=ss((yn-.70)/.2)[...,None]*.6*k; out=out*(1-sh)+np.float32([30,14,8])*sh
        out=over(out,np.roll(C,int((1-k)*40)-20,axis=0),float(k))
    return out.clip(0,255).astype(np.uint8)
DH=np.zeros((H,W),np.uint8); cv2.fillPoly(DH,[(np.array([(281,753),(300,750),(360,748),(420,750),(441,754),(434,800),(428,835),(432,872),(439,910),(438,945),(428,960),(424,976),(390,984),(330,984),(296,976),(292,960),(283,945),(282,910),(289,872),(293,835),(288,800)])*1.5).astype(np.int32)],255); DH=cv2.GaussianBlur(DH,(0,0),1.5)
SH2=pm([(118,130),(135,130),(140,230),(132,310),(118,400),(108,400),(122,300),(126,230)],4).astype(np.float32)
def reveal(u):
    if u>=LT: return lift(u)
    p=1-(1-np.clip(u/1.9,0,1))**3; q=ss(u/1.9); z=math.exp(math.log(5.0)*(1-q))
    drift=1+.045*ss((u-1.9)/2.7); 
    cx=GC[0]*(1-q)+540*q; cy=GC[1]*(1-q)+960*q; 
    if u>1.9: z=drift; cx,cy=540,960+ (1000-960)*0
    vw,vh=W/z,H/z; cx=np.clip(cx,vw/2,W-vw/2); cy=np.clip(cy,vh/2,H-vh/2)
    M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
    base=plate.astype(np.float32)
    if u>1.7:
        base=over(base,wipe(T1,ss((u-1.7)/.5)),.92)
        if u>2.35:
            k=(u-2.35)/.22; s=1+.6*(1-ss(k)); MM=cv2.getRotationMatrix2D((540,705),0,s)
            base=over(base,cv2.warpAffine(T2,MM,(W,H)),float(ss(k)))
        if u>2.8: base=over(base,wipe(T3,ss((u-2.8)/.5)),.92)
    out=cv2.warpAffine(base,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).clip(0,255)
    wa=1.
    if wa>0:
        w=shotD(6.98+.35*math.cos(u*2.2)).astype(np.float32); teaT=ss(u/1.2)*.22
        w=w*(1-teaT)+tea(w.astype(np.uint8))*teaT
        # world rect in plate coords: viewport at z=5, gently settle
        rw=216*1.12**ss(u/1.2) ; k=ss(u/.45); s=rw*z/W; s=s*k+max(s,1.03)*(1-k); X=(GC[0]-cx)*z+W/2; Y=(GC[1]-cy)*z+H/2
        WM=np.float32([[s,0,X-W/2*s],[0,s,Y-H/2*s]])
        ww=cv2.warpAffine(w,WM,(W,H),flags=cv2.INTER_AREA,borderMode=cv2.BORDER_REPLICATE)
        g=cv2.warpAffine(gm,M,(W,H))/255.; 
        g=(1-k)+g*k; g=g[...,None]*wa
        out=out*(1-g)+ww*g*(1+.12*k)
    return out.clip(0,255).astype(np.uint8)
def frame(n):
    t=n/FPS
    if n<48: return rd(f'f2/{n+1:04d}.jpg')
    if n<120: return shotB(n+1)
    if t<D0-1e-6: return rd(f'f2/{min(n+1,191):04d}.jpg')
    if t<D1-1e-6: return shotD(tD(t-D0))
    return reveal(t-D1)
N=round(END*FPS)
if __name__=='__main__':
    if sys.argv[1]=='t':
        fs=[frame(int(float(x)*FPS)) for x in sys.argv[2:]]
        cv2.imwrite('t.jpg',np.vstack([np.hstack([cv2.resize(f,(432,768),interpolation=cv2.INTER_AREA) for f in fs[i:i+6]]) for i in range(0,len(fs),6)]))
    else:
        a,m=int(sys.argv[1]),int(sys.argv[2])
        for n in range(a,N,m): cv2.imwrite(f'o/{n:04d}.jpg',frame(n),[1,97])
