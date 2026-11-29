# Original energetic score (150 BPM, A minor) + sound design + Gemini voiceover -> mix.wav
# All music and SFX are synthesized here (no samples).
import json, numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt, fftconvolve
SR = 48000
TL = json.load(open('timeline.json')); DUR = TL['dur']; BEAT = TL['beat']; C = TL['cuts']
N = int((DUR + 0.2) * SR); rng = np.random.default_rng(3)
def T(d): return np.arange(int(d * SR)) / SR
def filt(x, f, kind, o=2): return sosfilt(butter(o, f, kind, fs=SR, output='sos'), x)
def mtof(m): return 440 * 2 ** ((m - 69) / 12)
def env(n, a=.005, r=.1):
    e = np.ones(n); ia = max(1, int(a * SR)); e[:ia] = np.linspace(0, 1, ia)
    ir = min(n, int(r * SR)); e[-ir:] *= np.linspace(1, 0, ir); return e
music = np.zeros((N, 2)); sfx = np.zeros((N, 2))
def put(buf, x, t, g=1.0, pan=0.0):
    i = int(t * SR); x = x[:max(0, N - i)]
    if x.ndim == 1: x = np.stack([x * (1 - pan) ** .5 * 1.0, x * (1 + pan) ** .5], 1) / 1.0
    buf[i:i + len(x)] += x * g

# ---- instruments
def kick():
    t = T(.38); f = 48 + 120 * np.exp(-t / .035)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .16)
    x += .3 * filt(rng.standard_normal(len(t)), 3000, 'high') * np.exp(-t / .006)
    return np.tanh(2.2 * x) * .9
def clap():
    t = T(.25); n = filt(rng.standard_normal(len(t)), [900, 3500], 'band')
    e = np.exp(-t / .07)
    for k in (0, .011, .022): e += .7 * np.exp(-np.clip(t - k, 0, None) / .006) * (t >= k)
    return n * e * .55
def hat(open_=False):
    t = T(.22 if open_ else .05); x = filt(rng.standard_normal(len(t)), 7000, 'high')
    return x * np.exp(-t / (.07 if open_ else .015)) * .22
def saw(f, t, det=0.0):
    ph = (f * (1 + det) * t) % 1.0; return 2 * ph - 1
def bass(m, d):
    t = T(d); f = mtof(m)
    x = .6 * saw(f, t) + .5 * np.sin(2 * np.pi * f / 2 * t)
    x = filt(x, 700, 'low'); return np.tanh(1.5 * x) * env(len(t), .004, .05) * .45
def stab(ms, d, cut=3500):
    t = T(d); x = np.zeros(len(t))
    for m in ms:
        for dt in (-.006, 0, .007): x += saw(mtof(m), t, dt)
    x = filt(x, cut, 'low') / (3 * len(ms)); return x * env(len(t), .003, .08) * np.exp(-t / .5) * .9
def pluck(m, d=.3):
    t = T(d); f = mtof(m)
    x = (saw(f, t) * .5 + np.sin(2 * np.pi * f * t)) * np.exp(-t / .12)
    return filt(x, 4200, 'low') * env(len(t), .002, .05) * .32

prog = [(57, [69, 72, 76]), (53, [69, 72, 77]), (48, [67, 72, 76]), (55, [67, 71, 74])]  # Am F C G
bars = int(np.ceil(DUR / (4 * BEAT)))
for b in range(bars):
    t0 = b * 4 * BEAT; root, ch = prog[b % 4]
    sec = 'intro' if t0 < 3.2 else 'prob' if t0 < 6.4 else 'main' if t0 < 11.2 else 'build' if t0 < 12.8 else 'drop' if t0 < 18.8 else 'end'
    if sec == 'end':
        if abs(t0 - 19.2) < .01:
            pass
        continue
    for k in range(4):
        tb = t0 + k * BEAT
        if tb >= 18.8: break
        if not (sec == 'build' and tb >= 12.0): put(music, kick(), tb, .95)
        if sec in ('main', 'drop', 'intro') and k in (1, 3): put(music, clap(), tb, .8, .05)
        if sec == 'prob' and k == 3: put(music, clap(), tb, .5)
        put(music, hat(), tb + BEAT / 2, .9, .3)
        if sec in ('main', 'drop'):
            put(music, hat(), tb + BEAT / 4, .45, -.3); put(music, hat(), tb + 3 * BEAT / 4, .45, -.3)
        if not (sec == 'build' and tb >= 12.0):
            put(music, bass(root - 12, BEAT / 2 - .02), tb + BEAT / 2, 1.0)
            put(music, bass(root - 12, BEAT / 4), tb + BEAT * .75, .6)
        cut = 1100 if sec == 'prob' else 3800 if sec != 'drop' else 5200
        if sec != 'build' or tb < 12.0:
            put(music, stab(ch, BEAT * .45, cut), tb + BEAT / 2, .8, (-.25 if k % 2 else .25))
        if sec in ('main', 'drop'):
            arp = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12]
            for j in range(2):
                put(music, pluck(arp[(k * 2 + j) % 4], .3), tb + j * BEAT / 2, .55 if sec == 'main' else .7, .4 * (1 if j else -1))
# build: snare roll + riser
t = 11.2; step = BEAT / 2
while t < 12.8:
    put(music, clap(), t, .35 + .5 * (t - 11.2) / 1.6, 0)
    step = BEAT / 2 if t < 11.8 else BEAT / 4 if t < 12.4 else BEAT / 8
    t += step
r = T(1.6); rz = filt(rng.standard_normal(len(r)), 2500, 'high') * (r / 1.6) ** 2 * .22
rs = np.sin(2 * np.pi * np.cumsum(200 + 900 * (r / 1.6) ** 2) / SR) * (r / 1.6) ** 2 * .12
put(music, rz + rs, 11.2)
# ending: final chord + low hit with reverb
t = T(2.0); endc = np.zeros(len(t))
for m in [57, 64, 69, 72, 76]:
    for dt in (-.005, 0, .006): endc += saw(mtof(m), t, dt)
endc = filt(endc, 2600, 'low') / 15 * np.exp(-t / .9) * env(len(t), .004, .4)
put(music, endc, 18.8, .9); put(music, kick(), 18.8, 1.0)

# ---- SFX
def whoosh(d=.5, f0=400, f1=4000, g=.5):
    t = T(d); n = rng.standard_normal(len(t)); out = np.zeros(len(t)); seg = 1024
    for i in range(0, len(t), seg):
        u = i / len(t); fc = f0 * (f1 / f0) ** u
        out[i:i + seg] = filt(n[i:i + seg], [fc * .6, min(fc * 1.6, 20000)], 'band', 1)
    return out * np.sin(np.pi * t / d) ** 2 * g
def impact(g=1.0):
    t = T(1.2); f = 35 + 90 * np.exp(-t / .08)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .45)
    x += filt(rng.standard_normal(len(t)), 1500, 'low') * np.exp(-t / .12) * .5
    return np.tanh(1.8 * x) * g
def pop(f=900, g=.35):
    t = T(.12); fr = f * (1 + 1.5 * np.exp(-t / .01))
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-t / .03) * g
def tick(g=.12):
    t = T(.03); return filt(rng.standard_normal(len(t)), 3000, 'high') * np.exp(-t / .006) * g
def chime(ms, g=.18):
    out = np.zeros(int(1.4 * SR))
    for i, m in enumerate(ms):
        t = T(1.4 - i * .07); f = mtof(m)
        x = (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / .2)) * np.exp(-t / .5)
        out[int(i * .07 * SR):int(i * .07 * SR) + len(x)] += x
    return out * g
def popper():
    t = T(.8); x = filt(rng.standard_normal(len(t)), 1800, 'high') * np.exp(-t / .05) * .6
    for k in range(40):
        tt = rng.uniform(.05, .75); i = int(tt * SR); c = tick(.08 * rng.uniform(.4, 1))
        x[i:i + len(c)] += c[:len(x) - i]
    return x
put(sfx, impact(.55), 0.02)
put(sfx, whoosh(.45, 300, 6000, .6), 3.2 - .3, 1, -.3)
put(sfx, whoosh(.3, 2000, 200, .4)[::-1], 6.4 - .3); put(sfx, impact(.8), 6.4)
put(sfx, whoosh(.75, 250, 5000, .6), 10.05, 1, .3)
put(sfx, impact(1.0), 12.8); put(sfx, whoosh(.5, 5000, 300, .45), 12.8)
put(sfx, whoosh(.5, 400, 3000, .45), 18.55)
for i in range(5):
    s = C[i] + (.25 if i == 0 else .18); put(sfx, pop(950 + 80 * i), s, 1, .2)
    for k in range(5): put(sfx, tick(.09), s + .2 + k * .09 + .08, 1, (k % 2 - .5) * .6)
put(sfx, pop(700, .3), .6); put(sfx, chime([81, 85, 88], .14), 1.0, 1, .3)
put(sfx, chime([84, 88, 91], .12), 7.2, 1, .3); put(sfx, chime([83, 86, 91], .12), 10.9, 1, .3)
put(sfx, popper(), TL['burst'], 1, .2); put(sfx, chime([88, 93, 96, 100], .16), TL['burst'] + .25, 1, .2)
put(sfx, pop(600, .45), TL['button']); put(sfx, chime([84, 88, 91, 96], .14), TL['button'] + .15)
put(sfx, pop(500, .5), TL['endPop']); put(sfx, chime([69, 76, 81, 88, 93], .18), TL['endPop'] + .1)

# ---- voice
voice = np.zeros(N); act = np.zeros(N)
for i, st in enumerate(TL['voice']):
    v, sr = sf.read(f'vt/l{i+1}.wav'); assert sr == SR
    v = v / (np.max(np.abs(v)) + 1e-9) * .9; v = filt(v, 90, 'high')
    j = int(st * SR); v = v[:N - j]; voice[j:j + len(v)] += v; act[j:j + len(v)] = 1
# ducking envelope (smooth)
k = int(.12 * SR); duck = np.convolve(act, np.ones(k) / k, 'same')
mg = 1 - .55 * duck
# reverb on music+sfx
ir_t = T(1.1); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / .3); ir = filt(ir, 5000, 'low'); ir /= np.sqrt(np.sum(ir ** 2))
wet = np.stack([fftconvolve(sfx[:, c] + .3 * music[:, c], ir)[:N] for c in range(2)], 1) * .18
mus = music * mg[:, None] * .55; fx = sfx * (1 - .25 * duck)[:, None] * .8
mix = mus + fx + wet + np.stack([voice, voice], 1) * 1.0
# master: fade, soft clip, normalize
fade = np.ones(N); fl = int(1.0 * SR); e = int(DUR * SR); fade[e - fl:e] = np.linspace(1, 0, fl); fade[e:] = 0
mix *= fade[:, None]
mix = np.tanh(mix * 1.1) / np.tanh(1.1)
mix *= .89 / np.max(np.abs(mix))
sf.write('mix.wav', mix[:int(DUR * SR)], SR, subtype='PCM_16')
print('ok', mix.shape, round(float(np.sqrt(np.mean(mix ** 2))), 3))
