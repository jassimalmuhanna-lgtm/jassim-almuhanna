# Audio for the baby-court reel (numpy only): Gemini narration + light playful music box/pluck score + foley.
import numpy as np, wave, subprocess, os
HERE=os.path.dirname(os.path.abspath(__file__)); SR=48000; DUR=15.0; N=int(SR*DUR)
rng=np.random.default_rng(3)
def T(d): return np.arange(int(d*SR))/SR
def mtof(m): return 440*2**((m-69)/12)
def add(buf,x,t,g=1.0,pan=0.0):
    i=int(t*SR); x=x[:max(0,N-i)]
    buf[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2); buf[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def fade(x,a=.003,b=.05):
    ia,ib=int(a*SR),int(b*SR); x=x.copy()
    if ia: x[:ia]*=np.linspace(0,1,ia)
    if ib: x[-ib:]*=np.linspace(1,0,ib)
    return x
def lp(x,a=0.2):  # one-pole lowpass
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def mbox(m,d=1.2,v=1.0):
    f=mtof(m); t=T(d); return fade((np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t/.15))*np.exp(-t/.6)*v*.2)
def pluck(m,d=.5,v=1.0):
    f=mtof(m); t=T(d); return fade((np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t/.18)*v*.22)
def tok(v=1.0):  # wooden knock (pacifier on the bench)
    t=T(.25); x=(np.sin(2*np.pi*180*t)*np.exp(-t/.05)+.6*np.sin(2*np.pi*420*t)*np.exp(-t/.025)+ .5*rng.standard_normal(len(t))*np.exp(-t/.006))
    return fade(x*v*.8,.0005,.03)
def flash():
    t=T(.9); click=rng.standard_normal(int(.03*SR))*np.exp(-np.arange(int(.03*SR))/(SR*.004))
    whine=np.sin(2*np.pi*np.cumsum(2500+2500*t/.9)/SR)*np.exp(-t/.35)*.25
    x=whine.copy(); x[:len(click)]+=click*.9; return fade(x*.6)
def pop(v=1.0):
    t=T(.12); f=900-500*t/.12; return fade(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.04)*v*.35)
def whoosh(d=.3):
    n=rng.standard_normal(int(d*SR)); env=np.sin(np.linspace(0,np.pi,len(n)))**2; return lp(n,0.08)*env*.5
def boing():
    t=T(.6); f=220+90*np.sin(2*np.pi*7*t)*np.exp(-t/.4); return fade(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.3)*.4)
def chime():
    out=np.zeros(int(1.6*SR))
    for k,m in enumerate([72,76,79,84]):
        x=mbox(m,1.4,1.2); i=int(k*.07*SR); out[i:i+len(x)]+=x[:len(out)-i]
    return out
mus=np.zeros((N,2)); fx=np.zeros((N,2)); vox=np.zeros((N,2))
# score: 132 bpm, C major bouncy 2-bar loop
B=60/132
MEL=[(0,76),(1,79),(2,84),(3,79),(4,81),(5,79),(6,76),(7,72),(8,74),(9,76),(10,79),(11,76),(12,74),(13,72),(14,74),(15,67)]
BAS=[48,48,53,53,55,55,48,48]
end_music=12.55
t0=0.0
while t0<DUR:
    for st,m in MEL:
        t=t0+st*B/2
        if t<end_music and st%1==0: add(mus,mbox(m,.8,.8 if st%2 else 1.0),t,1,-.2)
    for k,m in enumerate(BAS):
        t=t0+k*B
        if t<end_music: add(mus,pluck(m-12+12,.45,1.0),t,1,.15)
    t0+=8*B
add(mus,chime(),12.65,1.4,0)
# foley
for h in [0.55,1.15,1.75]: add(fx,tok(1.0),h,1,.25)
add(fx,tok(1.3),10.8,1.2,0); add(fx,tok(.8),10.86,1,0)
add(fx,flash(),6.65,1,.3)
add(fx,boing(),9.95,1,0)
for tb in [2.15,5.1,8.8,10.55,12.6]: add(fx,whoosh(.3),tb-0.08,1,0)
for tw in [0.15,0.55,2.25,3.55,4.15,5.2,6.6,7.0,7.4,8.9,9.95,10.65,10.95,12.8,13.45]: add(fx,pop(.6),tw,1,0)
# narration
fast=os.path.join(HERE,'voice','vo_final.wav')
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',fast,'-ar',str(SR),'-ac','1',os.path.join(HERE,'voice','vo48.wav')],check=True)
w=wave.open(os.path.join(HERE,'voice','vo48.wav')); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
add(vox,v,0.15,1,0)
def rms(x): x=x[np.abs(x).sum(1)>1e-4]; return np.sqrt((x**2).mean())
vox*=0.22/rms(vox); mus*=(0.22/10**(13/20))/rms(mus)
from numpy.lib.stride_tricks import sliding_window_view
act=(np.abs(vox).sum(1)>0.02).astype(float); k=int(.2*SR); act=np.convolve(act,np.ones(k)/k,'same')
mus*=(1-0.45*np.clip(act*2,0,1))[:,None]
fx*=0.55/ (np.abs(fx).max()+1e-9)
mix=vox+mus+fx
mix*=0.89/np.abs(mix).max()
mix[-int(.4*SR):]*=np.linspace(1,0,int(.4*SR))[:,None]
o=wave.open(os.path.join(HERE,'mix.wav'),'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); o.close(); print('mix ok', mix.shape[0]/SR)
