import wave,numpy as np,subprocess
SR=48000; FPS=24
def rd(p):
    r=subprocess.run(f'ffmpeg -v error -i {p} -f f32le -ac 2 -ar {SR} -'.split(),capture_output=True).stdout
    return np.frombuffer(r,'<f4').reshape(-1,2).copy()
A,B,C,H=38,12,240,40; T=lambda f:int(f/FPS*SR); mix=np.zeros((T(A+B+C+H),2),'f4')
def add(x,f,g):
    i=T(f); n=min(len(x),len(mix)-i); mix[i:i+n]+=x[:n]*g
o=rd('src.wav')
def fade(x,a,b):
    x=x.copy();a=int(a*SR);b=int(b*SR); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; return x
add(fade(o[T(125):T(163)],.02,.08),0,.7)
add(fade(o[T(0):T(160)][::-1][::3][:T(B)],.02,.05)*1.0,A,.5)
add(fade(o[:T(240)],.02,.35),A+B,1.)
s={k:rd(f'sfx/{k}.wav') for k in 'impact pop glitch whoosh whoosh-short click sparkle ding swipe riser'.split()}
b=A+B
for k,f,g in [('pop',0,.35),('impact',13,.55),('glitch',A,.35),('whoosh',A-2,.5),('pop',b+1,.3),('pop',b+44,.4),('pop',b+49,.4),('swipe',b+118,.3),('click',b+195,.6),('click',b+198,.5),('sparkle',b+198,.35),('impact',b+199,.3),('pop',b+240,.45),('ding',b+247,.3)]: add(s[k],f,g)
print('peak',abs(mix).max()); mix/=max(1,abs(mix).max()/.95)
w=wave.open('mix.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype('<i2').tobytes());w.close()
