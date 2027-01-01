#!/usr/bin/env python3
"""صوت ريل النعمة: يرتب الفويس ويطلع التوقيت + جو حزين يتحول لدافي + صدى النهاية. python3 audio.py مجلد out.wav"""
import sys, os, wave, json, numpy as np
W, OUT = sys.argv[1], sys.argv[2]; SR = 48000; rng = np.random.default_rng(3)
def rd(f):
    w = wave.open(f'{W}/{f}.wav'); r = w.getframerate(); x = np.frombuffer(w.readframes(-1), '<i2')/32768
    return np.interp(np.arange(0, len(x), r/SR), np.arange(len(x)), x)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1/SR); X[(f < lo) | (f > hi)] = 0; return np.fft.irfft(X, len(x))
nm = lambda s: s/(np.abs(s).max()+1e-9); tt = lambda d: np.arange(int(SR*d))/SR; noise = lambda t: rng.normal(0, 1, len(t))
V = {'a': rd('full3'), 'b': rd('full2'), 'e': rd('end2')}
# (مصدر، بداية، نهاية، السكتة بعدها)
SEG = [('a',.42,1.36,.28),('a',1.93,2.80,.75),('a',4.02,4.86,.45),('a',5.83,6.95,.95),
 ('b',6.45,9.04,.28),('b',9.29,11.15,.5), ('b',12.03,16.5,.45), ('b',17.38,19.09,.3),('b',19.44,20.25,.3),('b',20.58,21.55,.4),
 ('b',21.98,24.55,.38),('b',24.93,27.12,.5), ('b',27.85,28.7,.4),('b',29.17,30.72,.5),('b',31.18,32.9,.5),
 ('b',33.7,34.3,.4),('b',34.77,35.84,.5),('b',36.52,37.9,.4),('b',38.34,39.2,.5), ('b',39.94,42.37,.55),('b',42.91,43.62,.4),('b',44.19,45.95,.7),
 ('e',0,1.42,.35),('e',2.26,4.2,0)]
t, seg = .12, []
for s, a, b, g in SEG: seg.append([round(t,3), round(t+b-a,3)]); t += b-a+g
END = round(t+1.9, 2); N = int(SR*END); json.dump({'seg': seg, 'end': END}, open(W+'/A/time.json','w'))
vo = np.zeros(N); wet = np.zeros(N); duck = np.ones(N); T = np.arange(N)/SR
for (s, a, b, _), (x, y) in zip(SEG, seg):
    c = V[s][int(a*SR):int(b*SR)].copy(); c *= {'a':1.0,'b':1.0,'e':1.0}[s]*.13/np.sqrt((c[np.abs(c)>.02]**2).mean())
    r = 900; c[:r] *= np.linspace(0,1,r); c[-r:] *= np.linspace(1,0,r); k = int(x*SR); vo[k:k+len(c)] += c
    if s == 'e':
        for n in range(1,6):
            j = k+int(n*.3*SR); m = min(len(c), N-j)
            if m > 0: wet[j:j+m] += band(c,180,4200-n*450)[:m]*.5*.58**(n-1)
    duck = np.minimum(duck, np.interp(T,[x-.15,x,y,y+.3],[1,.5,.5,1]))
vo = vo + .22*band(vo,60,190)              # غلظة خفيفة
ir = noise(tt(1.3))*np.exp(-tt(1.3)*4.2); n = N+len(ir); rev = np.fft.irfft(np.fft.rfft(vo,n)*np.fft.rfft(ir,n),n)[:N]
vo = vo + band(rev,200,5000)*.045/np.sqrt((ir**2).sum())*8*.12 + wet
bus = np.zeros((N,2))
def put(s, t, g, pan=0):
    a = max(0,int(t*SR)); n = min(len(s), N-a)
    if n > 0: bus[a:a+n,0] += s[:n]*g*(1-pan); bus[a:a+n,1] += s[:n]*g*(1+pan)
def boom(d=1.8):
    t = tt(d); return nm(np.sin(2*np.pi*(41*t+4*(1-np.exp(-t*12))))*np.exp(-t*2.6)+band(noise(t),40,240)*np.exp(-t*14)*.5)
def whoosh(d=1.0):
    t = tt(d); s = np.sin(np.pi*t/d); return nm(band(noise(t),150,2200)*s**2)
def key(f, d=3.2):
    t = tt(d); return sum(a*np.sin(2*np.pi*f*h*t)*np.exp(-t*(1.1+h*.7)) for h,a in ((1,1),(2,.45),(3,.18),(4.01,.08)))*np.minimum(1,t*180)
def clink():
    t = tt(1.1); return nm(sum(np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,k in ((2350,6),(3710,9),(5480,13))))
def fly(d):
    t = tt(d); f = 205+22*np.sin(2*np.pi*.7*t)+9*np.sin(2*np.pi*5.3*t); p = 2*np.pi*np.cumsum(f)/SR
    return nm(sum(np.sin(h*p)/h for h in range(1,9))*(.35+.65*np.sin(2*np.pi*.33*t+.6)**2))
def tick():
    t = tt(.05); return nm(band(noise(t),1800,7000)*np.exp(-t*130))
def pad(fs, d):
    t = tt(d); return nm(sum(np.sin(2*np.pi*f*t+rng.uniform(0,6))+.5*np.sin(2*np.pi*f*1.004*t) for f in fs)*np.interp(t,[0,1.6,d-1.8,d],[0,1,1,0]))
s0 = [x[0] for x in seg]; e0 = [x[1] for x in seg]; dark = e0[3]+.15
wind = band(rng.normal(0,1,int(SR*dark)),90,700); wind = nm(wind)*np.interp(tt(dark)[:len(wind)],[0,.1,dark-.25,dark],[.6,1,1,0]); put(wind,0,.10)
f = fly(dark); pn = np.sin(2*np.pi*.27*tt(dark)[:len(f)]); f *= np.interp(tt(dark)[:len(f)],[0,.1,dark-.2,dark],[0,1,1,0]); bus[:len(f),0] += f*.05*(1-pn*.8); bus[:len(f),1] += f*.05*(1+pn*.8)
put(boom(),0,.5); put(boom(),s0[2]-.05,.45)
q = s0[4]; put(pad([73.4,110,146.8,174.6],dark+.5),0,.10)
# من النعمة وطالع: كوردات دافية
L = s0[22]-q; C = [[73.4,146.8,185,220],[98,146.8,196,246.9],[82.4,164.8,196,246.9],[110,164.8,220,277.2]]; n = 9; d = L/n
for i in range(n):
    c = C[i%4]; put(pad(c,d+1.8),q-.4+i*d,.085+.006*i)
    for j,m in enumerate((2,1,3,2)):
        put(key(c[m]*2),q+i*d+j*d/4,.05+.004*i,(j-1.5)*.15)
for i in (4,6,7,10,12,15,19): put(whoosh(),s0[i]-.75,.13,.3*(-1)**i)
put(clink(),s0[6]+.05,.10); put(clink(),s0[6]+2.35,.14)
for i in (7,8,9): put(tick(),s0[i],.16); put(key(587),s0[i],.05)
for k in range(9): put(tick(),s0[14]+k*.16,.07)
put(key(880,1.6),e0[14],.09); put(key(1174,1.8),e0[14]+.12,.08)
put(key(587),s0[17],.10); put(whoosh(.4),s0[18]+.25,.16)
put(tick(),s0[19]+.25,.28); put(key(880,2),s0[19]+.3,.10)
put(whoosh(1.4),s0[22]-1.1,.2); put(boom(2.2),s0[22],.5); put(pad([73.4,146.8,185,220,293.7],END-s0[22]+.6),s0[22]-.5,.15); put(key(293.7,4),s0[23],.12); put(key(440,4),s0[23]+.15,.09)
def punch():
    t = tt(.55); return nm(np.sin(2*np.pi*(48*t+5*(1-np.exp(-t*26))))*np.exp(-t*9)+band(noise(t),300,3500)*np.exp(-t*45)*.55)
BT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'beats.json')))
for h,v in BT['hits']: put(whoosh(.3),h-.2,.12); put(punch(),h+.1,.42*v)
for k,h in enumerate(BT['pops']): put(tick(),h,.09,.25*(-1)**k)
m = bus*(duck*.9+.1)[:,None]*1.9 + vo[:,None]*1.5
m *= np.interp(T,[0,END-.9,END],[1,1,0])[:,None]; m = np.tanh(m); m *= .85/np.abs(m).max()
with wave.open(OUT,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m*32767).astype('<i2').tobytes())
print(END, [x[0] for x in seg])
