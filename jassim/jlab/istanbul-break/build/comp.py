import subprocess, numpy as np, json, math, random
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS = 1080, 1920, 30
D = '/tmp/claude-0/s/409152755040/scratchpad/ist/'
ORANGE = np.array([255, 122, 26], np.float32)
random.seed(3); np.random.seed(3)

class Reader:
    def __init__(s, path, start):
        s.start = start
        s.p = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        s.idx = -1; s.cur = None; s.done = False; s.clamp = None
    def get(s, g):
        want = max(0, g - s.start)
        if s.clamp is not None: want = min(want, s.clamp)
        while s.idx < want and not s.done:
            b = s.p.stdout.read(W * H * 3)
            if len(b) < W * H * 3: s.done = True; break
            s.cur = np.frombuffer(b, np.uint8).reshape(H, W, 3).astype(np.float32); s.idx += 1
        return s.cur

# segment starts (global frames). Incoming segments with a wipe start 6 frames early.
cuts = {'A': 0, 'B': 90, 'C': 150, 'D': 210, 'E': 258, 'F': 336, 'G': 396, 'H': 456, 'I': 522, 'J': 582, 'K': 660, 'L': 738}
early = {'E': 6, 'F': 6, 'G': 6, 'H': 6, 'I': 0, 'J': 6, 'K': 6, 'L': 4}
R = {k: Reader(D + f'seg/{k}.mp4', v - early.get(k, 0)) for k, v in cuts.items()}
R['D'].clamp = 22  # freeze moment
order = list(cuts)
END0, TOTAL = 822, 930

def seg_at(g):
    cur = 'A'
    for k in order:
        if g >= cuts[k]: cur = k
    return cur

# ---------- shapes
def tri_mask(cx, cy, size, rot=0.0):
    """play-triangle mask (apex to the right). returns (fill_mask, edge_mask) float [0,1]"""
    pts = [(-0.45, -0.55), (0.62, 0.0), (-0.45, 0.55)]
    c, s_ = math.cos(rot), math.sin(rot)
    P = [(cx + size * (x * c - y * s_), cy + size * (x * s_ + y * c)) for x, y in pts]
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(P, fill=255)
    e = Image.new('L', (W, H), 0); ImageDraw.Draw(e).polygon(P, outline=255, width=max(6, int(size * 0.02)) if size < 3000 else 18)
    e = e.filter(ImageFilter.GaussianBlur(2))
    glow = e.filter(ImageFilter.GaussianBlur(18))
    return (np.asarray(m, np.float32) / 255)[..., None], (np.asarray(e, np.float32) / 255)[..., None], (np.asarray(glow, np.float32) / 255)[..., None]

def ease(t): t = min(1, max(0, t)); return t * t * (3 - 2 * t)
def ease_in(t): t = min(1, max(0, t)); return t ** 2.2

def tri_wipe(a, b, t, from_right=True):
    """triangle grows from the side and swallows frame a, revealing b inside"""
    tt = ease_in(t)
    size = 40 + tt * 4200
    cx = (W + 120 - tt * 1500) if from_right else (-120 + tt * 1500)
    rot = 0 if from_right else math.pi
    m, e, g = tri_mask(cx, H * 0.5, size, rot)
    out = a * (1 - m) + b * m
    out = out * (1 - e) + ORANGE * e
    out = out + ORANGE * g * 0.6
    return out

def pixel_wipe(a, b, t, seed=1):
    bs = 54; gw, gh = W // bs + 1, H // bs + 1
    rng = np.random.default_rng(seed)
    xs = np.arange(gw)[None, :].repeat(gh, 0)
    thr = (1 - xs / gw) * 0.7 + rng.uniform(0, 0.3, (gh, gw))  # right side first
    state = t * 1.25 - thr  # >0 switched, near 0 = glowing
    sw = (state > 0).astype(np.float32)
    glow = np.clip(1 - np.abs(state) * 8, 0, 1)
    sw = np.kron(sw, np.ones((bs, bs)))[:H, :W, None]
    glow = np.kron(glow, np.ones((bs, bs)))[:H, :W, None]
    out = a * (1 - sw) + b * sw
    return out * (1 - glow * 0.65) + ORANGE * glow * 0.65

def pause_icon(fr, k):
    """k in [0,1]: 0 = play triangle, 1 = pause bars; drawn centered"""
    img = Image.new('L', (W, H), 0); d = ImageDraw.Draw(img)
    cx, cy, s = W / 2, H * 0.43, 170
    if k < 0.5:
        q = ease(k * 2)
        P = [(cx - 0.45 * s, cy - 0.55 * s), (cx + 0.62 * s * (1 - q) + 0.05 * s * q, cy), (cx - 0.45 * s, cy + 0.55 * s)]
        d.polygon(P, fill=255)
    else:
        q = ease((k - 0.5) * 2)
        bw, gap = 0.30 * s, 0.22 * s * q
        d.rounded_rectangle([cx - gap / 2 - bw, cy - 0.55 * s, cx - gap / 2, cy + 0.55 * s], 18, fill=255)
        d.rounded_rectangle([cx + gap / 2, cy - 0.55 * s, cx + gap / 2 + bw, cy + 0.55 * s], 18, fill=255)
    m = (np.asarray(img, np.float32) / 255)[..., None]
    g = (np.asarray(img.filter(ImageFilter.GaussianBlur(28)), np.float32) / 255)[..., None]
    fr = fr + ORANGE * g * 0.9
    return fr * (1 - m) + ORANGE * m

# ---------- captions
CAP = {}
def cap(id):
    if id not in CAP:
        im = Image.open(D + f'txt/{id}.png').convert('RGBA')
        CAP[id] = np.asarray(im, np.float32)
    return CAP[id]

caps = [('a1', 9, 90), ('a2', 48, 90), ('b', 93, 150), ('c', 153, 210, 'shake'), ('d', 244, 262, 'pop'),
        ('e', 270, 336), ('f', 342, 396), ('g', 402, 456), ('h1', 462, 522), ('h2', 489, 522), ('i', 528, 582),
        ('j', 588, 660), ('k', 666, 738), ('l', 750, 822, 'pop'), ('m1', 842, 930), ('m2', 866, 930), ('m3', 878, 930)]

def put(fr, arr, alpha, dx=0, dy=0, scale=1.0):
    if scale != 1.0:
        im = Image.fromarray(arr.astype(np.uint8), 'RGBA')
        nw, nh = int(W * scale), int(H * scale)
        im = im.resize((nw, nh), Image.BILINEAR)
        canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        canvas.paste(im, ((W - nw) // 2, int(H * 0.65 - nh * 0.65)))
        arr = np.asarray(canvas, np.float32)
    if dx or dy:
        arr = np.roll(np.roll(arr, int(dy), 0), int(dx), 1)
    a = arr[..., 3:4] / 255 * alpha
    return fr * (1 - a) + arr[..., :3] * a

def captions(fr, g):
    for c in caps:
        id, s, e = c[:3]; fx = c[3] if len(c) > 3 else ''
        if not (s <= g < e): continue
        tin = (g - s) / 7; tout = (e - g) / 5
        al = min(1, ease(tin), ease(tout))
        dy = (1 - ease(tin)) * 30
        dx = 0; sc = 1.0
        if fx == 'shake': dx = random.uniform(-7, 7); dy += random.uniform(-5, 5)
        if fx == 'pop': sc = 1 + 0.25 * (1 - ease((g - s) / 6)); dy = 0
        fr = put(fr, cap(id), al, dx, dy, sc)
    return fr

# ---------- end card
logo = Image.open(D + 'logo-main.png').convert('RGBA')
def end_card(g):
    t = (g - END0)
    yy, xx = np.mgrid[0:H, 0:W]
    bg = np.zeros((H, W, 3), np.float32) + np.array([6, 9, 22], np.float32)
    r = np.sqrt((xx - W / 2) ** 2 + (yy - H * 0.40) ** 2)
    bg += ORANGE * (np.exp(-(r / 520) ** 2) * 0.22)[..., None]
    k = ease(t / 16)
    sz = int(620 * (0.6 + 0.4 * k) * (1 + 0.04 * math.sin(t / 9)))
    lg = logo.resize((sz, sz), Image.LANCZOS)
    canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0)); canvas.paste(lg, ((W - sz) // 2, int(H * 0.40 - sz / 2)))
    arr = np.asarray(canvas, np.float32); a = arr[..., 3:4] / 255 * k
    return bg * (1 - a) + arr[..., :3] * a

def d_frame(g):
    s='D'; fr = R['D'].get(g)
    # pause sequence
    if s == 'D' and g >= 232:
        grey = fr.mean(2, keepdims=True)
        k = ease((g - 232) / 6)
        fr = (fr * (1 - 0.75 * k) + grey * 0.75 * k) * (1 - 0.35 * k)
        if g < 240:
            drop = ease((g - 232) / 8)
            # triangle falls in from the top
            sh = int((1 - drop) * -900)
            ic = pause_icon(np.zeros_like(fr), 0)
            ic = np.roll(ic, sh, 0)
            m = (ic.max(2, keepdims=True) > 1).astype(np.float32)
            fr = fr * (1 - m * 0.0) + ic
        else:
            kk = min(1, (g - 240) / 6) * 0.5 + 0.5 if g < 252 else 0.5 + 0.5 * (1 - min(1, (g - 252) / 4))
            fr = pause_icon(fr, kk)
    return fr

_bg_cache = {}
def frame(g):
    if g >= END0 - 12:
        endf = end_card(max(g, END0))
        if g < END0 + 4:
            base = R['L'].get(g)
            return tri_wipe(base, endf, (g - (END0 - 12)) / 16)
        return endf
    s = seg_at(g); fr = R[s].get(g)
    if s == 'D': fr = d_frame(g)
    # wipes into the next shot
    nxt = {'D': ('E', 'tri', True), 'E': ('F', 'tri', False), 'F': ('G', 'tri', True), 'G': ('H', 'pix', 1),
           'I': ('J', 'tri', True), 'J': ('K', 'pix', 2), 'K': ('L', 'fade', 0)}
    for a, (b, kind, opt) in nxt.items():
        T = cuts[b]; w0 = T - early[b]; w1 = T + 6
        if w0 <= g < w1:
            fa = d_frame(g) if a == 'D' else R[a].get(g)
            fb = R[b].get(g); t = (g - w0) / (w1 - w0)
            if a == 'D':
                fr = tri_wipe(fa, fb, t, True)
            elif kind == 'tri': fr = tri_wipe(fa, fb, t, opt)
            elif kind == 'pix': fr = pixel_wipe(fa, fb, t, opt)
            else: fr = fa * (1 - ease(t)) + fb * ease(t)
            break
    # quick punch-in on hard cuts in act 1
    for T in (90, 150):
        if T <= g < T + 4:
            z = 1 + 0.06 * (1 - (g - T) / 4)
            im = Image.fromarray(np.clip(fr, 0, 255).astype(np.uint8)).resize((int(W * z), int(H * z)))
            x0, y0 = (im.width - W) // 2, (im.height - H) // 2
            fr = np.asarray(im.crop((x0, y0, x0 + W, y0 + H)), np.float32)
    return fr

enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', D + 'video_noaudio.mp4'], stdin=subprocess.PIPE)
for g in range(TOTAL):
    f = frame(g)
    f = captions(f, g)
    enc.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    if g % 100 == 0: print(g, flush=True)
enc.stdin.close(); enc.wait(); print('done')
