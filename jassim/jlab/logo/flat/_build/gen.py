import math, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

NAVY = "#0A1633"; ORANGE = "#FF7A1A"; CREAM = "#FFF4E6"
FONT = TTFont(sys.path[0] + "/baloo800.ttf")
GS = FONT.getGlyphSet(); CMAP = FONT.getBestCmap()
OUT = "/home/user/jassim-almuhanna/jassim/jlab/logo/flat/"


def glyph(ch, x, y, s):
    """path d for one glyph, baseline at (x,y), scale s"""
    g = CMAP[ord(ch)]
    p = SVGPathPen(GS)
    GS[g].draw(TransformPen(p, (s, 0, 0, -s, x, y)))
    return p.getCommands(), GS[g].width * s


def rtri(x1, y1, x2, y2, x3, y3, r):
    """rounded triangle path, corner radius r"""
    pts = [(x1, y1), (x2, y2), (x3, y3)]
    d = ""
    for i in range(3):
        p0 = pts[i - 1]; p1 = pts[i]; p2 = pts[(i + 1) % 3]
        def toward(a, b, dist):
            dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy)
            return (a[0] + dx / L * dist, a[1] + dy / L * dist)
        # angle at p1
        v1 = (p0[0] - p1[0], p0[1] - p1[1]); v2 = (p2[0] - p1[0], p2[1] - p1[1])
        ang = math.acos((v1[0] * v2[0] + v1[1] * v2[1]) / (math.hypot(*v1) * math.hypot(*v2)))
        t = r / math.tan(ang / 2)
        a = toward(p1, p0, t); b = toward(p1, p2, t)
        d += ("M" if i == 0 else "L") + f"{a[0]:.1f} {a[1]:.1f}"
        d += f"Q{p1[0]:.1f} {p1[1]:.1f} {b[0]:.1f} {b[1]:.1f}"
    return d + "Z"


def trace(points, w=7, color=ORANGE, end=True, start=False, dot=11):
    d = "M" + " L".join(f"{x:.1f} {y:.1f}" for x, y in points)
    s = f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round"/>'
    for flag, (x, y) in ((start, points[0]), (end, points[-1])):
        if flag:
            s += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{dot}" fill="{NAVY}" stroke="{color}" stroke-width="{w}"/>'
    return s


DEFS = f'''<defs>
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
  <feGaussianBlur in="SourceGraphic" stdDeviation="9" result="b"/>
  <feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 0.55 0" result="g"/>
  <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<radialGradient id="bg" cx="50%" cy="42%" r="60%">
  <stop offset="0" stop-color="#13244D"/><stop offset="1" stop-color="{NAVY}"/>
</radialGradient>
</defs>'''


def svg(body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">'
            f'{DEFS}<circle cx="540" cy="540" r="540" fill="url(#bg)"/>{body}</svg>')


def word(chars, s, track, cx, base):
    """returns list of (ch, x) positions centered on cx with custom widths"""
    pass


# ---------------- v1 : play triangle is the bowl of the b ----------------
def v1_word(x0, s, tr, base):
    out = []; x = x0
    left = x + 21 * s
    d, w = glyph("J", x, base, s); out.append(d); x += w + tr - 40 * s
    d, w = glyph("L", x, base, s); out.append(d); x += w + tr - 30 * s
    d, w = glyph("a", x, base, s); out.append(d); x += w + tr - 30 * s
    sl = x + 57 * s; sw = 170 * s; tt = base - 661 * s
    ty1 = base - 480 * s; ty2 = base + 8 * s
    apex = sl + 600 * s; my = (ty1 + ty2) / 2
    stem = f"M{sl:.1f} {my:.1f}V{tt + sw * 0.32:.1f}Q{sl:.1f} {tt:.1f} {sl + sw * 0.32:.1f} {tt:.1f}H{sl + sw * 0.68:.1f}Q{sl + sw:.1f} {tt:.1f} {sl + sw:.1f} {tt + sw * 0.32:.1f}V{my:.1f}Z"
    tri = rtri(sl, ty1, apex, my, sl, ty2, 15)
    return "".join(out), stem, tri, left, apex, my


def v1():
    s = 0.34; tr = 10; base = 540 + 602 * s / 2
    *_, l, r, my = v1_word(0, s, tr, base)
    word, stem, tri, left, apex, my = v1_word(540 - (l + r) / 2, s, tr, base)
    R = 452
    ring = f'<circle cx="540" cy="540" r="{R}" fill="none" stroke="{ORANGE}" stroke-width="9"/>'
    ring2 = f'<circle cx="540" cy="540" r="{R-30}" fill="none" stroke="{CREAM}" stroke-width="2" opacity="0.14"/>'
    t = []
    ex = 540 + math.sqrt((R - 4) ** 2 - (my - 540) ** 2)
    t.append(trace([(apex + 26, my), (ex, my)], w=6, end=False, start=True, dot=8))
    ex2 = 540 - math.sqrt((R - 4) ** 2 - (my - 540) ** 2)
    t.append(trace([(ex2, my), (left - 26, my)], w=6, dot=8, end=True))
    for sgn in (-1, 1):
        y = 540 + sgn * 168
        for sx in (-1, 1):
            t.append(trace([(540 + sx * 60, y), (540 + sx * 200, y), (540 + sx * 250, y + sgn * 50), (540 + sx * 330, y + sgn * 50)], w=5, dot=9, start=True))
        t.append(f'<circle cx="540" cy="{y}" r="8" fill="{ORANGE}"/>')
    body = (ring + ring2 + f'<g filter="url(#glow)">{"".join(t)}<path d="{tri}{stem}" fill="{ORANGE}"/></g>'
            + f'<path d="{word}" fill="{CREAM}"/>')
    return svg(body)


# ---------------- v2 : wordmark crossing a big play button (inverting colors) ----------------
def v2():
    H = 560; W = H * 0.9
    cxo = 540 + 18
    lx = cxo - W / 3; rx = lx + W; ty = 540 - H / 2; by = 540 + H / 2
    tri_d = rtri(lx, ty, rx, 540, lx, by, 48)
    s = 0.37; tr = -4
    widths = [412, 513, 544, 590]
    total = sum(widths) * s + 3 * tr - 21 * s - (590 - 559) * s
    x = 540 - total / 2 - 21 * s
    base = 540 + 602 * s / 2 - 6
    ds = []
    for ch in "JLab":
        d, w = glyph(ch, x, base, s); ds.append(d); x += w + tr
    td = "".join(ds)
    R = 468
    defs = f'<clipPath id="tri"><path d="{tri_d}"/></clipPath>'
    # circuit traces from the three vertices out to the ring
    trc = []
    trc.append(trace([(lx, ty - 30), (lx, ty - 70), (lx - 70, ty - 140)], w=6, dot=10))
    trc.append(trace([(lx, by + 30), (lx, by + 70), (lx - 70, by + 140)], w=6, dot=10))
    trc.append(trace([(rx + 30, 540), (rx + 75, 540)], w=6, dot=10))
    ring = f'<circle cx="540" cy="540" r="{R}" fill="none" stroke="{CREAM}" stroke-width="5" opacity="0.18"/>'
    body = (f'<defs>{defs}</defs>' + ring +
            f'<g filter="url(#glow)"><path d="{tri_d}" fill="{ORANGE}"/>{"".join(trc)}</g>' +
            f'<path d="{td}" fill="{CREAM}"/>' +
            f'<g clip-path="url(#tri)"><path d="{td}" fill="{NAVY}"/></g>')
    return svg(body)


# ---------------- v3 : round play button is the bowl of the a + circuit ring ----------------
def v3():
    s = 0.37; tr = 6
    base = 540 + 602 * s / 2 + 10
    xh = 460 * s
    bowl_r = xh / 2 + 6
    Jw, Lw, bw = 412 * s, 513 * s, 590 * s
    stem_w = 46
    a_w = bowl_r * 2 + 2 + stem_w
    total = (Jw - 21 * s) + Lw + a_w + bw - 31 * s + 3 * tr - 40 * s
    x = 540 - total / 2 - 21 * s + 26
    ds = []
    d, w = glyph("J", x, base, s); ds.append(d); x += w + tr - 40 * s
    d, w = glyph("L", x, base, s); ds.append(d); x += w + tr - 28 * s
    # the a : orange disc with navy play cut + cream stem
    bcx = x + 2 + bowl_r; bcy = base - xh / 2 - 2
    stem_x = bcx + bowl_r - stem_w + 2
    a_stem = f'<rect x="{stem_x:.1f}" y="{bcy - bowl_r:.1f}" width="{stem_w}" height="{bowl_r * 2 + 2:.1f}" rx="{stem_w / 2}" fill="{CREAM}"/>'
    t = bowl_r * 0.42
    play = rtri(bcx - t * 0.62, bcy - t, bcx + t * 0.95, bcy, bcx - t * 0.62, bcy + t, 6)
    disc = f'<circle cx="{bcx:.1f}" cy="{bcy:.1f}" r="{bowl_r:.1f}" fill="{ORANGE}"/>'
    x = stem_x + stem_w + tr + 16
    d, w = glyph("b", x - 54 * s + 6, base, s); ds.append(d)
    text = f'<path d="{"".join(ds)}" fill="{CREAM}"/>'
    # circuit ring
    R = 470; Ri = 408
    parts = [f'<circle cx="540" cy="540" r="{R}" fill="none" stroke="{ORANGE}" stroke-width="8"/>']
    # PCB bus: vertical traces dropping from the ring, outer ones bend outward (mirrored top/bottom)
    spec = [(0, 330, 0), (-56, 300, 0), (56, 300, 0), (-112, 262, -1), (112, 262, 1), (-168, 236, -1), (168, 236, 1)]
    for sg in (-1, 1):
        for dx, yend, bend in spec:
            y0 = 540 + sg * math.sqrt((R - 4) ** 2 - dx ** 2)
            ye = yend if sg < 0 else 1080 - yend
            if bend:
                ymid = ye + sg * 40
                pts = [(540 + dx, y0), (540 + dx, ymid), (540 + dx + bend * 40, ye)]
            else:
                pts = [(540 + dx, y0), (540 + dx, ye)]
            parts.append(trace(pts, w=5, dot=8 if dx else 10))
    # two bent traces on left/right touching the wordmark band
    lx = 540 - total / 2 - 24 + 26
    rx = 540 + total / 2 + 24 + 26
    for sx, xx in ((-1, lx), (1, rx)):
        edge = 540 + sx * math.sqrt((R - 4) ** 2 - 0)
        parts.append(trace([(edge, 540), (xx + sx * 0, 540)], w=6, dot=10, start=False))
    body = (f'<g filter="url(#glow)">{"".join(parts)}{disc}</g>' + a_stem + text +
            f'<path d="{play}" fill="{NAVY}"/>')
    return svg(body)


if __name__ == "__main__":
    for name, f in (("v1", v1), ("v2", v2), ("v3", v3)):
        open(OUT + f"jlab-flat-{name}.svg", "w").write(f())
    print("ok")
