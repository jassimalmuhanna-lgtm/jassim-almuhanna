"""Step 1: clean + grade the photo once, and build masks (all in SOURCE pixel space 1512x2016).
out: plate.png (graded, cleaned, iPad screen blanked), plate_far.png (DOF blurred), glass.png (glass layer, RGBA),
     hl.png (glass specular highlights), masks.npz, geom.json"""
import json, numpy as np, cv2
from PIL import Image, ImageOps
H = "/home/user/jassim-almuhanna/jassim/jlab/tests/ipad-tea/"
B = H + "_build/"
src = np.asarray(ImageOps.exif_transpose(Image.open(H + "source.jpg")).convert("RGB")).astype(np.float32) / 255
h, w = src.shape[:2]
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)

def poly(pts):
    m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array(pts, np.int32)], 255); return m.astype(np.float32) / 255
def feather(m, s): return cv2.GaussianBlur(m, (0, 0), s)

# ---------------- geometry (measured on the photo) ----------------
G = dict(
    rim=dict(cx=478, cy=858, rx=368, ry=97, ang=-3.2),          # outer rim ellipse
    tea=dict(cx=462, cy=985, rx=322, ry=80, ang=-3.2),          # tea surface
    base=[505, 1485],
    screen=[[540, 365], [1035, 358], [1030, 760], [545, 748]],  # TL TR BR BL
    bezel=[[531, 354], [1047, 348], [1043, 770], [538, 758]],
)
def ell_pts(e, a0, a1, n=80):
    t = np.linspace(a0, a1, n); c, s = np.cos(np.radians(e["ang"])), np.sin(np.radians(e["ang"]))
    x, y = e["rx"] * np.cos(t), e["ry"] * np.sin(t)
    return np.stack([e["cx"] + c * x - s * y, e["cy"] + s * x + c * y], 1)
def in_ell(e, shrink=0):
    c, s = np.cos(np.radians(e["ang"])), np.sin(np.radians(e["ang"]))
    dx, dy = xx - e["cx"], yy - e["cy"]; u, v = c * dx + s * dy, -s * dx + c * dy
    return ((u / (e["rx"] - shrink)) ** 2 + (v / (e["ry"] - shrink * 0.5)) ** 2 <= 1).astype(np.float32)

rim = G["rim"]
upper = ell_pts(rim, np.pi, 2 * np.pi)        # left -> top -> right (y down: sin<0 is up)
right_side = [(845, 840), (832, 880), (820, 900), (800, 1000), (780, 1100), (760, 1200), (740, 1300), (712, 1400), (685, 1440), (660, 1462)]
bottom = [(620, 1478), (520, 1487), (420, 1486), (360, 1478)]
left_side = [(345, 1462), (315, 1400), (275, 1300), (235, 1200), (200, 1100), (160, 1000), (125, 900), (112, 870)]
glass_pts = [tuple(p) for p in upper] + right_side + bottom + left_side
glass = poly(glass_pts)
glass = np.maximum(glass, in_ell(rim))         # include whole rim ellipse
glass_f = feather(glass, 1.5)
# centre line of the rim (tilted): below it and outside the inner opening = front wall
k = np.tan(np.radians(rim["ang"]))
below_center = (yy > rim["cy"] + (xx - rim["cx"]) * k).astype(np.float32)
front = glass * below_center * (1 - in_ell(rim, shrink=14))
front_f = feather(front, 1.5)
opening = in_ell(rim, shrink=14)

# ---------------- clean-up: things next to the iPad (bag, blue box, cable) ----------------
junk = poly([(1046, 548), (1238, 556), (1252, 800), (1300, 872), (1318, 990), (1262, 1062), (1150, 1050), (1060, 1008), (1012, 960), (1004, 862), (1044, 776)])
small = cv2.resize((src * 255).astype(np.uint8), (w // 4, h // 4), interpolation=cv2.INTER_AREA)
msmall = cv2.dilate((cv2.resize(junk, (w // 4, h // 4)) > 0.1).astype(np.uint8) * 255, np.ones((5, 5), np.uint8))
fill = cv2.inpaint(small, msmall, 12, cv2.INPAINT_TELEA)
fill = cv2.GaussianBlur(fill, (0, 0), 3)
fill = cv2.resize(fill, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255
rng = np.random.default_rng(3)
fill += rng.normal(0, 0.012, fill.shape).astype(np.float32)
jm = feather(junk, 10)[..., None]
img = src * (1 - jm) + fill * jm

# ---------------- iPad screen: blank it (content removed), glow is added per frame ----------------
scr_m = poly(G["screen"]); scr_f = feather(scr_m, 2)[..., None]
img = img * (1 - scr_f) + np.array([0.02, 0.03, 0.06], np.float32) * scr_f

# ---------------- grade: low-key teal/orange, light only on glass + iPad ----------------
bag = feather(poly([(776, 1046), (952, 1004), (1330, 1290), (1475, 1556), (1020, 1672), (958, 1520), (790, 1160)]), 30)
lum = img @ np.array([0.299, 0.587, 0.114], np.float32)
# desaturate background a lot, glass less
sat = 0.55 + 0.4 * glass_f
img = lum[..., None] + (img - lum[..., None]) * sat[..., None]
# exposure: dark everywhere, relit pools around glass and iPad
def blob(cx, cy, rx, ry): return np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2))
light = 0.22 + 0.8 * blob(478, 1150, 460, 520) + 0.35 * blob(790, 560, 380, 300)
light = np.maximum(light, 0.95 * glass_f)                 # glass keeps its sparkle
light *= 1 - 0.85 * bag                                    # Tat Tat bag pushed into shadow
img = img * light[..., None]
# split tone: teal shadows, warm highlights
l2 = (img @ np.array([0.299, 0.587, 0.114], np.float32))[..., None]
sh = np.clip(1 - l2 * 2.2, 0, 1); hi = np.clip((l2 - 0.35) * 2, 0, 1)
img = img + sh * np.array([-0.012, 0.010, 0.022], np.float32) * 1.4 + hi * np.array([0.04, 0.012, -0.03], np.float32)
# contrast curve (filmic-ish)
img = np.clip(img, 0, None); img = np.clip(img * 1.15, 0, 1) ** 1.65
# vignette (strong)
cxv, cyv = 560, 1040
r = np.sqrt(((xx - cxv) / 900) ** 2 + ((yy - cyv) / 1150) ** 2)
vig = np.clip(1 - 0.85 * np.clip(r - 0.35, 0, 1) ** 1.4, 0.08, 1)
img = np.clip(img * vig[..., None], 0, 1)

# ---------------- layers ----------------
# far = everything except the glass + the table right around it, blurred (depth of field)
near = np.clip(feather(glass, 25) + feather(((yy > 1380).astype(np.float32)), 120) * 0.0, 0, 1)
far = cv2.GaussianBlur(img, (0, 0), 7)
# glass specular highlights from the ORIGINAL photo (re-added on top of whatever is inside the glass)
g0 = src @ np.array([0.299, 0.587, 0.114], np.float32)
hp = np.clip(g0 - cv2.GaussianBlur(g0, (0, 0), 10) - 0.03, 0, 1) * 2.2
hl = np.clip(hp * glass_f, 0, 1)

def save(a, name):
    Image.fromarray((np.clip(a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(B + name)
save(img, "plate.png"); save(far, "plate_far.png"); save(hl, "hl.png")
rgba = np.dstack([img, glass_f]); save(rgba, "glass.png")
np.savez_compressed(B + "masks.npz", glass=glass_f.astype(np.float16), front=front_f.astype(np.float16),
                    opening=opening.astype(np.float16), screen=scr_m.astype(np.float16), bag=bag.astype(np.float16))
json.dump(G, open(B + "geom.json", "w"), indent=1)
# preview
prev = img.copy(); prev[..., 1] = np.maximum(prev[..., 1], front_f * 0.6); prev[..., 2] = np.maximum(prev[..., 2], opening * 0.6)
save(cv2.resize(prev, (756, 1008)), "prev_masks.png"); save(cv2.resize(img, (756, 1008)), "prev_plate.png")
print("ok")
