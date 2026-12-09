"""Procedural sound for JLab Kinetic (free, no downloads).
usage: python3 sfx.py events.json out.wav [bpm] [beat 0/1]
events: tick, cut, pop, hit, whoosh, rise
"""
import json, sys, wave
import numpy as np

SR = 48000
ev = json.load(open(sys.argv[1]))
out = sys.argv[2]
bpm = float(sys.argv[3]) if len(sys.argv) > 3 else 120
beat_on = (sys.argv[4] if len(sys.argv) > 4 else "1") != "0"
total = ev["total"]
N = int((total + 0.6) * SR)
L = np.zeros(N); R = np.zeros(N)
rng = np.random.default_rng(7)

def env(n, a=0.002, d=0.1):
    t = np.arange(n) / SR
    return np.minimum(1, t / a) * np.exp(-t / d)

def lowpass(x, k):
    y = np.empty_like(x); acc = 0.0
    for i, v in enumerate(x):
        acc += k * (v - acc); y[i] = acc
    return y

def tone(f0, f1, dur, d, wave_="sine"):
    n = int(dur * SR); t = np.arange(n) / SR
    f = f0 * (f1 / f0) ** (t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) if wave_ == "sine" else np.sign(np.sin(ph)) * 0.5
    return s * env(n, 0.001, d)

def noise(dur): return rng.standard_normal(int(dur * SR))

def S_tick():  return tone(2400, 1800, 0.05, 0.012) * 0.35
def S_cut():
    n = noise(0.07); b = tone(160, 60, 0.12, 0.04) * 0.6
    b[:len(n)] += (n - lowpass(n, 0.2)) * env(len(n), 0.001, 0.015) * 0.5
    return b
def S_pop():   return tone(500, 1100, 0.12, 0.05) * 0.45
def S_hit():
    k = tone(120, 38, 0.6, 0.22) * 0.95
    n = noise(0.4); n = lowpass(n, 0.08) * env(len(n), 0.001, 0.12) * 0.5
    k[:len(n)] += n; return k
def S_whoosh():
    d = 0.45; n = noise(d); t = np.arange(len(n)) / SR
    y = np.empty_like(n); acc = 0.0
    ks = 0.02 + 0.25 * np.sin(np.pi * t / d) ** 2
    for i, v in enumerate(n): acc += ks[i] * (v - acc); y[i] = acc
    return y * np.sin(np.pi * t / d) ** 1.5 * 0.9
def S_rise():
    d = 0.9; n = noise(d); t = np.arange(len(n)) / SR
    y = lowpass(n, 0.15) * (t / d) ** 2 * 0.35
    return y + tone(200, 900, d, 10) * (t / d) ** 2 * 0.12

BANK = {k: f() for k, f in dict(tick=S_tick, cut=S_cut, pop=S_pop, hit=S_hit, whoosh=S_whoosh, rise=S_rise).items()}

def place(sig, at, pan=0.0, gain=1.0):
    i = int(at * SR)
    if i >= N: return
    s = sig[: N - i] * gain
    L[i:i + len(s)] += s * (1 - max(0, pan)); R[i:i + len(s)] += s * (1 + min(0, pan))

for i, (k, at) in enumerate(ev["events"]):
    sig = BANK.get(k)
    if sig is None: continue
    if k == "rise": at = max(0, at - 0.5)
    place(sig, at, pan=((i * 37) % 7 - 3) / 12)

if beat_on:  # light energetic bed: kick on beats, hat on off-beats, ducks under hits
    spb = 60 / bpm
    kick = tone(110, 45, 0.3, 0.12) * 0.55
    hat_n = noise(0.04); hat = (hat_n - lowpass(hat_n, 0.5)) * env(len(hat_n), 0.0005, 0.01) * 0.12
    t = 0.0; n = 0
    end = total - 2.2  # leave the outro clean for the logo hit
    while t < end:
        place(kick, t, gain=0.8 if n % 4 == 0 else 0.55)
        place(hat, t + spb / 2, pan=0.2)
        if n % 2 == 1: place(hat, t + spb * 0.75, pan=-0.2, gain=0.6)
        t += spb; n += 1

mix = np.stack([L, R], 1)
peak = np.max(np.abs(mix)) or 1
mix = np.tanh(mix / peak * 1.6) * 0.89
fade = int(0.4 * SR); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix * 32767).astype("<i2").tobytes())
print("sfx:", out)
