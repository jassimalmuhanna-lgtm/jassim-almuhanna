import numpy as np, wave
SR=48000; DUR=29.3; N=int(SR*DUR)
mix=np.zeros(N); rng=np.random.default_rng(7)
def rd(f):
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; return a
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig)); mix[i:j]+=sig[:j-i]*g
L=[(.35,1.00,['حامل؟']),(1.45,4.21,['وتبين','تسوين','جندر','ريفيل؟']),(4.60,7.13,['تعالي…','أعطيج','فكرة','جديدة']),(7.45,10.84,['صديقاتج','بعيد…','وخواتج','مسافرين؟']),(11.05,14.38,['الحين','يتجمعون','وياج…','من','أي','مكان!']),(14.55,17.68,['جندر','ريفيل','أونلاين!','رابط','واحد','للكل!']),(17.85,21.84,['باسم','عائلتكم،','ألوانكم،','صوركم…','على','كيفكم!']),(22.00,24.99,['ولحظة','الكشف…','تنفجر','فرحة!']),(25.35,27.57,['من','JLab…','خلي','فرحتج','توصل'])]
def wt(li,wi):
    s,e,w=L[li]; tot=len(' '.join(w)); c=sum(len(x)+1 for x in w[:wi]); return s+c/tot*(e-s)*.96
# voice
VF=[f'vo2/t{i}.wav' for i in range(8)]+['vo/t7.wav']
VG=[.8,.85,.9,1,1,1,1,1,1]
for i,(s,e,w) in enumerate(L): add(rd(VF[i]),s,VG[i])
env=lambda n,a,d: np.minimum(np.linspace(0,1,n)/max(a,1e-3)*1,1)*np.exp(-np.linspace(0,n/SR,n)/d)
def lp(x,k):  # simple one-pole lowpass smoothing
    y=np.copy(x); 
    for _ in range(k): y=np.convolve(y,np.ones(5)/5,'same')
    return y
def whoosh(d=.5,up=True):
    n=int(SR*d); x=rng.standard_normal(n); x=lp(x,3)-lp(x,12)
    e=np.sin(np.linspace(0,np.pi,n))**2; return x*e*.5
def pop(f=600):
    n=int(SR*.12); t=np.arange(n)/SR; fr=f*np.exp(-t*25)+180; ph=2*np.pi*np.cumsum(fr)/SR
    return np.sin(ph)*np.exp(-t*35)*.7
def ding(f=1320,d=1.2):
    n=int(SR*d); t=np.arange(n)/SR
    return (np.sin(2*np.pi*f*t)+.4*np.sin(2*np.pi*f*2.01*t)+.2*np.sin(2*np.pi*f*3.2*t))*np.exp(-t*4)*.35
def click():
    n=int(SR*.025); t=np.arange(n)/SR; return rng.standard_normal(n)*np.exp(-t*300)*.35
def boom():
    n=int(SR*1.4); t=np.arange(n)/SR; s=np.sin(2*np.pi*(55*np.exp(-t*2)+40)*t)*np.exp(-t*3)
    nz=rng.standard_normal(n)*np.exp(-t*7)*.5; return (s+nz)*.8
def sparkle(d=1.2):
    out=np.zeros(int(SR*d))
    for k in range(22):
        f=rng.uniform(2200,5200); o=int(rng.uniform(0,d-.15)*SR); n=int(SR*.15); t=np.arange(n)/SR
        out[o:o+n]+=np.sin(2*np.pi*f*t)*np.exp(-t*30)*.15
    return out
def riser(d=1.2):
    n=int(SR*d); t=np.arange(n)/SR; x=rng.standard_normal(n); x=lp(x,2)
    return x*(t/d)**2*.35
# SFX placement
add(sparkle(1.4),.2,.45)                          # soft open
add(pop(700),wt(1,2)-.03,.35); add(pop(820),wt(1,3)-.03,.35)   # pills
add(whoosh(.8),4.4,.4)
add(whoosh(.7),wt(2,0)-.2,.6); add(ding(1175,1.2),wt(2,2)-.03,.5)   # تعالي / فكرة
add(whoosh(.5),7.3,.6)
add(whoosh(.55),wt(3,1)-.05,.9); add(whoosh(.45),wt(3,3)-.05,1.0); add(pop(900),wt(3,3)+.05,.3)
add(whoosh(.4),10.95,.6); add(sparkle(1.0),wt(4,1)-.05,1.0); add(ding(988,1.0),wt(4,1)+.7,.5)
add(whoosh(.55),14.45,.9); add(ding(1320),wt(5,2)-.02,.8)
for k in range(10): add(click(),wt(5,5)-.15+k*.08,.6)
for k in range(16): add(click(),wt(6,0)+k*.9/16,.7)
for k in range(5): add(pop(450+k*90),wt(6,2)-.1+k*.48,.45)
add(pop(600),wt(6,5)-.05,.7)
add(riser(1.2),wt(7,2)-1.2,1.0); add(boom(),wt(7,2),1.0); add(sparkle(1.6),wt(7,2),1.2)
add(whoosh(.5),25.2,.8); add(pop(400),25.3,.7)
add(whoosh(.45),wt(8,4)-.15,.8); add(ding(1568,1.4),wt(8,4)+.3,.7); add(pop(760),27.5,.6)
# music that grows: pad -> plucks -> drums -> peak -> calm
bpm=100; beat=60/bpm; chords=[[261.6,329.6,392],[196,246.9,392],[220,261.6,329.6],[174.6,220,349.2]]
bed=np.zeros(N); T=wt(7,2)
def kick():
    n=int(SR*.25); t=np.arange(n)/SR; return np.sin(2*np.pi*(50+90*np.exp(-t*30))*t)*np.exp(-t*12)*.5
def hat():
    n=int(SR*.05); t=np.arange(n)/SR; x=rng.standard_normal(n); return (x-lp(x,1))*np.exp(-t*80)*.12
for b in range(int(DUR/beat)):
    tb=b*beat; i=int(tb*SR); ch=chords[(b//4)%4]
    if b%4==0:
        n2=int(SR*beat*4); t2=np.arange(n2)/SR; pad=sum(np.sin(2*np.pi*c/2*t2) for c in ch)*.05*np.sin(np.linspace(0,np.pi,n2)); j2=min(N,i+n2); bed[i:j2]+=pad[:j2-i]
    if tb>=4.4 and not (T-1.3<tb<T):
        f=ch[b%3]*(2 if b%2 else 1); n=int(SR*beat*1.6); t=np.arange(n)/SR
        s_=np.sin(2*np.pi*f*t)*np.exp(-t*3.2)*(.12 if tb<10.95 else .18); j=min(N,i+n); bed[i:j]+=s_[:j-i]
    if 14.45<=tb<25.2 and not (T-1.3<tb<T):
        k_=kick(); j=min(N,i+len(k_)); bed[i:j]+=k_[:j-i]*(1 if tb<T else 1.2)
        for h in (0,.5):
            hh=hat(); ih=int((tb+h*beat)*SR); jh=min(N,ih+len(hh)); bed[ih:jh]+=hh[:jh-ih]
fade=np.ones(N); fade[-int(SR*1.2):]=np.linspace(1,0,int(SR*1.2)); fade[:int(SR*1.5)]=np.linspace(0,1,int(SR*1.5))
# duck music under voice
vo=np.zeros(N)
for i,(s,e,w) in enumerate(L): vo[int(s*SR):int(e*SR)]=1
duck=np.convolve(vo,np.ones(SR//5)/(SR//5),'same'); grow=np.interp(np.arange(N)/SR,[0,4.4,10.95,14.45,T,25.2,DUR],[.45,.6,.8,1,1.15,.8,.7]); bed*=fade*grow*(1-.4*duck)
mix=mix+bed*.9
mix=mix/np.max(np.abs(mix))*.92
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print('ok')
