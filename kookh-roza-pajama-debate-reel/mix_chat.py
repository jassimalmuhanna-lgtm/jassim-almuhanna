"""Chat reel: voices + soft marimba bed + sound effects on every message and moving word -> out/mix_chat.wav"""
import json, wave, numpy as np, subprocess
SR = 48000
d = json.load(open('cues.json')); T = d['total']; N = int(T * SR) + SR; C = {c['id']: c for c in d['cues']}
HERO = {'l01':'قسم','l02':'بيجامة','l03':'طلعة','l04':'ينام','l05':'يطلع','l06':'يتمدد','l07':'تلمع','l08':'بيجامة','l09':'طقم',
        'l10':'سعره','l11':'بس','l12':'بالليل','l13':'الصبح','l14':'الكومنت'}
def ht(i):
    c = C[i]; k = max(0, c['text'].find(HERO[i])); return c['start'] + (c['end'] - c['start']) * (k / len(c['text'])) * 0.9
def rd(p):
    x = subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','s16le','-'], capture_output=True).stdout
    return np.frombuffer(x, np.int16) / 32768
out = np.zeros(N)
def put(x, t, g=1.0, maxlen=None, fade=0.15):
    if maxlen: x = x[:int(maxlen*SR)].copy(); n=int(fade*SR); x[-n:] *= np.linspace(1,0,n)
    i = int(max(0,t) * SR); out[i:i+len(x)] += x[:max(0,N-i)] * g
for c in d['cues']: put(rd(f"voice_trim/{c['id']}.wav"), c['start'], 0.95)
# soft marimba bed, ducked under the voices
def note(f, dur=0.6):
    t = np.arange(int(dur*SR))/SR; return (np.sin(2*np.pi*f*t)+0.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*18))*np.exp(-t*5.5)
bed = np.zeros(N); beat = 60/104; ch = [[261.6,329.6,392.0],[196.0,246.9,293.7],[220.0,261.6,329.6],[174.6,220.0,261.6]]
k = 0; t = 0.0
while t < T-0.5:
    c3 = ch[(k//8)%4]; f = c3[[0,1,2,1,2,1,0,2][k%8]]*(2 if k%4==3 else 1); n = note(f); i = int(t*SR)
    bed[i:i+len(n)] += n[:max(0,N-i)]*(0.9 if k%2==0 else 0.6); k += 1; t += beat/2
tt = np.arange(N)/SR; on = np.zeros(N)
for c in d['cues']: on[int(c['start']*SR):int(c['end']*SR)] = 1
duck = np.convolve(on, np.ones(4800)/4800, 'same')
bed *= np.clip(tt/0.4,0,1)*np.clip((T-tt)/1.2,0,1)*(0.075-0.035*duck); bed[int(d['endcard']*SR):] *= 1.7
out += bed
S = lambda n: rd(f'sfx/{n}.wav')
put(S('notify_motif'), 0.0, 0.45)                                   # hook: group notification
put(S('cloth_tear'), ht('l01')-0.05, 0.55, 0.7)                    # "قسم" tears in two
for c in d['cues'][1:]:                                            # every message lands
    put(S('send_lift' if c['team']=='home' else 'receive_drop'), c['start']-0.03, 0.5)
put(S('snore_person'), ht('l02')+0.1, 0.3, 0.9)                    # بيجامة: sleepy
put(S('pop_mouth'), ht('l03'), 0.6)                                # طلعة: pop
put(S('snore_person'), ht('l04')+0.15, 0.35, 1.3)                  # ينام
put(S('swipe_hand'), ht('l05')-0.05, 0.8)                          # يطلع: whoosh up
put(S('toy_squeak'), ht('l06'), 0.5)                               # يتمدد: stretchy squeak
put(S('camera_shutter'), ht('l07'), 0.6); put(S('like_twinkle'), ht('l07')+0.1, 0.5)  # تلمع
put(S('ball_bounce'), ht('l08'), 0.6); put(S('ball_bounce'), ht('l09'), 0.6)          # بيجامة! طقم!
put(S('toy_squeak'), ht('l10')+0.05, 0.25)                         # سعره؟ wobble
put(S('cash_register_open'), ht('l11')-0.1, 0.5, 1.3)              # بس! price
put(S('owl_hoot'), ht('l12')+0.1, 0.45)                            # بالليل
put(S('rooster_crow'), ht('l13'), 0.35, 1.2, 0.4)                  # الصبح
for j in range(7): put(S('keyboard_mechanical'), C['l14']['start']+0.45+j*0.25, 0.3)  # poll votes
put(S('purchase_chime'), d['endcard']+0.05, 0.4)                   # end card
out = out[:int(T*SR)]; out /= max(1, np.abs(out).max()/0.92)
with wave.open('out/mix_chat.wav','wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
print('ok', round(T,2))
