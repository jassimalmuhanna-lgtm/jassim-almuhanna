import numpy as np
from scipy.signal import lfilter, butter
from scipy.io import wavfile
SR = 44100
DUR = 31.5
out = np.zeros(int(SR * DUR))
rng = np.random.default_rng(7)

def add(sig, t):
    i = int(t * SR); j = min(len(out), i + len(sig))
    out[i:j] += sig[: j - i]

def ks(freq, dur, amp=0.5, bright=0.6):
    """plucked string (saz-like) via Karplus-Strong"""
    n = int(SR * dur); N = int(SR / freq)
    ex = np.zeros(n); burst = rng.uniform(-1, 1, N)
    b, a = butter(1, bright); burst = lfilter(b, a, burst)
    ex[:N] = burst
    d = 0.996
    aa = np.zeros(N + 2); aa[0] = 1; aa[N] = -0.5 * d; aa[N + 1] = -0.5 * d
    y = lfilter([1], aa, ex)
    # metallic body: add octave sympathetic shimmer
    env = np.minimum(1, np.arange(n) / (0.002 * SR))
    return amp * y * env

def note(name):
    m = {'D3':146.83,'A3':220.0,'D4':293.66,'Eb4':311.13,'F#4':369.99,'G4':392.0,'A4':440.0,'Bb4':466.16,'C5':523.25,'D5':587.33,'Eb5':622.25,'F#5':739.99,'G5':783.99,'A5':880.0}
    return m[name]

def saz(name, t, dur, tremolo=False, amp=0.32):
    f = note(name)
    if tremolo:
        k = 0; step = 0.085
        while k * step < dur:
            a = amp * (0.75 if k % 2 else 0.55) * (1 - 0.3 * k * step / dur)
            add(ks(f, 0.5, a, 0.55), t + k * step); k += 1
    else:
        add(ks(f, min(dur + 1.2, 2.5), amp), t)
        add(ks(f * 2, min(dur + 0.8, 2.0), amp * 0.18, 0.8), t + 0.004)

def ney(name, t, dur, amp=0.09):
    f = note(name) / 2 if note(name) > 500 else note(name)
    n = int(SR * dur); tt = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * tt) * np.minimum(1, tt / 0.6)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.25 * np.sin(2 * ph) + 0.08 * np.sin(3 * ph)
    breath = lfilter(*butter(2, [f * 0.8 / (SR / 2), f * 3 / (SR / 2)], 'band'), rng.normal(0, 1, n)) * 0.6
    env = np.minimum(1, tt / 0.35) * np.minimum(1, (dur - tt) / 0.5)
    add(amp * (tone + breath) * env, t)

def drone(t0, t1, amp, fs=(73.42, 110.0, 146.83)):
    n = int(SR * (t1 - t0)); tt = np.arange(n) / SR
    s = sum(np.sin(2 * np.pi * f * tt + i) * (0.6 ** i) for i, f in enumerate(fs))
    env = np.minimum(1, tt / 1.5) * np.minimum(1, (t1 - t0 - tt) / 0.4)
    add(amp * s * env, t0)

def frame_drum(t, deep=True, amp=0.35):
    n = int(SR * 0.45); tt = np.arange(n) / SR
    if deep:
        f = 70 * np.exp(-tt * 6) + 55
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
    else:
        s = lfilter(*butter(2, [2000 / (SR / 2), 7000 / (SR / 2)], 'band'), rng.normal(0, 1, n)) * np.exp(-tt * 40) * 0.7
    add(amp * s, t)

# ---- ACT 1 (0-7.8): tension drone + ticking, under street sound
drone(0, 7.8, 0.05, (73.42, 77.78, 110))
for k in range(int(7.6 / 0.4)):
    frame_drum(k * 0.4, deep=(k % 4 == 0), amp=0.12 + 0.012 * k)
# rising riser
n = int(SR * 2.0); tt = np.arange(n) / SR
riser = lfilter(*butter(2, 0.2), rng.normal(0, 1, n)) * (tt / 2.0) ** 2 * 0.25
add(riser, 5.8)
out[int(7.8 * SR):int(8.6 * SR)] = 0  # hard silence for the pause
out[int(7.75 * SR):int(7.8 * SR)] *= np.linspace(1, 0, int(0.05 * SR))

# ---- ACT 2 (8.6-27.4): Hicaz on D, ~72 bpm
B = 60 / 78
t = 8.8
drone(8.6, 31.0, 0.035)
phrase1 = [('A4', 1, False), ('G4', .5, False), ('F#4', .5, False), ('Eb4', 1, False), ('D4', 2, True)]
phrase2 = [('F#4', .5, False), ('G4', .5, False), ('A4', 1, False), ('Bb4', .5, False), ('A4', .5, False), ('G4', 1, False), ('A4', 2, True)]
phrase3 = [('D5', 1, False), ('C5', .5, False), ('Bb4', .5, False), ('A4', 1, False), ('G4', .5, False), ('F#4', .5, False), ('G4', 1, False), ('A4', 2, True)]
phrase4 = [('Bb4', .5, False), ('A4', .5, False), ('G4', .5, False), ('F#4', .5, False), ('Eb4', 1, False), ('D4', 3, True)]
for ph in (phrase1, phrase2, phrase3, phrase4):
    for nm, beats, trem in ph:
        saz(nm, t, beats * B, trem)
        t += beats * B
print('melody ends', t)
# ney pad joins for warmth
ney('A4', 13.2, 3.2); ney('D4', 16.6, 3.0); ney('F#4', 19.6, 2.6)
ney('A4', 22.2, 2.6, 0.11); ney('D5', 24.8, 2.8, 0.12)
# soft frame drum from 15s (aksak feel 2+2+2+3 in eighths)
e = B / 2
pat = [1, 0, 2, 0, 2, 0, 1, 0, 2]
tt0 = 15.2
while tt0 < 27.2:
    for k, p in enumerate(pat):
        if p and tt0 + k * e < 27.2:
            frame_drum(tt0 + k * e, deep=(p == 1), amp=0.16 if p == 1 else 0.10)
    tt0 += 9 * e
# final resolve on the logo (27.4)
for nm in ('D4', 'A4', 'D5'):
    saz(nm, 27.4, 3.5, False, 0.3)
ney('D4', 27.4, 3.6, 0.1)
frame_drum(27.4, True, 0.4)

# simple reverb (feedback delays)
rev = out.copy()
for dl, g in ((0.031, .35), (0.047, .3), (0.071, .25), (0.113, .2)):
    d = int(dl * SR); rev[d:] += g * out[:-d]
mix = 0.8 * out + 0.35 * rev
mix[int(7.8 * SR):int(8.6 * SR)] = 0
fade = int(1.2 * SR); mix[-fade:] *= np.linspace(1, 0, fade)
mix /= np.max(np.abs(mix)) + 1e-9
st = np.stack([mix * 0.9, np.roll(mix, 220) * 0.9], 1)
wavfile.write('/tmp/claude-0/s/409152755040/scratchpad/ist/music.wav', SR, (st * 32767 * 0.85).astype(np.int16))
print('ok')
