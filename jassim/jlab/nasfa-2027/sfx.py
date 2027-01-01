"""صوت ريل الناصفة، كله مولّد بالكود: طار وإيقاع + مؤثر على كل حركة.  python3 sfx.py info.json out.wav"""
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
# ---- الإيقاع (طار): خفيف بالبداية، كامل من الأبواب، وفاضي قبل الانفجار
def bar(t, lv):
    for o, k in ((0, 'd'), (.75, 't'), (1, 't'), (1.5, 'd'), (2, 'd'), (2.5, 't'), (3, 't'), (3.5, 't')):
        if t(o) is None: continue
        add(mus, t(o), dum() if k == 'd' else tak(), (.5 if k == 'd' else .26) * lv, -.1 if k == 'd' else .25)
def groove(a, beats, lv, full):
    b = 0
    while b < beats:
        bar(lambda o: a + (b + o) * B if b + o < beats - 1e-6 else None, lv)
        if full:
            for o in (1, 3):
                if b + o < beats: add(mus, a + (b + o) * B, clap(), .5 * lv, -.3)
            for o in np.arange(0, 4, .5):
                if b + o < beats: add(mus, a + (b + o) * B, jing(), .3 * lv, .4)
        b += 4
b = lambda i: round(D[i] / B)
groove(T0[0], b(0), .55, False); groove(T0[1], b(1), .8, True); groove(T0[2], b(2) + b(3) + b(4), .95, True); groove(T0[5], b(5), .8, True); groove(T0[6], b(6), 1.1, True)
groove(T0[8] + B, b(8) - 1, 1.75, True); groove(T0[9], b(9), 1.05, True)
# لحن بسيط فوق الإيقاع (نوتات جرس)
S = [392, 440, 493.9, 587.3, 659.3]
for a, n, seq in ((T0[1], 5, (0, 2, 3, 2, 4)), (T0[6], 6, (0, 1, 2, 3, 4, 4)), (T0[8] + B, 6, (4, 3, 4, 2, 3, 4)), (T0[9], 6, (2, 2, 3, 2, 1, 0))):
    for i, k in enumerate(seq): g = 2 if a > T0[7] else 1; add(mus, a + i * B, ding(S[k]), .2 * g, .15); add(mus, a + i * B, ding(S[k] * 2), .07 * g, -.3)
# ---- المؤثرات على الحركة
add(fx, 0, nz(D[0], 150, 700) * np.minimum(1, tt(D[0]) * 4), .012)
for i in range(1, 6): add(fx, T0[0] + (i - .35) * B, thump(), .6); add(fx, T0[0] + (i - .35) * B, crinkle(.2), .12)
for i in range(5): add(fx, T0[1] + i * B, thump(), .5)
for i in range(5): add(fx, T0[1] + (.15 + i * .9) * B, light(S[i % 5] * 2), .2, -.5 if i % 2 else .5)
for i in range(3):
    _, k1, k2, on = I['doors'][i]; a = T0[2 + i]; add(fx, a, whoosh(), .7, .3)
    for k in (k1, k2): add(fx, a + k, knock(), .95); add(fx, a + k, knock()[::1], .25, -.5)
    add(fx, a + on, light(1174 + 146 * i), .55); rain(a + on + .3, .4, 16, .3); add(fx, a + on + .25, crinkle(.45), .3)
add(fx, T0[5] - .1, whoosh(), .6)
for n, q in enumerate((1.5, 2.5, 3.5)): add(fx, T0[5] + q * B - .12, grow(.9 - .18 * n), .75); add(fx, T0[5] + q * B, thump(1.3), .8); add(fx, T0[5] + q * B + .05, crinkle(.3), .25)
for i in range(6):
    a = T0[6] + i * B
    if i: add(fx, a - .02, whoosh(.28), .75, .4 - .8 * (i % 2))
    add(fx, a + .46 * B, knock(), 1); add(fx, a + .46 * B, thump(1.2), .5); add(fx, a + .38 * B, light(S[min(4, i)] * 2), .4); rain(a + .5 * B, .25, 12, .26)
add(fx, T0[7] - .12, whoosh(.4), .8)
d = D[7] + .3; u = tt(d) / d; add(fx, T0[7], sweep(d, 90, 620, 2.2) * u ** 1.5 * .28 + nz(d, 400, 5000) * u ** 2.5 * .13)
q = 0.
while q < D[7]: add(fx, T0[7] + q, dum(), .45 + .45 * q / D[7]); q += B * (1 - .72 * (q / D[7]))
add(fx, T0[7] + .2, nz(D[7] - .1, 200, 900) * np.sin(2 * np.pi * 17 * tt(D[7] - .1)) * .05)
a = T0[8] + .3; t = tt(1.6); add(fx, a, np.sin(2 * np.pi * np.cumsum(42 + 130 * np.exp(-t * 18)) / SR) * np.exp(-t * 3.2), 1.25); add(fx, a, nz(1.2, 120, 5200) * np.exp(-tt(1.2) * 6), .4); add(fx, a + .02, clap(), 1.1)
for i in range(7): add(fx, a + .1 + i * .07, ding(S[i % 5] * (2 if i < 5 else 4)), .22, (-1) ** i * .6)
rain(a + .15, 2.6, 260, .34); rain(a + 1., 2., 150, .4)
add(fx, T0[9] - .1, whoosh(), .6)
add(fx, T0[9] + B, thump(), .6)
for q in (1.5, 2, 4.5, 5): add(fx, T0[9] + q * B, knock(), .95)
add(fx, T0[9] + 1., grow(1.6), .25)
# صدى خفيف يعطي إحساس الفريج
for bf, w in ((fx, .2), (mus, .12)):
    for dl, g in ((.083, .6), (.137, .42), (.211, .27), (.31, .16)): k = int(dl * SR); bf[k:] += bf[:-k][:, ::-1] * g * w
mix = fx * .8 + mus * .62; tv = np.arange(N) / SR; mix *= np.minimum(1, np.minimum((tv + .01) / .03, (total - tv) / .5))[:, None]
mix = np.tanh(mix * 1.15) * .85
with wave.open(sys.argv[2], 'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix * 32767).astype('<i2').tobytes())
