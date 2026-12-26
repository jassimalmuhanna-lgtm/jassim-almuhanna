#!/usr/bin/env python3
"""مواء مولّد بالكود (مجاني) لأبو خلف والزتني:  python3 meow.py abu|zatni <mood> out.wav
moods: annoyed زعلان | what مستغرب | no رافض | ok موافق | happy متحمس | plead يترجى | sleepy نعسان | shock مصدوم"""
import sys, wave
import numpy as np
SR = 48000
# mood: (duration, f0 contour multipliers, openness contour, roughness)
MOODS = dict(
    annoyed=(.75, [1.0, 1.12, .95, .62], [.1, 1, .8, .1], .35),   # ماااو نازلة
    what=(.60, [.85, .9, 1.15, 1.6], [.1, .8, 1, .5], .08),       # مياو؟ صاعدة
    no=(.32, [1.05, 1.0, .7], [.3, 1, .1], .45),                  # ماو! قصيرة حادة
    ok=(.45, [.9, 1.1, .95], [.1, .6, .1], .12),                  # مياو قصيرة هادية
    happy=(.65, [1.0, 1.5, 1.3, 1.6], [.2, 1, .8, .7], .03),      # مياو! ترقص
    plead=(1.2, [1.0, 1.3, 1.22, 1.3, .9], [.1, 1, .9, .8, .1], .04),
    sleepy=(1.3, [.9, .95, .75, .5], [.05, .9, .6, 0], .15),
    shock=(.8, [1.2, 2.0, 1.9, 1.5], [.4, 1, 1, .5], .2))

def meow(who='abu', mood='annoyed'):
    d, fc, oc, rough = MOODS[mood]
    base, fs = (300, .88) if who == 'abu' else (520, 1.12)        # أبو خلف خشن، الزتني ناعمة
    n = int(SR * d); t = np.arange(n) / SR; u = np.linspace(0, 1, n)
    curve = lambda c: np.interp(.5 * u + .5 * (.5 - .5 * np.cos(np.pi * u)), np.linspace(0, 1, len(c)), c)
    op = curve(oc); k = max(3, int(SR * .03)); op = np.convolve(np.pad(op, k, 'edge'), np.ones(k) / k, 'same')[k:-k]
    f0 = base * curve(fc) * (1 + .012 * np.sin(2 * np.pi * 6.5 * t) * u)
    ph = 2 * np.pi * np.cumsum(f0) / SR
    front = np.clip(1 - u * 1.6, 0, 1)                            # م -> ي/ا -> و
    F = [(fs * (380 + 620 * op), 130, 1), (fs * (950 + 500 * op + 900 * front * op), 190, .75), (fs * (2700 + 300 * front), 320, .3)]
    s = np.zeros(n)
    for h in range(1, 36):
        f = f0 * h
        env = sum(a / (1 + ((f - c) / b) ** 2) for c, b, a in F) + .015
        s += env * np.sin(ph * h + h * h * .3) / h ** .45 * (f < 11000)
    r = np.random.default_rng(3).normal(0, 1, n)
    s *= 1 + rough * np.sin(2 * np.pi * 38 * t + np.cumsum(r) * .004)
    s += .05 * r * op * np.abs(s).max() * .3
    s *= (.25 + .75 * op) * np.minimum(1, t / .04) * np.minimum(1, (d - t) / .09)
    return s / np.abs(s).max()

if __name__ == '__main__':
    s = meow(sys.argv[1], sys.argv[2]) * .8
    with wave.open(sys.argv[3], 'wb') as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((s * 32767).astype('<i2').tobytes())
