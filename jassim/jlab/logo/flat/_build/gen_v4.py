"""V4: black badge, big orange play triangle, cream JLab on top, chip-pin / PCB frame."""
import math
from gen import glyph, rtri, OUT

BLACK = "#07080C"; ORANGE = "#FF7A1A"; CREAM = "#FFF4E6"


def ell(cx, cy, rx, ry):
    return (f"M{cx - rx:.1f} {cy:.1f}A{rx:.1f} {ry:.1f} 0 1 0 {cx + rx:.1f} {cy:.1f}"
            f"A{rx:.1f} {ry:.1f} 0 1 0 {cx - rx:.1f} {cy:.1f}Z")


def word(x0, s, tr, base):
    out = []; x = x0
    left = x + 21 * s
    d, w = glyph("J", x, base, s); out.append(d); x += w + tr - 40 * s
    d, w = glyph("L", x, base, s); out.append(d); x += w + tr - 30 * s
    d, w = glyph("a", x, base, s); out.append(d); x += w + tr - 30 * s
    u = lambda v: v * s
    sl = x + u(57); sw = u(170); tt = base - u(661); rt = sw * 0.32; rb = u(70)
    stem = (f"M{sl:.1f} {tt + rt:.1f}Q{sl:.1f} {tt:.1f} {sl + rt:.1f} {tt:.1f}H{sl + sw - rt:.1f}"
            f"Q{sl + sw:.1f} {tt:.1f} {sl + sw:.1f} {tt + rt:.1f}V{base:.1f}H{sl + rb:.1f}"
            f"Q{sl:.1f} {base:.1f} {sl:.1f} {base - rb:.1f}Z")
    cx = sl + u(300); cy = base - u(236)
    counter = ell(cx + u(2), cy, u(127), u(122))
    bowl = ell(cx, cy, u(262), u(244)) + counter
    h = u(180); w3 = h * 0.87; o = u(6)
    play = rtri(cx - w3 / 3 + o, cy - h / 2, cx + 2 * w3 / 3 + o, cy, cx - w3 / 3 + o, cy + h / 2, u(18))
    return "".join(out) + stem, bowl, counter, play, left, cx + u(262)


DEFS = f'''<defs>
<filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
  <feGaussianBlur in="SourceGraphic" stdDeviation="10" result="b"/>
  <feColorMatrix in="b" type="matrix" values="1 0 0 0 0  0 1 0 0 0  0 0 1 0 0  0 0 0 0.5 0" result="g"/>
  <feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge>
</filter>
<filter id="shadow" x="-20%" y="-30%" width="140%" height="160%">
  <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#000" flood-opacity="0.55"/>
</filter>
<radialGradient id="bg" cx="50%" cy="45%" r="60%">
  <stop offset="0" stop-color="#14161D"/><stop offset="1" stop-color="{BLACK}"/>
</radialGradient>
</defs>'''


def frame(full):
    R = 470
    p = [f'<circle cx="540" cy="540" r="{R}" fill="none" stroke="{ORANGE}" stroke-width="{8 if full else 14}"/>']
    if not full:
        return "".join(p)
    p.append(f'<circle cx="540" cy="540" r="{R - 70}" fill="none" stroke="{ORANGE}" stroke-width="2" opacity="0.22"/>')
    # chip pins: parallel pins per side (like a chip package), inner ends aligned, each on a pad
    def pin(x1, y1, x2, y2, big):
        p.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round"/>')
        p.append(f'<circle cx="{x2:.1f}" cy="{y2:.1f}" r="{6.5 if big else 5}" fill="{ORANGE}"/>')
    for k in range(-3, 4):
        dx = k * 30
        yr = math.sqrt((R - 4) ** 2 - dx ** 2)
        for sg in (-1, 1):
            pin(540 + dx, 540 + sg * yr, 540 + dx, 540 + sg * (R - 64), k % 2 == 0)
    for k in range(-2, 3):
        dy = k * 30
        xr = math.sqrt((R - 4) ** 2 - dy ** 2)
        for sg in (-1, 1):
            pin(540 + sg * xr, 540 + dy, 540 + sg * (R - 46), 540 + dy, k % 2 == 0)
    # diagonal PCB traces with a 45-degree jog, ending in hollow vias
    for sx in (-1, 1):
        for sy in (-1, 1):
            a = math.atan2(sy, sx)
            x1, y1 = 540 + math.cos(a) * (R - 4), 540 + math.sin(a) * (R - 4)
            x2, y2 = 540 + math.cos(a) * (R - 60), 540 + math.sin(a) * (R - 60)
            x3, y3 = x2, y2 - sy * 46
            p.append(f'<path d="M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}L{x3:.1f} {y3:.1f}" fill="none" stroke="{ORANGE}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>')
            p.append(f'<circle cx="{x3:.1f}" cy="{y3:.1f}" r="8" fill="{BLACK}" stroke="{ORANGE}" stroke-width="4.5"/>')
    return "".join(p)


def badge(s, with_play, full):
    H = 520; W = H * 0.87
    lx = 540 - W / 3; rx = lx + W
    tri = rtri(lx, 540 - H / 2, rx, 540, lx, 540 + H / 2, 46)
    base = 540 + 602 * s / 2
    *_, l, r = word(0, s, 10, base)
    txt, bowl, counter, play, left, right = word(540 - (l + r) / 2, s, 10, base)
    sw = 16
    shapes = f'<path d="{txt}"/><path d="{bowl}" fill-rule="evenodd"/>'
    text = (f'<g filter="url(#shadow)"><g fill="{BLACK}" stroke="{BLACK}" stroke-width="{sw}" stroke-linejoin="round">{shapes}</g>'
            f'<g fill="{CREAM}">{shapes}</g></g>')
    extra = f'<path d="{counter}" fill="{BLACK}"/>'
    if with_play:
        extra += f'<g filter="url(#glow)"><path d="{play}" fill="{ORANGE}"/></g>'
    body = (f'<circle cx="540" cy="540" r="540" fill="url(#bg)"/>'
            f'<g filter="url(#glow)">{frame(full)}<path d="{tri}" fill="{ORANGE}"/></g>' + text + extra)
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">{DEFS}{body}</svg>'


if __name__ == "__main__":
    open(OUT + "jlab-flat-v4a.svg", "w").write(badge(0.34, True, True))
    open(OUT + "jlab-flat-v4b.svg", "w").write(badge(0.34, False, True))
    open(OUT + "jlab-profile-v4.svg", "w").write(badge(0.38, False, False))
    print("ok")
