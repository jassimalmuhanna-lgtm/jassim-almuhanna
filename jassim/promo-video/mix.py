# Original score + SFX + voice -> mix.wav (48k stereo). All synthesized here, no samples.
import numpy as np, wave
from scipy.signal import butter, sosfilt
SR=48000; DUR=26.0; N=int(DUR*SR); rng=np.random.default_rng(3)
def T(d): return np.arange(int(d*SR))/SR
def filt(x,kind,f,o=2): return sosfilt(butter(o,f,kind,fs=SR,output='sos'),x)
def add(buf,x,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(x));
    if i<N: buf[i:j]+=x[:j-i]*g
def mtof(m): return 440*2**((m-69)/12)
mus=np.zeros(N); sfx=np.zeros(N); vox=np.zeros(N)
# instruments
def kick(): t=T(.35); f=50+120*np.exp(-t*30); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9)
def clap():
    t=T(.25); n=rng.standard_normal(len(t)); e=np.exp(-t*25)+.6*np.exp(-np.maximum(t-.012,0)*30)*(t>.012)
    return filt(n,'bandpass',[900,3500])*e*.6
def hat(o=False): t=T(.18 if o else .05); return filt(rng.standard_normal(len(t)),'highpass',7000)*np.exp(-t*(15 if o else 70))*.35
def saw(f,d):
    t=T(d); x=sum(np.sin(2*np.pi*f*k*t)/k for k in range(1,12)); return x
def bass(m,d=.24):
    t=T(d); x=filt(saw(mtof(m),d),'lowpass',700)*np.minimum(1,t*200)*np.exp(-t*4); return x*.5
def stab(ms,d=.18):
    t=T(d); x=sum(filt(saw(mtof(m)*1.003,d)+saw(mtof(m)*.997,d),'lowpass',3000) for m in ms)
    return x*np.exp(-t*10)*.12
def pluck(m,d=.3): t=T(d); return (np.sin(2*np.pi*mtof(m)*t)+.3*np.sin(4*np.pi*mtof(m)*t))*np.exp(-t*12)*.25
# SFX
def whoosh(d=.6,up=True):
    t=T(d); n=rng.standard_normal(len(t)); out=np.zeros(len(t)); seg=480
    for i in range(0,len(t),seg):
        k=i/len(t); fc=(400+5000*k) if up else (5400-5000*k)
        out[i:i+seg]=filt(n[max(0,i-2000):i+seg],'bandpass',[fc*.7,fc*1.3])[-len(n[i:i+seg]):]
    return out*np.sin(np.pi*t/d)**2*.7
def boom(): t=T(1.6); f=35+60*np.exp(-t*6); return (np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*2.2)+filt(rng.standard_normal(len(t)),'lowpass',900)*np.exp(-t*6)*.5)*1.1
def riser(d):
    t=T(d); f=200*2**(t/d*3); n=filt(rng.standard_normal(len(t)),'highpass',2000)*(t/d)**2*.3
    return (np.sin(2*np.pi*np.cumsum(f)/SR)*.25*(t/d)**2+n)
def pop(f=900): t=T(.12); return np.sin(2*np.pi*np.cumsum(f*(1+3*np.exp(-t*60)))/SR)*np.exp(-t*30)*.5
def ding(m=88): t=T(1.2); f=mtof(m); return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.76*t)*np.exp(-t*4))*np.exp(-t*3)*.3
def tick(): t=T(.03); return filt(rng.standard_normal(len(t)),'bandpass',[2500,5000])*np.exp(-t*200)*.5
def thump(): t=T(.2); return np.sin(2*np.pi*55*t)*np.exp(-t*18)
def sparkle(d=.8):
    out=np.zeros(int(d*SR))
    for i in range(10): x=pluck(84+int(rng.integers(0,12)),.25)*.6; j=int(i/10*d*SR*.9); out[j:j+len(x)]+=x[:len(out)-j]
    return out
# --- S1 suspense: drone + clock ticks
t=T(3.3); add(mus,filt(saw(mtof(38),3.3),'lowpass',300)*np.minimum(1,t)*.18,0)
for k in range(7): add(sfx,tick(),.2+k*.5,.8)
add(sfx,riser(1.0),2.25,1.0)
# --- beat 120bpm from 3.25 to 25.6, minor progression (Am F C G in A minor -> energetic)
B=.5; start=3.25; prog=[45,41,48,43]
nb=int((25.6-start)/B)
for b in range(nb):
    tb=start+b*B; bar=b//4; root=prog[bar%4]
    filtered = 14.85<=tb<19.1  # lighter under showcase
    if not (18.9<=tb<19.6):
        add(mus,kick(),tb,.9 if not filtered else .5)
        if b%2==1: add(mus,clap(),tb,.7)
        add(mus,hat(),tb+B/2,.6); add(mus,hat(),tb+B/4,.3); add(mus,hat(),tb+3*B/4,.3)
        add(mus,bass(root),tb+B/2,1.0); add(mus,bass(root+12,.15),tb+3*B/4,.6)
        if b%4 in(0,2): add(mus,stab([root+24,root+27 if root in(45,) else root+28,root+31]),tb,1.0 if not filtered else .5)
        if filtered and b%2==0: add(mus,pluck(root+36),tb+B/4,.6)
add(sfx,riser(.8),18.8,1.2)
# --- hits & foley
add(sfx,boom(),3.25,1.0); add(sfx,boom(),19.6,1.0)
for a in(4.9,10.85,14.85): add(sfx,whoosh(.6),a-.3,.9)
add(sfx,pop(700),.35,.7); add(sfx,thump(),1.65,.9)
add(sfx,whoosh(.4),5.0,.4); add(sfx,sparkle(.7),5.35,.8); add(sfx,whoosh(.5),6.4,.35)
add(sfx,whoosh(.4,False),7.75,.6); add(sfx,pop(1100),7.95,.6)
add(sfx,whoosh(.4,False),8.9,.6)
for k in range(6): add(sfx,thump(),9.3+k*.7,.7)
for i,a in enumerate((11.0,11.55,12.1)): add(sfx,whoosh(.35,False),a-.1,.6); add(sfx,pop(600+200*i),a+.25,.7)
add(sfx,pop(500),12.95,.6)
for i in range(6): add(sfx,pop(900+i*150),13.2+i*.09,.45)
add(sfx,whoosh(.5),14.9,.5); add(sfx,ding(91),15.9,.8); add(sfx,sparkle(1.0),16.0,.5)
add(sfx,pop(800),20.9,.6)
add(sfx,whoosh(.4,False),22.2,.6); add(sfx,whoosh(.4,False),22.5,.6)
add(sfx,ding(84),23.1,.9); add(sfx,ding(88),23.25,.6)
add(sfx,boom(),25.55,.6)
# --- voice
V={'l1':.4,'l2':3.35,'l3':5.0,'l4':11.0,'l5':15.0,'l6':19.7}
def readwav(p):
    w=wave.open(p); d=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.0; return d
for k,a in V.items(): add(vox,readwav(f'vt/{k}.wav'),a,1.0)
vox=filt(vox,'highpass',90)
# duck music under voice
env=np.convolve(np.abs(vox),np.ones(2400)/2400,'same'); env=np.minimum(1,env*25)
env=np.convolve(env,np.ones(4800)/4800,'same'); duck=1-.55*env
mix=mus*.55*duck+sfx*.5*(1-.3*env)+vox*1.15
mix[-int(.5*SR):]*=np.linspace(1,0,int(.5*SR))
mix=np.tanh(mix*1.2)/np.tanh(1.2); mix/=np.max(np.abs(mix))/.95
st=np.stack([mix,mix],1)
w=wave.open('mix.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype(np.int16).tobytes()); w.close()
print('ok')
