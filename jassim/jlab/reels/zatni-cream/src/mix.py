import numpy as np,soundfile as sf,json,subprocess,glob,os
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
R=48000;V=json.load(open('vo.json'));T=V['N']/24;n=int(T*R);rng=np.random.default_rng(3)
def load(f):
  subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-ac','1','-ar','48000','tmp_.wav'],check=True);return sf.read('tmp_.wav')[0]
def put(o,x,t,g=1):
  i=int(t*R);
  if i<0:x=x[-i:];i=0
  x=x[:max(0,n-i)];o[i:i+len(x)]+=x*g
bp=lambda x,a,b:sosfilt(butter(2,[a,b],'band',fs=R,output='sos'),x)
vo=np.zeros(n);v=load('src.mp4');k=int(9.95*R);f=int(.01*R)
a=v[:k].copy();a[-f:]*=np.linspace(1,0,f);b=v[k:int(14.6*R)].copy();b[:f]*=np.linspace(0,1,f);b[-f:]*=np.linspace(1,0,f)
put(vo,a,0);put(vo,b,10.70)
L=load('t_3.1_Fenrir.wav');rms=lambda x:np.sqrt(np.mean(x[abs(x)>.02]**2));g=rms(v)/rms(L)*1.12
vv=np.zeros(n);put(vv,L,V['o'],g)
# echo tail on slogan
ec=vv.copy()
for d,q in((.19,.16),(.38,.07)):ec[int(d*R):]+=vv[:-int(d*R)]*q
vo+=ec
# music: light plucks
mu=np.zeros(n);bt=60/112
def pl(f,d=.5,br=5):
  t=np.arange(int(d*R))/R;return sum(np.sin(2*np.pi*f*h*t)*np.exp(-t*(br+4*h))/h**1.4 for h in range(1,6))*np.minimum(t/.003,1)
ch=[(48,[64,67,72]),(45,[64,69,72]),(50,[65,69,74]),(43,[62,67,71])];mel=[76,0,79,76,0,74,72,0, 76,0,72,74,0,76,69,0, 74,0,77,74,0,72,69,0, 71,74,0,79,0,77,74,0]
H=lambda m:440*2**((m-69)/12)
def seg(t0,t1,lv):
  i=0
  while t0+i*bt/2<t1-.05:
    t=t0+i*bt/2;c=ch[(i//8)%4]
    if i%4==0:put(mu,pl(H(c[0] if i%8==0 else c[0]+7),.6,4),t,.5*lv)
    if i%4==2:
      for m in c[1]:put(mu,pl(H(m),.25,12),t,.16*lv)
      h=rng.normal(size=int(.05*R))*np.exp(-np.arange(int(.05*R))/R*70);put(mu,bp(h,5000,12000),t,.25*lv)
    m=mel[i%32]
    if m:put(mu,pl(H(m),.35,9),t,.2*lv)
    i+=1
seg(0,9.9,1);seg(10.85,15.0,1);seg(15.72,T-.9,1.1)
for m in(48,64,67,72,76):put(mu,pl(H(m),1.2,2),T-.85,.2)
# foley
fx=np.zeros(n);N=lambda d:rng.normal(size=int(d*R))
t=np.arange(n)/R
def gate(a,b,fi=.4,fo=.3):return np.clip((t-a)/fi,0,1)*np.clip((b-t)/fo,0,1)
sz=bp(N(T+1)[:n],3500,11000)*.5
cr=np.zeros(n)
for q in rng.uniform(2.2,12.6,420):put(cr,bp(N(.012)*np.exp(-np.linspace(0,6,int(.012*R))),2000,9000),q,rng.uniform(.2,1))
fx+=(sz*.05+cr*.12)*gate(2.3,12.7,.9,.3)*(1-.85*gate(9.9,10.5,.05,.2))
pour=bp(N(T+1)[:n],350,1600)*(1+.5*np.interp(t,np.arange(0,T+1,.03),rng.normal(size=len(np.arange(0,T+1,.03)))))
fx+=pour*.085*gate(6.0,9.95,.3,.05)
for q in np.sort(rng.uniform(6.2,9.8,26)).tolist()+np.sort(rng.uniform(10.6,12.6,22)).tolist():
  d=rng.uniform(.05,.1);u=np.arange(int(d*R))/R;f0=rng.uniform(260,620);put(fx,np.sin(2*np.pi*(f0*u+f0*4*u*u))*np.sin(np.pi*u/d)**2,q,rng.uniform(.05,.13))
K=os.path.expanduser('~/.cache/sfx-kit')
def S(name,at,g,sync='peak'):
  p=[x for e in('wav','mp3','ogg') for x in glob.glob(f'{K}/**/{name}.{e}',recursive=True)];assert p,name
  x=load(p[0]);x=x/abs(x).max();put(fx,x,at-(abs(x).argmax()/R if sync=='peak' else 0),g)
S('pop-medium-bubble',.12,.4);S('whoosh-medium-soft',3.0,.22);S('pop-medium-in',6.25,.3)
for i,q in enumerate((7.1,7.9,8.6,9.2,9.6)):S(f'tone-step-{i+1}',q,.13)
S('notification-error-clear',9.93,.33,'s');S('whoosh-slow-medium',10.3,.5);S('props-splash',10.45,.5);S('transform-morph',10.6,.35,'s')
S('whoosh-medium-soft',12.55,.2)
for q in(12.95,13.55,14.15):S('notification-message-in-soft',q+.05,.22,'s')
for i in range(7):S('pop-small-bubble',12.97+i*.27,.07)
S('zip-out-medium',15.1,.3);S('pop-small-out',15.7,.35);S('shimmer-short-sparkle',V['c']+.25,.25);S('swish-medium',V['c']+.05,.2);S('pop-medium-in',V['d']+.05,.3)
put(fx,load('/home/user/jassim-almuhanna/jassim/jlab/brand/jlab-logo-anim-3s.mp4'),15.72,.55)
# duck music under voice
e=fftconvolve(abs(vo),np.ones(int(.15*R))/int(.15*R),'same');dk=1-.55*np.clip(e/.03,0,1)
o=vo+mu*.17*dk+fx;o=np.tanh(o*1.0/max(1,abs(o).max()/1.0));o[-int(.3*R):]*=np.linspace(1,0,int(.3*R))
sf.write('mix.wav',np.stack([o,o],1),R)
d=lambda x:20*np.log10(x[abs(x)>1e-3].std()+1e-9)
print('vo',d(vo),'mu',d(mu*.17*dk),'fx',d(fx))
