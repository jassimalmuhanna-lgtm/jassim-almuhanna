# Audio for winter-loading reel (numpy only): Gemini Zephyr VO + soft generated music box score + SFX synced to voice word times.
import numpy as np, wave, subprocess, os, json
HERE=os.path.dirname(os.path.abspath(__file__)); SR=48000; DUR=12.0; N=int(SR*DUR)
rng=np.random.default_rng(7)
TM=json.load(open(os.path.join(HERE,'voice','times.json'))); VO=0.08
LAND={k:TM[k]+VO+0.08 for k in ['body','pants','mitt','hat']}
def T(d): return np.arange(int(d*SR))/SR
def mtof(m): return 440*2**((m-69)/12)
def add(buf,x,t,g=1.0,pan=0.0):
    i=int(t*SR)
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]
    buf[i:i+len(x),0]+=x*g*np.sqrt((1-pan)/2); buf[i:i+len(x),1]+=x*g*np.sqrt((1+pan)/2)
def fade(x,a=.003,b=.05):
    ia,ib=int(a*SR),int(b*SR); x=x.copy()
    if ia: x[:ia]*=np.linspace(0,1,ia)
    if ib: x[-ib:]*=np.linspace(1,0,ib)
    return x
def mbox(m,d=1.2,v=1.0):
    f=mtof(m); t=T(d); return fade((np.sin(2*np.pi*f*t)+.3*np.sin(2*np.pi*f*4*t)*np.exp(-t/.15))*np.exp(-t/.6)*v*.2)
def pad(m,d,v=1.0):
    f=mtof(m); t=T(d); env=np.minimum(1,t/.4)*np.minimum(1,(d-t)/.5)
    return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.005*t)+.25*np.sin(4*np.pi*f*t))*env*v*.06
def pluck(m,d=.5,v=1.0):
    f=mtof(m); t=T(d); return fade((np.sin(2*np.pi*f*t)+.4*np.sin(4*np.pi*f*t))*np.exp(-t/.18)*v*.22)
def bandnoise(d,lo,hi):
    n=rng.standard_normal(int(d*SR)); F=np.fft.rfft(n); fr=np.fft.rfftfreq(len(n),1/SR); F[(fr<lo)|(fr>hi)]=0; return np.fft.irfft(F,len(n))
def whoosh(d=.42):  # falling air: band noise sweeping down + rising swell
    n=rng.standard_normal(int(d*SR)); t=T(d); out=np.zeros_like(n); s=0.0
    a=0.02+0.25*(1-t/d)  # lowpass opens then closes -> pitch-down feel
    for i in range(len(n)): s+=a[i]*(n[i]-s); out[i]=s
    env=(t/d)**1.5*np.exp(-((t-d*.85)/(d*.35))**2); return out*env*1.6
def pop(v=1.0):  # soft landing pop
    t=T(.14); f=520-260*t/.14; x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.035)
    th=np.sin(2*np.pi*95*t)*np.exp(-t/.05)*.7; return fade((x+th)*v*.5,.0008,.03)
def tick(v=1.0):
    t=T(.03); return fade(np.sin(2*np.pi*3200*t)*np.exp(-t/.004)*v*.35,.0003,.005)
def ding():
    out=np.zeros(int(2.2*SR))
    for k,(m,g) in enumerate([(84,1),(88,.8),(91,.7),(96,.6)]):
        f=mtof(m); t=T(2.0); x=(np.sin(2*np.pi*f*t)+.35*np.sin(2*np.pi*f*2.76*t)*np.exp(-t/.3))*np.exp(-t/.7)*g*.3
        i=int(k*.06*SR); out[i:i+len(x)]+=fade(x)[:len(out)-i]
    return out
def shimmer(d=1.6):
    out=np.zeros(int(d*SR))
    for k in range(26):
        m=rng.choice([84,86,88,91,93,96,98,100]); x=mbox(m,.5,.5*(1-k/30)); i=int(rng.uniform(0,d-.5)*SR); out[i:i+len(x)]+=x
    t=T(d); out+=bandnoise(d,6000,12000)*np.exp(-t/.6)*.05; return out
mus=np.zeros((N,2)); fx=np.zeros((N,2)); vox=np.zeros((N,2))
# score: 120 bpm lullaby-pop in F major, music box melody + soft pad + pluck bass
B=.5
PROG=[(65,[65,69,72]),(62,[62,65,69]),(70,[70,74,77]),(72,[72,76,79])]
MEL=[[77,81,84,81],[74,77,81,77],[74,79,82,79],[76,79,84,79]]
t0=0.0; bar=0
while t0<DUR-0.6:
    root,ch=PROG[bar%4]
    add(mus,pad(root-12,4*B,1),t0,1,0)
    for c in ch: add(mus,pad(c,4*B,.45),t0,1,.2)
    for k in range(4): add(mus,pluck(root-24 if k%2==0 else root-17,.45,.9),t0+k*B,1,-.1)
    for k,m in enumerate(MEL[bar%4]): add(mus,mbox(m+12 if bar>=4 else m,.9,.75),t0+k*B+(B/2 if k%2 else 0)*0,1,-.25)
    t0+=4*B; bar+=1
mus[int(11.0*SR):]*=np.linspace(1,0,N-int(11.0*SR))[:,None]**1.5
# sfx synced to voice
pct=[0,30,60,80,100]; prev=0
for k,name in enumerate(['body','pants','mitt','hat']):
    L=LAND[name]; w=whoosh(); add(fx,w,L-len(w)/SR+.02,.9,(-.3,.3,-.2,.25)[k]); add(fx,pop(1),L,1,0)
    steps=(pct[k+1]-pct[k])//5
    for j in range(steps): add(fx,tick(.8),L+.06+j*(.32/steps),1,.4 if j%2 else -.4)
H=LAND['hat']+.38
add(fx,ding(),H,1.1,0); add(fx,shimmer(1.8),H+.05,1,0)
add(fx,shimmer(1.0),TM['ready']+VO,.45,0)
add(fx,pop(.6),TM['turkish']+VO,1,0)
for j in range(3): add(fx,tick(.9),TM['soft']+VO+j*.22,1,0)
WIPE=TM['visit']+VO-0.45
add(fx,whoosh(.5),WIPE-.05,.8,0); add(fx,pop(1.0),TM['visit']+VO,1,0); add(fx,pop(1.1),TM['visit']+VO+.3,1,0)
add(fx,ding()*.5,TM['whats']+VO,1,0); add(fx,pop(.8),TM['whats']+VO+.05,1,0)
add(fx,shimmer(1.4),TM['kookh']+VO,.7,0)
# narration
src=os.path.join(HERE,'voice','vo_final.wav'); v48=os.path.join(HERE,'voice','vo48.wav')
subprocess.run(['ffmpeg','-y','-loglevel','error','-i',src,'-ar',str(SR),'-ac','1',v48],check=True)
w=wave.open(v48); v=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float64)/32768
add(vox,v,VO,1,0)
def rms(x): x=x[np.abs(x).sum(1)>1e-4]; return np.sqrt((x**2).mean())
vox*=0.22/rms(vox); mus*=(0.22/10**(14/20))/rms(mus)
act=(np.abs(vox).sum(1)>0.02).astype(float); k=int(.25*SR); act=np.convolve(act,np.ones(k)/k,'same')
mus*=(1-0.5*np.clip(act*2,0,1))[:,None]   # ducking under voice
fx*=0.5/(np.abs(fx).max()+1e-9)
mix=vox+mus+fx
mix*=0.89/np.abs(mix).max()
mix[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]
o=wave.open(os.path.join(HERE,'mix.wav'),'wb'); o.setnchannels(2); o.setsampwidth(2); o.setframerate(SR)
o.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes()); o.close(); print('mix ok',mix.shape[0]/SR, LAND, 'wipe',WIPE)
