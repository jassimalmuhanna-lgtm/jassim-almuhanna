import numpy as np, wave
SR=44100;BPM=124;beat=60/BPM;L=46
N=int(SR*L);out=np.zeros(N);rng=np.random.default_rng(3)
def add(sig,at):
    i=int(at*SR);j=min(N,i+len(sig));out[i:j]+=sig[:j-i]
def t(d):return np.arange(int(SR*d))/SR
tk=t(.35);kick=np.sin(2*np.cumsum(np.pi*(50+120*np.exp(-tk*30)))/SR)*np.exp(-tk*8)
th=t(.05);hat=np.diff(rng.standard_normal(len(th)+1))*np.exp(-th*90)*.12
ts=t(.2);snare=(rng.standard_normal(len(ts))*.5+np.sin(2*np.pi*190*ts))*np.exp(-ts*18)*.35
notes=[57,60,64,67, 57,60,64,69, 53,57,60,64, 55,59,62,67]  # Am F G
def saw(f,d):
    tt=t(d);x=2*((tt*f)%1)-1;return x*np.exp(-tt*9)*.12
nb=int(L/beat)
for b in range(nb):
    at=b*beat
    add(kick,at);add(hat,at+beat/2);add(hat*.6,at+beat*.75)
    if b%2==1:add(snare,at)
    bar=(b//4)%4
    root=[45,41,43,40][bar];add(np.sin(2*np.pi*440*2**((root-69)/12)*t(beat*.9))*np.exp(-t(beat*.9)*3)*.35,at)
    for k in range(4):
        n=notes[bar*4+k];add(saw(440*2**((n+12-69)/12),beat/4*.9),at+k*beat/4)
out/=np.abs(out).max();out*=.9
w=wave.open('sfx/music.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((out*32767).astype(np.int16).tobytes());w.close();print('ok')
