"""صوت فيديو «دقّينا بابك»، كله مولّد بالكود: طار وإيقاع + مؤثر على كل حركة.  python3 sfx.py info.json out.wav"""
import json, sys, wave
import numpy as np
SR = 48000; I = json.load(open(sys.argv[1])); B = I['beat']; T0 = [s[0] for s in I['shots']]; D = [s[1] for s in I['shots']]; total = I['total'] + .6
N = int(SR * total); mus = np.zeros((N, 2)); fx = np.zeros((N, 2)); rng = np.random.default_rng(7)
tt = lambda d: np.arange(int(SR * d)) / SR
def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(f / (1 + (lo / np.maximum(fr, 1)) ** 4) / (1 + (fr / hi) ** 4), len(x))
def nz(d, lo, hi): x = band(rng.standard_normal(int(SR * d)), lo, hi); return x / (x.std() + 1e-9)
def add(buf, t, x, g=1., pan=0.):
    a = int(t * SR); a0 = max(0, -a); a = max(0, a); x = x[a0:a0 + max(0, N - a)]; buf[a:a + len(x), 0] += x * g * np.sqrt((1 - pan) / 2) * 1.41; buf[a:a + len(x), 1] += x * g * np.sqrt((1 + pan) / 2) * 1.41
def sweep(d, f0, f1, c=1): t = tt(d); u = t / d; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * u ** c) / SR)
# ---- آلات
def dum(): t = tt(.45); return np.sin(2 * np.pi * np.cumsum(78 + 70 * np.exp(-t * 45)) / SR) * np.exp(-t * 9) + .12 * nz(.45, 200, 1500) * np.exp(-t * 70)
def tak(): t = tt(.16); return sum(np.sin(2 * np.pi * f * t) * a for f, a in ((410, .5), (655, .35), (930, .25))) * np.exp(-t * 42) + .22 * nz(.16, 1500, 6000) * np.exp(-t * 60)
def jing(): t = tt(.14); return nz(.14, 6000, 13000) * np.exp(-t * 32) * .3
def clap(): t = tt(.2); e = sum(np.exp(-np.maximum(0, t - o) * 90) * (t >= o) for o in (0, .011, .023)); return nz(.2, 900, 4200) * e * .3
def thump(h=1): t = tt(.2); return np.sin(2 * np.pi * np.cumsum(70 + 60 * np.exp(-t * 50)) / SR) * np.exp(-t * 20) * h + .25 * nz(.2, 300, 2200) * np.exp(-t * 38)
def knock(): t = tt(.18); return sum(np.sin(2 * np.pi * f * t) * a * np.exp(-t * d) for f, a, d in ((165, .9, 26), (340, .7, 38), (720, .4, 60), (1250, .2, 90))) + .3 * nz(.18, 500, 3500) * np.exp(-t * 120)
def whoosh(d=.34): u = tt(d) / d; return nz(d, 350, 3800) * np.sin(np.pi * u) ** 2 * .3
def ding(f): t = tt(.7); return sum(np.sin(2 * np.pi * f * m * t) * a * np.exp(-t * k) for m, a, k in ((1, .5, 6), (2.01, .22, 9), (3.9, .1, 16)))
def light(f=1320): x = ding(f) * .5; c = nz(.03, 2000, 9000) * np.exp(-tt(.03) * 160) * .3; x[:len(c)] += c; return x
def tick(): t = tt(.05); f = rng.uniform(1700, 4300); return np.sin(2 * np.pi * f * t) * np.exp(-t * 95) * .5 + .15 * nz(.05, 3000, 9000) * np.exp(-t * 130)
def crinkle(d=.3): x = nz(d, 2500, 9000); return x * (rng.random(len(x) // 300 + 1) ** 6).repeat(300)[:len(x)] * .5
def grow(k): d = .42; t = tt(d); return sweep(d, 150 * k, 420 * k, .7) * np.exp(-t * 4) * .5 * (1 + .5 * np.sin(2 * np.pi * 26 * t)) + .1 * nz(d, 300, 1600) * np.exp(-t * 9)
def rain(t0, d, n, g=.16):
    for _ in range(n): add(fx, t0 + d * rng.random(), tick(), g * rng.uniform(.4, 1), rng.uniform(-.8, .8))
S = [392, 440, 493.9, 587.3, 659.3]; T1 = T0[1]; _, k1, k2, on = I['doors'][0]; burst = T1 + on + B
def groove(a, beats, lv, full):
    for b in range(beats):
        for o, k in (((0, 'd'), (.75, 't')), ((0, 't'), (.5, 'd')), ((0, 'd'), (.5, 't')), ((0, 't'), (.5, 't')))[b % 4]: add(mus, a + (b + o) * B, dum() if k == 'd' else tak(), (.5 if k == 'd' else .26) * lv, -.1 if k == 'd' else .25)
        if full:
            if b % 2: add(mus, a + b * B, clap(), .5 * lv, -.3)
            for o in (0, .5): add(mus, a + (b + o) * B, jing(), .3 * lv, .4)
groove(0, 4, .8, True); groove(burst, 6, 1.3, True)   # الطار يسكت وقت الدق عشان ينسمع
for i in range(1, 5): add(fx, (i - .35) * B, thump(), .65); add(fx, (i - .35) * B, crinkle(.2), .15)
add(fx, T1 - .12, whoosh(), .8, .3); add(fx, T1 + B, thump(), .7)
for k in (k1, k2): add(fx, T1 + k, knock(), 1.3); add(fx, T1 + k, knock(), .35, -.5)
add(fx, T1 + on, light(1174), .7); add(fx, T1 + on + .05, light(1568), .4, .4)
add(fx, burst - .3, grow(.8), .6); add(fx, burst, thump(1.4), 1.1); add(fx, burst, clap(), .7); add(fx, burst, crinkle(.5), .4); rain(burst + .1, 1.5, 150, .34); rain(burst + .9, .9, 60, .4)
for i in range(6): add(mus, burst + i * B, ding(S[(4, 2, 3, 4, 3, 4)[i]]), .36, .15); add(mus, burst + i * B, ding(S[(4, 2, 3, 4, 3, 4)[i]] * 2), .12, -.3)
# صدى خفيف يعطي إحساس الفريج
for bf, w in ((fx, .2), (mus, .12)):
    for dl, g in ((.083, .6), (.137, .42), (.211, .27), (.31, .16)): k = int(dl * SR); bf[k:] += bf[:-k][:, ::-1] * g * w
mix = fx * .8 + mus * .62; tv = np.arange(N) / SR; mix *= np.minimum(1, np.minimum((tv + .01) / .03, (total - tv) / .5))[:, None]
mix = np.tanh(mix * 1.15) * .85
with wave.open(sys.argv[2], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
