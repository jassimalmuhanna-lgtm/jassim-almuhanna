import numpy as np, wave
SR=44100
rng=np.random.default_rng(7)
def save(n,a):
    a=np.clip(a/ (np.abs(a).max()+1e-9)*0.9,-1,1)
    w=wave.open(f'sfx/{n}.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((a*32767).astype(np.int16).tobytes());w.close()
def t(d): return np.arange(int(SR*d))/SR
def lp(x,a):  # one-pole lowpass with per-sample coefficient
    y=np.zeros_like(x);s=0
    a=np.broadcast_to(a,x.shape)
    for i in range(len(x)): s+=a[i]*(x[i]-s);y[i]=s
    return y
# whoosh: noise with sweeping lowpass, bell-shaped envelope
d=.45;tt=t(d);n=rng.standard_normal(len(tt))
cut=0.02+0.35*np.sin(np.pi*tt/d)**2
env=np.sin(np.pi*tt/d)**1.5
w=lp(n,cut)-lp(lp(n,cut),0.01);save('whoosh',w*env)
# ding: bell partials
tt=t(1.6);b=sum(a*np.sin(2*np.pi*f*tt)*np.exp(-tt*k) for f,a,k in [(1318,1,3.2),(2637,.5,5),(3951,.25,7),(1975,.3,4)])
save('ding',b*(1-np.exp(-tt*400)))
# referee whistle: ~2.9kHz with fast FM trill
tt=t(.75);f=2900+120*np.sin(2*np.pi*38*tt);ph=2*np.cumsum(np.pi*f)/SR
env=np.minimum(1,tt/0.02)*np.minimum(1,(0.75-tt)/0.06)
save('whistle',(np.sin(ph)+.25*np.sin(2*ph)+.05*rng.standard_normal(len(tt)))*env)
# pop: quick pitch-drop blip
tt=t(.12);f=900*np.exp(-tt*25)+250;save('pop',np.sin(2*np.cumsum(np.pi*f)/SR)*np.exp(-tt*35))
# click (button)
tt=t(.06);save('click',(rng.standard_normal(len(tt))*np.exp(-tt*300)+np.sin(2*np.pi*1800*tt)*np.exp(-tt*120)))
# key tick
tt=t(.04);save('key',rng.standard_normal(len(tt))*np.exp(-tt*400)*.6+np.sin(2*np.pi*3500*tt)*np.exp(-tt*300)*.3)
# impact boom
tt=t(1.2);f=120*np.exp(-tt*4)+38;bm=np.sin(2*np.cumsum(np.pi*f)/SR)*np.exp(-tt*3.5)+lp(rng.standard_normal(len(tt)),0.08)*np.exp(-tt*9)*.8;save('boom',bm)
# glass/lock break: bright noise burst + metallic partials
tt=t(.9);g=lp(rng.standard_normal(len(tt)),0.9)-lp(rng.standard_normal(len(tt)),0.2)
g=g*np.exp(-tt*7)+sum(np.sin(2*np.pi*f*tt)*np.exp(-tt*k)*.3 for f,k in[(3200,9),(4700,12),(6100,15),(2400,8)]);save('break',g)
# riser (tension)
tt=t(1.4);f=200+1200*(tt/1.4)**2;r=np.sin(2*np.cumsum(np.pi*f)/SR)*.4+lp(rng.standard_normal(len(tt)),0.05+0.4*tt/1.4)
save('riser',r*(tt/1.4)**2)
# freeze/record-scratch-ish stop
tt=t(.35);f=900*np.exp(-tt*9)+60;save('stop',np.sign(np.sin(2*np.cumsum(np.pi*f)/SR))*np.exp(-tt*6)*.5)
# fly (swish up)
tt=t(.6);f=400+1800*tt/.6;save('fly',np.sin(2*np.cumsum(np.pi*f)/SR)*np.sin(np.pi*tt/.6)*.4+lp(rng.standard_normal(len(tt)),0.3)*np.sin(np.pi*tt/.6)*.5)
print('ok')
