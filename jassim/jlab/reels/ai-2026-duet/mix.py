import json,wave,numpy as np
SR=44100;TL=json.load(open('build/timeline.json'));N=int(SR*TL['total'])+SR
def rd(f):
    w=wave.open(f);a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(float)/32768;return a
voice=np.zeros(N);fx=np.zeros(N)
def add(buf,a,t,g):
    i=int(t*SR);j=min(N,i+len(a));buf[i:j]+=a[:j-i]*g
for l in TL['lines']:
    for f in l['files']:
        add(voice,rd(f'build/{f}.wav'),l['start']+(0.06 if f.endswith('s') and len(l['files'])>1 else 0),0.95 if len(l['files'])==1 else 0.75)
# whisper line louder slightly
for s in TL['sfx']: add(fx,rd(f"sfx/{s['n']}.wav"),s['t'],s['v']*0.55)
m=rd('sfx/music.wav')[:N];m=np.pad(m,(0,N-len(m)))
env=np.abs(voice);k=int(.15*SR);env=np.convolve(env,np.ones(k)/k,'same');duck=1-np.clip(env*6,0,.55)
# music fades in fast, dips at whistle freeze (3.0-3.6)
tt=np.arange(N)/SR;dip=np.where((tt>3.0)&(tt<3.6),.25,1.0)
mix=voice+fx+m*0.16*duck*dip
mix=mix[:int(SR*TL['total'])];mix/=max(1,np.abs(mix).max()/0.95)
w=wave.open('build/mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
