# Builds timeline.json + free synthesized SFX/music + final audio mix.
import json, subprocess, os, numpy as np, wave
os.chdir(os.path.dirname(os.path.abspath(__file__)))
os.makedirs('build', exist_ok=True)
SR = 44100
TEMPO = 1.12
L = json.load(open('lines.json'))

def dur(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))

# speed up voices a bit for a snappy reel
t = 0.25
lines = []
for l in L:
    src = f"audio/{l['id']}_{l['who']}.wav"; out = f"build/{l['id']}.wav"
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-af', f'atempo={TEMPO},aresample={SR}', '-ac', '1', out], check=True)
    d = dur(out)
    lines.append({'id': l['id'], 'who': l['who'], 'text': l['text'], 'start': round(t, 3), 'dur': round(d, 3)})
    t += d + 0.12
    if l['id'] == '07':
        t += 3.2  # hold on the price list
total = round(t + 1.0, 2)

# visual beats (seconds from line start, as fraction of duration)
BEATS = {'01': [0, .45, .75], '02': [.05, .55], '03': [.05, .3, .5, .7], '04': [0], '05': [0, .22, .5, .75],
         '06': [0], '07': [0, .55], '08': [0, .45]}
events = []
for ln in lines:
    for k, f in enumerate(BEATS[ln['id']]):
        events.append({'id': ln['id'], 'k': k, 't': round(ln['start'] + f * ln['dur'], 3)})
l7 = next(x for x in lines if x['id'] == '07')
price0 = round(l7['start'] + .55 * l7['dur'] + .35, 3)
json.dump({'lines': lines, 'events': events, 'price0': price0, 'priceStep': .42, 'total': total}, open('build/timeline.json', 'w'), ensure_ascii=False, indent=1)

# ---------- synth helpers ----------
rng = np.random.default_rng(7)
def env(n, a=.005, r=.2):
    tt = np.arange(n) / SR
    return np.minimum(tt / a, 1) * np.exp(-tt / r)
def whoosh(d=.45):
    n = int(SR * d); x = rng.standard_normal(n)
    out = np.zeros(n); y = 0; tt = np.arange(n) / n
    cut = .02 + .25 * np.sin(np.pi * tt) ** 2
    for i in range(n):
        y += cut[i] * (x[i] - y); out[i] = y
    return out * np.sin(np.pi * tt) ** 1.5 * 3
def pop(f=900):
    n = int(SR * .12); tt = np.arange(n) / SR
    fr = f * np.exp(-tt * 18) + 200
    return np.sin(2 * np.pi * np.cumsum(fr) / SR) * env(n, .001, .035)
def ding(f=1568):
    n = int(SR * .9); tt = np.arange(n) / SR
    s = np.sin(2*np.pi*f*tt) + .5*np.sin(2*np.pi*f*2.01*tt) + .25*np.sin(2*np.pi*f*3.02*tt)
    return s * env(n, .002, .25) * .5
def boom():
    n = int(SR * .8); tt = np.arange(n) / SR
    fr = 140 * np.exp(-tt * 6) + 40
    return (np.sin(2*np.pi*np.cumsum(fr)/SR) * env(n, .002, .25) + rng.standard_normal(n) * env(n, .001, .03) * .4)
def kaching():
    a = ding(2093); b = ding(2637); out = np.zeros(len(a) + 4000); out[:len(a)] += a; out[4000:4000+len(b)] += b
    return out
def riser(d=1.2):
    n = int(SR * d); tt = np.arange(n) / SR
    return np.sin(2*np.pi*np.cumsum(200 + 900*(tt/d)**2)/SR) * (tt/d)**2 * .35 + whoosh(d) * .3

N = int(SR * total) + SR
sfx = np.zeros(N)
def put(sig, at, g=1.0):
    i = int(at * SR); j = min(N, i + len(sig)); sfx[i:j] += sig[:j-i] * g
for ln in lines:
    put(whoosh(), max(0, ln['start'] - .2), .5)
for e in events:
    if (e['id'], e['k']) == ('07', 0): put(boom(), e['t'], .9)
    elif e['id'] == '04': put(riser(), e['t'], .7)
    elif e['id'] == '06': put(pop(500), e['t'], .7)
    elif (e['id'], e['k']) == ('07', 1): put(kaching(), e['t'], .6)
    elif e['k'] > 0 or e['id'] in ('03', '05'): put(pop(700 + 150 * e['k']), e['t'], .55)
for i in range(6):
    put(ding(1318 + 110 * i), price0 + i * .42, .35)

# ---------- music bed: simple upbeat loop 120bpm ----------
bpm = 120; beat = 60 / bpm
mus = np.zeros(N)
def kick():
    n = int(SR*.3); tt = np.arange(n)/SR
    return np.sin(2*np.pi*np.cumsum(50+120*np.exp(-tt*30))/SR) * env(n, .001, .12)
def hat():
    n = int(SR*.05); return rng.standard_normal(n) * env(n, .0005, .012) * .3
def clap():
    n = int(SR*.15); return rng.standard_normal(n) * env(n, .001, .04) * .5
bass_notes = [55, 55, 65.4, 49]
b = 0
while b * beat < total:
    at = int(b * beat * SR)
    def add(sig, off=0, g=1):
        i = at + int(off*SR); j = min(N, i+len(sig)); mus[i:j] += sig[:j-i]*g
    add(kick(), 0, .9)
    add(hat(), beat/2, 1)
    if b % 2 == 1: add(clap(), 0, .7)
    f = bass_notes[(b // 4) % 4]; n = int(SR*beat*.9); tt = np.arange(n)/SR
    add(np.sign(np.sin(2*np.pi*f*tt)) * env(n, .005, .2) * .18)
    b += 1
# duck music under the price-list "لا!" boom moment a little, fade out end
fade = np.ones(N); fe = int((total - 1.0) * SR); fade[fe:] = np.linspace(1, 0, N - fe)
mus *= fade

def wr(name, sig):
    sig = np.clip(sig, -1, 1); w = wave.open(name, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((sig * 32767).astype(np.int16).tobytes()); w.close()
wr('build/sfx.wav', sfx * .8)
wr('build/music.wav', mus * .55)

# voice track
voice = np.zeros(N)
for ln in lines:
    w = wave.open(f"build/{ln['id']}.wav"); a = np.frombuffer(w.readframes(w.getnframes()), np.int16) / 32768; w.close()
    i = int(ln['start'] * SR); voice[i:i+len(a)] += a[:N-i]
wr('build/voice.wav', voice)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', 'build/voice.wav', '-i', 'build/music.wav', '-i', 'build/sfx.wav', '-filter_complex',
    '[0]volume=1.6,asplit[v][vk];[1]volume=0.35[m];[m][vk]sidechaincompress=threshold=0.05:ratio=6:release=300[md];[md][v][2]amix=inputs=3:normalize=0,alimiter=limit=0.95[out]',
    '-map', '[out]', '-t', str(total), '-ar', '44100', 'build/final_audio.wav'], check=True)
print('total', total, 'price0', price0)
