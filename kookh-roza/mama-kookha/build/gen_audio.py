# موسيقى دافية بلمسة تركية (مقام حجاز) + مؤثرات صوت، كلها مولدة بالكود
import numpy as np, wave, sys, os
SR=48000
OUT=sys.argv[1] if len(sys.argv)>1 else '.'
DUR=float(sys.argv[2]) if len(sys.argv)>2 else 45
rng=np.random.default_rng(7)
def save(name,x):
    x=np.clip(x,-1,1); st=np.stack([x,x],1) if x.ndim==1 else x
    with wave.open(os.path.join(OUT,name),'wb') as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((st*32767).astype('<i2').tobytes())
def lp(x,a):  # one-pole lowpass
    y=np.empty_like(x);s=0.0
    for i in range(len(x)): s+=a*(x[i]-s);y[i]=s
    return y
def mf(m): return 440*2**((m-69)/12)
# ---------- music ----------
N=int(DUR*SR); L=np.zeros(N); R=np.zeros(N)
bpm=76; beat=60/bpm; bar=4*beat
# D hijaz: D Eb F# G A Bb C
chords=[[50,54,57],[55,58,62],[48,51,55],[50,54,57]]  # D, Gm, Cm, D
t=np.arange(N)/SR
for b in range(int(DUR/bar)+1):
    ch=chords[b%4]; s0=int(b*bar*SR); n=int(bar*SR*1.15)
    if s0>=N: break
    n=min(n,N-s0); tt=np.arange(n)/SR
    env=np.minimum(tt/0.6,1)*np.exp(-tt/5.0)
    pad=sum(0.5*np.sin(2*np.pi*mf(m)*tt)+0.18*np.sin(2*np.pi*mf(m)*2.003*tt) for m in ch)
    pad*=env*0.055
    L[s0:s0+n]+=pad*1.0; R[s0:s0+n]+=pad*0.9
    # soft bass
    bn=min(int(beat*2*SR),N-s0); bt=np.arange(bn)/SR
    L[s0:s0+bn]+=0.10*np.sin(2*np.pi*mf(ch[0]-12)*bt)*np.exp(-bt/0.9)*np.minimum(bt/0.02,1)
    R[s0:s0+bn]+=0.10*np.sin(2*np.pi*mf(ch[0]-12)*bt)*np.exp(-bt/0.9)*np.minimum(bt/0.02,1)
def pluck(freq,dur=1.6,amp=0.16):  # Karplus-Strong (saz-like)
    n=int(dur*SR); p=int(SR/freq); buf=rng.uniform(-1,1,p); out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%p]; buf[i%p]=0.996*0.5*(buf[i%p]+buf[(i+1)%p])
    return lp(out,0.35)*amp
# melody motif (hijaz) in 8th notes, sparse
motif=[(0,62),(1,63),(2,66),(3,67),(4,69),(6,67),(7,66),(8,63),(10,62),(12,66),(13,67),(14,69),(15,70),(16,69),(18,67),(20,66),(21,63),(22,62)]
cache={}
for rep in range(int(DUR/(bar*4))+1):
    base=rep*bar*4+bar*0.5
    for st,m in motif:
        tt0=base+st*beat/2
        s0=int(tt0*SR)
        if s0>=N: continue
        if m not in cache: cache[m]=pluck(mf(m))
        p=cache[m][:N-s0]; pan=0.35+0.3*rng.random()
        L[s0:s0+len(p)]+=p*(1-pan); R[s0:s0+len(p)]+=p*pan
# tiny shaker on off-beats
for k in range(int(DUR/(beat/2))):
    if k%2==1:
        s0=int(k*beat/2*SR); n=min(int(0.05*SR),N-s0)
        if n<=0: break
        nz=rng.standard_normal(n)*np.exp(-np.arange(n)/SR/0.012)*0.012
        nz=nz-lp(nz,0.3); L[s0:s0+n]+=nz; R[s0:s0+n]+=nz*0.8
# simple reverb-ish (feedback delays)
for d,g in [(0.113,0.25),(0.171,0.2),(0.239,0.15)]:
    k=int(d*SR); L[k:]+=g*R[:-k].copy(); R[k:]+=g*L[:-k].copy()
fade=np.ones(N); fi=int(1.0*SR); fade[:fi]=np.linspace(0,1,fi)
m=np.stack([L*fade,R*fade],1); m/=np.abs(m).max()/0.6
save('music.wav',m)
# ---------- SFX ----------
def env_t(n,dec): tt=np.arange(n)/SR; return tt,np.exp(-tt/dec)
n=int(1.6*SR); tt,e=env_t(n,0.45)
ding=sum(a*np.sin(2*np.pi*1318.5*r*tt)*np.exp(-tt/(0.5/r**0.5)) for r,a in [(1,1),(2.0,0.35),(2.76,0.25),(5.4,0.08)])
ding*=np.minimum(tt/0.003,1); save('ding.wav',ding/np.abs(ding).max()*0.5)
n=int(0.55*SR); tt=np.arange(n)/SR; nz=rng.standard_normal(n)
env=np.sin(np.pi*np.clip(tt/0.55,0,1))**2
# sweeping lowpass
y=np.empty(n); s=0.0
for i in range(n):
    a=0.02+0.25*(tt[i]/0.55); s+=a*(nz[i]-s); y[i]=s
wh=(y-lp(y,0.01))*env; save('whoosh.wav',wh/np.abs(wh).max()*0.35)
n=int(0.14*SR); tt=np.arange(n)/SR; f=300+700*np.exp(-tt/0.02)
pop=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-tt/0.035)*np.minimum(tt/0.002,1); save('pop.wav',pop*0.45)
n=int(0.9*SR); sp=np.zeros(n)
for k in range(9):
    s0=int((k*0.07+rng.random()*0.03)*SR); fr=2600+rng.random()*2600; m2=int(0.35*SR)
    tt=np.arange(min(m2,n-s0))/SR; sp[s0:s0+len(tt)]+=np.sin(2*np.pi*fr*tt)*np.exp(-tt/0.08)*(1-k/12)
save('sparkle.wav',sp/np.abs(sp).max()*0.28)
n=int(0.05*SR); tt=np.arange(n)/SR
tick=np.sin(2*np.pi*1800*tt)*np.exp(-tt/0.008); save('tick.wav',tick*0.4)
print('ok')
