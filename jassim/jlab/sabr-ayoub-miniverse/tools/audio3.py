import numpy as np, wave, subprocess
SR=48000; T=44.7; rng=np.random.default_rng(3)
def band(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); X[(f<lo)|(f>hi)]=0; return np.fft.irfft(X,len(x))
def norm(s): return s/(np.abs(s).max()+1e-9)
def env(n,a,r): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t*r)
def whoosh(d=.6):
    n=int(SR*d); t=np.linspace(0,1,n); z=rng.normal(0,1,n); sw=np.sin(np.pi*t)
    return norm((band(z,150,900)*(1-.5*sw)+band(z,900,5000)*sw*.7)*sw**2)
def boom():
    n=int(SR*1.2); t=np.arange(n)/SR
    return norm(np.sin(2*np.pi*(45+70*np.exp(-t*10))*t)*np.exp(-t*3.5)+band(rng.normal(0,1,n),30,250)*np.exp(-t*8)*.5)
def crackle(d):
    n=int(SR*d); s=band(rng.normal(0,1,n),200,1500)*.25
    for _ in range(int(d*35)):
        a=rng.integers(0,n-800); s[a:a+800]+=band(rng.normal(0,1,800),1500,9000)*np.exp(-np.arange(800)/90)*rng.uniform(.5,1.5)
    return norm(s)
def sizzle(d):
    n=int(SR*d); z=band(rng.normal(0,1,n),3000,12000); m=1+.4*band(rng.normal(0,1,n),0.5,6)*20
    return norm(z*np.clip(m,.3,2))
def knife():
    n=int(SR*.5); t=np.arange(n)/SR
    return norm(band(rng.normal(0,1,n),2500,10000)*np.sin(np.pi*np.minimum(t/.25,1))**2*np.exp(-t*4)+np.sin(2*np.pi*3100*t)*np.exp(-t*9)*.25)
def squelch():
    n=int(SR*.45); t=np.arange(n)/SR; f=300+500*np.sin(np.pi*t/.45)
    return norm(np.sin(2*np.pi*np.cumsum(f)/SR)*band(rng.normal(0,1,n),200,2000)*np.exp(-t*5))
def brush():
    n=int(SR*.7); t=np.linspace(0,1,n); return norm(band(rng.normal(0,1,n),1500,7000)*np.sin(np.pi*t)**2*(1+.5*np.sin(2*np.pi*6*t)))
def market(d):
    n=int(SR*d); s=band(rng.normal(0,1,n),250,2500)*.5
    for _ in range(int(d*6)):
        a=rng.integers(0,n-SR//3); m=SR//3; tt=np.arange(m)/SR; f=rng.uniform(160,320)
        s[a:a+m]+=np.sin(2*np.pi*f*tt*(1+.08*np.sin(2*np.pi*4*tt)))*np.sin(np.pi*tt/tt[-1])*.25
    return norm(s)
def scrape():
    n=int(SR*.6); t=np.arange(n)/SR
    return norm(sum(np.sin(2*np.pi*f*t) for f in [2200,3350,4700])*band(rng.normal(0,1,n),1000,8000)*np.sin(np.pi*t/.6))
def ding():
    n=int(SR*1.4); t=np.arange(n)/SR
    return norm(sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*(3+k)) for k,(f,a) in enumerate([(1318,1),(1976,.5),(2637,.25)])))
fx=np.zeros(int(SR*T))
def put(s,t,g):
    a=int(t*SR); n=min(len(s),len(fx)-a); fx[a:a+n]+=s[:n]*g
put(market(5.6),0,.16); put(whoosh(.8),2.1,.4); put(boom(),2.6,.3); put(boom(),4.65,.22); put(whoosh(.6),5.3,.35); put(market(5.0),5.6,.1)
put(whoosh(.6),10.3,.35); put(crackle(4.6),10.6,.35); put(whoosh(.6),14.7,.35); put(knife(),15.8,.45); put(squelch(),16.5,.35)
put(whoosh(1.0),17.1,.55); put(boom(),18.0,.75); put(sizzle(12.4),18.0,.1); put(squelch(),20.7,.25); put(squelch(),25.7,.3); put(squelch(),28.5,.35)
put(whoosh(.6),30.1,.35); put(boom(),30.55,.35); put(whoosh(.6),31.8,.35); put(scrape(),32.6,.25); put(whoosh(.6),35.1,.3); put(brush(),36.2,.28); put(brush(),37.4,.22)
put(whoosh(.6),38.5,.4); put(ding(),38.9,.35); put(whoosh(.8),40.3,.45); put(boom(),40.6,.5); put(ding(),41.8,.3)
# music: 92bpm, hijaz plucks + kick + soft clap
bpm=92; beat=60/bpm; mus=np.zeros_like(fx)
def pluck(f,d=.6):
    n=int(SR*d); N=int(SR/f); buf=rng.uniform(-1,1,N); out=np.zeros(n)
    for i in range(n): out[i]=buf[i%N]; buf[i%N]=.5*(buf[i%N]+buf[(i+1)%N])*.996
    return out
def kick():
    n=int(SR*.35); t=np.arange(n)/SR; return np.sin(2*np.pi*(50+90*np.exp(-t*30))*t)*np.exp(-t*9)
clap=lambda: band(rng.normal(0,1,int(SR*.15)),900,5000)*np.exp(-np.arange(int(SR*.15))/SR*30)
scale=[293.7,311.1,370.0,392.0,440.0,466.2,523.3,587.3]  # D hijaz
pat=[0,2,3,4,3,2,1,0, 4,5,4,3,2,3,1,0]
cache={}
k=0; t=0.0
while t<T-1:
    i=int(t/beat+.5)
    if (t<17.7 or t>18.8) and not (30.3<t<32.1):  # drop out for dive impact
        if i%2==0: s=kick(); a=int(t*SR); n=min(len(s),len(mus)-a); mus[a:a+n]+=s[:n]*.55
        if i%4==2: s=clap(); a=int(t*SR); n=min(len(s),len(mus)-a); mus[a:a+n]+=s[:n]*.18
    f=scale[pat[k%16]]
    if f not in cache: cache[f]=pluck(f)
    s=cache[f]; a=int(t*SR); n=min(len(s),len(mus)-a); mus[a:a+n]+=s[:n]*.22
    if k%4==0:
        s=pluck(scale[0]/2,1.2); n=min(len(s),len(mus)-a); mus[a:a+n]+=s[:n]*.25
    k+=1; t+=beat/2
# cinematic pad (D minor -> Bb -> Gm -> A), slow swells
tt=np.arange(len(mus))/SR; pad=np.zeros_like(mus)
chords=[[146.8,174.6,220.0],[116.5,146.8,174.6],[98.0,116.5,146.8],[110.0,138.6,164.8]]
for i in range(int(T/5.5)+1):
    a0=i*5.5; ch=chords[i%4]; sl=(tt>=a0)&(tt<a0+6.5); x=tt[sl]-a0
    envp=np.sin(np.pi*np.clip(x/6.5,0,1))**1.5
    pad[sl]+=sum(np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.003*x) for f in ch)*envp
mus+=norm(band(pad,60,2500))*.35
# voice
vo=np.zeros_like(fx)
phr=np.load('vo/phr.npy',allow_pickle=True)
st=[.3,2.8,5.8,10.8,15.2,18.2,24.5,28.0,30.6,32.3,35.6,40.9]
for p,at in zip(phr,st):
    p=np.array(p,dtype=float); a_=int(at*SR); n=min(len(p),len(vo)-a_); vo[a_:a_+n]+=p[:n]
# light reverb (documentary room): multi-tap diffuse decay
rv=np.zeros_like(vo)
for d,g in [(.029,.33),(.041,.28),(.053,.24),(.067,.2),(.083,.17),(.101,.14),(.127,.11),(.157,.08),(.193,.06),(.239,.04)]:
    k_=int(d*SR); rv[k_:]+=vo[:-k_]*g
rv=band(rv,200,6000)
vo=vo+rv*.55
vo=norm(vo)*.95
# ducking
e=np.convolve(np.abs(vo),np.ones(4800)/4800,'same'); duck=1-.6*np.clip(e*8,0,1)
fade=np.ones_like(mus); fl=int(SR*1.2); fade[-fl:]=np.linspace(1,0,fl); fade[:int(SR*.3)]=np.linspace(0,1,int(SR*.3))
mix=vo+mus*duck*.45*fade+fx*(.6+.4*duck)
st=np.stack([mix,mix],1)
for d,g in [(.031,.12),(.057,.08)]:
    kk=int(d*SR); st[kk:,1]+=mix[:-kk]*g; st[kk:,0]+=mix[:-kk]*g*.7
st*=.9/np.abs(st).max()
with wave.open('mix3.wav','wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st*32767).astype('<i2').tobytes())
print('audio ok')
