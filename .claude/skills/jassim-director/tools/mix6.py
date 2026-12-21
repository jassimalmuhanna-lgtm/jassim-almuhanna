import numpy as np, subprocess, os
from scipy.io import wavfile
from scipy.signal import lfilter, butter, resample
SR = 44100; DUR = 31.0
D = '/tmp/claude-0/s/409152755040/scratchpad/ist/'
U = '/root/.claude/uploads/de6f46bf-42c8-5b3b-a894-6f86f5ba50b3/'
rng = np.random.default_rng(5)
N = int(SR * DUR)
street = np.zeros((N, 2)); sfx = np.zeros((N, 2)); vo = np.zeros((N, 2))

def load(path, ss=0, t=None, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-ss', str(ss)] + (['-t', str(t)] if t else []) + ['-i', path, '-vn', '-ac', '2', '-ar', str(SR)]
    if af: cmd += ['-af', af]
    cmd += ['-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True).stdout, np.float32).reshape(-1, 2).astype(np.float64)
    return a

def place(buf, a, t, gain=1.0, fi=0.05, fo=0.08):
    a = a.copy() * gain; n = len(a)
    if n == 0: return
    fi_n, fo_n = int(fi * SR), int(fo * SR)
    if fi_n: a[:fi_n] *= np.linspace(0, 1, min(fi_n, n))[:, None][:len(a[:fi_n])]
    if fo_n: a[-fo_n:] *= np.linspace(1, 0, min(fo_n, n))[:, None][-len(a[-fo_n:]):]
    i = int(t * SR); j = min(N, i + n); buf[i:j] += a[: j - i]

f = lambda k: U + [x for x in os.listdir(U) if x.startswith(k)][0]
def norm(a, db):
    r = np.sqrt(np.mean(a ** 2)) + 1e-9; return a / r * 10 ** (db / 20)

# ---- street sound
amb0=norm(load(f('b9fc4db6'), 10, 12), -24)
pos=np.cumsum(np.concatenate([np.ones(int(0.6*SR)), np.linspace(1,2.2,int(0.5*SR)), np.linspace(2.2,3,int(1.2*SR))]))
pos=pos[pos<len(amb0)-1].astype(int)
place(street, norm(load(f('4e83da6c'), 0.8, 10.4, 'atempo=2'), -21), 0.0, 1, 0.2, 0.3)

place(street, norm(load(f('6c43fc1c'), 1.9, 2.15), -13.5), 4.92, 1, 0.12, 0.15)
night = norm(load(f('0d87c73f'), 2.5, 0.8), -22)
place(street, night[: int(0.5 * SR)], 7.0, 1, 0.02, 0.0)
# tape stop: last 0.3s slowed down progressively
seg = night[int(0.5 * SR): int(0.8 * SR)]
idx = np.cumsum(np.linspace(1, 0.05, int(0.3 * SR)))
idx = idx[idx < len(seg) - 1].astype(int)
place(street, seg[idx] * np.linspace(1, 0, len(idx))[:, None], 7.5, 1, 0, 0.02)
# act 2 soft ambience (kept low under music)
amb = norm(load(f('b9fc4db6'), 36, 14), -33)
place(street, amb, 8.7, 1, 1.0, 1.0)

place(street, norm(load(f('19a57f62'), 0, 3.6), -30), 25.0, 1, 0.4, 1.0)
street[int(7.8 * SR):int(8.6 * SR)] = 0

# ---- synthesized sfx
def whoosh(dur=0.45, up=True, amp=0.35, lo=300, hi=6000):
    n = int(SR * dur); tt = np.linspace(0, 1, n)
    x = rng.normal(0, 1, n); y = np.zeros(n)
    # sweep a bandpass by chunks
    ch = 256
    for k in range(0, n, ch):
        p = tt[k]; fc = lo * (hi / lo) ** (p if up else 1 - p)
        b, a = butter(2, [max(50, fc * 0.6) / (SR / 2), min(SR / 2 - 100, fc * 1.6) / (SR / 2)], 'band')
        y[k:k + ch] = lfilter(b, a, x[k:k + ch])
    env = np.sin(np.pi * tt) ** 1.5
    pan = np.linspace(-0.7, 0.7, n) if up else np.linspace(0.7, -0.7, n)
    y = y * env * amp / (np.abs(y).max() + 1e-9)
    return np.stack([y * (1 - pan) / 1.4, y * (1 + pan) / 1.4], 1)

def click(amp=0.5, f0=2200):
    n = int(SR * 0.06); tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * f0 * tt) * np.exp(-tt * 120) + rng.normal(0, 1, n) * np.exp(-tt * 300) * 0.4
    y2 = np.sin(2 * np.pi * 120 * tt) * np.exp(-tt * 40)
    y = (y * 0.6 + y2) * amp; return np.stack([y, y], 1)

def sparkle(dur=0.5, amp=0.18):
    n = int(SR * dur); y = np.zeros(n)
    for k in range(14):
        t0 = rng.uniform(0, dur * 0.8); fq = rng.uniform(2500, 6000); m = int(SR * 0.08); tt = np.arange(m) / SR
        i = int(t0 * SR); y[i:i + m] += np.sin(2 * np.pi * fq * tt)[: len(y[i:i + m])] * np.exp(-tt * 50)[: len(y[i:i + m])]
    y *= amp / (np.abs(y).max() + 1e-9); return np.stack([y, np.roll(y, 90)], 1)

def pop(amp=0.12):
    n = int(SR * 0.05); tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * (500 + 900 * np.exp(-tt * 60)) * tt) * np.exp(-tt * 70) * amp
    return np.stack([y, y], 1)

def boom(amp=0.5):
    n = int(SR * 1.2); tt = np.arange(n) / SR
    y = np.sin(2 * np.pi * np.cumsum(45 + 40 * np.exp(-tt * 5)) / SR) * np.exp(-tt * 3.5) * amp
    return np.stack([y, y], 1)

def modal(parts, decs, amp, dur=1.0):
    n=int(SR*dur); tt=np.arange(n)/SR
    y=sum(np.sin(2*np.pi*f*tt+rng.uniform(0,6))*np.exp(-tt*d)*(0.7**i) for i,(f,d) in enumerate(zip(parts,decs)))
    y=y+rng.normal(0,1,n)*np.exp(-tt*400)*0.3
    y=y*amp/np.abs(y).max(); return np.stack([y,y],1)
spoon=lambda a=0.22: modal([3150,5080,7920,10400],[18,26,34,40],a,0.4)
glass=lambda a=0.2: modal([2600,4430,6910],[9,14,20],a,0.7)
def bell(a=0.3, f0=1180):
    return modal([f0,f0*2.0,f0*2.76,f0*4.07,f0*5.4],[3.5,4,5,7,9],a,1.6)
def step(a=0.18):
    n=int(SR*0.12); tt=np.arange(n)/SR
    y=lfilter(*butter(2,900/(SR/2)),rng.normal(0,1,n))*np.exp(-tt*45)+np.sin(2*np.pi*70*tt)*np.exp(-tt*35)*0.6
    y=y*a/np.abs(y).max(); return np.stack([y,y],1)
def rumble(dur,a=0.2):
    n=int(SR*dur); tt=np.linspace(0,1,n)
    y=lfilter(*butter(2,220/(SR/2)),rng.normal(0,1,n))
    y=y*np.sin(np.pi*tt)**1.2; y=y*a/np.abs(y).max(); return np.stack([y,y],1)
place(sfx, spoon(0.20), 24.05, 1,0,0); place(sfx, spoon(0.16), 24.3, 1,0,0); place(sfx, glass(0.16), 24.55,1,0,0)
place(street, norm(load(f('b9fc4db6'), 10, 2.4), -25), 24.0, 1, 0.2, 0.4)
place(street, norm(load(f('0d87c73f'), 5.0, 2.2), -24), 21.9, 1, 0.3, 0.3)
place(sfx, whoosh(0.8, True, 0.18, 150, 3000), 2.7, 1, 0.2, 0.2)
place(sfx, rumble(2.2,0.2), 1.4, 1,0,0)
place(sfx, bell(0.26), 6.93, 1,0,0); place(sfx, bell(0.22), 7.25, 1,0,0)
place(sfx, click(0.5, 1800), 7.74, 1, 0, 0); place(sfx, boom(0.3), 7.76, 1, 0, 0.3)
place(sfx, whoosh(0.5, True, 0.22, 200, 4000), 8.35, 1, 0, 0)
place(sfx, whoosh(0.7, True, 0.18, 300, 6000), 10.85, 1, 0, 0)
place(sfx, whoosh(0.55, True, 0.22, 150, 5000), 12.9, 1, 0, 0)

for t in np.arange(17.45, 18.9, 0.46): place(sfx, step(0.12), t, 1,0,0)

place(sfx, rumble(2.0,0.2), 17.6, 1,0,0)


for t in np.arange(25.2, 27.2, 0.56): place(sfx, step(0.08), t, 1,0,0)
def zap(a=0.15, dur=0.25):
    n=int(SR*dur); tt=np.arange(n)/SR
    y=np.sign(np.sin(2*np.pi*(900-2400*tt)*tt))*rng.normal(1,0.3,n)*np.exp(-tt*14)
    y=lfilter(*butter(2,[300/(SR/2),6000/(SR/2)],'band'),y); y=y*a/np.abs(y).max(); return np.stack([y,-y*0.8],1)
def hiss(dur=1.6, a=0.22):
    n=int(SR*dur); tt=np.linspace(0,1,n)
    y=lfilter(*butter(2,[2500/(SR/2),9000/(SR/2)],'band'),rng.normal(0,1,n))*np.sin(np.pi*tt**0.7)**1.5
    y=y*a/np.abs(y).max(); return np.stack([y,np.roll(y,300)],1)
def rise(dur=0.9, a=0.25):
    n=int(SR*dur); tt=np.arange(n)/SR
    y=np.sin(2*np.pi*(80*tt+140*tt**2/dur))*np.sin(np.pi*tt/dur)
    y=y+lfilter(*butter(2,1500/(SR/2)),rng.normal(0,1,n))*0.3*(tt/dur)
    y=y*a/np.abs(y).max(); return np.stack([y,y],1)
place(sfx, hiss(2.4, 0.22), 24.1, 1, 0.3, 0.4)
place(sfx, whoosh(0.55, True, 0.3, 120, 5000), 0.1, 1, 0, 0); place(sfx, boom(0.3), 0.55, 1, 0, 0.3); place(sfx, click(0.35, 1800), 0.12, 1, 0, 0)
def lap(dur=2.0, a=0.1):
    n=int(SR*dur); tt=np.arange(n)/SR
    y=lfilter(*butter(2,[200/(SR/2),1400/(SR/2)],'band'),rng.normal(0,1,n))*(0.6+0.4*np.sin(2*np.pi*1.3*tt))**2
    y=y*np.sin(np.pi*tt/dur); y=y*a/np.abs(y).max(); return np.stack([y,np.roll(y,500)],1)
place(sfx, lap(2.0, 0.12), 13.2, 1, 0.2, 0.3)
for t in np.arange(13.4, 15.0, 0.21): place(sfx, step(0.035) if 'step' in dir() else pop(0.02), t, 1, 0, 0)
place(sfx, sparkle(0.9, 0.1), 24.9, 1, 0.1, 0.3)
place(sfx, rise(1.0, 0.28), 15.2, 1, 0, 0.2); place(sfx, boom(0.28), 16.0, 1, 0, 0.3)
for t in (16.3, 16.6, 16.9): place(sfx, boom(0.18), t, 1, 0, 0.1)
place(sfx, whoosh(0.7, True, 0.28, 100, 5000), 16.85, 1, 0, 0)
place(sfx, whoosh(0.6, False, 0.24, 120, 4000), 19.65, 1, 0, 0); place(sfx, pop(0.12), 20.15, 1, 0, 0)
place(sfx, whoosh(0.7, True, 0.26, 100, 4000), 21.55, 1, 0, 0); place(sfx, bell(0.26), 22.0, 1,0,0); place(sfx, bell(0.2), 22.3, 1,0,0)

for t in (15.8, 16.2): place(sfx, pop(0.08), t, 1, 0, 0)
place(sfx, whoosh(0.6, True, 0.22, 150, 3000), 26.9, 1, 0, 0)
place(sfx, sparkle(0.9, 0.18), 27.45, 1, 0, 0.3)
for t in (0.4, 1.33, 3.2, 3.6, 5.2, 9.07, 9.47, 11.4, 11.73, 13.4, 13.73, 17.53, 17.93, 20.0, 20.4, 22.2, 22.67, 25.0, 25.4, 28.07, 28.87, 29.27):
    place(sfx, pop(0.07), t, 1, 0, 0)

# ---- voice (whisper)
def wav(p):
    sr, a = wavfile.read(p); a = a.astype(np.float64) / 32768
    a = resample(a, int(len(a) * SR / sr))
    a = lfilter(*butter(2, 90 / (SR / 2), 'high'), a)
    # trim silence
    th = 0.02 * np.abs(a).max(); nz = np.where(np.abs(a) > th)[0]
    a = a[max(0, nz[0] - 800): nz[-1] + 4000]
    return np.stack([a, a], 1)
V = D + 'vo/'
w4 = V + 'w4.wav' if os.path.exists(V + 'w4.wav') else V + 'l4_Achernar.wav'
lines = [(V + 'w1.wav', 7.95), (V + 'w2.wav', 22.35), (V + 'w3.wav', 25.15), (w4, 28.0)]
vo_env = np.zeros(N)
for p, t in lines:
    a = norm(wav(p), -17); place(vo, a, t, 1, 0.02, 0.1)
    i = int(t * SR); vo_env[i:i + len(a)] = 1
print('vo lengths', [round(len(wav(p)) / SR, 2) for p, _ in lines])

# ---- music + ducking under voice
sr, m = wavfile.read(D + 'music.wav'); m = m.astype(np.float64) / 32768
m = m[:N]; m = np.pad(m, ((0, N - len(m)), (0, 0)))
duck = np.convolve(vo_env, np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
music_gain = 0.55 * (1 - 0.45 * np.clip(duck, 0, 1))
i0,i1=int(4.9*SR),int(7.0*SR); music_gain[i0:i1]*=0.28
# adaptive: quiet street -> music fills; loud/characterful street -> music steps back
env = np.convolve(np.abs(street).mean(1), np.ones(int(0.4*SR))/int(0.4*SR), 'same')
lv = np.clip(env / (np.percentile(env, 95) + 1e-9), 0, 1)
music_gain *= (1.3 - 0.6 * lv)
mix = street * 1.0 + sfx * 0.9 + vo * 1.0 + m * music_gain[:, None]
# the pause: everything silent except the whisper
mix[int(7.82 * SR):int(8.6 * SR)] = vo[int(7.82 * SR):int(8.6 * SR)] + sfx[int(7.82 * SR):int(8.6 * SR)] * 0.6
# soft limiter
mix = np.tanh(mix * 1.6) / 1.6
mix /= np.abs(mix).max(); mix *= 0.89
fo = int(0.6 * SR); mix[-fo:] *= np.linspace(1, 0, fo)[:, None]
wavfile.write(D + 'mix6.wav', SR, (mix * 32767).astype(np.int16))
wavfile.write(D + 'sfx_only.wav', SR, (np.clip(sfx, -1, 1) * 32767).astype(np.int16))
print('ok')
