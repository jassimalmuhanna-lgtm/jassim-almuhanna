import numpy as np,wave,subprocess
SR=44100;D=33.2;N=int(SR*D)
def rd(f):
    b=subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(SR),'-f','s16le','-'],capture_output=True).stdout
    return np.frombuffer(b,np.int16).astype(float)/32768
V={'1':.35,'2':3.85,'3':7.9,'4':11.2,'5':13.75,'6':19.05,'7a':22.3,'7b':23.5,'7c':26.3,'8':29.0}
vo=np.zeros(N);fx=np.zeros((N,2))
def add(b,a,t):
    i=int(t*SR);n=min(len(a),N-i)
    if n>0:b[i:i+n]+=a[:n]
for k,t in V.items(): add(vo,rd(f'v/{k}.wav'),t)
S={}
def s(n,t,g,pan=0):
    if n not in S:S[n]=rd(f'sfx/{n}.wav')
    a=S[n]*g;add(fx,np.stack([a*(1-max(0,pan)),a*(1+min(0,pan))],1),t)
E=[('whoosh',.0,.5,-.5),('whoosh',.25,.45,.5),('whoosh',.55,.3),('pop',1.44,.45),('whoosh',2.2,.35),('boom',2.86,.4),('fly',3.35,.5),
('whoosh',3.72,.45),('pop',3.95,.4),('pop',5.98,.5),('ding',6.78,.4),('boom',6.84,.35),
('whoosh',7.7,.45,.4),('whoosh',8.05,.4,.4),('stop',9.72,.5),('boom',9.8,.45),('pop',10.3,.4),('ding',10.05,.22),
('stop',11.38,.4),('boom',11.44,.4),('pop',12.5,.6),('ding',12.55,.35),('whoosh',12.6,.3),
('whoosh',13.62,.4),('whoosh',13.85,.45,.6),('whoosh',15.45,.45,-.6),('pop',15.75,.35),('whoosh',16.3,.4,.6),('whoosh',17.08,.45,.6),('click',18.0,.6),('ding',18.12,.4),
('whoosh',18.9,.4),*[('pop',19.03+i*.07,.3,(i%2)*1.2-.6) for i in range(6)],('boom',20.4,.35),('riser',20.95,.5),('whoosh',21.65,.5,.7),
('whoosh',22.14,.6,-.7),('boom',22.36,.75),('boom',22.78,.5),
('whoosh',23.38,.4),('pop',23.72,.45),*[('click',a,.55) for a in(24.0,24.32,24.64,24.96,25.28,25.6)],('ding',25.62,.3),
('whoosh',26.15,.4),('ding',26.45,.4),('boom',26.42,.45),('boom',27.72,.45),('boom',28.02,.5),('break',28.26,.65),
('whoosh',28.88,.45),('pop',29.12,.4),('pop',29.57,.4),('pop',30.02,.4),('whoosh',30.4,.35,.6),*[('key',30.7+i*.06,.4) for i in range(12)],('fly',31.75,.35),('ding',32.1,.4)]
for e in E:s(*e)
# phone feed ticks slow into the brake
for t in np.arange(8.4,9.7,.2):s('click',t,.25)
m=rd('sfx/music.wav')[:N];tt=np.arange(N)/SR
k=int(.12*SR);env=np.convolve(np.abs(vo),np.ones(k)/k,'same');duck=1-np.clip(env*7,0,.6)
hole=np.interp(tt,[0,11.36,11.4,12.5,12.52,21.9,22.0,22.34,22.36,D-.7,D],[1,1,.1,.1,1,1,.12,.12,1.15,1.15,0])
mus=m*.42*duck*hole
x=vo[:,None]*.95+fx*.42+mus[:,None]
x=np.tanh(x*1.05)
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(x,-1,1)*32000).astype(np.int16).tobytes());w.close()
r=lambda a:20*np.log10(np.sqrt((a**2).mean())+1e-9)
print('vo',r(vo),'fx',r(fx*.42),'mus',r(mus))
