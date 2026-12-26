#!/usr/bin/env python3
"""Original synthesized music + SFX for the reel: audio.py events.json out.wav"""
import json, sys, wave, os
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../../.claude/skills/abu-khalaf'))
from meow import meow
SR = 48000; R = np.random.default_rng(5); pi2 = 2 * np.pi
T = lambda d: np.arange(int(SR * d)) / SR
N = lambda x: x / (np.abs(x).max() + 1e-9)
def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (lo / np.maximum(f, 1)) ** 6) / (1 + (f / hi) ** 6); return np.fft.irfft(X, len(x))
nz = lambda t: R.normal(0, 1, len(t))
sw = lambda f: np.sin(pi2 * np.cumsum(f) / SR)
def bell(f, d=.5, dec=9, h=((1, 1), (3.9, .28), (9.2, .06))):
    t = T(d); return N(sum(a * np.sin(pi2 * f * m * t) * np.exp(-t * dec * m ** .5) for m, a in h) * np.minimum(1, t * 800))
def whoosh(d=.55, lo=300, hi=5000):
    t = T(d); u = t / d; z = nz(t); return N((band(z, lo, 1200) * (1 - u) + band(z, 1200, hi) * u) * np.sin(np.pi * u) ** 2)
def pop(): t = T(.14); return N(sw(300 + 700 * np.minimum(1, t / .05)) * np.exp(-t * 32) * np.minimum(1, t * 900))
def boom(): t = T(.8); return N(sw(48 + 90 * np.exp(-t * 18)) * np.exp(-t * 5.5) + .25 * band(nz(t), 60, 900) * np.exp(-t * 22))
def inflate(): t = T(.4); u = t / .4; return N(band(nz(t), 500, 4000) * .3 * u + sw(180 + 700 * u ** 2) * u * .6) * np.minimum(1, (0.4 - t) / .02)
def boing(): t = T(.7); return N(sw(210 + 90 * np.sin(pi2 * 9 * t) * np.exp(-t * 4) + 60 * np.exp(-t * 8)) * np.exp(-t * 5))
def sparkle():
    o = np.zeros(int(SR * 1.3))
    for i in range(12): s = bell(1500 * 2 ** (i * 2 / 12 % 1.9) , .5, 12); a = int(i * .055 * SR); o[a:a + len(s)] += s * (.5 + .5 * R.random())
    return N(o)
def gavel(): t = T(.35); return N(np.sin(pi2 * 190 * t) * np.exp(-t * 28) + .7 * np.sin(pi2 * 640 * t) * np.exp(-t * 45) + .6 * band(nz(t), 800, 5000) * np.exp(-t * 160))
def rise():
    o = whoosh(1.0, 300, 3000) * .5
    for i in range(9): s = pop() * .5; a = int((.05 + i * .09) * SR); o[a:a + len(s)] += s[:len(o) - a]
    return N(o)
def squeak(): t = T(.35); return N(sw(900 + 700 * np.sin(np.pi * t / .35) + 60 * np.sin(pi2 * 40 * t)) * np.sin(np.pi * t / .35))
def zagh(): # playful ululation-like trill
    t = T(1.5); f = 1050 + 160 * np.sign(np.sin(pi2 * 11 * t)) * (t > .1) + 120 * np.sin(np.pi * t / 1.5); f = np.convolve(f, np.ones(600) / 600, 'same')
    p = pi2 * np.cumsum(f) / SR; return N((np.sin(p) + .45 * np.sin(2 * p) + .2 * np.sin(3 * p)) * (.7 + .3 * np.sin(pi2 * 11 * t)) * np.sin(np.pi * t / 1.5) ** .5)
def scratch(): t = T(.45); u = t / .45; f = 300 + 900 * np.abs(np.sin(pi2 * 2.2 * u)) * (1 - u); return N((band(nz(t), 400, 4500) * .8 + np.sign(sw(f)) * .35) * np.abs(np.sin(pi2 * 2.2 * u)) * (1 - u) ** .5)
def crash():
    o = np.zeros(int(SR * 1.0))
    for i in range(14): s = N(band(nz(T(.12)), 150 + 500 * R.random(), 2500)) * np.exp(-T(.12) * 40) * (1 - i / 18); a = int(i * .045 * SR + R.random() * 900); o[a:a + len(s)] += s
    return N(o)
def key(): t = T(.03); return N(band(nz(t), 1800, 7000) * np.exp(-t * 220))
def msg(): return N(np.concatenate([bell(988, .08, 12), bell(1480, .3, 14)]))
def leave(): return N(np.concatenate([bell(740, .13, 9), bell(587, .13, 9), bell(415, .5, 8)]))
def sting(): t = T(.5); return N(sum(np.tanh(3 * sw(f * (1 - .04 * t))) for f in (147, 185, 220)) * np.exp(-t * 7) + 2 * band(nz(t), 3000, 9000) * np.exp(-t * 25))
def yawn(): t = T(1.1); u = t / 1.1; f = 330 + 190 * np.sin(np.pi * u ** .7) - 90 * u; p = pi2 * np.cumsum(f) / SR; return N(sum(np.sin(p * h) / h * np.exp(-((f * h - (500 + 500 * np.sin(np.pi * u))) / 500) ** 2) for h in range(1, 8)) * np.sin(np.pi * u) ** .7 + .06 * band(nz(t), 600, 3000) * np.sin(np.pi * u))
def slide(): t = T(.8); return N(sw(900 - 620 * (t / .8) + 25 * np.sin(pi2 * 7 * t)) * np.minimum(1, t * 30) * np.minimum(1, (.8 - t) * 12))
def snore(): t = T(.7); return N(band(nz(t), 120, 900) * (.55 + .45 * np.sign(np.sin(pi2 * 26 * t))) * np.sin(np.pi * t / .7) ** 1.5)
E_ = dict(whoosh=(whoosh, .4), swish=(lambda: whoosh(.35, 900, 8000), .32), pop=(pop, .5), boom=(boom, .85), inflate=(inflate, .5), boing=(boing, .4), sparkle=(sparkle, .25), gavel=(gavel, .9), rise=(rise, .42), squeak=(squeak, .16), zagh=(zagh, .2), scratch=(scratch, .6), crash=(crash, .5), key=(key, .2), msg=(msg, .42), leave=(leave, .4), sting=(sting, .3), yawn=(yawn, .5), slide=(slide, .24), snore=(snore, .4), ding=(lambda: bell(1318, 1.1, 5), .35),
  note0=(lambda: bell(523, .6), .45), note1=(lambda: bell(659, .6), .45), note2=(lambda: bell(784, .7), .5))
data = json.load(open(sys.argv[1])); tot = data['total']; L = int(SR * tot)
mus = np.zeros(L + SR * 3); fx = np.zeros((L + SR * 3, 2)); duck = np.ones(L + SR * 3)
def add(b, s, t, g): a = int(t * SR); b[a:a + len(s)] += s * g
# ---- music, 120 bpm
def doum(): t = T(.35); return N(sw(70 + 70 * np.exp(-t * 30)) * np.exp(-t * 11))
def tek(): t = T(.09); return N(band(nz(t), 1200, 6000) * np.exp(-t * 60) + .8 * np.sin(pi2 * 420 * t) * np.exp(-t * 50))
def clap():
    t = T(.16); z = band(nz(t), 900, 5000); e = sum(np.where(t >= d, np.exp(-(t - d) * (60 if d > .02 else 160)), 0) for d in (0, .011, .023)); return N(z * e)
D_, K_, C_ = doum(), tek(), clap(); mid = lambda m: 440 * 2 ** ((m - 69) / 12)
def pizz(m, d=.4): t = T(d); f = mid(m); return N(sum(np.sin(pi2 * f * h * t) / h ** 1.3 * np.exp(-t * (7 + 3 * h)) for h in range(1, 7)) * np.minimum(1, t * 500))
def bass(m): t = T(.35); f = mid(m); return N((np.sin(pi2 * f * t) + .4 * np.sin(pi2 * 2 * f * t)) * np.exp(-t * 7) * np.minimum(1, t * 300))
MEL = [74, 78, 81, 78, 83, 81, 78, 76, 74, 76, 78, 81, 78, 76, 74, 69]; ROOT = [38, 38, 43, 45]
def groove(a, b, full):
    for i in range(int(round((b - a) / .125))):
        t = a + i * .125; s = i % 16
        if s in (0, 6, 8, 11): add(mus, D_, t, .55)
        if full:
            if s in (2, 4, 7, 10, 12, 14, 15): add(mus, K_, t, .16 + .06 * (s % 4 == 0))
            if s in (4, 12, 14): add(mus, C_, t, .3)
        elif s in (4, 12): add(mus, C_, t, .2)
        if s % 2 == 0: m = MEL[(i // 2) % 16]; add(mus, pizz(m), t, .2); full and add(mus, pizz(m + 12), t, .07)
        if s in (0, 3, 6, 8, 11, 14): add(mus, bass(ROOT[(i // 16) % 4]), t, .36)
for i, m in enumerate([74, 78, 81]): add(mus, pizz(m), i * .5, .28); add(mus, D_, i * .5, .3)
groove(2, 4, True)
for i in range(9): add(mus, bass([38, 38, 41, 38, 37, 38, 41, 37, 38][i]), 4.25 + i * .25, .4); add(mus, pizz(62 + (i % 2), .2), 4.25 + i * .25, .14)
groove(6.5, 11.5, True); groove(14.5, 21.25, False)
for i in range(13): add(mus, K_, 21.75 + i * .25, .2 if i % 2 else .3)
for i, m in enumerate([62, 66, 69, 66, 62, 66]): add(mus, pizz(m), 21.75 + i * .5, .22)
for i, m in enumerate([81, 78, 74, 78, 81, 78, 74, 69]): add(mus, bell(mid(m), .9, 4), 25.05 + i * .25, .15)
groove(27, 30.5, True); add(mus, D_, 30.5, .8); add(mus, C_, 30.5, .4)
for m in (62, 66, 69, 74): add(mus, bell(mid(m), .5, 6), 30.5, .15)
# ---- effects, music ducks under each
for i, e in enumerate(data['events']):
    if e['type'].startswith('meow:'): s, g = meow('abu', e['type'][5:]), .7
    else: f, g = E_[e['type']]; s = f()
    g *= e['gain']; pan = 0 if g > .55 else ((i * 37) % 7 - 3) / 12; a = int(e['t'] * SR)
    fx[a:a + len(s), 0] += s * g * (1 - pan); fx[a:a + len(s), 1] += s * g * (1 + pan)
    if g > .3: duck[a:a + len(s)] = np.minimum(duck[a:a + len(s)], .5 if e['type'].startswith('meow') else .68)
duck = np.convolve(duck, np.ones(2400) / 2400, 'same')
mix = fx + (mus * duck * .8)[:, None]; wet = mix.copy()
for d, g in ((.031, .13), (.047, .1), (.083, .06)): k = int(d * SR); wet[k:] += mix[:-k, ::-1] * g
o = wet[:L]; o[-int(.15 * SR):] *= np.linspace(1, 0, int(.15 * SR))[:, None]; o = np.tanh(o / np.percentile(np.abs(o), 99.8) * .85) * .9
with wave.open(sys.argv[2], 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((o * 32767).astype('<i2').tobytes())
print('audio ok', len(data['events']), 'events')
