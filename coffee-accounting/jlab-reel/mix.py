# Original synthesized music + SFX + Gemini voice -> out/mix.wav (48 kHz stereo). Free, no samples.
import json, os, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__))
TM = json.load(open(os.path.join(HERE, 'timing.json')))
SR = 48000; DUR = TM['dur']; N = int(DUR * SR); rng = np.random.default_rng(5)
L = {l['id']: l for l in TM['lines']}; S = lambda i: L[i]['start']
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
def env(d, a, r): t = T(d); return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
mus = np.zeros((N, 2)); sfx = np.zeros((N, 2))
def add(buf, x, t, pan=0.0, g=1.0):
    i = int(t * SR);
    if i >= N or i < 0: return
    x = x[:N - i] * g
    buf[i:i + len(x), 0] += x * (1 - pan) ** .5 if pan > 0 else x
    buf[i:i + len(x), 1] += x * (1 + pan) ** .5 if pan < 0 else x

tB = S('l3') - .35          # wipe into the solution
# ---------- problem: clock tick + low tense drone ----------
for k in range(int(tB / .5)):
    t = .2 + k * .5; d = .03
    add(mus, filt(rng.standard_normal(int(d * SR)), 'highpass', 2500) * env(d, .001, .008) * .25, t, .3 if k % 2 else -.3)
dr = T(tB + .4); drone = (np.sin(2 * np.pi * 55 * dr) + .5 * np.sin(2 * np.pi * 58.3 * dr)) * .05 * np.minimum(1, dr / 1.5) * np.clip((tB + .4 - dr) / .4, 0, 1)
add(mus, drone, 0)

# ---------- solution: 112 bpm groove ----------
bpm = 112; b = 60 / bpm; t0 = tB + .1
tEnd = DUR - .8
chords = [[48, 55, 64, 67], [43, 55, 62, 71], [45, 57, 64, 72], [41, 57, 65, 69]]  # C G Am F
def kick():
    t = T(.35); f = 50 + 90 * np.exp(-t / .03); return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(.35, .002, .12) * .9
def clap():
    d = .18; x = filt(rng.standard_normal(int(d * SR)), 'bandpass', [900, 4000]) * env(d, .002, .05); return x * .35
def hat(o=False):
    d = .25 if o else .05; return filt(rng.standard_normal(int(d * SR)), 'highpass', 7000) * env(d, .001, .09 if o else .015) * .18
def pad(ns, d):
    t = T(d); x = sum(np.sin(2 * np.pi * mtof(n) * t) + .3 * np.sin(2 * np.pi * mtof(n) * 2.003 * t) for n in ns)
    return filt(x, 'lowpass', 1500) * np.minimum(1, t / .25) * np.clip((d - t) / .3, 0, 1) * .045
def pluck(n, d=.4):
    t = T(d); f = mtof(n); x = (np.sin(2 * np.pi * f * t) + .4 * np.sin(4 * np.pi * f * t)) * env(d, .002, .12); return x * .09
def bass(n, d):
    t = T(d); f = mtof(n - 12); x = np.tanh(2.2 * np.sin(2 * np.pi * f * t)) * env(d, .005, .5); return filt(x, 'lowpass', 500) * .22
beat = 0; t = t0
while t < tEnd:
    bar, bi = divmod(beat, 4); ch = chords[bar % 4]
    if bi == 0: add(mus, pad(ch, 4 * b), t);
    add(mus, kick(), t, 0, .9)
    if bi in (1, 3): add(mus, clap(), t, 0, 1)
    add(mus, hat(), t, .2); add(mus, hat(bi == 3), t + b / 2, -.2)
    add(mus, bass(ch[0], b * .9), t)
    add(mus, pluck(ch[(beat * 2) % 4] + 12), t + b / 2, -.3 if beat % 2 else .3)
    beat += 1; t = t0 + beat * b
# final ring
add(mus, pad([48, 55, 64, 67, 72], 2.5) * 1.6, tEnd)
fo = np.clip((DUR - T(DUR)) / .5, 0, 1); mus *= fo[:, None]

# ---------- sfx ----------
def whoosh(d=.45):
    n = rng.standard_normal(int(d * SR)); t = T(d)
    x = filt(n, 'bandpass', [400, 5000]) * np.sin(np.pi * t / d) ** 2; return x * .22
def pop(f=1200):
    d = .09; t = T(d); return np.sin(2 * np.pi * f * (1 + 2 * np.exp(-t / .01)) * t) * env(d, .001, .025) * .22
def thud():
    d = .5; t = T(d); x = np.sin(2 * np.pi * (60 + 80 * np.exp(-t / .02)) * t) * env(d, .001, .15)
    return x * .8 + filt(rng.standard_normal(len(t)), 'lowpass', 2500) * env(d, .001, .03) * .5
def click(): d = .03; return filt(rng.standard_normal(int(d * SR)), 'bandpass', [1500, 6000]) * env(d, .0005, .006) * .3
def drop(): d = .3; t = T(d); return np.sin(2 * np.pi * (220 * np.exp(-t / .2)) * t) * env(d, .002, .08) * .35
s1, s2, s3 = S('l1'), S('l2'), S('l3')
for dt in (0, .85, 1.7): add(sfx, drop(), s1 + dt + .25)
add(sfx, whoosh(.5), s1 + 2.4, -.4)
for dt in (.55, 1.35, 2.35): add(sfx, pop(700), s2 + dt)
add(sfx, whoosh(.6) * 1.4, tB - .15)
add(sfx, whoosh(.7), s3 + 2.3)  # phone rises
for i, sid in enumerate(['l5', 'l6', 'l7', 'l8', 'l9', 'l10']): add(sfx, whoosh(.35), S(sid) - .2, .3 if i % 2 else -.3)
for c in range(4): add(sfx, click(), S('l4') + 1.6 + c * .16)
H = [(S('l4') + 1.5, 1000)] + [(S('l5') + .35 + i * .22, 900 + 120 * i) for i in range(4)] + [(S('l6') + .9 + i * .35, 900 + 120 * i) for i in range(3)]
H += [(S('l7') + 2.2, 1000), (S('l7') + 3.0, 1150), (S('l7') + 3.9, 1300), (S('l8') + 2.3, 1100), (S('l9') + .5, 800), (S('l10') + 1.4, 1300)]
for tt, f in H: add(sfx, pop(f), tt)
add(sfx, thud(), S('l8') + .38)
add(sfx, whoosh(.4), S('l8') + 2.5)
add(sfx, whoosh(.6), S('l11') - .2); add(sfx, pop(1400) * 1.2, S('l11') + 1.2)

# ---------- voice + ducking ----------
vox = np.zeros(N)
for l in TM['lines']:
    v, sr = sf.read(os.path.join(HERE, 'voice', 'f' + l['id'][1:] + '.wav')); assert sr == SR
    i = int(l['start'] * SR); v = v[:N - i]; vox[i:i + len(v)] += v
vox = vox / (np.abs(vox).max() + 1e-9) * .9
e = np.convolve(np.abs(vox), np.ones(2400) / 2400, 'same'); e = np.convolve((e > .02).astype(float), np.ones(9600) / 9600, 'same')
duck = 1 - .55 * np.clip(e, 0, 1)
mix = mus * duck[:, None] * .8 + sfx * .7 + vox[:, None] * 1.0
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix = mix / np.abs(mix).max() * .93
os.makedirs(os.path.join(HERE, 'out'), exist_ok=True)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.astype(np.float32), SR)
print('mix', round(DUR, 2), 's')
