"""JLab 3D: export glyph outlines (y-down font units, flipped in JS) + flat badge background (PCB frame) for the Three.js scene."""
import json, sys
sys.path.insert(1, "/home/user/jassim-almuhanna/jassim/jlab/logo/flat/_build")
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
import gen_v4

HERE = sys.path[0] + "/"
F = TTFont(HERE + "baloo800.ttf"); GS = F.getGlyphSet(); CM = F.getBestCmap()

import pathops

def g(ch, x):
    # union overlapping contours first (otherwise the 3D bevels show seams inside letters)
    pp = pathops.Path(); GS[CM[ord(ch)]].draw(pathops.PathPen(pp, GS)); pp.simplify()
    p = SVGPathPen(GS); pp.draw(TransformPen(p, (1, 0, 0, -1, x, 0)))
    return p.getCommands(), GS[CM[ord(ch)]].width

tr = 29; x = 0; letters = []
for ch, k in (("J", -40), ("L", -30), ("a", -30), ("b", 0)):
    d, w = g(ch, x); letters.append({"ch": ch, "d": d, "x": x, "w": w}); x += w + tr + k
json.dump({"letters": letters, "width": x}, open(HERE + "glyphs.json", "w"))

bg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 1080" width="1080" height="1080">{gen_v4.DEFS}'
      f'<circle cx="540" cy="540" r="540" fill="url(#bg)"/><g filter="url(#glow)">{gen_v4.frame(True)}</g></svg>')
open(HERE + "bg.svg", "w").write(bg)
print("ok", x)
