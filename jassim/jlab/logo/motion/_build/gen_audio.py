"""JLab logo sting audio: synthesized SFX synced to the animation timeline + robot voice "JLab" with echo.
usage: python3 gen_audio.py <short|long> <out.wav>
Everything is generated with numpy (no third-party sounds). Loudness is set afterwards with ffmpeg loudnorm."""
import sys, wave, numpy as np
SR = 48000
HERE = sys.path[0]
tl, out = sys.argv[1], sys.argv[2]
rng = np.random.default_rng(11)

# --- timeline (must match TL in scene_anim.html) ---
TL = {
    "short": dict(dur=3.0, tri=(0.0, 0.75), jl=(0.45, 0.95), ab=(0.6, 1.15), power=(0.7, 1.0), comet=(0.8, 1.6),
                  pins=(0.85, 1.55), glint=(1.25, 1.75), spark=(1.6, 1.95), pix=(1.45, 1.95), voice=1.62),
    "long": dict(dur=6.0, tri=(0.2, 1.6), jl=(1.3, 2.3), ab=(1.6, 2.7), power=(1.9, 2.5), comet=(2.2, 3.6),
                 pins=(2.3, 3.5), glint=(3.3, 4.2), spark=(3.9, 4.6), pix=(3.6, 4.7), voice=4.55),
}[tl]
N = int(TL["dur"] * SR); L = np.zeros(N); R = np.zeros(N)


def add(x, t0, gain=1.0, pan=0.0):
    s0 = int(t0 * SR)
    if s0 >= N: return
    x = x[: N - s0]
    L[s0:s0 + len(x)] += x * gain * (1 - max(pan, 0))
    R[s0:s0 + len(x)] += x * gain * (1 + min(pan, 0))


def lp(x, a):  # one-pole lowpass (vectorised via cumulative filter would be overkill; lengths are short)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += a * (x[i] - s); y[i] = s
    return y


def sweep_lp(x, a0, a1):
    y = np.empty_like(x); s = 0.0; n = len(x)
    for i in range(n): a = a0 + (a1 - a0) * i / n; s += a * (x[i] - s); y[i] = s
    return y


def whoosh(d, a0=0.01, a1=0.3):
    n = int(d * SR); t = np.arange(n) / SR; nz = rng.standard_normal(n)
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * (t / d) ** 0.5
    y = sweep_lp(nz, a0, a1); y = y - lp(y, 0.01)
    return y * env / (np.abs(y * env).max() + 1e-9)


def impact(d=1.2):
    n = int(d * SR); t = np.arange(n) / SR
    f = 42 + 90 * np.exp(-t / 0.05)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.35)
    click = rng.standard_normal(n) * np.exp(-t / 0.006) * 0.6
    sub = np.tanh(2.2 * boom) * 0.9
    y = sub + lp(click, 0.5)
    return y / np.abs(y).max()


def tick(f=3200, d=0.05):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / 0.008) * np.minimum(t / 0.0005, 1)


def hum(d, f=110):  # electric pulse: buzzy saw with tremolo, lowpassed
    n = int(d * SR); t = np.arange(n) / SR
    saw = 2 * ((f * t) % 1) - 1 + 0.5 * (2 * ((2.01 * f * t) % 1) - 1)
    trem = 0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 14 * t))
    env = np.minimum(t / 0.05, 1) * np.minimum((d - t) / 0.25, 1)
    y = lp(saw * trem, 0.12) * env
    return y / np.abs(y).max()


def shimmer(d):
    n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
    for k, f in enumerate([2637, 3136, 3951, 4699, 5274]):
        y += np.sin(2 * np.pi * f * t + k) * (0.5 + 0.5 * np.sin(2 * np.pi * (7 + k) * t)) * np.exp(-((t - d * (0.3 + 0.1 * k)) / (d * 0.35)) ** 2)
    return y / np.abs(y).max()


def glitch(d):
    n = int(d * SR); y = np.zeros(n); i = 0
    while i < n:
        seg = int(SR * rng.uniform(0.012, 0.045)); f = rng.choice([180, 360, 720, 1440, 2880]) * rng.uniform(0.9, 1.1)
        t = np.arange(seg) / SR; sq = np.sign(np.sin(2 * np.pi * f * t))
        if rng.random() < 0.35: sq = rng.standard_normal(seg)
        y[i:i + seg] = sq[: n - i] * (rng.random() > 0.25)
        i += seg + int(SR * rng.uniform(0, 0.02))
    y = np.round(y * 4) / 4  # bitcrush
    env = np.minimum(np.arange(n) / SR / 0.02, 1) * np.linspace(1, 0.2, n)
    return y * env


def ting(f=2093, d=1.0):
    n = int(d * SR); t = np.arange(n) / SR
    y = sum(a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (0.4 / r ** 0.5)) for r, a in [(1, 1), (2.0, 0.4), (2.76, 0.25), (5.4, 0.1)])
    return y * np.minimum(t / 0.002, 1) / 1.8


def seg(r): return r[0], r[1] - r[0]


# --- place SFX ---
s, d = seg(TL["tri"])
add(whoosh(d * 0.8, 0.005, 0.35), s, 0.55)
add(impact(), s + d * 0.5, 0.9)                         # triangle lands (overshoot peak)
s, d = seg(TL["jl"]); add(whoosh(d * 0.7, 0.03, 0.4), s, 0.45, pan=0.5)    # JL from the left
s, d = seg(TL["ab"])
n = int(d * 0.8 * SR); t = np.arange(n) / SR                                 # ab rising out of the glass
rise = np.sin(2 * np.pi * np.cumsum(180 + 500 * (t / t[-1]) ** 2) / SR) * np.sin(np.pi * t / t[-1]) ** 2
add(lp(rise, 0.2) * 0.8 + whoosh(d * 0.8, 0.05, 0.5) * 0.4, s, 0.45, pan=-0.3)
s, d = seg(TL["power"]); add(hum(d + (TL["comet"][1] - TL["power"][1]), 98), s, 0.28)    # electric pulse while lines light up
s, d = seg(TL["pins"])
for idx in range(14):                                   # one click per pin switching on
    pp = (idx / 14 * 0.8 + 0.12) / 1.25
    add(tick(2600 + 120 * idx), s + pp * d, 0.22, pan=0.4 if idx < 7 else -0.4)
s, d = seg(TL["glint"]); add(shimmer(d * 1.2), s, 0.2)
s, d = seg(TL["pix"]); add(glitch(d * 0.8), s, 0.16, pan=-0.5)
s, d = seg(TL["spark"]); add(ting(), s + d * 0.3, 0.3)

# --- voice: strong robot + echo, still intelligible ---
with wave.open(HERE + "/audio/jlab_raw.wav") as w:
    v = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(float) / 32768; vsr = w.getframerate()
v = v[int(0.22 * vsr): int(1.18 * vsr)]
v = np.interp(np.arange(0, len(v), vsr / SR), np.arange(len(v)), v)          # 24k -> 48k
t = np.arange(len(v)) / SR
ring = v * np.sin(2 * np.pi * 55 * t)                    # ring-mod (metallic robot)
crush = np.round(v[:: 3].repeat(3)[: len(v)] * 24) / 24  # sample-hold + bitcrush
k = int(0.006 * SR); comb = v.copy(); comb[k:] += 0.7 * comb[:-k]               # short comb = metallic resonance
robot = 0.42 * ring + 0.3 * crush + 0.35 * comb + 0.45 * v
robot = robot / np.abs(robot).max()
tail = np.zeros(len(robot) + int(1.6 * SR)); tail[: len(robot)] = robot
for dl, gn in [(0.16, 0.5), (0.32, 0.3), (0.48, 0.18), (0.64, 0.1), (0.8, 0.05)]:   # echo that repeats and fades
    k = int(dl * SR); tail[k:k + len(robot)] += gn * lp(robot, 0.35)
add(tail, TL["voice"], 0.95)
# short boom under the voice
add(impact(0.9) * 0.6, TL["voice"], 0.5)

m = np.stack([L, R], 1)
fo = int(0.25 * SR); m[-fo:] *= np.linspace(1, 0, fo)[:, None]   # fade end
m /= np.abs(m).max() / 0.9
with wave.open(out, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((m * 32767).astype("<i2").tobytes())
print(out)
