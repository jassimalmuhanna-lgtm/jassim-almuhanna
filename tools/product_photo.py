#!/usr/bin/env python3
"""يوحّد صور منتجات المتجر: يشيل الخلفية، يحط القطعة في النص على خلفية كريمي، ظل ناعم، ويطلع WebP (وJPG احتياط).

مجاني، على الجهاز، بدون مفتاح. التفريغ عن طريق tools/remove_bg.sh (rembg + birefnet-hrsod).
إذا الصورة أصلاً مفرغة (PNG فيه شفافية) ما يعيد التفريغ.

أمثلة:
  python3 tools/product_photo.py صورة.jpg -o طلع/
  python3 tools/product_photo.py مجلد_الصور/ -o طلع/ --size 1200x1500 --sheet
  python3 tools/product_photo.py قطعة.png -o طلع/ --shadow floor --bg "#FFF9F2" --format webp

الخيارات:
  --size     مقاس الكانفس (الافتراضي 1200x1200، مربع يناسب كروت المتجر)
  --bg       لون الخلفية (الافتراضي كريمي كوخ روزا #FFF9F2)
  --margin   الفراغ حوالين القطعة كنسبة (الافتراضي 0.10)
  --shadow   drop (ظل ناعم تحت وورا القطعة، الافتراضي) أو floor (ظل بيضاوي تحت) أو none
  --format   webp,jpg (الافتراضي الاثنين) أو webp أو jpg أو png
  --quality  جودة الضغط (الافتراضي 82)
  --model    موديل التفريغ (الافتراضي birefnet-hrsod)
  --sheet    يسوي contact-sheet.jpg فيه كل الصور عشان المراجعة
"""
import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageOps

try:  # صور الآيفون HEIC: تنقرا إذا pillow-heif موجود (موجود في ~/.cache/rembg-venv)
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

HERE = Path(__file__).resolve().parent
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic"}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def has_alpha(im):
    if im.mode != "RGBA":
        return False
    lo, _ = im.getchannel("A").getextrema()
    return lo < 250


def cutout(path, model):
    """يرجع صورة RGBA مفرغة."""
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)  # صور الآيفون تجي مقلوبة أحياناً
    if has_alpha(im.convert("RGBA") if im.mode in ("RGBA", "LA", "P") else im):
        return im.convert("RGBA")
    with tempfile.TemporaryDirectory() as td:
        src = Path(td) / "in.png"
        dst = Path(td) / "out.png"
        im.convert("RGB").save(src)
        subprocess.run([str(HERE / "remove_bg.sh"), str(src), str(dst), model, "--clean"], check=True)
        return Image.open(dst).convert("RGBA")


def trim(im):
    a = im.getchannel("A").point(lambda v: 255 if v > 12 else 0)
    box = a.getbbox()
    return im.crop(box) if box else im


def compose(piece, size, bg, margin, shadow):
    W, H = size
    piece = trim(piece)
    pw, ph = piece.size
    s = min(W * (1 - 2 * margin) / pw, H * (1 - 2 * margin) / ph)
    piece = piece.resize((max(1, round(pw * s)), max(1, round(ph * s))), Image.LANCZOS)
    pw, ph = piece.size
    x = (W - pw) // 2
    y = (H - ph) // 2
    canvas = Image.new("RGBA", (W, H), bg + (255,))
    shade = (max(0, bg[0] - 70), max(0, bg[1] - 60), max(0, bg[2] - 55))  # ظل دافي مو أسود

    if shadow == "drop":
        a = piece.getchannel("A")
        layer = Image.new("L", (W, H), 0)
        off = max(4, round(min(W, H) * 0.012))
        layer.paste(a, (x + off // 2, y + off))
        layer = layer.filter(ImageFilter.GaussianBlur(min(W, H) * 0.018))
        layer = layer.point(lambda v: int(v * 0.35))
        canvas.paste(Image.new("RGBA", (W, H), shade + (255,)), (0, 0), layer)
    elif shadow == "floor":
        layer = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(layer)
        ew, eh = pw * 0.8, max(10, ph * 0.06)
        cy = y + ph - eh * 0.2
        d.ellipse([W / 2 - ew / 2, cy - eh / 2, W / 2 + ew / 2, cy + eh / 2], fill=110)
        layer = layer.filter(ImageFilter.GaussianBlur(eh * 0.6))
        canvas.paste(Image.new("RGBA", (W, H), shade + (255,)), (0, 0), layer)

    canvas.alpha_composite(piece, (x, y))
    return canvas


def save(img, out_base, formats, quality):
    outs = []
    for f in formats:
        p = out_base.with_suffix("." + f)
        if f == "webp":
            img.convert("RGB").save(p, "WEBP", quality=quality, method=6)
        elif f == "jpg":
            img.convert("RGB").save(p, "JPEG", quality=quality + 6, optimize=True, progressive=True)
        elif f == "png":
            img.convert("RGB").save(p, "PNG", optimize=True)
        outs.append(p)
    return outs


def sheet(paths, out):
    thumbs = [Image.open(p).convert("RGB") for p in paths]
    if not thumbs:
        return
    t = 300
    cols = min(4, len(thumbs))
    rows = (len(thumbs) + cols - 1) // cols
    s = Image.new("RGB", (cols * (t + 10) + 10, rows * (t + 10) + 10), (220, 220, 220))
    for i, im in enumerate(thumbs):
        im.thumbnail((t, t))
        s.paste(im, (10 + (i % cols) * (t + 10), 10 + (i // cols) * (t + 10)))
    s.save(out, quality=85)


def main():
    ap = argparse.ArgumentParser(description="توحيد صور المنتجات على خلفية كريمي")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--size", default="1200x1200")
    ap.add_argument("--bg", default="#FFF9F2")
    ap.add_argument("--margin", type=float, default=0.10)
    ap.add_argument("--shadow", choices=["drop", "floor", "none"], default="drop")
    ap.add_argument("--format", default="webp,jpg")
    ap.add_argument("--quality", type=int, default=82)
    ap.add_argument("--model", default=os.environ.get("REMBG_MODEL", "birefnet-hrsod"))
    ap.add_argument("--sheet", action="store_true")
    a = ap.parse_args()

    W, H = (int(v) for v in a.size.lower().split("x"))
    formats = [f.strip().lower() for f in a.format.split(",") if f.strip()]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    files = []
    for i in a.inputs:
        p = Path(i)
        if p.is_dir():
            files += sorted(f for f in p.iterdir() if f.suffix.lower() in EXTS)
        else:
            files.append(p)
    if not files:
        sys.exit("ما لقيت صور.")

    made = []
    for f in files:
        try:
            img = compose(cutout(f, a.model), (W, H), hex_rgb(a.bg), a.margin, a.shadow)
            outs = save(img, out / f.stem, formats, a.quality)
            made.append(outs[0])
            kb = ", ".join(f"{p.suffix[1:]} {p.stat().st_size // 1024}KB" for p in outs)
            print(f"تم: {f.name} -> {kb}", file=sys.stderr)
        except Exception as e:  # صورة وحدة خربانة ما توقف الباقي
            print(f"خطأ في {f.name}: {e}", file=sys.stderr)
    if a.sheet and made:
        sheet(made, out / "contact-sheet.jpg")
        print(f"المراجعة: {out / 'contact-sheet.jpg'}", file=sys.stderr)


if __name__ == "__main__":
    main()
