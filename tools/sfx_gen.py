#!/usr/bin/env python3
"""مولّد مؤثرات صوتية بالكود: مجاني ١٠٠٪ وملكنا (ما في حقوق لأحد)، بدون نت.

الأصوات: whoosh (سحبة)، whoosh-short، riser (تصاعد قبل الكشف)، impact (ضربة/بوم)،
pop (فقعة لظهور نص)، click (نقرة)، glitch (تشويش ديجيتال)، sparkle (لمعة نجوم)،
chime (جرس ناعم لكوخ روزا)، swipe (سحبة خفيفة للانتقال)، ding (تنبيه).

أمثلة:
  python3 tools/sfx_gen.py whoosh طلع.wav
  python3 tools/sfx_gen.py riser طلع.wav --dur 2
  python3 tools/sfx_gen.py --all مجلد/      (يطلع كل الأصوات مرة وحدة)
يحتاج numpy بس. الصوت WAV ستيريو 48kHz، الذروة -3dB.
"""
import argparse, os, sys, wave

import numpy as np

SR = 48000
rng = np.random.default_rng(7)


def t_(d):
    return np.arange(int(SR * d)) / SR


def env(n, a=0.01, r=0.3, shape=3.0):
    """غلاف صوت: دخلة سريعة وطلعة ناعمة."""
    t = np.linspace(0, 1, n)
    at = max(int(n * a), 1)
    e = np.ones(n)
    e[:at] = np.linspace(0, 1, at)
    e[at:] = (1 - np.linspace(0, 1, n - at)) ** shape
    return e


def lowpass_sweep(x, f0, f1):
    """فلتر يتحرك ترددياً (بسيط، one-pole)."""
    fc = np.geomspace(f0, f1, len(x))
    a = np.exp(-2 * np.pi * fc / SR)
    y = np.zeros_like(x)
    prev = 0.0
    for i in range(len(x)):
        prev = (1 - a[i]) * x[i] + a[i] * prev
        y[i] = prev
    return y


def pan_sweep(m, left_to_right=True):
    p = np.linspace(0, 1, len(m)) if left_to_right else np.linspace(1, 0, len(m))
    return np.stack([m * np.cos(p * np.pi / 2), m * np.sin(p * np.pi / 2)], 1)


def whoosh(d=0.7):
    n = int(SR * d)
    noise = rng.standard_normal(n)
    up = np.concatenate([np.geomspace(300, 5000, n // 2), np.geomspace(5000, 400, n - n // 2)])
    # فلتر بتردد يطلع وينزل
    a = np.exp(-2 * np.pi * up / SR)
    y = np.zeros(n); prev = 0.0
    for i in range(n):
        prev = (1 - a[i]) * noise[i] + a[i] * prev
        y[i] = prev
    t = np.linspace(0, 1, n)
    e = np.sin(np.pi * t) ** 1.5
    return pan_sweep(y * e)


def swipe(d=0.35):
    return whoosh(d)


def riser(d=1.8):
    t = t_(d)
    f = np.geomspace(150, 1600, len(t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    tone = np.sin(ph) + 0.5 * np.sin(2.01 * ph) + 0.3 * np.sin(3.02 * ph)
    noise = lowpass_sweep(rng.standard_normal(len(t)), 200, 9000)
    e = (t / d) ** 2
    m = (0.5 * tone + 1.2 * noise) * e
    return np.stack([m, np.roll(m, 240)], 1)


def impact(d=1.4):
    t = t_(d)
    f = 120 * np.exp(-t * 6) + 38
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.5)
    hit = lowpass_sweep(rng.standard_normal(len(t)), 4000, 200) * np.exp(-t * 25)
    m = np.tanh(1.8 * body + 1.5 * hit)
    return np.stack([m, m], 1)


def pop(d=0.18):
    t = t_(d)
    f = 900 * np.exp(-t * 30) + 300
    m = np.sin(2 * np.pi * np.cumsum(f) / SR) * env(len(t), 0.02, 1, 4)
    return np.stack([m, m], 1)


def click(d=0.06):
    t = t_(d)
    m = (np.sin(2 * np.pi * 2500 * t) + 0.5 * rng.standard_normal(len(t))) * np.exp(-t * 120)
    return np.stack([m, m], 1)


def glitch(d=0.6):
    n = int(SR * d)
    out = np.zeros(n)
    pos = 0
    while pos < n:
        seg = int(SR * rng.uniform(0.015, 0.06))
        kind = rng.integers(0, 3)
        tt = np.arange(seg) / SR
        if kind == 0:
            s = np.sign(np.sin(2 * np.pi * rng.uniform(200, 2000) * tt))
        elif kind == 1:
            s = np.round(rng.standard_normal(seg) * 3) / 3
        else:
            s = np.zeros(seg)
        out[pos:pos + seg] = s[: n - pos] * 0.7
        pos += seg
    m = out * env(n, 0.005, 1, 0.5)
    return np.stack([m, np.roll(m, 300)], 1)


def bell(freqs, d, decay):
    t = t_(d)
    m = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * decay * (1 + i * 0.6)) / (i + 1)
            for i, f in enumerate(freqs))
    return m * env(len(t), 0.003, 1, 0.1)


def chime(d=1.6):
    notes = [1046.5, 1318.5, 1568.0]  # دو مي صول
    n = int(SR * d)
    out = np.zeros((n, 2))
    for k, f in enumerate(notes):
        b = bell([f, f * 2.76, f * 5.4], d - k * 0.12, 3)
        st = int(SR * 0.12 * k)
        pan = [0.3, 0.5, 0.7][k]
        out[st:st + len(b), 0] += b * (1 - pan)
        out[st:st + len(b), 1] += b * pan
    return out


def sparkle(d=1.2):
    n = int(SR * d)
    out = np.zeros((n, 2))
    for k in range(14):
        f = rng.uniform(2500, 6000)
        b = bell([f, f * 1.5], 0.35, 14)
        st = int(rng.uniform(0, d - 0.36) * SR)
        p = rng.uniform(0, 1)
        out[st:st + len(b), 0] += b * (1 - p) * 0.6
        out[st:st + len(b), 1] += b * p * 0.6
    return out * env(n, 0.05, 1, 1.2)[:, None]


def ding(d=0.9):
    b = bell([1760, 1760 * 2.4], d, 5)
    return np.stack([b, b], 1)


SOUNDS = {"whoosh": whoosh, "whoosh-short": lambda d=None: whoosh(0.35), "swipe": swipe,
          "riser": riser, "impact": impact, "pop": pop, "click": click, "glitch": glitch,
          "sparkle": sparkle, "chime": chime, "ding": ding}


def save(x, path):
    x = x / (np.max(np.abs(x)) + 1e-9) * 10 ** (-3 / 20)
    pcm = (x * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(pcm.tobytes())
    print("تم:", path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("name", nargs="?", choices=list(SOUNDS))
    p.add_argument("out", nargs="?")
    p.add_argument("--dur", type=float)
    p.add_argument("--all")
    a = p.parse_args()
    if a.all:
        os.makedirs(a.all, exist_ok=True)
        for k, f in SOUNDS.items():
            save(f(), os.path.join(a.all, f"{k}.wav"))
        return
    if not a.name or not a.out:
        p.error("لازم اسم الصوت واسم الملف، أو --all مجلد")
    f = SOUNDS[a.name]
    save(f(a.dur) if a.dur else f(), a.out)


if __name__ == "__main__":
    main()
