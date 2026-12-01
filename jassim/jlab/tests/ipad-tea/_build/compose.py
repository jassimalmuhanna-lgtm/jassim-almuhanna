"""Step 3: composite every frame (1080x1920): graded plate + iPad screen glow + coin (rendered by coin.html)
+ glass masking (coin goes BEHIND the front wall, darkened inside the tea) + splash / ripples / bubbles + ending (logo intro).
usage: python3 compose.py <coinDir> <introDir> <uiDir> <outDir> [frame list csv]"""
import json, math, os, sys, numpy as np, cv2
from multiprocessing import Pool
import timeline as TLm

B = os.path.dirname(os.path.abspath(__file__)) + "/"
COIN, INTRO, UI, OUT = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
ONLY = set(map(int, sys.argv[5].split(","))) if len(sys.argv) > 5 else None
from splash import Splash
W, H = 1080, 1920
FR = json.load(open(B + "frames.json"))["frames"]
T = TLm.T
G = json.load(open(B + "geom.json"))

def rd(name, flags=cv2.IMREAD_UNCHANGED):
    a = cv2.imread(B + name, flags).astype(np.float32) / 255
    if a.ndim == 3 and a.shape[2] == 3: a = a[..., ::-1]
    elif a.ndim == 3 and a.shape[2] == 4: a = np.dstack([a[..., 2::-1], a[..., 3]])
    return np.ascontiguousarray(a)
PLATE, FAR, GLASS, HL = rd("plate.png"), rd("plate_far.png"), rd("glass.png"), rd("hl.png", cv2.IMREAD_GRAYSCALE)
MK = np.load(B + "masks.npz")
GMASK, FRONT, SCREEN = [MK[k].astype(np.float32) for k in ("glass", "front", "screen")]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
clamp, prog, lerp = TLm.clamp, TLm.prog, TLm.lerp

def M_cam(c): s = c["s"]; return np.float32([[s, 0, 540 - s * c["Fx"]], [0, s, 960 - s * c["Fy"]]])
def M_glass(c):
    s, g = c["s"], c["g"]; bx, by = 505, 1485
    return np.float32([[s * g, 0, s * (bx * (1 - g) - c["Fx"]) + 540], [0, s * g, s * (by * (1 - g) - c["Fy"]) + 960]])
def warp(a, M): return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
def pt(M, x, y): return float(M[0, 0] * x + M[0, 2]), float(M[1, 1] * y + M[1, 2])
def over(dst, src_pre, a):  # premultiplied "over"
    return src_pre + dst * (1 - a[..., None])

# ---------------- iPad screen (generated, tech glow) ----------------
SW, SH = 1250, 1000
sy, sx = np.mgrid[0:SH, 0:SW].astype(np.float32)
_u, _v = (sx / SW - 0.5) * 2, (sy / SH - 0.5) * 2
R_SCR = np.sqrt(_u * _u + (_v * 0.8) ** 2)
SCR_VIG = (1 - 0.28 * np.clip(np.sqrt(_u * _u + _v * _v) - 0.4, 0, 1))[..., None]          # LCD falloff to the edges
GLARE = np.clip(1 - np.abs((_u * 0.8 + _v) + 0.35) / 0.5, 0, 1)[..., None] * 0.05        # soft diagonal reflection
def screen_tex(t):
    i = min(int(round(t * 30)), len(os.listdir(UI)) - 1)
    ui = cv2.imread(os.path.join(UI, "ui_%04d.png" % i))[..., ::-1].astype(np.float32) / 255
    on = TLm.ease_io(prog(t, *T["screen_on"]))
    flick = 1.0 if t > 0.45 else (0.6 + 0.4 * abs(math.sin(t * 47)))                       # power-on flicker
    img = (ui ** 1.1) * 1.05 * SCR_VIG
    r = R_SCR; pp = prog(t, *T["portal"])
    if pp > 0:   # portal opens INSIDE the preview window of the UI
        dim = 1 - 0.55 * math.sin(math.pi * clamp(pp * 1.2))
        img *= dim
        for k in range(3):
            rr = (pp * 1.2 - k * 0.2)
            if 0 < rr < 1.0: img += np.exp(-((r - rr * 0.55) / 0.025) ** 2)[..., None] * np.float32([1.0, 0.6, 0.25]) * (1.1 - rr) * (1 - prog(t, T["emerge"] + 0.15, T["emerge"] + 0.7))
        core = math.exp(-((t - T["emerge"]) / 0.18) ** 2)
        img += np.exp(-(r / (0.12 + 0.2 * core)) ** 2)[..., None] * np.float32([1.0, 0.72, 0.42]) * 1.5 * core
    after = 1 - 0.3 * prog(t, T["emerge"] + 0.3, T["impact"])
    img = (img + GLARE) * on * flick * after
    return np.clip(img, 0, 1.6), on

def screen_layer(t, Mc):
    tex, on = screen_tex(t)
    src_q = np.float32([[0, 0], [SW, 0], [SW, SH], [0, SH]])
    dst_q = np.float32([pt(Mc, *p) for p in G["screen"]])
    P = cv2.getPerspectiveTransform(src_q, dst_q)
    lay = cv2.warpPerspective(tex, P, (W, H), flags=cv2.INTER_LINEAR)
    m = warp(SCREEN, Mc)
    return lay, m, on

# ---------------- splash / ripples / bubbles (source px, glass space) ----------------
rng = np.random.default_rng(5)
IMPX, IMPY = 470.0, float(TLm.TEA_Y)
def _drop():   # splash leaves from both edges of the coin (it enters edge-down, face to camera) and a bit from its front
    side = rng.choice([-1, 1]); off = rng.uniform(60, 150) * side
    return dict(x0=IMPX + off, y0=IMPY + rng.uniform(-6, 6), vx=side * rng.uniform(80, 420) + rng.uniform(-40, 40),
                vy=-rng.uniform(420, 1200), r=rng.uniform(3, 11))
DROPS = [_drop() for _ in range(56)]
CROWN = [dict(a=a, r=rng.uniform(2, 5), h=rng.uniform(90, 190)) for a in np.linspace(0, 2 * np.pi, 34, endpoint=False)]
BUBS = [dict(t0=rng.uniform(0.05, 2.6), x=rng.uniform(-110, 110), y=rng.uniform(-90, 120), v=rng.uniform(140, 300), r=rng.uniform(2, 6.5),
             ph=rng.uniform(0, 6)) for _ in range(55)]
GRAV = 2800.0
SPL = Splash(IMPX, IMPY)

def tea_y(x): return IMPY + (x - 462) * math.tan(math.radians(-3.2))

def draw_fx(t, Mg, coin_c, surf):
    """returns premultiplied RGBA layers: fx_above (droplets, crown, jet), fx_surface (ripples), fx_bubbles"""
    ti = T["impact"]; tau = t - ti
    k = Mg[0, 0]
    above = np.zeros((H, W, 4), np.float32); rip = np.zeros((H, W, 4), np.float32); bub = np.zeros((H, W, 4), np.float32)
    if tau < 0: return above, rip, bub
    def P(x, y): return pt(Mg, x, y)
    def ipt(p): return (int(round(p[0] * 16)), int(round(p[1] * 16)))
    body = (0.62, 0.28, 0.07, 0.75); spec = (1.0, 0.96, 0.88, 0.9)   # translucent amber tea, sharp specular
    def drop(layer, x, y, vx, vy, r):
        a = P(x, y); vlen = math.hypot(vx, vy) * k / 60 + 1e-6
        b = (a[0] - vx * k / 40, a[1] - vy * k / 40)   # motion-blur streak
        rr = max(1, int(r * k))
        col = tuple(c * body[3] for c in body[:3]) + (body[3],)
        cv2.line(layer, ipt(a), ipt(b), col, rr * 2, cv2.LINE_AA, 4)
        cv2.circle(layer, ipt(a), rr * 16, (0.9 * 0.5, 0.55 * 0.5, 0.3 * 0.5, 0.5), 1, cv2.LINE_AA, 4)
        cv2.circle(layer, ipt((a[0] - rr * 0.35, a[1] - rr * 0.35)), max(1, int(rr * 0.45)) * 16, tuple(c * spec[3] for c in spec[:3]) + (spec[3],), -1, cv2.LINE_AA, 4)
    # droplets (ballistic)
    for d in DROPS:
        tend = -2 * d["vy"] / GRAV
        if tau > tend: continue
        x = d["x0"] + d["vx"] * tau; y = d["y0"] + d["vy"] * tau + 0.5 * GRAV * tau * tau
        drop(above, x, y, d["vx"], d["vy"] + GRAV * tau, d["r"] * (1 - 0.3 * tau / tend))
    # crown: ring of tiny droplets rising and falling at the edge of the impact
    if tau < 0.32:
        e = tau / 0.32
        for c in CROWN:
            rx = 150 + 120 * e; x = IMPX + rx * math.cos(c["a"]); y = IMPY + rx * 0.26 * math.sin(c["a"]) - c["h"] * math.sin(math.pi * e)
            drop(above, x, y, 0, -300 * math.cos(math.pi * e), c["r"])
    # ripples on the tea surface
    for kk in range(5):
        tk = tau - kk * 0.13
        if tk <= 0 or tk > 2.2: continue
        r = 150 + 330 * tk ** 0.7; a = 0.85 * (1 - tk / 2.2) ** 1.5
        c = P(IMPX, IMPY + 4)
        cv2.ellipse(rip, (int(c[0] * 16), int(c[1] * 16)), (int(r * k * 16), int(r * k * 0.25 * 16)), -3.2, 0, 360,
                    (1.0 * a, 0.78 * a, 0.5 * a, a), max(1, int(3 * k)), cv2.LINE_AA, 4)
    rip *= surf[..., None]
    # bubbles rising from the coin
    if coin_c is not None:
        for b in BUBS:
            tb = tau - b["t0"]
            if tb <= 0: continue
            y = coin_c[1] + b["y"] - b["v"] * tb; x = coin_c[0] + b["x"] + 6 * math.sin(tb * 9 + b["ph"])
            if y < tea_y(x) + 6: continue
            p = P(x, y); rr = max(1.0, b["r"] * k)
            a = 0.75 * min(1, tb / 0.15)
            cv2.circle(bub, ipt(p), int(rr * 16), (1.0 * a * 0.9, 0.75 * a * 0.9, 0.5 * a * 0.9, a * 0.9), max(1, int(rr * 0.35)), cv2.LINE_AA, 4)
            cv2.circle(bub, ipt((p[0] - rr * 0.3, p[1] - rr * 0.3)), max(16, int(rr * 0.35 * 16)), (a, a, a * 0.95, a), -1, cv2.LINE_AA, 4)
    return above, rip, bub

def blob(cx, cy, r): return np.exp(-(((xx - cx) ** 2 + (yy - cy) ** 2) / (r * r)))

# ---------------- intro (logo motion) ----------------
INTRO_FR = sorted(os.listdir(INTRO))
def intro_frame(t):
    k = int(clamp((t - T["intro"]) / T["intro_len"]) * (len(INTRO_FR) - 1) + 0.5)
    a = cv2.imread(os.path.join(INTRO, INTRO_FR[min(k, len(INTRO_FR) - 1)]))[..., ::-1].astype(np.float32) / 255
    return cv2.resize(a, (1080, 1080), interpolation=cv2.INTER_AREA)

def scene(i, t):
    c = TLm.camera(t); Mc, Mg = M_cam(c), M_glass(c)
    kfar = 0.35 + 0.65 * TLm.ease_io(prog(t, 1.4, 2.9))
    out = warp(PLATE, Mc) * (1 - kfar) + warp(FAR, Mc) * kfar
    # iPad screen + light spill
    lay, m, on = screen_layer(t, Mc)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.6 + 1.6 * kfar)          # same depth of field as the iPad around it
    out = out * (1 - m[..., None]) + lay * m[..., None]
    small = cv2.resize(lay, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    spill_far = cv2.resize(cv2.GaussianBlur(small, (0, 0), 40), (W, H))      # wide light falling on table + glass
    spill = cv2.GaussianBlur(lay, (0, 0), 40) * 0.7 + spill_far * 1.1
    out += spill
    # glass layer (sharp)
    g = warp(GLASS, Mg)
    gm, fr, hl = warp(GMASK, Mg), warp(FRONT, Mg), warp(HL, Mg)
    tau = t - T["impact"]
    x0, y0 = pt(Mg, 0, tea_y(0)); x1, y1 = pt(Mg, 1512, tea_y(1512))
    line0 = y0 + (xx - x0) * (y1 - y0) / (x1 - x0)
    kk = Mg[0, 0]
    if tau > 0:   # tea level rises + wave runs to the walls and back: warp the tea in the glass layer
        xs = (xx[0] - Mg[0, 2]) / kk
        hout = SPL.h(xs, tau) * kk
        w = np.clip(1 - np.abs(yy - line0) / 130, 0, 1) * gm
        g = cv2.remap(g, xx, yy + hout[None, :] * w, cv2.INTER_LINEAR)
    else:
        hout = np.zeros(W, np.float32)
    ga = g[..., 3]
    out = g[..., :3] * ga[..., None] + out * (1 - ga[..., None])
    out += spill * gm[..., None] * 0.35                               # screen light on the glass itself
    # coin
    f = FR[i]; cc = f["coin"][-1] if f["coin"] else None
    inside = np.zeros((H, W, 4), np.float32)
    path = os.path.join(COIN, "coin_%04d.png" % i)
    if cc and os.path.exists(path):
        cimg = cv2.imread(path, cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
        rgb, a = cimg[..., 2::-1], cimg[..., 3]
        inside = np.dstack([rgb * a[..., None], a])
        if cc["blur"] > 0.3: inside = cv2.GaussianBlur(inside, (0, 0), cc["blur"])
    # tea surface line in output space; "submerged" = inside the glass and below the surface
    line = line0 - hout[None, :]
    gin = cv2.dilate(gm, np.ones((9, 9), np.uint8))
    sub = gin * np.clip((yy - line) / 3 + 0.5, 0, 1)
    tint = np.float32([0.40, 0.19, 0.07])
    inside[..., :3] *= (1 - sub[..., None] * (1 - tint))
    inside[..., 3] *= (1 - sub * 0.12)
    # splash fx
    csrc = TLm.coin_src(t)
    surf = gin * np.clip(1 - np.abs(yy - line) / 70, 0, 1)    # band around the surface for ripples
    to_out = lambda x, y: pt(Mg, x, y)
    surf_y = lambda x: tea_y(0) + (np.asarray(x, np.float32) - 0) * math.tan(math.radians(-3.2)) - SPL.h(np.asarray(x, np.float32), tau)
    if tau > 0:
        under = SPL.under_layer(tau, to_out, kk, H, W, surf)
        inside = inside + under * (1 - inside[..., 3:4])                     # cavity + ripples UNDER the coin
        bub = SPL.bubbles(tau, to_out, kk, H, W, (csrc["x"], csrc["y"]) if csrc else None, surf_y)
        inside = bub + inside * (1 - bub[..., 3:4])
        liq = SPL.liquid_layer(tau, to_out, kk, H, W, surf_y)
        if liq is not None: inside = liq + inside * (1 - liq[..., 3:4])
    # front wall of the glass: coin seen THROUGH the glass (refraction wobble + slight dimming + glass highlights on top)
    if inside[..., 3].max() > 0.01:
        frm = fr
        if (frm * inside[..., 3]).max() > 0.01:
            dx = 5.0 * np.sin(xx / 21.0) * frm; dy = 1.5 * np.sin(yy / 37.0) * frm
            ref = cv2.remap(inside, xx + dx, yy + dy, cv2.INTER_LINEAR)
            inside = inside * (1 - frm[..., None]) + ref * frm[..., None]
            inside[..., :3] *= (1 - 0.2 * frm[..., None])
        out = over(out, inside[..., :3], inside[..., 3])
        out += (hl * frm * inside[..., 3] * 0.9)[..., None]
    if tau > 0.4:   # drops running down the outside of the glass
        rim = G["rim"]
        rf = lambda x: rim["cy"] + rim["ry"] * math.sqrt(max(0, 1 - ((x - rim["cx"]) / rim["rx"]) ** 2)) + (x - rim["cx"]) * math.tan(math.radians(rim["ang"]))
        dr = SPL.drips(tau, to_out, kk, H, W, rf)
        out = over(out, dr[..., :3], dr[..., 3])
    # coin light: warm glow in the air, then the tea glows from inside
    if cc:
        flight = 1 - prog(t, T["impact"] - 0.1, T["impact"] + 0.2)
        out += blob(cc["x"], cc["y"], cc["d"] * 0.75)[..., None] * np.float32([1.0, 0.45, 0.12]) * 0.22 * flight
        lv = 0.10 + 0.55 * TLm.ease_io(prog(t, *T["glow"]))
        if t > T["impact"]:
            out += (blob(cc["x"], cc["y"], cc["d"] * 1.1) * gm)[..., None] * np.float32([1.0, 0.42, 0.10]) * lv
        fl = math.exp(-((t - T["impact"]) / 0.06) ** 2)
        if fl > 0.01:
            ix, iy = pt(Mg, IMPX, IMPY); out += blob(ix, iy, 160)[..., None] * np.float32([1.0, 0.8, 0.6]) * 0.35 * fl
    # pixels bursting out of the screen when the coin leaves it
    pe = prog(t, T["emerge"] - 0.1, T["emerge"] + 0.6)
    if 0 < pe < 1:
        px = np.zeros((H, W, 3), np.float32); rr = np.random.default_rng(9)
        sx0, sy0 = pt(Mc, *TLm.P0)
        for _ in range(60):
            ang = rr.uniform(0, 2 * np.pi); sp = rr.uniform(80, 420) * c["s"]; s = rr.uniform(3, 9)
            de = rr.uniform(0, 0.3); e = clamp((pe - de) / (1 - de))
            if e <= 0: continue
            x = sx0 + math.cos(ang) * sp * TLm.ease_out(e); y = sy0 + math.sin(ang) * sp * 0.7 * TLm.ease_out(e)
            col = (1.0, 0.55, 0.15) if rr.random() < 0.6 else (0.55, 0.75, 1.0)
            cv2.rectangle(px, (int(x - s / 2), int(y - s / 2)), (int(x + s / 2), int(y + s / 2)), tuple(v * (1 - e) for v in col), -1)
        out += cv2.GaussianBlur(px, (0, 0), 1.0) + cv2.GaussianBlur(px, (0, 0), 8) * 0.8
    return out

END_BG = None
def frame(i):
    t = i / 30.0
    if ONLY and i not in ONLY: return
    if t < T["intro"]:
        out = scene(i, t)
        fl = prog(t, T["flash"][0], T["intro"])   # warm bloom from the glass into the logo
        if fl > 0:
            c = TLm.camera(t); gx, gy = pt(M_glass(c), 478, 1080)
            out = out * (1 - 0.6 * fl) + (blob(gx, gy, 250 + 700 * fl) * (fl ** 2) * 1.1)[..., None] * np.float32([1.0, 0.5, 0.18])
    else:
        bg = np.zeros((H, W, 3), np.float32) + np.float32([5, 5, 7]) / 255
        it = intro_frame(t)
        bg[420:1500] = np.maximum(bg[420:1500], it)
        out = bg
        fo = 1 - prog(t, T["intro"], T["intro"] + 0.3)   # fade from the bloom into the intro
        if fo > 0:
            out = out + (blob(540, 960, 900) * fo * 0.9)[..., None] * np.float32([1.0, 0.5, 0.18])
    # film finish: highlight bloom + grain
    hi = np.clip(out - 0.75, 0, None)
    out = out + cv2.GaussianBlur(hi, (0, 0), 14) * 0.35
    out += np.random.default_rng(i).normal(0, 0.010, (H, W, 1)).astype(np.float32)
    o8 = (np.clip(out, 0, 1) ** (1 / 1.0) * 255 + 0.5).astype(np.uint8)
    cv2.imwrite(os.path.join(OUT, "f%04d.png" % i), o8[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 1])

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    idx = sorted(ONLY) if ONLY else range(len(FR))
    with Pool(4) as p: p.map(frame, idx, chunksize=4)
    print("frames", len(list(idx)))
