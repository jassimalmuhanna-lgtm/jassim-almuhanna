#!/usr/bin/env python3
"""Clean page by diffusion inpainting + miniature cutout. 1080x1920."""
import numpy as np, sys, os
from PIL import Image, ImageDraw, ImageFilter

SRC = '/home/user/jassim-almuhanna/jassim/jlab/lookbook-reel/pages'
OUT = os.path.expanduser('~/tools/lb/cut'); os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1920
K = W / 1449.0
SPINE = [(907 * K, 856 * K), (553 * K, 1762 * K)]
BOX = {'01-rawda': (29, 763, 528, 1142), '02-teachers': (34, 715, 523, 1118), '03-shops': (58, 706, 526, 1085),
       '04-students': (53, 691, 523, 1085), '05-projects': (62, 686, 523, 1085)}

def spine_x(y):
    (x1, y1), (x2, y2) = SPINE
    return x1 + (x2 - x1) * (y - y1) / (y2 - y1)

def paper_mask(a):
    mx, mn = a.max(2), a.min(2)
    sat = (mx - mn) / (mx + 1)
    return (mx > 150) & (sat < 0.16)

def left_edge(a, box):
    """measure left page outer edge per row, fit smooth curve using rows outside the box"""
    pm = paper_mask(a)
    x0, y0, x1, y1 = box
    rows, xs = [], []
    for y in range(400, 1400, 4):
        if y0 - 10 <= y <= y1 + 10:
            continue
        r = pm[y, :600]
        run = np.convolve(r.astype(int), np.ones(12, int), 'valid')
        idx = np.nonzero(run == 12)[0]
        if len(idx):
            rows.append(y); xs.append(idx[0])
    rows, xs = np.array(rows), np.array(xs)
    c = np.polyfit(rows, xs, 2)
    return lambda y: np.polyval(c, y)

def jacobi(img, unknown, valid, iters):
    img = img.copy()
    v = valid.astype(np.float32)
    for _ in range(iters):
        p = np.pad(img * v[..., None], ((1, 1), (1, 1), (0, 0)))
        pv = np.pad(v, 1)
        s = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]
        n = pv[:-2, 1:-1] + pv[2:, 1:-1] + pv[1:-1, :-2] + pv[1:-1, 2:]
        new = s / np.maximum(n, 1)[..., None]
        img[unknown] = new[unknown]
    return img

def process(name):
    im = Image.open(f'{SRC}/{name}.jpg').convert('RGB').resize((W, H), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32)
    bx0, by0, bx1, by1 = BOX[name]
    x0, y0, x1, y1 = bx0 - 24, by0 - 30, bx1 + 44, by1 + 52
    edge = left_edge(a, (x0, y0, x1, y1))
    yy, xx = np.mgrid[0:H, 0:W]
    page = (xx > edge(yy) + 2) & (xx < spine_x(yy) - 3) & (yy > 380) & (yy < 1500)
    unknown = page & (xx >= x0) & (xx < x1) & (yy >= y0) & (yy < y1)
    # crop work area
    cx0, cy0, cx1, cy1 = max(0, x0 - 8), y0 - 8, min(W, x1 + 8), y1 + 8
    A = a[cy0:cy1, cx0:cx1]; U = unknown[cy0:cy1, cx0:cx1]; P = page[cy0:cy1, cx0:cx1]
    # coarse solve at 1/4
    f = 4
    hh, ww = A.shape[0] // f, A.shape[1] // f
    As = np.asarray(Image.fromarray(A.astype(np.uint8)).resize((ww, hh), Image.BOX)).astype(np.float32)
    Us = np.asarray(Image.fromarray(U.astype(np.uint8) * 255).resize((ww, hh), Image.BOX)) > 0
    Ps = np.asarray(Image.fromarray(P.astype(np.uint8) * 255).resize((ww, hh), Image.BOX)) > 250
    Us &= Ps | Us
    init = As.copy(); init[Us] = As[~Us & Ps].mean(0)
    sol = jacobi(init, Us, Ps | Us, 2500)
    up = np.asarray(Image.fromarray(sol.clip(0, 255).astype(np.uint8)).resize((A.shape[1], A.shape[0]), Image.BICUBIC)).astype(np.float32)
    B = A.copy(); B[U] = up[U]
    B = jacobi(B, U, P | U, 250)
    rng = np.random.default_rng(1)
    grain = rng.normal(0, 1.6, B.shape[:2])[..., None]
    B[U] = (B + grain)[U]
    clean = a.copy(); clean[cy0:cy1, cx0:cx1] = B
    clean_im = Image.fromarray(clean.clip(0, 255).astype(np.uint8))
    # object vs shadow
    la = a.mean(2) + 1; lc = clean.mean(2) + 1
    r = la / lc
    resid = np.abs(a - clean * r[..., None]).max(2)
    obj = ((resid > 14) | (r < 0.5)) & unknown
    m = Image.fromarray(obj.astype(np.uint8) * 255)
    m = m.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.MaxFilter(3))   # open: drop specks
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.MinFilter(7))   # close: seal outline
    mm = np.asarray(m) > 127
    # keep biggest region: drop specks far away using heavy open
    core = np.asarray(Image.fromarray(mm.astype(np.uint8)*255).filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9))) > 127
    ys, xs = np.nonzero(core)
    pts = sorted(set(zip(xs.tolist(), ys.tolist())))
    def cross(o, a_, b_): return (a_[0]-o[0])*(b_[1]-o[1])-(a_[1]-o[1])*(b_[0]-o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0: hi.pop()
        hi.append(p)
    hull = lo[:-1] + hi[:-1]
    hm = Image.new('L', (W, H), 0); ImageDraw.Draw(hm).polygon(hull, fill=255)
    full = np.asarray(hm).copy()
    # remove paper wedges: paper-like pixels reachable from outside the hull
    rs = np.asarray(Image.fromarray(np.clip(resid*8,0,255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)/8
    paperlike = ((rs < 10) & (r > 0.86)) | ((rs < 22) & (r > 1.02))
    barrier = np.asarray(Image.fromarray(mm.astype(np.uint8)*255).filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.MinFilter(17))) > 127
    paperlike &= ~barrier
    pl = np.where(full > 0, np.where(paperlike, 255, 0), 255).astype(np.uint8)  # outside hull counts as reachable
    pim = Image.fromarray(pl).copy()
    ImageDraw.floodfill(pim, (0, 0), 128)
    reach = np.asarray(pim) == 128
    full = np.where(reach, 0, full).astype(np.uint8)
    full = np.asarray(Image.fromarray(full).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(5)).filter(ImageFilter.MaxFilter(3))).copy()
    hullm = np.asarray(hm) > 0
    if name == '01-rawda':
        ip = Image.new('L', (W, H), 0); dr = ImageDraw.Draw(ip)
        dr.polygon([(138, 853), (287, 765), (358, 771), (358, 790), (221, 869)], fill=255)
        dr.polygon([(216, 768), (262, 768), (262, 815), (216, 815)], fill=255)
        full = np.where(np.asarray(ip) > 0, 255, full).astype(np.uint8)
        full[:820, :100] = 0
    mxc, mnc = a.max(2), a.min(2); satc = (mxc - mnc) / (mxc + 1)
    XL = {'01-rawda': 105, '02-teachers': 125, '03-shops': 88, '04-students': 122, '05-projects': 120}[name]
    wedge = (xx < XL) & (yy < 905) & (satc < 0.09)
    wedge = np.asarray(Image.fromarray(wedge.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(3))) > 0
    full = np.where(wedge, 0, full).astype(np.uint8)
    full &= unknown.astype(np.uint8) * 255
    alpha = Image.fromarray(full).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.9))
    sh = np.clip((1 - r) / 0.4, 0, 1) * unknown * (np.asarray(alpha) < 128)
    Image.fromarray((sh * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)).save(f'{OUT}/{name}_shadow.png')
    rgba = im.copy(); rgba.putalpha(alpha)
    rgba.save(f'{OUT}/{name}_fg.png'); clean_im.save(f'{OUT}/{name}_clean.png'); im.save(f'{OUT}/{name}_full.png')
    al = np.asarray(alpha) > 128; ys, xs = np.nonzero(al)
    print(name, 'fg bbox', xs.min(), ys.min(), xs.max(), ys.max())
    dbg = Image.new('RGB', (W * 2, H), (255, 0, 255)); dbg.paste(rgba, (0, 0), rgba); dbg.paste(clean_im, (W, 0))
    dbg.crop((0, 500, W * 2, 1500)).resize((1080, 500)).save(f'{OUT}/{name}_dbg.jpg')

for n in sys.argv[1:]:
    process(n)
