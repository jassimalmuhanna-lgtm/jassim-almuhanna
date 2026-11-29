#!/usr/bin/env python3
"""فحص اللوقو بالحجم الصغير: ياخذ PNG ويطلع صورة وحدة فيها النسخ 128 و64 و40 بكسل
على خلفية فاتحة وخلفية غامقة، عشان نشوف هل الاسم ينقرا صغير.

الاستخدام:
    python3 check_small.py logo.png                 # يطلع logo_small_check.png جنبه
    python3 check_small.py logo.png -o out.png      # اسم ملف الإخراج
    python3 check_small.py logo.png --circle        # يقص دائرة مثل صورة البروفايل
    python3 check_small.py logo.png --zoom 2        # تكبير بالبكسل (للعرض على الجوال بس)
    python3 check_small.py logo.png --sizes 32 40 64 128
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageOps

LIGHT = (245, 243, 238)
DARK = (10, 22, 51)  # كحلي جاسم #0A1633
PAD = 24
LABEL_H = 22


def fit_square(img: Image.Image) -> Image.Image:
    """يحط الصورة في مربع شفاف بدون ما يمطها."""
    img = img.convert("RGBA")
    side = max(img.size)
    sq = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    sq.paste(img, ((side - img.width) // 2, (side - img.height) // 2))
    return sq


def circle_crop(img: Image.Image) -> Image.Image:
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).ellipse((0, 0, img.width - 1, img.height - 1), fill=255)
    out = img.copy()
    out.putalpha(Image.composite(img.getchannel("A"), mask, mask))
    return out


def downscale(img: Image.Image, size: int) -> Image.Image:
    # تصغير على مراحل عشان الخطوط الرفيعة ما تختفي ولا تتكسر
    cur = img
    while cur.width > size * 2:
        cur = cur.resize((cur.width // 2, cur.height // 2), Image.LANCZOS)
    return cur.resize((size, size), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description="فحص اللوقو بالحجم الصغير")
    ap.add_argument("png")
    ap.add_argument("-o", "--out")
    ap.add_argument("--sizes", type=int, nargs="+", default=[128, 64, 40])
    ap.add_argument("--circle", action="store_true", help="قص دائري مثل البروفايل")
    ap.add_argument("--zoom", type=int, default=1, help="تكبير بالبكسل بعد التصغير")
    a = ap.parse_args()

    src = fit_square(Image.open(a.png))
    if a.circle:
        src = circle_crop(src)

    sizes = sorted(a.sizes, reverse=True)
    smalls = [downscale(src, s) for s in sizes]
    if a.zoom > 1:
        smalls = [s.resize((s.width * a.zoom, s.height * a.zoom), Image.NEAREST) for s in smalls]

    cell_w = max(s.width for s in smalls) + PAD
    row_h = max(s.height for s in smalls) + PAD + LABEL_H
    W = cell_w * len(smalls) + PAD
    sheet = Image.new("RGB", (W, row_h * 2), LIGHT)
    draw = ImageDraw.Draw(sheet)
    draw.rectangle((0, row_h, W, row_h * 2), fill=DARK)

    for r, (bg, fg, name) in enumerate([(LIGHT, (40, 40, 40), "light"), (DARK, (230, 230, 230), "dark")]):
        y0 = r * row_h
        for i, (s, px) in enumerate(zip(smalls, sizes)):
            x = PAD + i * cell_w
            y = y0 + PAD // 2 + (row_h - PAD - LABEL_H - s.height)
            sheet.paste(s, (x, y), s)
            draw.text((x, y0 + row_h - LABEL_H), f"{px}px {name}", fill=fg)

    out = a.out or os.path.splitext(a.png)[0] + "_small_check.png"
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
