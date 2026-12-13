import numpy as np, wave
SR=44100
def save(n,x):
  x=np.clip(x/ (np.abs(x).max()+1e-9)*0.9,-1,1)
  w=wave.open(f'sfx/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
t=lambda d:np.arange(int(SR*d))/SR
rng=np.random.default_rng(1)
def env(d,a,r): 
  tt=t(d); return np.minimum(tt/a,1)*np.exp(-tt/r)
def lp(x,k): return np.convolve(x,np.ones(k)/k,'same')
# whoosh: filtered noise swell
d=0.45;n=rng.standard_normal(len(t(d)));e=np.sin(np.pi*t(d)/d)**2
wh=lp(n,6)*e; wh=wh-lp(wh,40)*0.5; save('whoosh',wh)
# pop
tt=t(0.12);save('pop',np.sin(2*np.pi*(900-5000*tt)*tt)*np.exp(-tt*40))
# ding (score)
tt=t(0.9);save('ding',(np.sin(2*np.pi*1318*tt)+0.6*np.sin(2*np.pi*1976*tt)+0.3*np.sin(2*np.pi*2637*tt))*np.exp(-tt*5))
# lock click: two clicks + metal
tt=t(0.3);c=np.zeros_like(tt)
for s0 in [0,0.07]:
  i=int(s0*SR);k=t(0.04);c[i:i+len(k)]+=rng.standard_normal(len(k))*np.exp(-k*150)+np.sin(2*np.pi*3200*k)*np.exp(-k*90)
save('lock',c)
# fire: crackle + rumble
d=0.8;tt=t(d);x=lp(rng.standard_normal(len(tt)),30)*3
cr=(rng.random(len(tt))>0.9985)*rng.standard_normal(len(tt))*8
x=(x+lp(cr,3))*np.minimum(tt/0.05,1)*np.exp(-tt*2.5);save('fire',x)
# glitch (scramble)
d=0.8;tt=t(d);sq=np.sign(np.sin(2*np.pi*(200+800*rng.random(len(tt))//1)*tt));g=sq*((tt*20).astype(int)%2)*np.exp(-tt*4);save('glitch',g+0.3*rng.standard_normal(len(tt))*np.exp(-tt*6))
# tremble: wobbly low buzz
d=0.9;tt=t(d);save('tremble',np.sin(2*np.pi*140*tt+3*np.sin(2*np.pi*14*tt))*np.sin(2*np.pi*14*tt)**2*np.exp(-tt*1.5)+0.4*np.sin(2*np.pi*95*tt)*np.exp(-tt*2))
# rise (fly up)
d=0.5;tt=t(d);save('rise',np.sin(2*np.pi*(300*tt+1400*tt**2))*np.sin(np.pi*tt/d)+0.3*lp(rng.standard_normal(len(tt)),4)*tt/d)
# boom (zoom in)
d=1.0;tt=t(d);save('boom',np.sin(2*np.pi*(90-40*tt)*tt)*np.exp(-tt*4)+0.5*lp(rng.standard_normal(len(tt)),20)*np.exp(-tt*8))
# tick for score flip
tt=t(0.05);save('tick',rng.standard_normal(len(tt))*np.exp(-tt*120))
# music bed: 120bpm simple beat + bass, 30s
d=30;tt=t(d);m=np.zeros_like(tt);beat=0.5
for b in range(int(d/beat)):
  s=int(b*beat*SR);k=t(0.25)
  if b%2==0: m[s:s+len(k)]+=np.sin(2*np.pi*(120*np.exp(-k*20)+50)*k)*np.exp(-k*14)*1.2
  else: kk=t(0.15);m[s:s+len(kk)]+=lp(rng.standard_normal(len(kk)),2)*np.exp(-kk*30)*0.5
  hs=int((b*beat+beat/2)*SR);h=t(0.05);m[hs:hs+len(h)]+=rng.standard_normal(len(h))*np.exp(-h*90)*0.25
  notes=[55,55,65.4,49]; f=notes[(b//8)%4]; bs=t(beat*0.9)
  m[s:s+len(bs)]+=np.sin(2*np.pi*f*bs)*np.exp(-bs*3)*0.5*(b%2==0)
save('music',m)
