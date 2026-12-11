"""Night reel: calm voice + music-box lullaby + night sound effects -> out/mix.wav"""
import json, wave, numpy as np, subprocess
SR = 48000
d = json.load(open('cues.json')); T = d['total']; N = int(T*SR)+SR; C = {c['id']: c for c in d['cues']}; END = d['endcard']
def ht(i):
    c = C[i]; k = max(0, c['text'].find(c['hero'])); return c['start']+(c['end']-c['start'])*(k/len(c['text']))*0.9
def rd(p):
    x = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','s16le','-'], capture_output=True).stdout
    return np.frombuffer(x, np.int16)/32768
out = np.zeros(N)
def put(x, t, g=1.0, maxlen=None, fade=0.15):
    if maxlen: x = x[:int(maxlen*SR)].copy(); n = int(fade*SR); x[-n:] *= np.linspace(1,0,n)
    i = int(max(0,t)*SR); out[i:i+len(x)] += x[:max(0,N-i)]*g
for c in d['cues']: put(rd(f"voice_trim/{c['id']}.wav"), c['start'], 1.0)
# music box lullaby (3/4), soft; brighter once the lamp is on
def bell(f, dur=1.6):
    t = np.arange(int(dur*SR))/SR
    return (np.sin(2*np.pi*f*t)+0.4*np.sin(2*np.pi*2.76*f*t)*np.exp(-t*6)+0.2*np.sin(2*np.pi*5.4*f*t)*np.exp(-t*12))*np.exp(-t*3.2)
mel = [659.3,587.3,523.3, 587.3,659.3,659.3, 587.3,523.3,493.9, 523.3,392.0,392.0, 440.0,523.3,659.3, 587.3,523.3,587.3, 659.3,587.3,523.3, 523.3,523.3,523.3]
bass = [130.8,196.0,174.6,130.8,110.0,174.6,130.8,196.0]
beat = 0.42; mb = np.zeros(N)
for i in range(int(T/beat)):
    t0 = i*beat; f = mel[i % len(mel)]; b = bell(f); s = int(t0*SR); mb[s:s+len(b)] += b[:max(0,N-s)]*0.5
    if i % 3 == 0:
        bb = bell(bass[(i//3) % len(bass)], 2.0); mb[s:s+len(bb)] += bb[:max(0,N-s)]*0.35
tt = np.arange(N)/SR; on = np.zeros(N)
for c in d['cues']: on[int(c['start']*SR):int(c['end']*SR)] = 1
duck = np.convolve(on, np.ones(6000)/6000, 'same')
mb *= np.clip(tt/0.3,0,1)*np.clip((T-tt)/1.0,0,1)*(0.11-0.05*duck)*np.where(tt > C['v5']['start'], 1.35, 1.0)
out += mb
S = lambda n: rd(f'sfx/{n}.wav')
put(S('crickets'), 0, 0.12, C['v5']['start']-0.1, 0.8)            # night air until the lamp
for j in range(int(C['v2']['start']/0.5)): put(S('clock_mechanical'), 0.05+j*0.5, 0.22)   # clock ticks
put(S('car_door_slam'), 1.15, 0.35)                                 # car stops, door shuts softly
put(S('door_opening'), C['v2']['start']-0.1, 0.35, 1.4, 0.4)       # house door opens
put(S('swipe_hand'), ht('v2'), 0.45)                                # "تبدلينهم" flips
put(S('cloth_rustle'), C['v3']['start']+0.2, 0.4)                   # the pajamas on the rack
put(S('like_twinkle'), ht('v3')+0.15, 0.5)                          # "جهزي" ✓
put(S('shh'), ht('v4')+0.05, 0.3, 1.0, 0.3)                         # "يصحون" shh
put(S('owl_hoot'), C['v4']['start']+0.1, 0.18)
put(S('switch_lamp'), C['v5']['start']-0.3, 0.5)                    # lamp on → warm ending
for j in range(5): put(S('pop_mouth'), C['v5']['start']+1.95+j*0.16, 0.3)   # kids pop in
put(S('swipe_hand'), C['v5']['start']+(C['v5']['end']-C['v5']['start'])*0.45*0.95-0.05, 0.5)  # "بثواني" zips in
put(S('purchase_chime'), END+0.05, 0.35)
out = out[:int(T*SR)]; out /= max(1, np.abs(out).max()/0.92)
with wave.open('out/mix.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok', round(T,2))
