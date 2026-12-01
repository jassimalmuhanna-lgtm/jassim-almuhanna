"""Shared timeline for the JLab ipad-tea shot. All positions are SOURCE pixels (1512x2016 photo).
Run directly to write frames.json (used by render_coin.js and compose.py)."""
import json, math
FPS, DUR = 30, 10.5
NF = int(FPS * DUR)
OUT_W, OUT_H = 1080, 1920
T = dict(screen_on=(0.0, 0.9), portal=(0.9, 1.6), emerge=1.5, apex=2.7, impact=3.45, settle=5.2,
         glow=(4.6, 6.25), flash=(6.0, 6.55), intro=6.45, intro_len=3.0, voice=8.0)
P0, P1, P2 = (788, 560), (640, 445), (470, 0)     # screen centre, apex, impact x
TEA_Y, D_FLY, D_IN = 985, 290, 280

clamp = lambda x, a=0.0, b=1.0: max(a, min(b, x))
lerp = lambda a, b, t: a + (b - a) * t
ease_io = lambda x: x * x * (3 - 2 * x)
ease_out = lambda x: 1 - (1 - x) ** 3
def prog(t, a, b): return clamp((t - a) / (b - a))


def camera(t):
    """out = (src - F) * s + (540, 960)"""
    p = ease_io(prog(t, 0.0, 6.4))
    return dict(s=lerp(1.1, 1.26, p), Fx=lerp(575, 505, p), Fy=lerp(980, 1060, p), g=1 + 0.035 * p)


def coin_src(t):
    """coin centre (src px), diameter (src px), rotations (rad), sharpness blur (out px). None = not visible"""
    te, ta, ti = T["emerge"], T["apex"], T["impact"]
    if t < te - 0.05 or t > T["flash"][1]: return None
    t = max(t, te)
    if t <= ta:
        u = (t - te) / (ta - te)
        x = lerp(P0[0], P1[0], ease_out(u)); y = lerp(P0[1], P1[1], 1 - (1 - u) ** 2)
        d = lerp(40, D_FLY, ease_out(u))
    elif t <= ti:
        u = (t - ta) / (ti - ta)
        x = lerp(P1[0], P2[0], u); yc = TEA_Y - D_IN / 2
        y = lerp(P1[1], yc, u * u)                       # gravity
        d = lerp(D_FLY, D_IN, u)
    else:
        u = clamp((t - ti) / (T["settle"] - ti))
        x = P2[0] + 6 * math.sin((t - ti) * 5) * (1 - u)
        tp = t - ti                                         # fast plunge (fully under by ~0.27s), then slow sink
        if tp < 0.28: y = lerp(TEA_Y - D_IN / 2, 1150, 1 - (1 - tp / 0.28) ** 2)
        else: y = lerp(1150, 1268, 1 - (1 - clamp((tp - 0.28) / (T["settle"] - ti - 0.28))) ** 2)
        d = D_IN
    spin = 2 * math.pi * ease_io(prog(t, te, ti - 0.15))   # one full turn, face to camera at impact
    rx = lerp(0.0, 0.42, math.sin(math.pi * prog(t, te, ti))) + (0.08 if t > ti else 0)
    rz = -0.18 * math.sin(math.pi * prog(t, te, ti)) + (0.05 * math.sin((t - ti) * 6) * (1 - prog(t, ti, T["settle"])) if t > ti else 0)
    blur = lerp(3.5, 0.0, prog(t, te, te + 0.9))
    return dict(x=x, y=y, d=d, ry=spin, rx=rx, rz=rz, blur=blur)


def to_out(cam, x, y, glass=True):
    if glass:  # inside/near the glass: follow the glass layer's parallax (anchored at the glass base)
        bx, by = 505, 1485; x = bx + (x - bx) * cam["g"]; y = by + (y - by) * cam["g"]
    return ((x - cam["Fx"]) * cam["s"] + 540, (y - cam["Fy"]) * cam["s"] + 960)


def coin_out(t):
    c = coin_src(t)
    if c is None: return None
    cam = camera(t); x, y = to_out(cam, c["x"], c["y"])
    k = cam["s"] * cam["g"]
    return dict(x=x, y=y, d=c["d"] * k, rx=c["rx"], ry=c["ry"], rz=c["rz"], blur=c["blur"])


if __name__ == "__main__":
    frames = []
    for i in range(NF):
        t = i / FPS
        subs = [coin_out(t - (8 - j) / 8 * 0.5 / FPS) for j in range(9)]   # 180-degree shutter, 9 samples
        subs = [s for s in subs if s]
        frames.append(dict(i=i, t=t, coin=subs))
    json.dump(dict(fps=FPS, frames=frames, T=T), open(__file__.replace("timeline.py", "frames.json"), "w"))
    print(sum(1 for f in frames if f["coin"]), "coin frames")
