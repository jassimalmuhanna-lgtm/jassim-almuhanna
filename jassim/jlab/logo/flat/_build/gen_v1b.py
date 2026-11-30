"""V1b: cream b with a round closed bowl + orange play inside, and the profile (no traces) version."""
import math
from gen import glyph, rtri, trace, svg, NAVY, ORANGE, CREAM, OUT


def word(x0, s, tr, base):
    out = []; x = x0
    left = x + 21 * s
    d, w = glyph("J", x, base, s); out.append(d); x += w + tr - 40 * s
    d, w = glyph("L", x, base, s); out.append(d); x += w + tr - 30 * s
    d, w = glyph("a", x, base, s); out.append(d); x += w + tr - 30 * s
    # custom b : stem + elliptical ring bowl (cream), play triangle in the counter
    u = lambda v: v * s
    sl = x + u(57); sw = u(170); tt = base - u(661); rt = sw * 0.32; rb = u(70)
    stem = (f"M{sl:.1f} {tt + rt:.1f}Q{sl:.1f} {tt:.1f} {sl + rt:.1f} {tt:.1f}H{sl + sw - rt:.1f}"
            f"Q{sl + sw:.1f} {tt:.1f} {sl + sw:.1f} {tt + rt:.1f}V{base:.1f}H{sl + rb:.1f}"
            f"Q{sl:.1f} {base:.1f} {sl:.1f} {base - rb:.1f}Z")
    cx = sl + u(300); cy = base - u(236); rx, ry = u(262), u(244)
    irx, iry = u(127), u(122)
    def ell(cx, cy, rx, ry):
        return (f"M{cx - rx:.1f} {cy:.1f}A{rx:.1f} {ry:.1f} 0 1 0 {cx + rx:.1f} {cy:.1f}"
                f"A{rx:.1f} {ry:.1f} 0 1 0 {cx - rx:.1f} {cy:.1f}Z")
    bowl = ell(cx, cy, rx, ry) + ell(cx + u(2), cy, irx, iry)
    h = u(180); w3 = h * 0.87
    tri = rtri(cx - w3 / 3 + u(6), cy - h / 2, cx + 2 * w3 / 3 + u(6), cy, cx - w3 / 3 + u(6), cy + h / 2, u(18))
    right = cx + rx
    return "".join(out), stem, bowl, tri, left, right


def badge(s, traces, ring_w=9):
    base = 540 + 602 * s / 2
    *_, l, r = word(0, s, 10, base)
    txt, stem, bowl, tri, left, right = word(540 - (l + r) / 2, s, 10, base)
    my = base - 236 * s
    R = 452
    ring = f'<circle cx="540" cy="540" r="{R}" fill="none" stroke="{ORANGE}" stroke-width="{ring_w}"/>'
    ring2 = f'<circle cx="540" cy="540" r="{R - 30}" fill="none" stroke="{CREAM}" stroke-width="2" opacity="0.14"/>'
    t = []
    if traces:
        ex = 540 + math.sqrt((R - 4) ** 2 - (my - 540) ** 2)
        t.append(trace([(right + 26, my), (ex, my)], w=6, end=False, start=True, dot=8))
        t.append(trace([(540 - (ex - 540), my), (left - 26, my)], w=6, dot=8))
        for sgn in (-1, 1):
            y = 540 + sgn * 168
            for sx in (-1, 1):
                t.append(trace([(540 + sx * 60, y), (540 + sx * 200, y), (540 + sx * 250, y + sgn * 50),
                                (540 + sx * 330, y + sgn * 50)], w=5, dot=9, start=True))
            t.append(f'<circle cx="540" cy="{y}" r="8" fill="{ORANGE}"/>')
    body = (ring + (ring2 if traces else "") + f'<g filter="url(#glow)">{"".join(t)}</g>'
            + f'<path d="{txt}{stem}" fill="{CREAM}"/><path d="{bowl}" fill="{CREAM}" fill-rule="evenodd"/>'
            + f'<g filter="url(#glow)"><path d="{tri}" fill="{ORANGE}"/></g>')
    return svg(body)


if __name__ == "__main__":
    open(OUT + "jlab-flat-v1b.svg", "w").write(badge(0.34, True))
    open(OUT + "jlab-profile.svg", "w").write(badge(0.385, False, ring_w=16))
    print("ok")
