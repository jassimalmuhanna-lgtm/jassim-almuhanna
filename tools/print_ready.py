#!/usr/bin/env python3
"""print_ready.py: يحول تصميم (PNG أو JPG) لملف PDF جاهز للمطبعة: مقاس بالملي، هامش قص (bleed)،
علامات قص في الزوايا، ودقة 300 DPI، ويحذرك إذا الصورة دقتها واطية أو النص قريب من الحافة.

JLab يصمم بس وما يطبع، فهالأداة تخلي الملف اللي نسلمه للزبون تقبله أي مطبعة بدون رد وطلب.
مجاني: Pillow بس، على الجهاز.

أمثلة:
  python3 tools/print_ready.py دعوة.png --size a5 -o دعوة_طباعة.pdf
  python3 tools/print_ready.py بوستر.png --size a3 --bleed 5 --cmyk -o بوستر.pdf
  python3 tools/print_ready.py كرت.png --size 90x50 -o كرت.pdf      # كرت شخصي
المقاسات الجاهزة: a3 a4 a5 a6 dl card (90x50) 4x6 5x7 square15 (150x150)، أو عرضxطول بالملي.
"""
import argparse, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageOps

Image.MAX_IMAGE_PIXELS = None
SIZES = {"a3": (297, 420), "a4": (210, 297), "a5": (148, 210), "a6": (105, 148), "dl": (99, 210),
         "card": (90, 50), "4x6": (101.6, 152.4), "5x7": (127, 177.8), "square15": (150, 150)}
MM = 25.4


def px(mm, dpi):
    return round(mm / MM * dpi)


def parse_size(s):
    s = s.lower()
    if s in SIZES:
        return SIZES[s]
    try:
        w, h = s.split("x")
        return float(w), float(h)
    except ValueError:
        sys.exit(f"مقاس مو معروف: {s}")


def main():
    ap = argparse.ArgumentParser(description="ملف PDF جاهز للمطبعة")
    ap.add_argument("image")
    ap.add_argument("--size", default="a5")
    ap.add_argument("--bleed", type=float, default=3, help="هامش القص بالملي (المطابع عادة 3)")
    ap.add_argument("--dpi", type=int, default=300)
    ap.add_argument("--fit", choices=["cover", "contain"], default="cover",
                    help="cover يعبي الورقة ويقص الزايد، contain يحط التصميم كامل بخلفية")
    ap.add_argument("--bg", default="#FFFFFF", help="لون الخلفية مع contain")
    ap.add_argument("--cmyk", action="store_true", help="يحول الألوان CMYK (تحويل بسيط بدون بروفايل)")
    ap.add_argument("--no-marks", action="store_true", help="بدون علامات قص")
    ap.add_argument("-o", "--out")
    a = ap.parse_args()

    wmm, hmm = parse_size(a.size)
    src = Image.open(a.image)
    src = ImageOps.exif_transpose(src).convert("RGB")
    # اتجاه الورقة يتبع اتجاه التصميم
    if (src.width > src.height) != (wmm > hmm) and wmm != hmm:
        wmm, hmm = hmm, wmm
    W, H = px(wmm, a.dpi), px(hmm, a.dpi)
    b = px(a.bleed, a.dpi)

    # فحص الدقة
    eff = min(src.width / (wmm / MM), src.height / (hmm / MM))
    print(f"الورقة {wmm:g}×{hmm:g} ملي + قص {a.bleed:g} ملي | دقة التصميم الفعلية ~{eff:.0f} DPI")
    if eff < 150:
        print("تحذير: الدقة واطية وايد، بيطلع مكسر بالطباعة. كبّر التصميم أو صغّر المقاس.")
    elif eff < 250:
        print("تنبيه: الدقة مقبولة بس مو مثالية (أحسن شي 300).")

    # التصميم على الورقة + هامش القص
    if a.fit == "cover":
        art = ImageOps.fit(src, (W + 2 * b, H + 2 * b), Image.LANCZOS)
        print("تنبيه: مع cover، أي شي على بعد أقل من", a.bleed + 3, "ملي من الحافة ممكن ينقص. خل النصوص داخل.")
    else:
        inner = ImageOps.contain(src, (W, H), Image.LANCZOS)
        art = Image.new("RGB", (W + 2 * b, H + 2 * b), a.bg)
        art.paste(inner, ((art.width - inner.width) // 2, (art.height - inner.height) // 2))

    # علامات القص برا منطقة القص
    m = 0 if a.no_marks else px(8, a.dpi)
    page = Image.new("RGB", (art.width + 2 * m, art.height + 2 * m), "white")
    page.paste(art, (m, m))
    if m:
        d = ImageDraw.Draw(page)
        t = max(1, px(0.25, a.dpi))
        L = px(5, a.dpi)
        x0, y0 = m + b, m + b
        x1, y1 = x0 + W, y0 + H
        for x in (x0, x1):
            for y, dy in ((y0, -1), (y1, 1)):
                d.line([(x, y + dy * (b + px(1, a.dpi))), (x, y + dy * (b + px(1, a.dpi) + L))], fill="black", width=t)
        for y in (y0, y1):
            for x, dx in ((x0, -1), (x1, 1)):
                d.line([(x + dx * (b + px(1, a.dpi)), y), (x + dx * (b + px(1, a.dpi) + L), y)], fill="black", width=t)

    if a.cmyk:
        page = page.convert("CMYK")
    out = Path(a.out or Path(a.image).with_suffix("").as_posix() + "_print.pdf")
    page.save(out, "PDF", resolution=a.dpi)
    tw = (page.width / a.dpi) * MM
    th = (page.height / a.dpi) * MM
    print(f"طلع: {out} | مقاس الملف {tw:.1f}×{th:.1f} ملي ({'CMYK' if a.cmyk else 'RGB'})")


if __name__ == "__main__":
    main()
