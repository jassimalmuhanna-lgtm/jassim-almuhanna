import json,os,subprocess,numpy as np,wave,sys
SR=48000;K=os.path.expanduser('~/.cache/sfx-kit/');S={x['id']:x for x in json.load(open(K+'sounds.json'))['sounds']}
def load(p,af='anull'):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-af',af,'-ac','2','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
N=SR*25;fx=np.zeros((N,2),np.float32);vo=np.zeros((N,2),np.float32)
def put(b,a,t,g):
    i=int(t*SR)
    if i<0:a=a[-i:];i=0
    a=a[:N-i];b[i:i+len(a)]+=a*10**(g/20)
def s(t,n,g=-6):
    x=S[n];put(fx,load(K+x['file']),t-x['sync']['at'],g)
# scene 1
s(.15,'pop-medium-in',-8);s(.47,'impact-light-firm',-7);s(.62,'phone-vibrate-table',-1);s(.62,'phone-ring-modern',-5);s(.82,'pop-small-in',-12)
s(1.32,'whoosh-fast-hard',-5);[s(1.47+i*.07,'notification-message-in-clear' if i%3==0 else 'pop-small-in',-9) for i in range(6)];s(1.5,'notification-failure-thud',-5)
s(1.97,'boom-hit-strong',-7);s(2.0,'whoosh-fast-medium',-7)
# scene 2
s(3.45,'whoosh-fast-hard',-5);s(3.6,'pop-medium-in',-9);s(4.68,'mechanical-latch-light',-6)
s(5.22,'move-zoom-in',-5);s(5.45,'pop-medium-in',-9);s(6.08,'click-tap-firm',-3);s(6.33,'swipe-medium-soft',-6);s(6.42,'tone-step-1',-12)
s(7.0,'click-tap-firm',-3);s(7.27,'swipe-medium-soft',-6);s(7.35,'tone-step-2',-12);s(8.1,'click-toggle-on-firm',-2);s(8.45,'swipe-medium-soft',-6);s(8.5,'tone-step-3',-12)
s(8.65,'digital-scan-subtle',-6);s(9.25,'mechanical-lock-heavy',-2);s(9.32,'notification-success-chime',-8);s(10.0,'faller-1s-soft',-12);s(10.0,'whoosh-medium-soft',-6)
s(10.35,'pop-medium-in',-10);s(11.08,'swish-medium',-10)
s(12.33,'whoosh-medium-medium',-6);s(12.35,'move-spin',-9);s(12.82,'click-toggle-on-firm',-2);s(13.32,'click-tap-firm',-3);s(13.38,'notification-message-out-clear',-5);s(13.85,'pop-large-in',-7);s(14.4,'appear-dissolve',-2);s(14.5,'appear-poof',-3)
# scene 3
s(15.33,'whoosh-medium-soft',-5);s(16.62,'pop-medium-in',-9);s(16.88,'mechanical-lock-light',-4)
s(18.1,'mechanical-shutter-heavy',-3);s(18.12,'impact-medium-firm',-7);s(18.45,'mechanical-lock-heavy',-1);s(18.65,'swish-medium',-7);s(18.88,'writing-marker-tick',-4);s(19.05,'swish-medium',-7);s(19.28,'writing-marker-tick',-4);s(19.45,'click-tap-firm',-4);s(19.5,'digital-denied',-7)
s(20.4,'mechanical-shutter-light',-3);s(20.65,'pop-medium-in',-10);s(20.95,'impact-light-firm',-8)
[s(t,'pop-medium-bubble',-6) for t in (22.05,22.3,22.55)];s(23.25,'swish-medium',-9);s(23.35,'pop-medium-in',-7);s(24.05,'click-tap-firm',-2);s(24.12,'notification-success-pluck',-8)
# quiet room tone, not music
r=np.random.default_rng(1).normal(0,1,(N,2)).astype(np.float32);f=np.fft.rfft(r,axis=0);h=np.fft.rfftfreq(N,1/SR);f*=(1/(1+(h/180)**2))[:,None];r=np.fft.irfft(f,N,axis=0).astype(np.float32);r/=np.abs(r).max();fx+=r*.012
V='highpass=f=80,loudnorm=I=-16:TP=-2:LRA=7'
def v(n,a,b,at,g=0):
    x=load(f'v/{n}.wav',f'atrim={a}:{b},asetpts=N/SR/TB,{V},afade=t=in:d=0.015');k=int(.02*SR);x[-k:]*=np.linspace(1,0,k)[:,None];put(vo,x,at,g)
M1,A,B=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
v('chat_m',1.55,2.4,0.0,-9)
v(M1,A,B,1.97,2)
# lip clips: speech file t0=.20 placed at lip .25 ; A starts lip .1 at 3.4 ; B starts lip 2.0 at 10.1
v('s1',.2,1.95,3.4-.1+.25);v('s1',1.96,3.95,10.1-2.0+.25+1.76)
v('m2',.18,2.2,15.2+.25);v('s2b',.2,1.15,20.3+.25,1)
e=np.abs(vo).max(1);w=int(.05*SR);e=np.convolve(e,np.ones(w)/w,'same');duck=1-np.clip(e/.08,0,1)*.45
m=vo+fx*duck[:,None]*.8;m=np.clip(m*.9,-1,1)
o=wave.open('mix.wav','wb');o.setnchannels(2);o.setsampwidth(2);o.setframerate(SR);o.writeframes((m*32767).astype('<i2').tobytes());o.close()
