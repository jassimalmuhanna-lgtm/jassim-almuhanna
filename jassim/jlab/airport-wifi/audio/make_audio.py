# Free synthesized SFX + music bed for the airport Wi-Fi reel (no samples, no credits).
import numpy as np, wave
SR=44100; T=24.2; N=int(SR*T); rng=np.random.default_rng(7)
def out(name,x):
    x=np.clip(x,-1,1); w=wave.open(name,'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x*32767).astype(np.int16).tobytes()); w.close()
def lp(x,a):  # one-pole lowpass, a in (0,1)
    y=np.empty_like(x); s=0.0
    for i,v in enumerate(x): s+=a*(v-s); y[i]=s
    return y
def env(n,att,dec):
    t=np.arange(n)/SR; return np.minimum(1,t/max(att,1e-4))*np.exp(-t/dec)
def add(buf,t0,x,g=1.0):
    i=int(t0*SR); j=min(len(buf),i+len(x)); buf[i:j]+=x[:j-i]*g
def whoosh(d=0.6,lo=0.02,hi=0.35):
    n=int(d*SR); noise=rng.standard_normal(n); t=np.linspace(0,1,n)
    a=lo+(hi-lo)*np.sin(np.pi*t)  # sweep up then down
    y=np.empty(n); s=0.0
    for i in range(n): s+=a[i]*(noise[i]-s); y[i]=s
    return y*np.sin(np.pi*t)**1.5*3
def jet(d=1.4):
    y=whoosh(d,0.01,0.12)*1.3; t=np.arange(len(y))/SR
    tone=np.sin(2*np.pi*(180+600*t/d)*t)*0.08*np.sin(np.pi*t/d)
    return y+tone
def click(f=2500,d=0.03): n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+rng.standard_normal(n)*.5)*np.exp(-t/0.006)
def flap(): return sum(np.pad(click(1800+rng.integers(0,1500),0.02)*0.5,(int(k*0.035*SR),0)) [:int(0.4*SR)] if True else 0 for k in range(9))
def flap_snd():
    n=int(0.4*SR); y=np.zeros(n)
    for k in range(9):
        c=click(1500+rng.integers(0,1800),0.02)*(0.6 if k<8 else 1.0); i=int(k*0.04*SR); y[i:i+len(c)]+=c[:n-i]
    return y
def ding(f=1320,d=0.8): n=int(d*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*2*f*t)+.2*np.sin(2*np.pi*3.01*f*t))*np.exp(-t/0.18)*0.5
def pop(): n=int(0.12*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*(900-600*t/0.12)*t)*np.exp(-t/0.03)
def boom(): n=int(0.9*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*(90*np.exp(-t*3))*t)*np.exp(-t/0.25)+lp(rng.standard_normal(n),0.05)*np.exp(-t/0.08)*2)
def alarm(d=1.2):
    n=int(d*SR); t=np.arange(n)/SR; f=np.where((t*4)%1<.5,880,660); ph=2*np.pi*np.cumsum(f)/SR
    return np.sign(np.sin(ph))*0.18*np.minimum(1,(d-t)/0.1)
def glitch(d=0.5):
    n=int(d*SR); x=rng.standard_normal(n)*0.5; gate=(np.floor(np.arange(n)/SR*40)%2)
    t=np.arange(n)/SR; return (x*gate+np.sign(np.sin(2*np.pi*120*t))*0.3*(1-gate))*0.8
def bonk(): n=int(0.25*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*220*t)*np.exp(-t/0.06)
sfx=np.zeros(N)
add(sfx,0.0,jet(1.2),0.7)
for st,cnt in [(0.05,4),(2.65,3),(4.65,1),(8.2,6),(12.9,2),(18.15,3),(21.05,3)]:
    for i in range(cnt): add(sfx,st+i*0.12,flap_snd(),0.35)
add(sfx,2.72,boom(),0.7); add(sfx,2.75,alarm(1.3),0.5)
add(sfx,2.8,pop(),0.6); add(sfx,2.92,pop(),0.6)
add(sfx,4.0,boom(),0.9)
add(sfx,6.1,glitch(0.5),0.6); add(sfx,6.9,pop(),0.6)
add(sfx,8.15,whoosh(0.5),0.7)
for t0 in (10.0,10.95,11.7): add(sfx,t0,click(3000,0.05),0.8)
add(sfx,13.9,ding(1320),0.9); add(sfx,15.6,ding(1480),0.9); add(sfx,17.1,bonk(),0.9)
add(sfx,17.8,whoosh(0.4),0.6)
add(sfx,18.1,ding(1047),0.7); add(sfx,18.25,ding(1568),0.6); add(sfx,18.3,pop(),0.5); add(sfx,19.5,click(1200,0.06),1.0)
add(sfx,21.35,jet(1.6),0.9)
add(sfx,22.65,boom(),0.6); add(sfx,22.75,ding(1760,1.2),0.7)
out("audio/sfx.wav",sfx*0.8)
# music: 128bpm tense pulse in A minor, ends with a hit at the logo
bpm=128; b=60/bpm; mus=np.zeros(N)
kick=lambda: (lambda t: np.sin(2*np.pi*(55+120*np.exp(-t*30))*t)*np.exp(-t/0.18))(np.arange(int(0.3*SR))/SR)
hat=lambda: lp(rng.standard_normal(int(0.05*SR)),0.9)*np.exp(-np.arange(int(0.05*SR))/SR/0.01)*0.3
notes=[55,55,65.4,55,73.4,55,65.4,49]
k=0; t=0.0
while t<22.6:
    add(mus,t,kick(),0.8)
    add(mus,t+b/2,hat(),0.6)
    for h in (0,0.5):
        f=notes[k%8]; n=int(b/2*SR*0.9); tt=np.arange(n)/SR
        add(mus,t+h*b,(np.sign(np.sin(2*np.pi*f*tt))*0.5+np.sin(2*np.pi*2*f*tt)*0.3)*np.exp(-tt/0.12)*0.35)
    k+=1; t+=b
mus=lp(mus,0.25)
add(mus,22.65,boom(),0.8)
out("audio/music.wav",mus*0.6)
