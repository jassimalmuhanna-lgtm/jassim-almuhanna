"""صوت ستوري: بيت حماسي بالكود + مؤثرات. usage: mix.py out.wav dur "t:name:gain,..." [logo_voice_at]"""
import numpy as np, wave, subprocess, sys
SR=48000; out,dur,ev=sys.argv[1],float(sys.argv[2]),sys.argv[3]; lv=float(sys.argv[4]) if len(sys.argv)>4 else None
N=int(SR*dur); mix=np.zeros((N,2),np.float32); rng=np.random.default_rng(3)
def load(p):
    raw=subprocess.run(["ffmpeg","-loglevel","error","-i",p,"-ar",str(SR),"-ac","2","-f","s16le","-"],capture_output=True).stdout
    return np.frombuffer(raw,np.int16).reshape(-1,2).astype(np.float32)/32768
def put(x,t,g):
    i=int(t*SR); j=min(N,i+len(x))
    if i<N: mix[i:j]+=x[:j-i]*g
b=60/124
def kick():
    t=np.arange(int(.35*SR))/SR; s=np.sin(2*np.pi*np.cumsum(50+90*np.exp(-t*30))/SR)*np.exp(-t*9); return np.stack([s,s],1)
def clap():
    t=np.arange(int(.2*SR))/SR; s=np.convolve(rng.normal(0,1,len(t))*np.exp(-t*22),np.ones(6)/6,'same'); return np.stack([s,s],1)*.6
def hat():
    t=np.arange(int(.05*SR))/SR; s=np.diff(rng.normal(0,1,len(t)+1))*np.exp(-t*80); return np.stack([s,s*.8],1)*.25
def bass(f):
    t=np.arange(int(b*.9*SR))/SR; s=np.tanh(2*np.sin(2*np.pi*f*t))*np.exp(-t*3); return np.stack([s,s],1)*.35
start=lv+2.9 if lv is not None else 0.0
k=0; t=start; notes=[55,55,65.4,49]
while t<dur-0.2:
    put(kick(),t,.5); put(bass(notes[(k//4)%4]),t,.55)
    if k%2: put(clap(),t,.4)
    put(hat(),t+b/2,.6); k+=1; t+=b
S="../../projects/student-einstein/sfx/"
for e in ev.split(","):
    tt,n,g=e.split(":"); put(load(S+n+".wav"),float(tt),float(g))
if lv is not None: put(load(S+"logo-voice.wav"),lv,1.0)
f=np.ones(N); m=int(.4*SR); f[-m:]=np.linspace(1,0,m); mix*=f[:,None]
mix=mix/np.abs(mix).max()*.85
with wave.open(out,"wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix*32767).astype(np.int16).tobytes())
