import subprocess, numpy as np, json, math, random, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, '/tmp/claude-0/s/409152755040/scratchpad/ist')
from cupmask import cup_mask
MODE = sys.argv[1] if len(sys.argv) > 1 else 'calm'
W, H, FPS = 1080, 1920, 30
D = '/tmp/claude-0/s/409152755040/scratchpad/ist/'
ORANGE = np.array([255, 122, 26], np.float32)
random.seed(3)

class Reader:
    def __init__(s, path, start, clamp=None):
        s.start = start; s.clamp = clamp
        s.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        s.idx = -1; s.cur = None; s.done = False
    def get(s, g):
        want = max(0, g - s.start)
        if s.clamp is not None: want = min(want, s.clamp)
        while s.idx < want and not s.done:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: s.done = True; break
            s.cur = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32); s.idx += 1
        return s.cur

cuts = {'A': 0, 'B': 90, 'C': 150, 'D': 210, 'E': 258, 'F': 336, 'G': 396, 'H': 456, 'I': 522, 'J': 582, 'K': 660, 'L': 738}
early = {'E': 6, 'J': 14}
if MODE == 'crazy':
    cuts = {'B3': 0, 'C': 150, 'D': 210, 'E': 258, 'F': 336, 'G': 396, 'H': 456, 'J': 522, 'I': 600, 'N': 660, 'T': 720, 'K': 750, 'L': 790}
    early = {'E': 6, 'J': 16, 'I': 10, 'N': 12, 'K': 22, 'L': 8}
R = {k: Reader(D + f'seg/{k}.mp4', v - early.get(k, 0), 22 if k == 'D' else None) for k, v in cuts.items()}
if MODE == 'crazy':
    R['H'] = Reader(D + 'seg/H_crazy3.mp4', cuts['H'])
    CAKE_A = np.load(D + 'crz/cake_alpha.npz')['a']
order = sorted(cuts, key=lambda k: cuts[k]); END0, TOTAL = 822, 930
def seg_at(g):
    cur = 'A'
    for k in order:
        if g >= cuts[k]: cur = k
    return cur
def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def ease_in(t): t = min(1, max(0, t)); return t ** 2.2
def ease_out(t): t = min(1, max(0, t)); return 1 - (1 - t) ** 2.4
def to_img(a): return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def zoom(a, z, cx=0.5, cy=0.5):
    if abs(z - 1) < 1e-3: return a
    im = to_img(a); nw, nh = int(W * z), int(H * z)
    im = im.resize((nw, nh), Image.BILINEAR)
    x0 = int(cx * nw - cx * W); y0 = int(cy * nh - cy * H)
    x0 = max(0, min(nw - W, x0)); y0 = max(0, min(nh - H, y0))
    return np.asarray(im.crop((x0, y0, x0 + W, y0 + H)), np.float32)
def shift(a, dx, dy, blur=0, axis='x'):
    out = np.roll(np.roll(a, int(dy), 0), int(dx), 1)
    if blur > 1:
        n = 6; acc = np.zeros_like(out)
        for k in range(n):
            o = int(blur * (k / (n - 1) - 0.5))
            acc += np.roll(out, o, 1 if axis == 'x' else 0)
        out = acc / n
    return out

# ---------- signature JLab triangle
def tri_mask(cx, cy, size, rot=0.0):
    pts = [(-0.45, -0.55), (0.62, 0.0), (-0.45, 0.55)]
    c, s_ = math.cos(rot), math.sin(rot)
    P = [(cx + size * (x * c - y * s_), cy + size * (x * s_ + y * c)) for x, y in pts]
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(P, fill=255)
    e = Image.new('L', (W, H), 0); ImageDraw.Draw(e).polygon(P, outline=255, width=10)
    glow = e.filter(ImageFilter.GaussianBlur(16))
    return (np.asarray(m, np.float32) / 255)[..., None], (np.asarray(e.filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255)[..., None], (np.asarray(glow, np.float32) / 255)[..., None]
def tri_wipe(a, b, t):
    tt = ease_in(t); size = 40 + tt * 4200; cx = W / 2 + 60 - tt * 300
    m, e, g = tri_mask(cx, H * 0.45, size)
    out = a * (1 - m) + b * m
    return out * (1 - e) + ORANGE * e + ORANGE * g * 0.5

def pause_icon(fr, k, cy=H * 0.22):
    img = Image.new('L', (W, H), 0); d = ImageDraw.Draw(img)
    cx, s = W / 2, 150
    if k < 0.5:
        q = ease(k * 2)
        d.polygon([(cx - 0.45 * s, cy - 0.55 * s), (cx + 0.62 * s * (1 - q) + 0.05 * s * q, cy), (cx - 0.45 * s, cy + 0.55 * s)], fill=255)
    else:
        q = ease((k - 0.5) * 2); bw, gap = 0.30 * s, 0.22 * s * q
        d.rounded_rectangle([cx - gap / 2 - bw, cy - 0.55 * s, cx - gap / 2, cy + 0.55 * s], 16, fill=255)
        d.rounded_rectangle([cx + gap / 2, cy - 0.55 * s, cx + gap / 2 + bw, cy + 0.55 * s], 16, fill=255)
    m = (np.asarray(img, np.float32) / 255)[..., None]
    g = (np.asarray(img.filter(ImageFilter.GaussianBlur(28)), np.float32) / 255)[..., None]
    return (fr + ORANGE * g * 0.8) * (1 - m) + ORANGE * m

def pixel_wipe(a, b, t, seed=1):
    bs = 54; gw, gh = W // bs + 1, H // bs + 1
    rng = np.random.default_rng(seed)
    xs = np.arange(gw)[None, :].repeat(gh, 0)
    thr = (1 - xs / gw) * 0.7 + rng.uniform(0, 0.3, (gh, gw))
    st = t * 1.25 - thr
    sw = np.kron((st > 0).astype(np.float32), np.ones((bs, bs)))[:H, :W, None]
    gl = np.kron(np.clip(1 - np.abs(st) * 8, 0, 1), np.ones((bs, bs)))[:H, :W, None]
    out = a * (1 - sw) + b * sw
    return out * (1 - gl * 0.5) + ORANGE * gl * 0.5

def light_leak(fr, k):
    yy, xx = np.mgrid[0:H:4, 0:W:4]
    r = np.sqrt((xx - W * 0.85) ** 2 + (yy - H * 0.2) ** 2)
    g = np.exp(-(r / 700) ** 2)
    g = np.asarray(Image.fromarray((g * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR), np.float32)[..., None] / 255
    col = np.array([255, 170, 90], np.float32)
    return fr * (1 - 0.6 * k * g) + col * (0.95 * k * g) + 255 * 0.25 * k * g

# cup mask for the train-into-cup transition (computed on I's frames)
def cup_window(a, b, t):
    m2 = cup_mask(np.clip(a, 0, 255).astype(np.uint8))
    ys, xs = np.where(m2 > 0.5)
    cx, cy = (xs.mean() / W, ys.mean() / H) if len(xs) else (0.3, 0.6)
    z = 1 + 9 * ease_in(t)
    az = zoom(a, z, cx, cy)
    mz = zoom(np.repeat(m2[..., None] * 255, 3, 2), z, cx, cy)[..., :1] / 255
    edge = np.asarray(to_img(np.repeat(mz * 255, 3, 2)).convert('L').filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(3)), np.float32)[..., None] / 255
    fade = ease((t - 0.75) / 0.25)
    inside = np.clip(mz + fade, 0, 1)
    return az * (1 - inside) + b * inside + ORANGE * np.clip(edge * 3, 0, 1) * 0.7 * (1 - fade)

def cup_out(a, b, t, m2=None):
    if m2 is None: m2 = cup_mask(np.clip(a, 0, 255).astype(np.uint8))
    ys, xs = np.where(m2 > 0.5)
    if len(xs): cx, cy, ch = xs.mean(), ys.mean(), ys.max() - ys.min()
    else: cx, cy, ch = W * 0.4, H * 0.6, 500
    s0 = max(0.12, ch * 0.8 / H); k = ease_in(t)
    sc = s0 + (1 - s0) * k
    px = cx + (W / 2 - cx) * k; py = cy + (H / 2 - cy) * k
    bi = to_img(b).resize((max(2, int(W * sc)), max(2, int(H * sc))), Image.BILINEAR)
    lay = Image.new('RGB', (W, H)); x0, y0 = int(px - W * sc / 2), int(py - H * sc / 2); lay.paste(bi, (x0, y0))
    rect = Image.new('L', (W, H), 0); ImageDraw.Draw(rect).rounded_rectangle([x0, y0, x0 + W * sc, y0 + H * sc], int(60 * (1 - k)), fill=255)
    rm = np.asarray(rect, np.float32)[..., None] / 255
    portal = ease((t - 0.0) / 0.3); free = ease((t - 0.3) / 0.3)
    mk = rm * (m2[..., None] * portal * (1 - free) + free)
    e = np.asarray(rect.filter(ImageFilter.FIND_EDGES).filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255
    bgd = a * (1 - 0.5 * free)
    out = bgd * (1 - mk) + np.asarray(lay, np.float32) * mk
    return out + ORANGE * np.clip(e * 4, 0, 1) * free * (1 - k) * 0.9

def cup_to_tram(a, b, t, tx=435, ty=725, th=550):
    m2 = cup_mask(np.clip(a, 0, 255).astype(np.uint8)); ys, xs = np.where(m2 > 0.5)
    cx, cy, ch = (xs.mean(), ys.mean(), ys.max() - ys.min()) if len(xs) else (W * 0.35, H * 0.6, 900)
    k = ease(t); sc = (ch / th) * (1 - k) + 1 * k
    ox = cx - tx * sc; oy = cy - ty * sc
    ox = ox * (1 - k); oy = oy * (1 - k)
    bi = to_img(b).resize((int(W * sc), int(H * sc)), Image.BILINEAR)
    lay = Image.new('RGB', (W, H)); lay.paste(bi, (int(ox), int(oy)))
    lay = np.asarray(lay, np.float32)
    grow = ease((t - 0.15) / 0.6)
    mm = np.clip(m2[..., None] * ease(t / 0.2) + grow, 0, 1)
    return a * (1 - mm) + lay * mm

BROWN_RIPPLE = True
def choc_lake(fr, g):
    r, gg, b = fr[..., 0], fr[..., 1], fr[..., 2]
    m = ((r > 50) & (r < 200) & (gg < 0.72 * r) & (b < 0.6 * r) & (r - b > 40)).astype(np.float32)
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4)), np.float32) / 255
    yy = np.arange(H)[:, None]; dx = (3 * np.sin(yy / 13.0 + g * 0.35)).astype(int)
    xs = np.clip(np.arange(W)[None, :] + dx, 0, W - 1)
    rip = fr[np.arange(H)[:, None], xs]
    hl = np.zeros((H, W), np.float32)
    out = fr * (1 - m[..., None]) + (rip + hl[..., None]) * m[..., None]
    bl = np.asarray(to_img(out).filter(ImageFilter.GaussianBlur(9)), np.float32)
    yv = np.arange(H)[:, None, None] / H
    band = np.clip((np.abs(yv - 0.66) - 0.17) / 0.12, 0, 1)
    out = out * (1 - band) + bl * band
    grey = out.mean(2, keepdims=True); out = np.clip(grey + (out - grey) * 1.25, 0, 255)
    return out
FIGS = None
def tiny_people(fr, g, l):
    global FIGS
    if FIGS is None:
        z = np.load(D + 'crz/figs.npz'); FIGS = {k: Image.fromarray(z[k], 'RGBA') for k in z.files}
    z = 1.05 + 0.004 * l; zr = z / 1.05; cx, cy = 0.45 * W, 0.62 * H
    out = to_img(fr)
    st = (l // 2) * 2  # stop-motion: move every 2 frames
    # name, feet x, feet y, height, vx, sway
    specs = [('map', 135, 1175, 150, 0.0, 1.5), ('bag', 205, 1575, 185, 0.0, 1.0), ('yellow', 380, 1540, 195, 0.0, 2.0),
             ('blue', 640, 1560, 195, 0.0, 2.0), ('couple', 900 - 1.6 * st, 1490, 190, 1, 0), ('pack', 1000 - 0.8 * st, 1270, 165, 1, 0)]
    specs.sort(key=lambda q: q[2])
    for n, fx, fy, hh, walk, sway in specs:
        im = FIGS[n]; h_ = int(hh * zr); w_ = int(im.width * h_ / im.height)
        bob = int(abs(math.sin(st * 0.5)) * 6 * zr) if walk else 0
        rot = math.sin(l * 0.15 + fx) * sway
        fi = im.resize((w_, h_), Image.LANCZOS)
        if rot: fi = fi.rotate(rot, resample=Image.BICUBIC, expand=True, center=(w_ / 2, h_))
        x = (fx - cx) * zr + cx; y = (fy - cy) * zr + cy
        sh = Image.new("L", (int(w_ * 1.5), int(h_ * 0.2)), 0)
        ImageDraw.Draw(sh).ellipse([sh.width * 0.12, sh.height * 0.2, sh.width * 0.88, sh.height * 0.8], fill=95)
        sh = sh.filter(ImageFilter.GaussianBlur(9))
        dark = Image.new('RGBA', sh.size, (25, 12, 5, 0)); dark.putalpha(sh)
        out.paste(dark, (int(x - sh.width / 2), int(y - sh.height / 2)), dark)
        out.paste(fi, (int(x - fi.width / 2), int(y - fi.height - bob)), fi)
    return np.asarray(out, np.float32)
MC = None
def mc_from_steam(fr, g, tl, gk=0.0):
    global MC
    if MC is None: MC = np.load(D + 'crz/mc.npy', mmap_mode='r')
    k = np.array(MC[min(len(MC) - 1, max(0, tl - 6))])
    yy_ = np.linspace(0, 1, 1220)[:, None]; xx_ = np.linspace(0, 1, 1080)[None, :]
    fb = np.clip((1 - yy_) / 0.35, 0, 1) ** 1.5; fl = np.clip(xx_ / 0.12, 0, 1)
    fade = (fb * fl) * (1 - gk) + gk
    k[..., 3] = (k[..., 3] * fade).astype(np.uint8)
    sc = 0.5 + 0.5 * gk; im = Image.fromarray(np.asarray(k), 'RGBA'); im = im.resize((int(1080 * sc), int(1220 * sc)), Image.BILINEAR)
    x0, y0 = (0.53 * W - 540 * 0.5), (0.53 * H - 1220 * 0.5)
    lay = Image.new('RGBA', (W, H)); lay.paste(im, (int(x0 * (1 - gk)), int(y0 * (1 - gk) + 700 * gk)))
    L = np.asarray(lay, np.float32); a = L[..., 3:4] / 255
    nz = steam_density(g, 1.0); appear = ease(tl / 26)
    th = np.clip((appear * 1.4 - (1 - nz)) * 2.5, 0, 1)
    a = a * th
    if gk < 0.6:
        TT = R['T'].get(g); rr, gg_, bb = TT[..., 0], TT[..., 1], TT[..., 2]
        gm0 = ((rr > 60) & (gg_ < 0.5 * rr) & (bb < 0.5 * rr)).astype(np.uint8) * 255
        gm_ = np.asarray(Image.fromarray(gm0).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(4)), np.float32)[..., None] / 255
        yy2 = (np.arange(H) > 0.5 * H)[:, None, None]
        a = a * (1 - gm_ * yy2 * (1 - gk / 0.6))
    a = np.maximum(a, L[..., 3:4] / 255 * gk)
    rgb = L[..., :3] * (0.85 + 0.15 * gk) + STEAM * 0.15 * (1 - gk)
    return fr * (1 - a) + rgb * a

TEA = np.asarray(Image.open(D + 'crz/tea.png').convert('RGB'), np.float32)
_rng = np.random.default_rng(7); NZ = [_rng.random((48 * 2 ** o, 27 * 2 ** o)) for o in range(4)]
def steam_density(g, amount, cx=0.53, rim=0.53):
    sh = (60, 34); acc = np.zeros(sh, np.float32)
    for o, n in enumerate(NZ[:2]):
        rows = n.shape[0]; off = int((g * (1.5 + o)) % rows)
        nn = np.roll(n, -off, 0)
        acc += np.asarray(Image.fromarray((nn * 255).astype(np.uint8)).resize((sh[1], sh[0]), Image.BICUBIC), np.float32) / 255 / (2 ** o)
    acc /= 1.5
    yy, xx = np.mgrid[0:sh[0], 0:sh[1]]; yy = yy / sh[0]; xx = xx / sh[1]
    h = np.clip(rim - yy, 0, None)
    wob = 0.04 * np.sin(yy * 14 - g * 0.25)
    plume = np.exp(-((xx - cx - wob) / (0.05 + 0.9 * h)) ** 2) * (yy < rim + 0.02) * np.clip(h / 0.03, 0, 1)
    fill = np.clip(amount * 2.4 - 1.5, 0, 1)
    d = np.clip((plume * amount * 2.2 + fill) * (0.45 + acc), 0, 1)
    d = np.asarray(Image.fromarray((d * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(28)), np.float32)[..., None] / 255
    return d
STEAM = np.array([248, 244, 238], np.float32)
def steam_tea(g, t):
    z = 1 + 0.25 * ease(t)
    fr = zoom(TEA, z, 0.53, 0.55)
    return fr * (1 - steam_density(g, ease(t))) + STEAM * steam_density(g, ease(t))
def steam_reveal(fr, g, t):
    d = steam_density(g, 1.0)
    rad = np.sqrt(((XX - W * 0.6) / W) ** 2 + ((YY - H * 0.55) / H) ** 2)[..., None]
    m = np.clip(1 - ease(t) * 2.0 + rad * 1.2 * ease(t) + (d - 0.5) * 0.6, 0, 1)
    return fr * (1 - m) + STEAM * m

# ---------- captions
CAP = {}
def cap(id):
    if id not in CAP: CAP[id] = np.asarray(Image.open(D + f'txt2/{id}.png').convert('RGBA'), np.float32)
    return CAP[id]
caps = [('a1', 12, 90, 'run' if MODE=='crazy' else ''), ('a2', 40, 90), ('b1', 96, 150), ('b2', 108, 150, 'tick' if MODE=='crazy' else ''), ('c1', 156, 210, 'shake'),
        ('d', 244, 266, 'pop'), ('e1', 272, 336), ('e2', 284, 336), ('f1', 342, 392), ('f2', 352, 392),
        ('g1', 402, 452), ('g2', 412, 452, 'melt' if MODE=='crazy' else ''), ('i1', 526, 568), ('i2', 538, 568), ('j1', 600, 660), ('j2', 612, 660), ('k1', 670, 738), ('k2', 684, 738),
        ('l1', 750, 822), ('l2', 762, 822), ('m1', 842, 930), ('m2', 866, 930), ('m3', 878, 930)]
if MODE == 'crazy':
    caps += [('h1', 470, 500), ('h2', 480, 500, 'grow')]
    rt = {'a1': (12, 84), 'i1': (604, 646), 'i2': (614, 646), 'j1': (532, 588), 'j2': (542, 588), 'k1': (672, 716), 'k2': (684, 716), 'l1': (762, 822), 'l2': (774, 822)}
    caps = [(c[0],) + rt[c[0]] + tuple(c[3:]) if c[0] in rt else c for c in caps if c[0] != 'a2']
def melt(arr, k):
    out = arr.copy(); rng = np.random.default_rng(5)
    cols = np.arange(W); drip = np.zeros(W)
    for _ in range(14):
        c = rng.integers(0, W); w = rng.integers(10, 34); L = rng.uniform(40, 170)
        drip[max(0, c - w):c + w] = np.maximum(drip[max(0, c - w):c + w], L * np.hanning(min(W, c + w) - max(0, c - w)))
    drip = drip * k
    a = arr[..., 3]
    res = np.zeros_like(arr)
    for x in np.where(a.max(0) > 10)[0]:
        d = int(drip[x])
        col = arr[:, x]
        if d <= 0: res[:, x] = col; continue
        ys = np.where(col[:, 3] > 10)[0]
        y1 = ys.max()
        res[:, x] = col
        stretch = np.arange(y1, min(H, y1 + d))
        res[stretch, x] = col[y1 - 3]
    return res
def put(fr, arr, alpha, dx=0, dy=0, scale=1.0):
    if scale != 1.0:
        a = arr[..., 3]; ys, xs = np.where(a > 10)
        cx, cy = (xs.mean() / W, ys.mean() / H) if len(xs) else (0.5, 0.5)
        arr = np.dstack([zoom(arr[..., :3], scale, cx, cy), zoom(np.repeat(arr[..., 3:4], 3, 2), scale, cx, cy)[..., :1]])
    if dx or dy: arr = np.roll(np.roll(arr, int(dy), 0), int(dx), 1)
    a = arr[..., 3:4] / 255 * alpha
    return fr * (1 - a) + arr[..., :3] * a
def captions(fr, g):
    for c in caps:
        id, s, e = c[:3]; fx = c[3] if len(c) > 3 else ''
        if not (s <= g < e): continue
        tin = (g - s) / 9; tout = (e - g) / 6
        al = min(1, ease(tin), ease(tout)); dy = (1 - ease_out(tin)) * 22; dx = 0; sc = 1.0
        if fx == 'shake' and g < 200: dx = random.uniform(-5, 5); dy += random.uniform(-4, 4)
        if fx == 'run':
            ar = cap(id); acc = np.zeros_like(ar)
            for k in range(8): acc += np.roll(ar, int(k * 9 * (1 + math.sin(g * 0.7))), 1)
            fr = put(fr, acc / 8, al, -int(40 * (1 - ease_out(tin))), dy); continue
        if fx == 'melt':
            fr = put(fr, melt(cap(id), ease((g - s - 6) / 30)), al, 0, 0); continue
        if fx == 'tick': sc = 1 + 0.12 * max(0, 1 - ((g - s) % 10) / 4); dy = 0
        if fx == 'grow': sc = 0.6 + 0.5 * ease_out((g - s) / 20); dy = 0
        if fx == 'pop': sc = 1 + 0.18 * (1 - ease_out((g - s) / 6)); dy = 0
        fr = put(fr, cap(id), al, dx, dy, sc)
    return fr

logo = Image.open(D + 'logo-main.png').convert('RGBA')
YY, XX = np.mgrid[0:H, 0:W]
BG = np.zeros((H, W, 3), np.float32) + np.array([6, 9, 22], np.float32)
BG += ORANGE * (np.exp(-(np.sqrt((XX - W / 2) ** 2 + (YY - H * 0.40) ** 2) / 520) ** 2) * 0.2)[..., None]
def end_card(g):
    t = g - END0; k = ease_out(t / 18)
    sz = int(600 * (0.75 + 0.25 * k))
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0)); canvas.paste(logo.resize((sz, sz), Image.LANCZOS), ((W - sz) // 2, int(H * 0.40 - sz / 2)))
    arr = np.asarray(canvas, np.float32); a = arr[..., 3:4] / 255 * k
    return BG * (1 - a) + arr[..., :3] * a

def d_frame(g):
    fr = R['D'].get(g)
    if g >= 232:
        grey = fr.mean(2, keepdims=True); k = ease((g - 232) / 6)
        fr = (fr * (1 - 0.75 * k) + grey * 0.75 * k) * (1 - 0.35 * k)
        if g < 240:
            ic = np.roll(pause_icon(np.zeros_like(fr), 0), int((1 - ease((g - 232) / 8)) * -500), 0)
            fr = np.maximum(fr, ic)
        else:
            kk = 0.5 + 0.5 * min(1, (g - 240) / 6) if g < 252 else 0.5 + 0.5 * (1 - min(1, (g - 252) / 4))
            fr = pause_icon(fr, kk)
    return fr

def frame(g):
    if g >= END0 - 12:
        endf = end_card(max(g, END0))
        if g < END0 + 4: return tri_wipe(R['L'].get(g), endf, (g - (END0 - 12)) / 16)
        return endf
    s = seg_at(g)
    fr = d_frame(g) if s == 'D' else R[s].get(g)
    if MODE == 'crazy':
        for c0, n, pa, pb in [(150, 12, 'B3', 'C'), (210, 12, 'C', 'D'), (396, 10, 'F', 'G'), (456, 10, 'G', 'H'), (720, 10, 'N', 'T'), (790, 12, 'K', 'L')]:
            if c0 - n <= g < c0 + n:
                ga = R[pa].get(g); gb = d_frame(g) if pb == 'D' else R[pb].get(g)
                k = ease((g - (c0 - n)) / (2 * n)); fr = ga * (1 - k) + gb * k
    # A -> B : whip pan right (people/tram move that way)
    if MODE != 'crazy' and 86 <= g < 90:  k = (g - 85) / 4; fr = shift(fr, k * 260, 0, 160 * k)
    if MODE != 'crazy' and 90 <= g < 95:  k = 1 - (g - 89) / 5; fr = shift(fr, -k * 260, 0, 160 * k)
    # D -> E : the JLab triangle (signature)
    if 252 <= g < 264: fr = tri_wipe(d_frame(g), R['E'].get(g), (g - 252) / 12)
    # E -> F : tilt up, following the cat's gaze
    if MODE != 'crazy' and 326 <= g < 346:
        t = ease((g - 326) / 20)
        a = R['E'].get(min(g, 335)); b = R['F'].get(g)
        fr = shift(a, 0, t * H, 90 * math.sin(math.pi * t), 'y')
        fb = shift(b, 0, (t - 1) * H, 90 * math.sin(math.pi * t), 'y')
        mask = (np.arange(H) < t * H)[:, None, None]
        fr = np.where(mask, fb, fr)
    # F -> G : cup to cup zoom-through
    if MODE != 'crazy' and 388 <= g < 396: fr = zoom(fr, 1 + 1.6 * ease_in((g - 387) / 8), 0.52, 0.62)
    if MODE != 'crazy' and 396 <= g < 404: fr = zoom(fr, 1 + 1.6 * (1 - ease_out((g - 395) / 8)), 0.25, 0.2)
    # G -> H : JLab pixels
    if MODE != 'crazy' and 456 <= g < 468: fr = pixel_wipe(R['G'].get(g), R['H'].get(g), (g - 456) / 12, 1)
    # I -> J : the train goes into the red cup
    if MODE == 'crazy':
        if g < 18:
            t = 0.08 + 0.92 * (g / 18)
            if g < 4: return BG.copy() + 0
            fr = tri_wipe(BG.copy(), fr, t)
        if 326 <= g < 346:
            t = ease((g - 326) / 20); a = R['E'].get(min(g, 335)); b = R['F'].get(g)
            off = int((t - 1) * H); fb = np.roll(b, off, 0)
            mask = (np.arange(H) < t * H)[:, None, None]
            edge = np.exp(-((np.arange(H) - t * H) / 40.0) ** 2)[:, None, None]
            fr = np.where(mask, fb, a * (1 - 0.35 * t)) * (1 - 0.45 * edge * (1 - mask))
        if 396 <= g < 456:
            fr = tiny_people(choc_lake(fr, g), g, g - 396)
        if 714 <= g < 772:
            tl = g - 714
            if g < 740:
                amt = ease(tl / 30)
                d = np.clip(steam_density(g, amt * 0.65, 0.53, 0.55) * 1.5, 0, 1)
                fr = fr * (1 - d) + STEAM * d
                if g >= 728:
                    full = steam_density(g, ease((g - 728) / 14) * 0.8)
                    fr = fr * (1 - full) + STEAM * full
                if tl >= 8:
                    gh = mc_from_steam(fr, g, tl - 8, 0.0)
                    fo = 1 - ease((g - 730) / 10)
                    fr = fr * (1 - fo) + gh * fo
            if g >= 732:
                global MC
                if MC is None: MC = np.load(D + 'crz/mc.npy', mmap_mode='r')
                kf = R['K'].get(g)
                ka = np.array(MC[min(len(MC) - 1, max(0, g - 728))])[..., 3]
                ka = np.asarray(Image.fromarray(ka).filter(ImageFilter.MinFilter(7)).filter(ImageFilter.GaussianBlur(16)), np.float32) / 255
                ms = np.zeros((H, W, 1), np.float32); ms[700:, :, 0] = ka
                q = ease((g - 732) / 12); p = ease((g - 742) / 24)
                aK = np.clip(np.maximum(p, ms * q), 0, 1)
                fr = fr * (1 - aK) + kf * aK
                v = np.clip(steam_density(g, 1.0) * (1 - ease((g - 744) / 26)) * 0.9, 0, 1) * (1 - ms * q * 0.85)
                fr = fr * (1 - v) + STEAM * v
        if 506 <= g < 524:
            ai = min(65, g - 456); m2 = np.asarray(Image.fromarray(CAKE_A[ai]).resize((W, H)), np.float32) / 255
            fr = cup_out(R['H'].get(g), R['J'].get(g), (g - 506) / 18, m2)
        if 590 <= g < 606: fr = cup_out(R['I'].get(g), R['J'].get(g), 1 - (g - 590) / 16)
        if 648 <= g < 668: fr = cup_to_tram(R['I'].get(min(g, 659)), R['N'].get(g), (g - 648) / 20, 594, 864, 690)
    elif 568 <= g < 582: fr = cup_window(R['I'].get(g), R['J'].get(g), (g - 568) / 14)
    # J -> K : warm light leak
    if MODE != 'crazy' and 652 <= g < 668: fr = light_leak(fr, math.sin(math.pi * (g - 652) / 16))
    # K -> L : soft punch-in
    if MODE != 'crazy' and 738 <= g < 744: fr = zoom(fr, 1 + 0.06 * (1 - (g - 738) / 6))
    if MODE == 'crazy':
        for a0, a1 in [] and [(84, 96), (500, 512), (566, 572)]:
            if a0 <= g < a1:
                k = math.sin(math.pi * (g - a0) / (a1 - a0)); o = int(26 * k)
                fr = np.dstack([np.roll(fr[..., 0], o, 1), fr[..., 1], np.roll(fr[..., 2], -o, 1)])
    return fr

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', D + f'v2_{MODE}_noaudio.mp4'], stdin=subprocess.PIPE)
for g in range(TOTAL):
    f = captions(frame(g), g)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    if g % 150 == 0: print(g, flush=True)
enc.stdin.close(); enc.wait(); print('done')
