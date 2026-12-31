#!/usr/bin/env python3
"""صوت الريل: مؤثرات على كل حركة + إيقاع خفيف يهدى تحت كلام المتحدث + صوت اللوقو. python3 audio.py مجلد_الأصول out.wav"""
import sys, wave, numpy as np
W, OUT = sys.argv[1], sys.argv[2]; SR = 48000; END = 39.0; N = int(SR*END); rng = np.random.default_rng(5)
def rd(f):
    w = wave.open(f); return np.frombuffer(w.readframes(-1), '<i2')/32768
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
nm = lambda s: s/(np.abs(s).max()+1e-9)
tt = lambda d: np.arange(int(SR*d))/SR
noise = lambda t: rng.normal(0, 1, len(t))
def whoosh(d=.8):
    t = tt(d); u = t/d; z = noise(t); s = np.sin(np.pi*u); return nm((band(z,120,900)+band(z,900,5000)*s*.6)*s**2)
def scooter(d=.85):
    t = tt(d); u = t/d; f = 70+75*np.sin(np.pi*u); p = 2*np.pi*np.cumsum(f)/SR
    return nm((np.sin(p)+.6*np.sin(2*p)+.45*np.sin(3*p)+.3*np.sin(5*p)+band(noise(t),200,1800)*.15)*np.sin(np.pi*u)**.8)
def pop():
    t = tt(.16); f = 950*np.exp(-t*22)+240; return nm(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*28))
def key():
    t = tt(.03); return nm(band(noise(t),2500,9000)*np.exp(-t*250))
def click():
    t = tt(.09); return nm(band(noise(t),1500,7000)*np.exp(-t*160)+np.sin(2*np.pi*900*t)*np.exp(-t*80)*.6)
def tone(f, d, k=4):
    t = tt(d); return (np.sin(2*np.pi*f*t)+.35*np.sin(4*np.pi*f*t)+.15*np.sin(6.01*np.pi*f*t))*np.exp(-t*k)*np.minimum(1,t*400)
def bell():
    o = np.zeros(int(SR*1.5)); a = tone(880,.9); b = tone(698,1.1); o[:len(a)] += a; k = int(.28*SR); o[k:k+len(b)] += b; return nm(o)
def ding(): return nm(tone(1318,1.0)+.5*tone(1976,1.0))
def boom():
    t = tt(.8); return nm(np.sin(2*np.pi*(52*t+4.5*(1-np.exp(-t*14))))*np.exp(-t*5)+band(noise(t),40,300)*np.exp(-t*18)*.6)
def rise(d=1.1):
    t = tt(d); u = t/d; f = 220*2**(u*1.6); return nm(np.sin(2*np.pi*np.cumsum(f)/SR)*u**1.5+band(noise(t),1500,8000)*u**2*.5)
def honk():
    o = np.zeros(int(SR*.32)); t = tt(.1)
    for k in (0,.15):
        s = (np.sign(np.sin(2*np.pi*440*t))+np.sign(np.sin(2*np.pi*554*t)))*np.minimum(1,(.1-t)*80); a = int(k*SR); o[a:a+len(s)] += s
    return nm(band(o,250,3500))
T = [0,2.05,4.65,11.3,12.85,17.1,20.5,24.8,28.15,31.2,35.8]
sfx = np.zeros((N,2)); 
def put(s, t, g, pan=0):
    a = max(0,int(t*SR)); n = min(len(s), N-a)
    if n > 0: sfx[a:a+n,0] += s[:n]*g*(1-pan); sfx[a:a+n,1] += s[:n]*g*(1+pan)
put(boom(),0,.8); put(bell(),.12,.42); put(rise(),.45,.22); put(boom(),1.27,.5); put(honk(),1.62,.16)
for i,t in enumerate(T[1:],1): put(whoosh(),t-.42,.36,.3*(-1)**i); put(scooter(),t-.42,.2,.35*(-1)**i); put(pop(),t+.36,.3)
for i,a in {1:[.1,.4,.5,.72,1.15,1.45],3:[.38,.62,.7],5:[.6,1.0,1.35,2.2,2.6],6:[.35,.75,.8,1.4,1.9],8:[.35,.75,1.05,1.8,2.1,2.4],9:[.5,1.1,1.65,2.55],10:[.95,1.12]}.items():
    for k,x in enumerate(a): put(pop(),T[i]+x,.2+.03*(k%3),(k%3-1)*.25)
for k in range(12): put(key(),T[1]+.85+k*.0625,.26)
for t in (T[1]+1.88,T[5]+3.0,T[6]+3.8,T[9]+4.05): put(click(),t,.5); put(ding(),t+.05,.2)
put(rise(.7),T[3]+.7,.16)
put(ding(),T[5]+2.2,.28); put(rise(.45),T[6]+1.95,.16); put(ding(),T[6]+3.0,.22)
for k in range(22): put(key(),13.1+k*.034,.16)
for k in range(14): put(key(),15.9+k*.04,.16)
put(ding(),13.85,.16); put(ding(),16.45,.2)

# إيقاع ١٠٥: طبلة وتصفيق وبيس
bed = np.zeros(N); b = 60/105
def add(s,t,g):
    a = int(t*SR); n = min(len(s),N-a)
    if n > 0: bed[a:a+n] += s[:n]*g
def dum():
    t = tt(.3); return nm(np.sin(2*np.pi*(62*t+2.2*(1-np.exp(-t*30))))*np.exp(-t*11))
def tak():
    t = tt(.1); return nm(band(noise(t),900,5000)*np.exp(-t*55)+np.sin(2*np.pi*420*t)*np.exp(-t*60)*.5)
def hat():
    t = tt(.05); return nm(band(noise(t),6000,14000)*np.exp(-t*90))
notes=[110,110,87.31,98]; q = 0
while q*b < 35.8:
    bar, bt = divmod(q,4); t = q*b
    if bt in (0,1.5,2.5): add(dum(),t,.5)
    if bt in (1,3,3.5): add(tak(),t,.22)
    add(hat(),t,.07 if q%1 else .11)
    if bt in (0,1.5,2.5): add(nm(tone(notes[int(bar)%4],.42,6)),t,.24)
    if bt in (.5,2,3): add(nm(tone(notes[int(bar)%4]*(4 if bt==2 else 6),.3,9)),t,.07)
    q += .5
t = np.arange(N)/SR; g = np.ones(N)
g *= np.interp(t,[0,1.8,2.1,35.2,35.8],[.55,.6,1,1,0])
voice = np.zeros(N); duck = np.ones(N)
def say(x, a, lo):
    global duck
    k = int(a*SR); x = x.copy(); r = 480; x[:r] *= np.linspace(0,1,r); x[-r:] *= np.linspace(1,0,r)
    voice[k:k+len(x)] += x; e = a+len(x)/SR; duck = np.minimum(duck, np.interp(t,[a-.12,a,e,e+.2],[1,lo,lo,1]))
q = {i: rd(f'{W}/q{i}.wav') for i in (1,2,3)}
# كلام المتحدث كامل بدون قطع، وصوت جي لاب يفتح له قبله ويكمّل بعده
say(q[1],4.75,.26); say(q[2],12.85,.26); say(q[3],24.8,.26)
for f,a in (('v1',.12),('v2',2.1),('n1',11.27),('n2',17.12),('n3',20.52),('v6',28.12),('v7',31.2)):
    say(rd(f'{W}/vo_{f}.wav')*1.35,a,.4)
lg = rd(W+'/logo.wav'); k = int(35.9*SR); n = min(len(lg),N-k); voice[k:k+n] += lg[:n]*.8
m = sfx*(.35+.65*duck)[:,None]*.85 + (bed*g*duck*.62)[:,None] + voice[:,None]*1.05
m *= np.interp(t,[0,END-.25,END],[1,1,0])[:,None]
m = np.tanh(m*1.05); m *= .9/np.abs(m).max()
with wave.open(OUT,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
