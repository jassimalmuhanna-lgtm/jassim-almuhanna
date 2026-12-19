#!/usr/bin/env python3
"""Free synthesized SFX from the engine's timeline: python3 sfx.py events.json out.wav"""
import json, sys, wave
import numpy as np

SR = 48000
rng = np.random.default_rng(7)

def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))

def norm(s): return s / (np.abs(s).max() + 1e-9)

def whoosh(d=.6):
    n = int(SR * d); t = np.linspace(0, 1, n); z = rng.normal(0, 1, n)
    sw = np.sin(np.pi * t)
    return norm((band(z, 150, 900) * (1 - .5 * sw) + band(z, 900, 5000) * sw * .7) * sw ** 2)

def pop():
    n = int(SR * .16); t = np.arange(n) / SR
    f = 950 * np.exp(-t * 22) + 220
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) + band(rng.normal(0, 1, n), 2000, 8000) * np.exp(-t * 300) * .4)

def tick():
    n = int(SR * .04); t = np.arange(n) / SR
    return norm(np.sin(2 * np.pi * 2600 * t) * np.exp(-t * 110))

def click():
    n = int(SR * .08); t = np.arange(n) / SR
    return norm(band(rng.normal(0, 1, n), 1500, 7000) * np.exp(-t * 160) + np.sin(2 * np.pi * 900 * t) * np.exp(-t * 80) * .6)

def key():
    n = int(SR * .03); t = np.arange(n) / SR
    return norm(band(rng.normal(0, 1, n), 2500, 9000) * np.exp(-t * 250))

def ding():
    n = int(SR * 1.2); t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * t) * np.exp(-t * (3 + k)) for k, (f, a) in enumerate([(1318, 1), (1976, .5), (2637, .25)]))
    return norm(s * np.minimum(1, t * 300))

def recv():
    n = int(SR * .22); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 880 * t) * (t < .09) + np.sin(2 * np.pi * 1320 * t) * (t >= .09)
    return norm(s * np.exp(-((t % .09)) * 30))

def send():
    n = int(SR * .18); t = np.arange(n) / SR
    f = 500 + 1400 * t / t[-1]
    return norm(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18))

def boom():
    n = int(SR * .7); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (55 + 60 * np.exp(-t * 14)) * t) * np.exp(-t * 6) + band(rng.normal(0, 1, n), 40, 300) * np.exp(-t * 18) * .6
    return norm(s)

def swish():
    n = int(SR * .35); t = np.linspace(0, 1, n)
    return norm(band(rng.normal(0, 1, n), 2000, 9000) * np.sin(np.pi * t) ** 3)

SOUNDS = dict(whoosh=whoosh, pop=pop, tick=tick, click=click, key=key, ding=ding, recv=recv, send=send, boom=boom, swish=swish)
LEVEL = dict(whoosh=.45, pop=.55, tick=.5, click=.7, key=.35, ding=.45, recv=.5, send=.45, boom=.8, swish=.55)

data = json.load(open(sys.argv[1]))
total = data['total']
mix = np.zeros((int(SR * (total + 2)), 2))
for i, e in enumerate(data['events']):
    s = SOUNDS[e['type']]() * LEVEL[e['type']] * e.get('gain', 1)
    pan = ((i * 37) % 7 - 3) / 10
    a = int(e['t'] * SR); n = min(len(s), len(mix) - a)
    if n <= 0: continue
    mix[a:a + n, 0] += s[:n] * (1 - pan); mix[a:a + n, 1] += s[:n] * (1 + pan)
out = mix.copy()
for d, g in [(.043, .22), (.071, .15), (.113, .1)]:
    k = int(d * SR); out[k:] += mix[:-k] * g
out = out[:int(SR * total)]
out *= .89 / (np.abs(out).max() + 1e-9)
with wave.open(sys.argv[2], 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype('<i2').tobytes())
print('sfx ok', len(data['events']), 'events')
