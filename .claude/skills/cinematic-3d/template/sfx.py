"""مؤثرات مولّدة بالكود: موتور، كفر على شارع مبلّل، ووش ونقرة مع كل مسحة.
python3 sfx.py out.wav المدة وقت_المسحة ..."""
import sys, wave
import numpy as np
SR = 44100
out, dur, wipes = sys.argv[1], float(sys.argv[2]), [float(x) for x in sys.argv[3:]]
n = int(SR * dur); t = np.arange(n) / SR; rng = np.random.default_rng(3)

def band(x, lo, hi):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1 / SR)
    return np.fft.irfft(f * np.exp(-np.maximum(0, lo - fr) / (lo * .3)) * np.exp(-np.maximum(0, fr - hi) / (hi * .3)), len(x))

ph = 2 * np.pi * np.cumsum(62 + 6 * np.sin(t * .9) + 1.5 * np.sin(t * 5)) / SR
engine = sum(np.sin(ph * k + k) / k ** 1.1 for k in (.5, 1, 1.5, 2, 3, 4)) * (1 + .15 * np.sin(ph * .5))
def hiss(seed):
    r = np.random.default_rng(seed); x = band(r.standard_normal(n), 900, 5200)
    return x / x.std() * (1 + .25 * np.sin(t * 2.1 + seed))
L = .045 * engine + .035 * hiss(1); R = .045 * engine + .035 * hiss(2)
for w in wipes:
    m = int(.6 * SR); u = np.arange(m) / m; x = band(rng.standard_normal(m), 400, 3500); x = x / x.std() * np.sin(np.pi * u) ** 2 * .16
    click = np.sin(2 * np.pi * 950 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * 55) * .2
    a = max(0, int((w - .08) * SR)); k = min(m, n - a)
    L[a:a + k] += (x * (1 - u) + click)[:k]; R[a:a + k] += (x * u + click)[:k]
fade = np.minimum(1, np.minimum(t / .15, (dur - t) / .4))
s = np.stack([L, R], 1) * fade[:, None]; s = np.tanh(s / np.abs(s).max() * 1.1) * .8
with wave.open(out, 'wb') as f:
    f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((s * 32767).astype('<i2').tobytes())
