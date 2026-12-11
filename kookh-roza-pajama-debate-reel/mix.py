"""Voice lines at their cues + soft marimba bed + small pops on each moving word -> out/mix.wav"""
import json, wave, numpy as np
SR = 48000
d = json.load(open('cues.json')); T = d['total']; N = int(T * SR) + SR
out = np.zeros(N)
def rd(p):
    w = wave.open(p); x = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; return x
for c in d['cues']:
    x = rd(f"voice_trim/{c['id']}.wav"); i = int(c['start'] * SR); out[i:i + len(x)] += x * 0.95
# marimba bed: I–V–vi–IV, 104 bpm, soft
def note(f, dur=0.6):
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2*np.pi*f*t) + 0.35*np.sin(2*np.pi*4*f*t)*np.exp(-t*18)) * np.exp(-t*5.5)
bed = np.zeros(N); beat = 60 / 104
chords = [[261.6, 329.6, 392.0], [196.0, 246.9, 293.7], [220.0, 261.6, 329.6], [174.6, 220.0, 261.6]]
k = 0; t = 0.0
while t < T - 0.5:
    ch = chords[(k // 8) % 4]; f = ch[[0, 1, 2, 1, 2, 1, 0, 2][k % 8]] * (2 if k % 4 == 3 else 1)
    n = note(f); i = int(t * SR); bed[i:i + len(n)] += n[:max(0, N - i)] * (0.9 if k % 2 == 0 else 0.6)
    k += 1; t += beat / 2
env = np.ones(N); tt = np.arange(N) / SR
env *= np.clip(tt / 0.4, 0, 1) * np.clip((T - tt) / 1.2, 0, 1)
voice_on = np.zeros(N)
for c in d['cues']: voice_on[int(c['start']*SR):int(c['end']*SR)] = 1
duck = np.convolve(voice_on, np.ones(4800) / 4800, 'same')
bed *= env * (0.10 - 0.05 * duck); bed[int(d['endcard']*SR):] *= 1.6
out += bed
# pop on each scene start (moving word), plus a chime on the end card
def pop(f0=900):
    t = np.arange(int(0.12 * SR)) / SR; return np.sin(2*np.pi*(f0 - 500*t/0.12)*t) * np.exp(-t*40) * 0.18
for c in d['cues']:
    i = int(c['start'] * SR); p = pop(); out[i:i+len(p)] += p
i = int(d['endcard'] * SR)
for j, f in enumerate([523.3, 659.3, 784.0, 1046.5]):
    n = note(f, 1.2) * 0.12; s = i + int(j * 0.09 * SR); out[s:s+len(n)] += n
out = out[:int(T * SR)]; out /= max(1, np.abs(out).max() / 0.92)
with wave.open('out/mix.wav', 'wb') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype(np.int16).tobytes())
print('mix', round(T, 2), 's')
