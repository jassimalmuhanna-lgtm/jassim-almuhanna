import numpy as np,wave,subprocess
SR=48000;D0=7.95;D1=11.95;END=20.95;L=D1+4.6;N=int(END*SR)
def ld(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
mx=np.zeros((N,2));mu=np.zeros((N,2))
def put(b,x,t,g=1,fi=.02,fo=.05):
    x=x.copy();n=len(x);a=int(fi*SR);o=int(fo*SR)
    if a:x[:a]*=np.linspace(0,1,a)[:,None]
    if o:x[-o:]*=np.linspace(1,0,o)[:,None]
    i=int(t*SR);n=min(n,N-i);b[i:i+n]+=x[:n]*g
c=lambda x,a,b:x[int(a*SR):int(b*SR)]
v1,v2=ld('v1.mp4'),ld('v2.mp4')
put(mx,c(v2,0,8.0),0,1.7,.01,.08)
put(mx,c(v1,2.0,3.9),D0,1.7,.05,.3); put(mx,c(v1,3.9,5.6),D0+1.3,1.3,.3,.3); put(mx,c(v1,5.5,7.35),D0+2.15,.8,.2,.1)
put(mx,c(v1,11.25,12.1),D0+3.2,1.5,.02,.06)
for a in (0,1.8,3.6,5.4,7.1): put(mx,c(v2,13,15),D1+a,1.3,.2,.3)
def st(x,p=.5): return np.stack([x*(1-p)**.5,x*p**.5],1)
sf=lambda n:ld(f'sfx/{n}.wav')
r=sf('riser'); put(mx,r,D1-len(r)/SR,.28)
put(mx,sf('whoosh'),D1-.05,.55); put(mx,sf('impact'),D1+.02,.5)
put(mx,sf('swipe'),D1+1.7,.35); put(mx,sf('pop'),D1+2.38,.6); put(mx,sf('sparkle'),D1+2.4,.3); put(mx,sf('swipe'),D1+2.8,.3); put(mx,sf('ding'),L+2.75,.32)
put(mx,sf('whoosh-short'),L+.1,.3); put(mx,sf('whoosh'),L+.8,.5)
def clink(g):
    x=np.arange(int(.7*SR))/SR; y=sum(a*np.sin(2*np.pi*f*x)*np.exp(-x*e) for f,a,e in((2350,1,14),(3890,.6,20),(5620,.4,28),(7900,.2,40))); return st(y*g)
put(mx,clink(.16),L+1.42,1,0); put(mx,clink(.07),L+1.56,1,0); put(mx,sf('impact'),L+1.42,.22)
put(mx,sf('whoosh'),L+1.8,.4); put(mx,c(v1,2.4,3.5),L+1.85,1.3,.05,.3)
put(mx,c(v1,11.25,12.1),L+2.05,1.3,.02,.06)
rng=np.random.default_rng(1)
def pl(f,d=1.4,b=.996):
    p=int(SR/f);n=int(d*SR);buf=rng.uniform(-1,1,p);buf=np.convolve(np.r_[buf,buf],np.ones(5)/5,'same')[:p];o=np.zeros(n)
    for i in range(0,n,p):
        m=min(p,n-i);o[i:i+m]=buf[:m];buf=b*.5*(buf+np.roll(buf,1))
    return o/np.abs(o).max()
hz=lambda m:440*2**((m-69)/12)
mel=[50,57,62,63,66,63,62,57,50,57,62,66,67,66,63,62]
t=.25;k=0
while t<D1-.22:
    q=t/D1;iv=.46-.31*q**1.6;m=mel[k%16]+(12 if q>.72 and k%2 else 0)
    put(mu,st(pl(hz(m)),.35+.3*(k%2)),t,.30+.22*q,0,.1)
    if k%2==0:
        x=np.arange(int(.18*SR))/SR;put(mu,st(np.sin(2*np.pi*(70*x+3*np.exp(-x*30)*-1))*np.exp(-x*22)),t,.22+.3*q,0,.02)
    if q>.35:
        n=int(.035*SR);put(mu,st(np.diff(rng.normal(0,1,n+1))*np.exp(-np.arange(n)/300),.7),t+iv/2,.05+.07*q,0,.005)
    t+=iv;k+=1
def pad(ms,d,g):
    x=np.arange(int(d*SR))/SR;o=np.zeros((len(x),2))
    for m in ms:
        for ch,dt in ((0,.998),(1,1.002)):
            f=hz(m)*dt;o[:,ch]+=sum(np.sin(2*np.pi*f*h*x+h)/h**1.7 for h in range(1,7))
    return o/len(ms)*g
p=pad([50,57,62],D1-1.2,.16);p*=np.linspace(.2,1,len(p))[:,None]**1.5;put(mu,p,1,1,1,.12)
for ms,a,d in (([38,50,57,62,66,69],0,2.9),([43,50,59,62,67,71],2.35,1.9),([38,50,57,62,66,74],3.8,1.6),([35,47,54,59,62,66],5.0,1.5),([43,50,59,62,67,71],6.1,1.3),([38,50,57,62,66,74],7.0,2.0)): put(mu,pad(ms,d,.34),D1+a,1,.12,.6)
def bell(m,d=2):
    x=np.arange(int(d*SR))/SR;return sum(a*np.sin(2*np.pi*hz(m)*r*x)*np.exp(-x*e) for r,a,e in((1,1,2.5),(2.76,.4,5),(5.4,.2,9)))
for i,m in enumerate([74,78,81,86,81,78,83,86,79,83,86,90,86,81,78,74,71,74,78,83,79,83,86,90,86,81,78,74]): 
    if i*.3+.1<8.4: put(mu,st(bell(m),.3+.4*(i%2)),D1+.1+i*.3,.13,0,.2)
    if i%2==0 and i*.3<8.2: put(mu,st(pl(hz([50,57,55,62,50,57,62,50,47,54,55,62,50,57][i//2]),1.6)),D1+i*.3,.34,0,.1)
w=np.zeros(N//1);  # simple reverb
ir=rng.normal(0,1,(int(1.3*SR),2))*np.exp(-np.arange(int(1.3*SR))/SR*4.5)[:,None]
from scipy.signal import fftconvolve
wet=np.stack([fftconvolve(mu[:,c],ir[:,c])[:N] for c in(0,1)],1);wet*=np.abs(mu).max()/np.abs(wet).max()
mu=mu+.35*wet
o=mx+mu*.55; fo=int(.5*SR);o[-fo:]*=np.linspace(1,0,fo)[:,None]
o=np.tanh(o/np.abs(o).max()*1.6)*.8
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((o*32767).astype('<i2').tobytes())
