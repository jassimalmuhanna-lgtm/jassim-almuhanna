"""ميكس الصوت: فويس + مؤثرات + بيت حماسي بالكود (مجاني) + صوت لوقو JLab."""
import numpy as np, wave, subprocess, io
SR=48000; T=16.6; N=int(SR*T)
def load(p):
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-ar",str(SR),"-ac","2","-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).reshape(-1,2).astype(np.float32)/32768
mix=np.zeros((N,2),np.float32)
def put(x,t,g=1.0):
    i=int(t*SR); j=min(N,i+len(x)); mix[i:j]+=x[:j-i]*g
# بيت ١٢٤ bpm
rng=np.random.default_rng(1); bpm=124; b=60/bpm
def kick():
    t=np.arange(int(.35*SR))/SR; f=50+90*np.exp(-t*30); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9); return np.stack([s,s],1)
def clap():
    t=np.arange(int(.2*SR))/SR; s=rng.normal(0,1,len(t))*np.exp(-t*22); s=np.convolve(s,np.ones(6)/6,'same'); return np.stack([s,s],1)*.6
def hat():
    t=np.arange(int(.05*SR))/SR; s=np.diff(rng.normal(0,1,len(t)+1))*np.exp(-t*80); return np.stack([s,s*.8],1)*.25
def bass(f):
    t=np.arange(int(b*.9*SR))/SR; s=np.tanh(2*np.sin(2*np.pi*f*t))*np.exp(-t*3); return np.stack([s,s],1)*.35
bed=np.zeros((N,2),np.float32); notes=[55,55,65.4,49]
def bput(x,t,g):
    i=int(t*SR); j=min(N,i+len(x));
    if i<N: bed[i:j]+=x[:j-i]*g
k=0; t=0.0
while t<12.6:
    bput(kick(),t,.9); bput(bass(notes[(k//4)%4]),t,1)
    if k%2==1: bput(clap(),t,.7)
    bput(hat(),t+b/2,1); k+=1; t+=b
fade=np.ones(N); i0,i1=int(12.2*SR),int(12.75*SR); fade[i0:i1]=np.linspace(1,0,i1-i0); fade[i1:]=0
bed*=fade[:,None]
# دك البيت تحت الصوت
vo=[(0.35,"voice/t1.wav"),(3.65,"voice/t2.wav"),(7.3,"voice/t3.wav"),(10.55,"voice/t4.wav")]
env=np.ones(N)
for t0,p in vo:
    x=load(p); put(x,t0,1.25); i=int(t0*SR); env[i:i+len(x)]=0.45
env=np.convolve(env,np.ones(2400)/2400,'same')
mix+=bed*env[:,None]*0.55
S="sfx/"; sf=lambda n:load(S+n+".wav")
for t,n,g in [(0.1,"impact",.6),(1.6,"pop",.6),(2.6,"impact",.8),(3.3,"whoosh",.9),(3.6,"swipe",.5),(4.0,"pop",.5),
              (4.55,"riser2",.6),(5.15,"impact",1.0),(5.2,"sparkle",.5),(5.9,"whoosh-short",.6),(6.45,"whoosh-short",.6),
              (7.1,"glitch",.6),(7.3,"whoosh",.7),(8.15,"impact",.9),(8.4,"ding",.5),(8.85,"whoosh-short",.7),(9.3,"pop",.6),
              (9.75,"whoosh",.7),(10.0,"impact",.7),(10.45,"click",.6),(10.55,"click",.6),(10.7,"whoosh",.9),(11.1,"pop",.6),
              (12.3,"riser2",.5),(13.9,"pop",.5),(14.15,"pop",.5)]:
    put(sf(n),t,g)
put(load(S+"logo-voice.wav"),12.75,1.0)
pk=np.abs(mix).max(); mix=mix/pk*0.89
with wave.open("build/mix.wav","wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
print("ok peak",pk)
