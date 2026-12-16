import numpy as np, wave
SR=48000; DUR=23.5; N=int(SR*DUR)
mix=np.zeros(N); rng=np.random.default_rng(7)
def rd(f):
    w=wave.open(f); a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768; return a
def add(sig,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(sig)); mix[i:j]+=sig[:j-i]*g
L=[(.30,3.36,['صديقاتج','بعيد…','وخواتج','مسافرين']),(3.55,6.13,['بس','الكل','يبي','يعرف:','ولد','ولا','بنت؟']),(6.30,9.13,['الحين','يتجمعون','وياج…','من','أي','مكان']),(9.30,11.93,['جندر','ريفيل','أونلاين…','رابط','واحد','للكل']),(12.10,13.06,['باسم','عائلتكم']),(13.25,16.59,['ألوانكم،','صوركم…','كل','شي','على','كيفكم']),(16.80,19.33,['ولحظة','الكشف…','تنفجر','فرحة!']),(19.55,21.77,['من','JLab…','خلي','فرحتج','توصل'])]
def wt(li,wi):
    s,e,w=L[li]; tot=len(' '.join(w)); c=sum(len(x)+1 for x in w[:wi]); return s+c/tot*(e-s)*.96
# voice
for i,(s,e,w) in enumerate(L): add(rd(f'vo/t{i}.wav'),s,1.0)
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
add(whoosh(.55),wt(0,1)-.05,.9)          # بعيد recedes
add(whoosh(.45),wt(0,3)-.05,1.0); add(pop(900),wt(0,3)+.05,.3)   # مسافرين flies
add(whoosh(.4),3.45,.6)                   # wipe
add(pop(520),wt(1,3)-.05,.9)              # يعرف
add(pop(700),wt(1,4)-.03,.8); add(pop(820),wt(1,6)-.03,.8)       # ولد / بنت
add(whoosh(.4),6.2,.6); add(sparkle(1.0),wt(2,1)-.05,1.0)        # gather
add(ding(988,1.0),wt(2,1)+.7,.5)
add(whoosh(.55),9.2,.9)                   # phone in
add(ding(1320),wt(3,2)-.02,.8)            # أونلاين
for k in range(10): add(click(),wt(3,5)+k*.08,.6)   # guests counter
for k in range(16): add(click(),12.2+k*.75/16,.7)   # typing
for k in range(5): add(pop(450+k*90),13.4+k*.52,.45)  # palette swaps
add(pop(600),wt(5,5)-.05,.7)
add(riser(1.2),wt(6,2)-1.2,1.0); add(boom(),wt(6,2),1.0); add(sparkle(1.6),wt(6,2),1.2)  # تنفجر
add(whoosh(.5),19.4,.8); add(pop(400),19.55,.7)           # logo
add(whoosh(.45),wt(7,4)-.15,.8); add(ding(1568,1.4),wt(7,4)+.3,.7)  # توصل
add(pop(760),21.6,.6)
# soft music bed: gentle plucks I-V-vi-IV at 100bpm
bpm=100; beat=60/bpm; chords=[[261.6,329.6,392],[196,246.9,392],[220,261.6,329.6],[174.6,220,349.2]]
bed=np.zeros(N)
for b in range(int(DUR/beat)):
    ch=chords[(b//4)%4]; f=ch[b%3]*(2 if b%2 else 1); n=int(SR*beat*1.6); t=np.arange(n)/SR
    s=np.sin(2*np.pi*f*t)*np.exp(-t*3.2)*.18; i=int(b*beat*SR); j=min(N,i+n); bed[i:j]+=s[:j-i]
    if b%4==0:
        n2=int(SR*beat*4); t2=np.arange(n2)/SR; pad=sum(np.sin(2*np.pi*c/2*t2) for c in ch)*.04*np.sin(np.linspace(0,np.pi,n2)); j2=min(N,i+n2); bed[i:j2]+=pad[:j2-i]
fade=np.ones(N); fade[-int(SR*1.2):]=np.linspace(1,0,int(SR*1.2)); fade[:int(SR*.3)]=np.linspace(0,1,int(SR*.3))
# duck music under voice
vo=np.zeros(N)
for i,(s,e,w) in enumerate(L): vo[int(s*SR):int(e*SR)]=1
duck=np.convolve(vo,np.ones(SR//5)/(SR//5),'same'); bed*=fade*(1-.45*duck)
mix=mix+bed*.9
mix=mix/np.max(np.abs(mix))*.92
w=wave.open('mix.wav','wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes()); w.close()
print('ok')
