"""Audio for the ipad-tea shot (all synthesized, no third-party sounds) + deep cinematic "JLab" voice with reverb/echo.
usage: python3 gen_audio.py <out.wav>   (timing comes from timeline.T)"""
import sys, wave, numpy as np
from scipy.signal import fftconvolve, butter, sosfilt
sys.path.insert(0, "/home/user/jassim-almuhanna/tools")
import sfx_gen as G
import timeline as TLm
T = TLm.T; SR = 48000; DUR = TLm.DUR
N = int(DUR * SR); M = np.zeros((N, 2))
rng = np.random.default_rng(21)
HERE = sys.path[1] if False else __file__.rsplit("/", 1)[0]

def norm(x): return x / (np.abs(x).max() + 1e-9)
def st(x, pan=0.0): x = np.asarray(x); return x if x.ndim == 2 else np.stack([x * (1 - max(pan, 0)), x * (1 + min(pan, 0))], 1)
def add(x, t0, g=1.0, pan=0.0):
    x = st(norm(x), pan); s0 = int(t0 * SR)
    if s0 < 0: x = x[-s0:]; s0 = 0
    n = min(len(x), N - s0)
    if n > 0: M[s0:s0 + n] += x[:n] * g
def bp(x, lo, hi, order=2): return sosfilt(butter(order, [lo, hi], btype="band", fs=SR, output="sos"), x)
def lp(x, f): return sosfilt(butter(2, f, btype="low", fs=SR, output="sos"), x)
def tt(d): return np.arange(int(d * SR)) / SR

# room tone / dark drone under everything (fades out into the logo)
t = tt(DUR); drone = (np.sin(2 * np.pi * 55 * t) * 0.5 + np.sin(2 * np.pi * 82.4 * t + 1) * 0.3) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.2 * t))
drone += lp(rng.standard_normal(len(t)), 300) * 2.0
env = np.clip(t / 1.2, 0, 1) * np.clip((T["intro"] + 0.2 - t) / 0.6, 0, 1)
add(drone * env, 0, 0.10)
# iPad power-on hum + portal riser + emergence
x = tt(1.6); add(lp(np.sign(np.sin(2 * np.pi * 120 * x)), 900) * np.clip(x / 0.5, 0, 1) * np.exp(-np.maximum(x - 1.2, 0) * 6), T["screen_on"][0] + 0.1, 0.10)
add(G.riser(0.75), T["portal"][0], 0.25)
add(G.glitch(0.45), T["emerge"] - 0.05, 0.12, pan=0.3)
add(G.whoosh(1.0), T["emerge"] - 0.05, 0.55, pan=0.2)
# spin whirr while it flies (amplitude follows the spin)
x = tt(T["impact"] - T["emerge"]); nz = bp(rng.standard_normal(len(x)), 900, 5000)
add(nz * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 1.6 * x))) * np.sin(np.pi * x / x[-1]), T["emerge"], 0.12)
add(G.whoosh(0.7), T["apex"] - 0.05, 0.45, pan=-0.2)      # falling whoosh
# impact: glass clink + liquid splash + low plop
x = tt(1.4)
clink = sum(a * np.sin(2 * np.pi * f * x + p) * np.exp(-x / dcy) for f, a, dcy, p in
            [(2210, 1, 0.55, 0), (3580, 0.7, 0.4, 1), (5150, 0.45, 0.3, 2), (7340, 0.3, 0.2, 3), (1320, 0.35, 0.7, 4)])
add(clink * np.minimum(x / 0.0008, 1), T["impact"] - 0.01, 0.5)
x = tt(0.6); spl = bp(rng.standard_normal(len(x)), 350, 4200) * np.exp(-x / 0.13) * (0.6 + 0.4 * np.sin(2 * np.pi * 37 * x))
add(spl * np.minimum(x / 0.004, 1), T["impact"], 0.7)
x = tt(0.5); plop = np.sin(2 * np.pi * np.cumsum(90 + 260 * np.exp(-x / 0.03)) / SR) * np.exp(-x / 0.12)
add(plop, T["impact"] + 0.02, 0.55)
# droplets falling back: tiny drips
for k in range(14):
    x = tt(0.08); f = rng.uniform(900, 2200)
    add(np.sin(2 * np.pi * np.cumsum(f * (1 + 1.5 * x / 0.08)) / SR) * np.exp(-x / 0.02), T["impact"] + rng.uniform(0.25, 0.9), 0.08 * rng.uniform(0.5, 1), pan=rng.uniform(-0.6, 0.6))
# bubbles
for k in range(26):
    x = tt(0.05); f = rng.uniform(450, 1100)
    add(np.sin(2 * np.pi * np.cumsum(f * (1 + 0.8 * x / 0.05)) / SR) * np.sin(np.pi * x / 0.05), T["impact"] + 0.15 + rng.uniform(0, 2.4), 0.05, pan=rng.uniform(-0.4, 0.4))
# build-up to the logo + boom
add(G.riser(T["intro"] - 4.9), 4.9, 0.32)
add(G.impact(1.6), T["intro"] - 0.02, 0.75)
add(G.sparkle(1.2), T["intro"] + 1.25, 0.10)
# ---------------- voice: deep cinematic + big reverb + echo ----------------
with wave.open(HERE + "/audio/jlab_charon.wav") as w:
    v = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; vsr = w.getframerate()
a = np.abs(v) > 0.02; i0, i1 = np.argmax(a), len(a) - np.argmax(a[::-1])
v = v[max(0, i0 - 600): i1 + 1200]
shift = 2 ** (-2.0 / 12)                                     # 2 semitones down (also a touch slower = heavier)
v = np.interp(np.arange(0, len(v), vsr / SR * shift), np.arange(len(v)), v)
v = v + 0.35 * lp(v, 180)                                    # chest
ir_t = tt(3.2); ir = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.75); ir = lp(ir, 5000); ir[0] = 0
wet = fftconvolve(v, ir)[: len(v) + len(ir_t)]; wet = norm(wet)
out = np.zeros(len(v) + len(ir_t) + int(2.0 * SR)); out[: len(v)] += norm(v)
out[: len(wet)] += 0.32 * wet
for k, (d, g) in enumerate([(0.38, 0.42), (0.76, 0.25), (1.14, 0.14), (1.52, 0.07)]):   # echo that repeats and fades
    s0 = int(d * SR); e = lp(norm(v), 3500 - 600 * k); out[s0:s0 + len(e)] += g * e
vo = st(out); vo[:, 0] = np.roll(vo[:, 0], int(0.004 * SR)) * 0.95                       # a little width
add(vo, T["voice"], 0.95)

M[-int(0.4 * SR):] *= np.linspace(1, 0, int(0.4 * SR))[:, None]
M /= np.abs(M).max() / 0.9
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((M * 32767).astype("<i2").tobytes())
print(sys.argv[1], len(v) / SR, "s voice")
