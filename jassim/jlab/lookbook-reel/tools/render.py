#!/usr/bin/env python3
"""JLab lookbook reel renderer: rise, page flip, close, end card. 1080x1920 @30."""
import numpy as np, os, subprocess, sys, math, wave
from PIL import Image, ImageDraw, ImageFilter, ImageFont

D = os.path.expanduser('~/tools/lb')
C = f'{D}/cut'
SRC = '/home/user/jassim-almuhanna/jassim/jlab/lookbook-reel/pages'
W, H, FPS = 1080, 1920, 30
NAMES = ['01-rawda', '02-teachers', '03-shops', '04-students', '05-projects']
PREVIEW = '--preview' in sys.argv

def load(p, mode='RGB'):
    return np.asarray(Image.open(p).convert(mode)).astype(np.float32)

full = [load(f'{C}/{n}_full.png') for n in NAMES]
clean = [load(f'{C}/{n}_clean.png') for n in NAMES]
fgim = [Image.open(f'{C}/{n}_fg.png').convert('RGBA') for n in NAMES]
shadow = [load(f'{C}/{n}_shadow.png', 'L') / 255 for n in NAMES]
cover = np.asarray(Image.open(f'{SRC}/06-cover.jpg').convert('RGB').resize((W, H), Image.LANCZOS)).astype(np.float32)

S1, S2 = np.array([676., 638.]), np.array([412., 1313.])
O1, O2 = np.array([1151., 727.]), np.array([960., 1454.])
L1, L2 = np.array([200., 528.]), np.array([-55., 1215.])

def homog(src, dst):
    A = []
    for (x, y), (u, v) in zip(src, dst):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y, -u]); A.append([0, 0, 0, x, y, 1, -v * x, -v * y, -v])
    _, _, Vt = np.linalg.svd(np.array(A)); h = Vt[-1].reshape(3, 3); return h / h[2, 2]

UNIT = [(0, 0), (1, 0), (1, 1), (0, 1)]

def apply(h, x, y):
    d = h[2, 0] * x + h[2, 1] * y + h[2, 2]
    return (h[0, 0] * x + h[0, 1] * y + h[0, 2]) / d, (h[1, 0] * x + h[1, 1] * y + h[1, 2]) / d

def sample(img, x, y):
    x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, H - 1.001)
    x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    a = img[y0, x0]; b = img[y0, x0 + 1]; c = img[y0 + 1, x0]; d = img[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy

def warp_quad(canvas, tex, texquad, dstquad, shade_fn):
    xs = [p[0] for p in dstquad]; ys = [p[1] for p in dstquad]
    bx0, bx1 = int(max(0, min(xs) - 2)), int(min(W, max(xs) + 2)); by0, by1 = int(max(0, min(ys) - 2)), int(min(H, max(ys) + 2))
    if bx1 <= bx0 or by1 <= by0: return canvas
    hd = homog(dstquad, UNIT); hs = homog(UNIT, texquad)
    yy, xx = np.mgrid[by0:by1, bx0:bx1].astype(np.float32)
    u, v = apply(hd, xx, yy)
    m = (u >= 0) & (u <= 1) & (v >= 0) & (v <= 1)
    if not m.any(): return canvas
    sx, sy = apply(hs, u, v)
    col = sample(tex, sx, sy) * shade_fn(u, v)[..., None]
    # soft edge
    e = np.clip(np.minimum.reduce([u, 1 - u, v, 1 - v]) * 300, 0, 1)[..., None] * m[..., None]
    reg = canvas[by0:by1, bx0:bx1]
    canvas[by0:by1, bx0:bx1] = reg * (1 - e) + col * e
    return canvas

rmask = Image.new('L', (W, H), 0)
ImageDraw.Draw(rmask).polygon([tuple(S1 + (0, -60)), tuple(O1 + (200, -60)), tuple(O2 + (200, 300)), tuple(S2 + (0, 300))], fill=255)
RMASK = (np.asarray(rmask.filter(ImageFilter.GaussianBlur(3))) / 255.)[..., None].astype(np.float32)

def flip_frame(cur_full, nxt_full, nxt_clean, th):
    base = cur_full * (1 - RMASK) + nxt_full * RMASK
    c, s = math.cos(th), math.sin(th)
    lift = np.array([0, -1.0])
    vt = (1 + c) / 2 * (O1 - S1) + (1 - c) / 2 * (L1 - S1) + s * lift * 0.62 * np.linalg.norm(O1 - S1)
    vb = (1 + c) / 2 * (O2 - S2) + (1 - c) / 2 * (L2 - S2) + s * lift * 0.62 * np.linalg.norm(O2 - S2)
    dst = [tuple(S1), tuple(S1 + vt), tuple(S2 + vb), tuple(S2)]
    # shadow of the lifted sheet on the pages
    sh = Image.new('L', (W // 4, H // 4), 0)
    flat_t = (1 + c) / 2 * (O1 - S1) + (1 - c) / 2 * (L1 - S1); flat_b = (1 + c) / 2 * (O2 - S2) + (1 - c) / 2 * (L2 - S2)
    q = [S1, S1 + flat_t * 1.05, S2 + flat_b * 1.05, S2]
    ImageDraw.Draw(sh).polygon([tuple(p / 4) for p in q], fill=int(255 * 0.30 * s))
    sh = np.asarray(sh.filter(ImageFilter.GaussianBlur(12)).resize((W, H), Image.BILINEAR)) / 255.
    base = base * (1 - sh[..., None])
    if th < math.pi / 2:
        tex, tq = cur_full, [tuple(S1), tuple(O1), tuple(O2), tuple(S2)]
        shade = lambda u, v: 1 - 0.22 * s * (1 - u) * 0.6 - 0.12 * s
    else:
        tex, tq = nxt_clean, [tuple(S1), tuple(L1), tuple(L2), tuple(S2)]
        shade = lambda u, v: 1 - 0.18 * s * (1 - u) * 0.6 - 0.08 * s
    return warp_quad(base, tex, tq, dst, shade)

def ease_out_back(t, k=1.9):
    t -= 1; return 1 + (k + 1) * t ** 3 + k * t ** 2

def smooth(t): t = min(max(t, 0), 1); return t * t * (3 - 2 * t)

FGBOX = []
for im in fgim:
    al = np.asarray(im)[..., 3] > 128; ys, xs = np.nonzero(al)
    FGBOX.append((xs.min(), ys.min(), xs.max(), ys.max()))

def rise_frame(i, p):
    """p: 0..1 rise progress"""
    out = clean[i] * (1 - shadow[i][..., None] * 0.55 * smooth(p * 1.4 - 0.3))
    if p <= 0: return out
    x0, y0, x1, y1 = FGBOX[i]
    sy = max(0.001, ease_out_back(min(p, 1)))
    sx = 0.86 + 0.14 * smooth(p)
    w, h = x1 - x0 + 1, y1 - y0 + 1
    nw, nh = max(1, int(w * sx)), max(1, int(h * sy))
    piece = fgim[i].crop((x0, y0, x1 + 1, y1 + 1)).resize((nw, nh), Image.BICUBIC)
    ax, ay = (x0 + x1) / 2, y1 - h * 0.18  # anchor near base
    px = int(ax - nw / 2); py = int(ay - (h * 0.82) * sy)
    canvas = Image.fromarray(out.clip(0, 255).astype(np.uint8))
    fade = smooth(p * 3)
    if fade < 1:
        a = np.asarray(piece).copy(); a[..., 3] = (a[..., 3] * fade).astype(np.uint8); piece = Image.fromarray(a)
    canvas.paste(piece, (px, py), piece)
    return np.asarray(canvas).astype(np.float32)

# ---------------- end card assets
def ig_logo(size):
    S = size * 4
    grad = Image.new('RGB', (S, S))
    gy, gx = np.mgrid[0:S, 0:S] / S
    t = np.clip((gx * 0.35 + (1 - gy) * 0.65), 0, 1)[..., None]
    c1 = np.array([253, 200, 72.]); c2 = np.array([225, 48, 108.]); c3 = np.array([131, 58, 180.])
    col = np.where(t < 0.5, c1 * (1 - t * 2) + c2 * (t * 2), c2 * (2 - t * 2) + c3 * (t * 2 - 1))
    grad = Image.fromarray(col.astype(np.uint8))
    m = Image.new('L', (S, S), 0); d = ImageDraw.Draw(m)
    lw = int(S * 0.085)
    d.rounded_rectangle([lw, lw, S - lw, S - lw], radius=int(S * 0.28), outline=255, width=lw)
    r = S * 0.22; d.ellipse([S / 2 - r, S / 2 - r, S / 2 + r, S / 2 + r], outline=255, width=lw)
    rr = S * 0.06; cx, cy = S * 0.74, S * 0.26; d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], fill=255)
    grad.putalpha(m)
    return grad.resize((size, size), Image.LANCZOS)

LOGO = ig_logo(200)
FONT = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf', 58)

def end_frame(t_dark, t_logo, t_text):
    img = cover * (1 - 0.78 * smooth(t_dark))
    can = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA')
    if t_logo > 0:
        s = 0.7 + 0.3 * ease_out_back(min(t_logo, 1), 1.6)
        lg = LOGO.resize((max(1, int(200 * s)), max(1, int(200 * s))), Image.LANCZOS)
        a = np.asarray(lg).copy(); a[..., 3] = (a[..., 3] * smooth(t_logo * 2)).astype(np.uint8); lg = Image.fromarray(a)
        can.alpha_composite(lg, (W // 2 - lg.width // 2, 860 - lg.height // 2))
    if t_text > 0:
        txt = '@JLAB.BH'
        layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
        # letter spacing
        sp = 6; widths = [d.textlength(ch, font=FONT) for ch in txt]; tw = sum(widths) + sp * (len(txt) - 1)
        x = W / 2 - tw / 2; y = 1010 + 20 * (1 - smooth(t_text))
        for ch, wch in zip(txt, widths):
            d.text((x, y), ch, font=FONT, fill=(255, 255, 255, int(255 * smooth(t_text))))
            x += wch + sp
        can.alpha_composite(layer)
    return np.asarray(can.convert('RGB')).astype(np.float32)

# ---------------- timeline
CYC = 3.2
RISE0, RISE1, XF = 0.15, 0.90, 0.25
FLIP0, FLIP1 = 2.4, 3.2
P5 = 4 * CYC
CLOSE0, CLOSE1 = P5 + 2.4, P5 + 3.0
DARK0 = CLOSE1 + 1.5
LOGO0 = DARK0 + 0.35
TEXT0 = LOGO0 + 0.3
END = DARK0 + 2.6
EVENTS = []

def frame_at(t):
    if t < P5 + 2.4 + 1e-6 or t < CLOSE0:
        k = min(int(t // CYC), 4); lt = t - k * CYC
        if k < 4 and lt >= FLIP0:
            th = math.pi * smooth((lt - FLIP0) / (FLIP1 - FLIP0))
            return flip_frame(full[k], full[k + 1], clean[k + 1], th)
        if lt < RISE1:
            return rise_frame(k, (lt - RISE0) / (RISE1 - RISE0))
        rf = rise_frame(k, 1.0)
        a = smooth((lt - RISE1) / XF)
        return rf * (1 - a) + full[k] * a
    if t < CLOSE1:
        a = smooth((t - CLOSE0) / (CLOSE1 - CLOSE0))
        # zoom-through crossfade
        z = 1 + 0.10 * math.sin(a * math.pi)
        A = full[4] * (1 - a) + cover * a
        im = Image.fromarray(A.clip(0, 255).astype(np.uint8))
        if z > 1.001:
            cw, ch = W / z, H / z
            im = im.crop((int(W / 2 - cw / 2), int(1000 - ch * 1000 / H), int(W / 2 + cw / 2), int(1000 + ch * (H - 1000) / H))).resize((W, H), Image.BILINEAR)
        return np.asarray(im).astype(np.float32)
    return end_frame((t - DARK0) / 0.6, (t - LOGO0) / 0.5, (t - TEXT0) / 0.5)

WM = None
def watermark(img):
    global WM
    if WM is None:
        WM = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(WM)
        lg = ig_logo(46); wl = Image.new('RGBA', lg.size, (255, 255, 255, 0)); wl.putalpha(lg.getchannel('A'))
        WM.alpha_composite(wl, (880, 400))
        f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Bold.otf', 22)
        d.text((903, 470), '@JLAB.BH', font=f, fill=(255, 255, 255, 235), anchor='mm')
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8)).convert('RGBA'); im.alpha_composite(WM)
    return np.asarray(im.convert('RGB')).astype(np.float32)

def camera(img, t):
    if t < DARK0: img = watermark(img)
    z = 1.0 + 0.07 * (t / END)
    if t >= DARK0: z = 1.0 + 0.07 * (DARK0 / END)  # freeze on end card
    im = Image.fromarray(img.clip(0, 255).astype(np.uint8))
    cw, ch = W / z, H / z; cx, cy = 560, 1000
    l = min(max(cx - cw / 2, 0), W - cw); tp = min(max(cy - ch * (cy / H), 0), H - ch)
    box = (l, tp, l + cw, tp + ch)
    return im.resize((W, H), Image.BICUBIC, box=box)

def render(out):
    n = int(END * FPS)
    frames = range(n) if not PREVIEW else [int(x * FPS) for x in [0.2, 0.5, 0.8, 1.5, 2.6, 2.8, 3.0, 3.6, 13.0, 15.5, 16.5, DARK0 + 1.5]]
    if PREVIEW:
        for f in frames:
            t = f / FPS; camera(frame_at(t), t).resize((360, 640)).save(f'{D}/prev_{f:04d}.jpg')
        return
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for f in frames:
        t = f / FPS
        p.stdin.write(camera(frame_at(t), t).tobytes())
    p.stdin.close(); p.wait()

if __name__ == '__main__':
    render(f'{D}/video_silent.mp4')
    print('END', END, 'CYC', CYC)
