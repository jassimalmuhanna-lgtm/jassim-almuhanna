#!/usr/bin/env python3
"""Synthesized SFX track (free, generated) for the JLab lookbook reel."""
import numpy as np, wave
SR = 48000; DUR = 19.9
rng = np.random.default_rng(7)
mix = np.zeros((int(SR * DUR) + SR, 2))

def band(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X[(f < lo) | (f > hi)] = 0
    return np.fft.irfft(X, len(x))

def add(sig, t, gain=1.0, pan=0.0):
    i = int(t * SR); sig = sig * gain
    l, r = np.sqrt((1 - pan) / 2), np.sqrt((1 + pan) / 2)
    n = min(len(sig), len(mix) - i)
    mix[i:i + n, 0] += sig[:n] * l * 1.414; mix[i:i + n, 1] += sig[:n] * r * 1.414

def whoosh(d=0.8):
    n = int(SR * d); t = np.linspace(0, 1, n)
    noise = rng.normal(0, 1, n)
    lo = band(noise, 150, 900); hi = band(noise, 900, 5000)
    env = np.sin(np.pi * t) ** 2 * (t < 1)
    sweep = np.clip(np.sin(np.pi * t), 0, 1)
    s = (lo * (1 - 0.5 * sweep) + hi * sweep * 0.7) * env
    return s / np.abs(s).max()

def paper(d=0.35):
    n = int(SR * d); t = np.linspace(0, 1, n)
    s = band(rng.normal(0, 1, n), 1500, 9000) * np.exp(-t * 9) * (rng.random(n) > 0.35)
    return s / np.abs(s).max()

def pop():
    n = int(SR * 0.16); t = np.arange(n) / SR
    f = 950 * np.exp(-t * 22) + 220
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) * np.exp(-t * 28)
    click = band(rng.normal(0, 1, n), 2000, 8000) * np.exp(-t * 300) * 0.4
    s = s + click
    return s / np.abs(s).max()

def tick():
    n = int(SR * 0.05); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 90) + np.sin(2 * np.pi * 3600 * t) * np.exp(-t * 120) * 0.5
    return s / np.abs(s).max()

def thump():
    n = int(SR * 0.45); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * (62 + 40 * np.exp(-t * 18)) * t) * np.exp(-t * 9)
    s += band(rng.normal(0, 1, n), 60, 400) * np.exp(-t * 25) * 0.5
    return s / np.abs(s).max()

def chime():
    n = int(SR * 2.2); t = np.arange(n) / SR
    s = np.zeros(n)
    for k, (f, a) in enumerate([(1046.5, 1), (1568, .7), (2093, .45), (2637, .25)]):
        s += a * np.sin(2 * np.pi * f * t) * np.exp(-t * (2.2 + k))
    s *= np.minimum(1, t * 200)
    return s / np.abs(s).max()

CYC = 3.2
for k in range(5):
    st = CYC * k
    add(pop(), st + 0.17, 0.55, -0.4)
    add(tick(), st + 0.52, 0.18, -0.4)
    if k < 4:
        add(whoosh(0.85), st + 2.38, 0.42, 0.3)
        add(paper(0.3), st + 2.45, 0.12, 0.5)
        add(paper(0.25), st + 3.12, 0.10, -0.3)
close0 = 4 * CYC + 2.4
add(whoosh(0.7), close0, 0.5, 0.0)
add(thump(), close0 + 0.55, 0.6)
dark0 = close0 + 0.6 + 1.5
add(chime(), dark0 + 0.38, 0.45)
add(tick(), dark0 + 0.68, 0.15)

# gentle reverb: a few decaying echoes
out = mix.copy()
for d, g in [(0.043, .25), (0.071, .18), (0.113, .12), (0.167, .08)]:
    i = int(d * SR); out[i:] += mix[:-i] * g
out = out[:int(SR * DUR)]
out *= 0.89 / np.abs(out).max()
pcm = (out * 32767).astype('<i2')
with wave.open('/root/tools/lb/sfx.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('ok')
