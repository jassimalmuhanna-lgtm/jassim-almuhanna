import numpy as np,wave
SR=48000;D=37.4;N=int(SR*D);rg=np.random.default_rng(7)
fx=np.zeros((N,2));mu=np.zeros((N,2));vo=np.zeros(N)
def add(b,t,x,g=1,pan=0):
    i=int(t*SR);x=x[:max(0,N-i)]
    if b.ndim==1: b[i:i+len(x)]+=x*g
    else: b[i:i+len(x),0]+=x*g*min(1,1-pan); b[i:i+len(x),1]+=x*g*min(1,1+pan)
T=lambda d:np.arange(int(d*SR))/SR
def filt(x,lo,hi):
    f=np.fft.rfft(x);q=np.fft.rfftfreq(len(x),1/SR);m=1/(1+(lo/np.maximum(q,1))**4)/(1+(q/hi)**4);return np.fft.irfft(f*m,len(x))
def noise(d,lo,hi): x=filt(rg.standard_normal(int(d*SR)),lo,hi);return x/abs(x).max()
def whoosh(d,lo=250,hi=2600,pk=.6): t=T(d)/d;e=np.where(t<pk,(t/pk)**2,((1-t)/(1-pk))**1.6);a=noise(d,lo,hi*.5);b=noise(d,lo*2,hi);n=min(len(a),len(e));return (a*(1-t)+b*t)[:n]*e[:n]
def pop(f=520,d=.13): t=T(d);return np.sin(2*np.pi*(f*t+f*1.6*(1-np.exp(-t*30))/30))*np.exp(-t*32)
def bell(f,d=1.2): t=T(d);return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*k) for m,a,k in((1,1,4),(2.01,.45,6),(3.9,.2,10)))
def click(): t=T(.05);return noise(.05,1500,9000)*np.exp(-t*110)
def shutter(): x=np.zeros(int(.22*SR));c=click();x[:len(c)]+=c;x[int(.085*SR):int(.085*SR)+len(c)]+=c*.8;return x
def boom(f=52,d=1.3): t=T(d);return np.sin(2*np.pi*(f*t+f*.9*(1-np.exp(-t*18))/18))*np.exp(-t*3.4)
def pluck(f,d=.9,b=.5):
    n=int(SR/f);x=rg.uniform(-1,1,n);x=np.convolve(x,np.ones(4)/4,'same');L=int(d*SR);o=np.empty(L)
    for i in range(0,L,n):
        o[i:i+n]=x[:min(n,L-i)];x=.994*(b*x+(1-b)*np.roll(x,1))
    return o*np.exp(-T(d)[:L]*2.2)
def kick(): t=T(.28);return np.sin(2*np.pi*(48*t+75*(1-np.exp(-t*38))/38))*np.exp(-t*13)
def clap(): x=np.zeros(int(.2*SR));
_c=noise(.16,900,5200)*np.exp(-T(.16)*28)
def clap():
    x=np.zeros(int(.22*SR))
    for o in(0,.011,.023): i=int(o*SR);x[i:i+len(_c)]+=_c*.5
    return x
def pad(fs,d,b=900):
    t=T(d);x=sum(np.sin(2*np.pi*f*q*t+rg.uniform(0,6))/(k*1.4) for f in fs for q in(1,1.004,.997) for k in(1,)) ;e=np.minimum(1,np.minimum(t/.7,(d-t)/.8));return filt(x,60,b)*e/len(fs)/3
hz=lambda m:440*2**((m-69)/12)
BPM=104;b=60/BPM
def groove(a,z,chords,mel,g=1,clp=True,hat=True):
    i=0
    while a+i*b/4<z-.05:
        t=a+i*b/4;s=i%16;bar=i//16;c=chords[bar%len(chords)]
        if s in(0,6,8,14): add(mu,t,kick(),.5*g)
        if clp and s in(4,7,12,15): add(mu,t,clap(),.3*g if s in(4,12) else .16*g,.2)
        if hat and s%2==0: add(mu,t,noise(.05,6000,14000)*np.exp(-T(.05)*80),.07*g,-.3)
        if s in(0,3,6,10,12): add(mu,t,pluck(hz(c-12),.45,.5),.42*g)
        m=mel[i%len(mel)]
        if m: add(mu,t,pluck(hz(m),.8,.55),.33*g,.25)
        i+=1
o=0;M1=[74,o,75,o,78,o,79,78,o,75,o,74,o,72,74,o, 81,o,79,o,78,o,75,o,78,79,o,78,75,o,74,o]
# 0-2.4 happy party, tape-stop
groove(0,2.4,[62,62],M1,.9)
a,z=int(1.45*SR),int(2.6*SR);seg=mu[a:z+SR].copy();n=z-a;sp=np.linspace(1,0,n)**1.2;ps=np.cumsum(sp);k=ps.astype(int);mu[a:]=0;mu[a:z]=seg[k]*np.linspace(1,.3,n)[:,None]
# lonely
add(mu,2.9,pad([hz(62),hz(65),hz(69)],5.0,1100),.4)
for t,m in((3.3,77),(4.0,76),(4.7,74),(5.5,69),(6.3,70)): add(mu,t,bell(hz(m),2),.10)
groove(7.65,21.6,[62,62,60,58],M1,.62)
add(mu,7.7,pad([hz(50),hz(57)],13.8,600),.25)
groove(23.55,28.9,[50+12,51+12],[o]*16,.55,clp=False)
add(mu,23.5,pad([hz(50),hz(51),hz(57)],5.6,500),.35)
M2=[74,o,78,o,81,o,83,81,o,78,o,81,o,78,76,o, 86,o,83,o,81,o,78,o,81,83,o,81,78,o,76,o]
groove(29.95,36.2,[62,67,69,62],M2,.75)
add(mu,29.8,pad([hz(62),hz(66),hz(69),hz(74)],7.4,1400),.4)
# sfx
A=lambda t,x,g,p=0:add(fx,t,x,g,p)
for i in(0,1): A(.08+i*.1,bell(2100,.12),.06)
A(.55,pop(430),.4,-.3);A(1.4,pop(330),.5,.3);A(2.35,whoosh(.8,150,900,.3),.25)
A(3.0,whoosh(2.2,300,1800,.5),.22);A(5.7,whoosh(2.0,150,4200,.88),.6);A(7.5,boom(),.5);A(7.6,whoosh(1.3,300,2400,.4),.3)
A(9.1,pop(600),.25);A(9.45,pop(700),.25);A(10.35,whoosh(.8),.3)
for t in(10.7,17.1,23.6): A(t,pop(760),.35)
A(11.4,shutter(),.8);A(13.9,whoosh(1.0,500,3800,.5),.3)
A(14.85,pop(480),.25,-.3);A(15.2,noise(.35,1800,6000)*np.sin(np.pi*T(.35)/.35),.22)
A(16.55,whoosh(.9,250,2200,.5),.3);A(17.4,pop(300,.2),.4)
A(19.55,click(),.9);A(19.57,boom(70,.4),.35)
for i,m in enumerate((74,78,81,86)): A(19.7+i*.07,bell(hz(m+12),1.4),.1,(-1)**i*.4)
A(19.6,whoosh(1.2,700,6000,.35),.25)
A(22.05,boom(44,1.6),.6);A(22.45,pop(620,.2),.4);t=T(.32);A(23.3,np.sin(2*np.pi*(260*t+900*t*t))*np.exp(-t*9),.35);A(23.42,whoosh(.5),.25)
met=sum(np.sin(2*np.pi*f*T(.6))*np.exp(-T(.6)*k) for f,k in((310,9),(743,12),(1187,14),(1960,20)))/3
A(24.72,met,.32);A(24.72,boom(60,.5),.5)
for i in range(46): q=24.8+.85*rg.random()**.8;A(q,noise(.03,700,5000)*np.exp(-T(.03)*90),.2*rg.uniform(.3,1),rg.uniform(-.6,.6))

for i in range(60): A(25.85+1.1*rg.random(),pop(rg.uniform(500,1500),.05),.13,rg.uniform(-.8,.8))
A(25.8,whoosh(1.2,150,1500,.6),.35);A(26.45,pop(900),.3);A(28.2,pop(520),.4);A(28.87,click(),1);A(28.9,boom(65,.5),.5)
for i in range(60): A(29.0+.85*rg.random()**.7,pop(rg.uniform(700,2000),.045),.12,rg.uniform(-.8,.8))
for i,m in enumerate((74,78,81,86,90)): A(29.75+i*.06,bell(hz(m+12),1.8),.1,(-1)**i*.4)
A(30.2,whoosh(1.1,300,3000,.4),.25)
for i in range(5):
    q=31.12+i*.27;A(q,pop(500+i*70),.3,(-1)**i*.4);A(q+.02,bell(hz(86+(i%3)*2),.7),.09,(-1)**i*.4)
A(32.95,whoosh(.45),.3);A(33.7,whoosh(1.0,150,4500,.75),.55);A(34.55,boom(50,1.2),.5)
for i,m in enumerate((62,69,74,78)): A(34.55+i*.03,bell(hz(m+12),1.8),.09)
A(35.5,pop(680),.35)
for i,s in enumerate((.5,3.95,7.65,10.6,17.32,22.0,24.05,27.3,30.25,34.3)):
    w=wave.open(f'wav/{i}.wav');x=np.frombuffer(w.readframes(-1),np.int16)/32768.;r=w.getframerate();x=np.interp(np.arange(int(len(x)*SR/r))*r/SR,np.arange(len(x)),x)
    if i==4: k=int(.72*SR);x=np.concatenate([x[:k],np.zeros(int(.53*SR)),x[k:]])
    x=filt(x,90,15000);x=np.tanh(x/np.sqrt((x**2).mean())*(.16 if i else .13)*1.1)/1.1*1.2;add(vo,s,x)
e=np.convolve(np.abs(vo),np.ones(9600)/9600,'same');duck=1-.62*np.clip(e/.05,0,1)
rv=np.zeros(int(1.1*SR));rv=noise(1.1,300,6000)*np.exp(-T(1.1)*5.5);rv/=np.sqrt((rv**2).sum());L=2**int(np.ceil(np.log2(N+len(rv))))
wet=np.fft.irfft(np.fft.rfft(vo,L)*np.fft.rfft(rv,L),L)[:N]
y=mu*1.0*duck[:,None]+fx*.85*(1-.35*np.clip(e/.05,0,1))[:,None]+(vo*.8+wet*.035)[:,None]
f=int(.7*SR);y[-f:]*=np.linspace(1,0,f)[:,None];y=np.tanh(y*1.1);y*=.93/abs(y).max()
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((y*32767).astype(np.int16).tobytes())
R=lambda q:round(20*np.log10(np.sqrt((q**2).mean())+1e-9),1)
print('vo',R(vo[abs(vo)>.01]),'mu',R(mu*.42*duck[:,None]),'fx',R(fx*.5))
