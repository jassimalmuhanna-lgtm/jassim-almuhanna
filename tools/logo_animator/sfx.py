"""مؤثرات صوتية مولدة بالكود (numpy بس، بلا أي صوت خارجي = بلا حقوق).
الاستخدام: python3 sfx.py <style> <dur> <out.wav>
التوقيتات لازم تمشي مع stage.html. الصوت يتعدل لـ -14 LUFS بعدين في animate.py."""
import sys, wave
import numpy as np

SR = 48000


def env_ad(n, a=0.005, d=0.3):
    t = np.arange(n) / SR
    return np.minimum(t / max(a, 1e-4), 1) * np.exp(-t / d)


def band(x, lo, hi):
    """فلتر بالـ FFT (سريع وبسيط)."""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    m = np.clip((f - lo * 0.8) / (lo * 0.2 + 1e-9), 0, 1) * np.clip((hi * 1.25 - f) / (hi * 0.25), 0, 1)
    return np.fft.irfft(X * m, len(x))


def norm(x):
    return x / (np.abs(x).max() + 1e-9)


class Mix:
    def __init__(self, dur, seed=1):
        self.n = int(dur * SR); self.L = np.zeros(self.n); self.R = np.zeros(self.n)
        self.rng = np.random.default_rng(seed); self.dur = dur

    def add(self, x, t0, g=1.0, pan=0.0):
        s = int(t0 * SR)
        if s >= self.n: return
        if s < 0: x = x[-s:]; s = 0
        x = x[: self.n - s]
        self.L[s:s + len(x)] += x * g * np.sqrt(0.5 * (1 - pan)) * 1.414
        self.R[s:s + len(x)] += x * g * np.sqrt(0.5 * (1 + pan)) * 1.414

    # ---------- sound recipes ----------
    def noise(self, d):
        return self.rng.standard_normal(int(d * SR))

    def whoosh(self, d, lo=200, hi=3000, rise=0.6, rev=False):
        n = int(d * SR); t = np.arange(n) / n
        env = np.where(t < rise, (t / rise) ** 2, np.exp(-(t - rise) / (1 - rise + 1e-9) * 3))
        parts = []; k = 8
        for i in range(k):  # sweeping band = chunks with moving centre
            c = lo * (hi / lo) ** (np.sin(np.pi * (i + 0.5) / k) * 0.9)
            parts.append(band(self.noise(d / k + 0.02), c * 0.5, c * 1.6)[: n // k])
        y = np.concatenate(parts); y = np.pad(y, (0, n - len(y)))
        y = norm(y) * env
        return y[::-1].copy() if rev else y

    def riser(self, d, f0=180, f1=1400):
        n = int(d * SR); t = np.arange(n) / SR; u = t / d
        f = f0 * (f1 / f0) ** u
        tone = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + np.sin(2 * np.pi * np.cumsum(f * 1.5) / SR) * 0.2
        y = tone + 0.6 * norm(band(self.noise(d), 800, 7000)) * u
        return norm(y) * u ** 2

    def boom(self, d=1.3, f0=48, sweep=110):
        n = int(d * SR); t = np.arange(n) / SR
        f = f0 + sweep * np.exp(-t / 0.05)
        y = np.tanh(2.0 * np.sin(2 * np.pi * np.cumsum(f) / SR)) * np.exp(-t / 0.4)
        y += 0.5 * band(self.noise(d), 60, 900) * np.exp(-t / 0.03)
        return norm(y)

    def thud(self, d=0.4, f=90):
        n = int(d * SR); t = np.arange(n) / SR
        y = np.sin(2 * np.pi * np.cumsum(f + 60 * np.exp(-t / 0.02)) / SR) * np.exp(-t / 0.09)
        y += 0.4 * band(self.noise(d), 200, 2500) * np.exp(-t / 0.012)
        return norm(y)

    def tick(self, f=3000, d=0.06, decay=0.01):
        n = int(d * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * f * t) * np.exp(-t / decay) * np.minimum(t / 0.0005, 1)

    def bell(self, f, d=2.0, bright=1.0):
        n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
        for r, a, dec in [(1, 1, 1.2), (2.01, 0.5 * bright, 0.7), (3.02, 0.3 * bright, 0.45), (4.17, 0.18 * bright, 0.3), (5.43, 0.1 * bright, 0.2)]:
            y += a * np.sin(2 * np.pi * f * r * t) * np.exp(-t / (dec * d / 2))
        return norm(y) * np.minimum(t / 0.003, 1)

    def shimmer(self, d, count=40, lo=2500, hi=7000):
        y = np.zeros(int(d * SR))
        for i in range(count):
            t0 = self.rng.random() * d * 0.9; f = self.rng.uniform(lo, hi)
            x = self.tick(f, 0.25, 0.05) * self.rng.uniform(0.3, 1)
            s = int(t0 * SR); y[s:s + len(x)] += x[: len(y) - s]
        return norm(y) * np.sin(np.pi * np.arange(len(y)) / len(y)) ** 0.7

    def glitch(self, d):
        n = int(d * SR); y = np.zeros(n); s = 0
        while s < n:
            L = int(self.rng.uniform(0.012, 0.06) * SR); kind = self.rng.integers(0, 4); t = np.arange(L) / SR
            if kind == 0: x = np.sign(np.sin(2 * np.pi * self.rng.uniform(200, 1800) * t))
            elif kind == 1: x = np.round(self.rng.standard_normal(L) * 2) / 2
            elif kind == 2: x = np.sin(2 * np.pi * self.rng.uniform(60, 120) * t) * 1.5
            else: x = np.zeros(L)
            x = x * self.rng.uniform(0.3, 1)
            y[s:s + L] += x[: n - s]; s += L
        return np.clip(y, -1, 1) * 0.8

    def boing(self, d=0.5, f0=170, f1=420):
        n = int(d * SR); t = np.arange(n) / SR
        f = f0 + (f1 - f0) * (1 - np.exp(-t / 0.05)) + 30 * np.sin(2 * np.pi * 12 * t) * np.exp(-t / 0.2)
        return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / 0.16) * np.minimum(t / 0.002, 1)

    def pop(self, f=600):
        n = int(0.12 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(f * 2.5 * np.exp(-t / 0.02) + f) / SR) * np.exp(-t / 0.03)

    def plop(self, f=300):
        n = int(0.18 * SR); t = np.arange(n) / SR
        return np.sin(2 * np.pi * np.cumsum(f * (1 + 2 * (1 - np.exp(-t / 0.04)))) / SR) * np.exp(-t / 0.045) * np.minimum(t / 0.002, 1)

    def scribble(self, d):
        n = int(d * SR); t = np.arange(n) / SR
        y = band(self.noise(d), 1500, 6000)
        am = 0.55 + 0.45 * np.sin(2 * np.pi * (7 + 3 * np.sin(2 * np.pi * 0.9 * t)) * t)
        return norm(y * am) * np.minimum(t / 0.05, 1) * np.minimum((d - t) / 0.1, 1)

    def square(self, f, d, decay=0.08):
        n = int(d * SR); t = np.arange(n) / SR
        return np.sign(np.sin(2 * np.pi * f * t)) * 0.5 * np.exp(-t / decay) * np.minimum(t / 0.001, 1)

    def pad(self, freqs, d, level=1.0):
        n = int(d * SR); t = np.arange(n) / SR; y = np.zeros(n)
        for i, f in enumerate(freqs):
            y += np.sin(2 * np.pi * f * t + i) * (1 + 0.2 * np.sin(2 * np.pi * 0.3 * t + i)) / (i + 1)
        env = np.minimum(t / 0.6, 1) * np.minimum((d - t) / 0.35, 1).clip(0)
        return norm(y) * env * level

    def finish(self, wet=0.25):
        """ريفيرب بسيط بالـ convolution."""
        ir_n = int(1.3 * SR); t = np.arange(ir_n) / SR
        out = []
        for ch in (self.L, self.R):
            ir = self.rng.standard_normal(ir_n) * np.exp(-t / 0.35); ir[0] = 0
            ir = band(ir, 300, 9000); ir /= np.sqrt((ir ** 2).sum())
            m = len(ch) + ir_n; Fx = np.fft.rfft(ch, m) * np.fft.rfft(ir, m)
            rv = np.fft.irfft(Fx, m)[: len(ch)]
            out.append(ch + wet * rv * 0.5)
        y = np.stack(out, 1)
        fade = np.minimum((self.n - np.arange(self.n)) / (0.12 * SR), 1)
        return y * fade[:, None] / (np.abs(y).max() + 1e-9) * 0.7


def build(style, dur):
    m = Mix(dur, seed=sum(map(ord, style)) + 3)
    if style == 'glitch':
        m.add(m.pad([55, 110, 165], dur, 1), 0, 0.10)
        for i, (t0, d) in enumerate([(0.2, 0.18), (0.45, 0.22), (0.75, 0.25), (1.05, 0.2), (1.3, 0.12)]):
            m.add(m.glitch(d), t0, 0.5 - i * 0.05, pan=(-1) ** i * 0.4)
        m.add(m.riser(1.2, 300, 2400), 0.25, 0.25)
        m.add(m.boom(1.6, 45, 120), 1.42, 1.0)
        m.add(m.tick(5200, 0.08), 1.45, 0.35)
        m.add(m.glitch(0.15), 2.45, 0.35, pan=0.3)
        m.add(m.tick(3800, 0.05), 1.58, 0.2)
    elif style == 'shine':
        m.add(m.pad([220, 277.2, 329.6, 440], dur, 1), 0, 0.12)
        m.add(m.whoosh(1.1, 300, 4000, 0.85), 0.0, 0.35)
        m.add(m.shimmer(1.0), 0.95, 0.45)
        m.add(m.bell(880, 2.2), 1.45, 0.55, -0.1); m.add(m.bell(1318.5, 2.0, 0.6), 1.5, 0.35, 0.2)
        for i, tc in enumerate([1.35, 1.57, 1.79]): m.add(m.tick(4200 + 600 * i, 0.2, 0.04), tc, 0.3, (i - 1) * 0.6)
        m.add(m.shimmer(0.7, 20), 2.55, 0.25); m.add(m.bell(1760, 1.2, 0.4), 2.9, 0.18, 0.4)
        m.add(m.boom(1.2, 50, 60), 1.45, 0.3)
    elif style == 'bounce':
        m.add(m.pad([261.6, 329.6, 392], dur, 1), 0, 0.10)
        n = int(0.45 * SR); t = np.arange(n) / SR  # falling whistle
        m.add(np.sin(2 * np.pi * np.cumsum(1400 - 1000 * t / 0.45) / SR) * np.minimum(t / 0.05, 1) * 0.5, 0.15, 0.25)
        for t0, g, f in [(0.6, 1.0, 150), (1.02, 0.6, 210), (1.3, 0.4, 260), (1.46, 0.25, 320)]:
            m.add(m.boing(0.5, f, f * 2.4), t0, g); m.add(m.thud(0.3, 80), t0, g * 0.8)
        m.add(m.pop(700), 0.62, 0.5)
        for i in range(14): m.add(m.tick(m.rng.uniform(2500, 6000), 0.05, 0.008), 0.65 + m.rng.random() * 0.8, 0.25, m.rng.uniform(-0.8, 0.8))
        m.add(m.pop(900), 1.52, 0.45)
    elif style == 'particles':
        m.add(m.pad([196, 293.7, 392], dur, 1), 0, 0.10)
        for i in range(160):
            u = (m.rng.random() ** 0.6); t0 = 0.1 + u * 1.45
            m.add(m.tick(m.rng.uniform(1800, 7500), 0.04, 0.006), t0, 0.12 + 0.2 * u, m.rng.uniform(-0.9, 0.9))
        m.add(m.whoosh(1.5, 200, 5000, 0.95, rev=False), 0.12, 0.45)
        m.add(m.riser(1.4, 200, 1600), 0.2, 0.25)
        m.add(m.boom(1.4, 50, 100), 1.58, 0.9); m.add(m.bell(1046.5, 1.8, 0.7), 1.6, 0.35)
        m.add(m.shimmer(1.2, 18, 4000, 8000), 1.8, 0.18)
    elif style == 'draw':
        m.add(m.pad([174.6, 261.6, 349.2], dur, 1), 0, 0.10)
        m.add(m.scribble(1.33), 0.12, 0.45)
        m.add(m.whoosh(0.8, 300, 3000, 0.7), 1.2, 0.35)
        m.add(m.bell(698.5, 2.0, 0.8), 1.9, 0.5); m.add(m.thud(0.4, 70), 1.9, 0.45)
    elif style == 'zoom':
        m.add(m.pad([41.2, 82.4, 123.5], dur, 1), 0, 0.18)
        braam = m.boom(2.4, 38, 30) * 0.7 + m.pad([55, 82.4, 110, 164.8], 2.4, 0.5)
        m.add(norm(braam), 0.05, 0.9)
        m.add(m.whoosh(1.5, 80, 1200, 0.15, rev=False), 0.02, 0.45)
        m.add(m.whoosh(0.9, 500, 6000, 0.5), 1.25, 0.3, 0.5)
        m.add(m.boom(1.5, 42, 70), 1.75, 0.6); m.add(m.bell(523.3, 1.5, 0.3), 1.85, 0.2)
    elif style == 'ink':
        m.add(m.pad([233.1, 293.7, 349.2], dur, 1), 0, 0.10)
        liquid = band(m.noise(1.4), 120, 1200) * (0.6 + 0.4 * np.sin(2 * np.pi * 5 * np.arange(int(1.4 * SR)) / SR))
        m.add(norm(liquid) * np.sin(np.pi * np.arange(len(liquid)) / len(liquid)), 0.1, 0.4)
        for i in range(12): m.add(m.plop(m.rng.uniform(200, 600)), 0.25 + m.rng.random() * 0.75, 0.35, m.rng.uniform(-0.7, 0.7))
        m.add(m.whoosh(0.7, 150, 1500, 0.6), 1.15, 0.3)
        m.add(m.thud(0.5, 60), 1.8, 0.6); m.add(m.bell(932.3, 1.6, 0.5), 1.82, 0.3)
    elif style == 'flip':
        m.add(m.pad([146.8, 220, 293.7], dur, 1), 0, 0.10)
        d = 1.62; n = int(d * SR); t = np.arange(n) / SR
        speed = np.exp(-t / 0.5); rot = np.cumsum(speed) / SR * 9
        flutter = norm(band(m.noise(d), 300, 3500)) * (0.4 + 0.6 * np.abs(np.sin(np.pi * rot))) * speed
        m.add(flutter * np.minimum(t / 0.05, 1), 0.08, 0.55)
        m.add(m.thud(0.5, 75), 1.7, 0.9); m.add(m.tick(2400, 0.12, 0.02), 1.7, 0.3)
        m.add(m.bell(1174.7, 1.4, 0.6), 1.25, 0.3, 0.3)
        m.add(m.boom(1.2, 50, 60), 1.7, 0.35)
    elif style == 'pixel':
        m.add(m.pad([130.8, 196, 261.6], dur, 1), 0, 0.10)
        notes = [261.6, 329.6, 392, 523.3, 659.3, 784, 1046.5, 1318.5]
        for i, f in enumerate(notes): m.add(m.square(f, 0.14), 0.15 + i * 1.3 / 8, 0.3)
        m.add(m.square(1046.5, 0.09, 0.05), 1.45, 0.35); m.add(m.square(1568, 0.4, 0.15), 1.53, 0.35)
        m.add(m.thud(0.35, 70), 1.45, 0.5)
        for i in range(8): m.add(m.square(2093 if i % 2 else 1760, 0.03, 0.01), 1.6 + i * 0.075, 0.15)
    else:
        raise SystemExit('ستايل مو معروف: ' + style)
    return m.finish(0.35 if style in ('shine', 'zoom', 'draw') else 0.22)


def write(y, out):
    y16 = (np.clip(y, -1, 1) * 32767).astype('<i2')
    with wave.open(out, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y16.tobytes())


if __name__ == '__main__':
    style, dur, out = sys.argv[1], float(sys.argv[2]), sys.argv[3]
    write(build(style, dur), out)
