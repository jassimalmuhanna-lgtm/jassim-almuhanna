#!/usr/bin/env python3
"""qr_brand.py: باركود QR بألوان الزبون ولوقو في النص، ويتأكد بنفسه إنه ينقرا قبل لا يسلمه.

ينفع لبطاقات الدعوة (لوكيشن القاعة)، وبوسترات المحلات (واتساب أو انستا)، ومبادرات المدارس.
مجاني بالكامل: segno (BSD) للرسم، وzxing-cpp (Apache) للفحص، على الجهاز بلا نت ولا مفتاح.

التثبيت (مرة وحدة، بلا حساب):
  python3 -m venv --system-site-packages ~/.cache/qr-venv
  ~/.cache/qr-venv/bin/pip install segno zxing-cpp

أمثلة:
  ~/.cache/qr-venv/bin/python tools/qr_brand.py https://maps.app.goo.gl/xxx طلع.png --logo لوقو.png
  ~/.cache/qr-venv/bin/python tools/qr_brand.py --wa 97300000000 --msg "أبي أطلب" طلع.png --fg "#0A1633" --dots
  ~/.cache/qr-venv/bin/python tools/qr_brand.py --wifi "اسم الشبكة" --password "..." طلع.png
يطلع PNG (للسوشيال) وSVG بنفس الاسم (للطباعة، ما يتكسر مهما كبر).
"""
import argparse, sys, urllib.parse
from pathlib import Path

import segno
from PIL import Image, ImageDraw


def hex2rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def lum(c):
    r, g, b = [x / 255 for x in c]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def build(args):
    if args.wa:
        data = "https://wa.me/" + args.wa.lstrip("+")
        if args.msg:
            data += "?text=" + urllib.parse.quote(args.msg)
    elif args.wifi:
        from segno import helpers
        return helpers.make_wifi(ssid=args.wifi, password=args.password, security="WPA", hidden=False)
    else:
        data = args.data
    if not data:
        sys.exit("عطني رابط أو --wa أو --wifi")
    return segno.make(data, error="h", micro=False)


def render(qr, size, fg, bg, dots, border=4):
    m = qr.matrix
    n = len(m) + border * 2
    cell = max(1, size // n)
    W = cell * n
    img = Image.new("RGB", (W, W), bg)
    d = ImageDraw.Draw(img)
    N = len(m)

    def is_finder(r, c):
        return (r < 7 and c < 7) or (r < 7 and c >= N - 7) or (r >= N - 7 and c < 7)

    for r, row in enumerate(m):
        for c, v in enumerate(row):
            if not v or (dots and is_finder(r, c)):
                continue
            x, y = (c + border) * cell, (r + border) * cell
            if dots:
                p = cell * 0.08
                d.ellipse([x + p, y + p, x + cell - p, y + cell - p], fill=fg)
            else:
                d.rectangle([x, y, x + cell - 1, y + cell - 1], fill=fg)
    if dots:  # عيون الباركود بزوايا دائرية (لازم تبقى واضحة عشان ينقرا)
        for r0, c0 in ((0, 0), (0, N - 7), (N - 7, 0)):
            x, y = (c0 + border) * cell, (r0 + border) * cell
            d.rounded_rectangle([x, y, x + 7 * cell - 1, y + 7 * cell - 1], radius=cell * 2, fill=fg)
            d.rounded_rectangle([x + cell, y + cell, x + 6 * cell - 1, y + 6 * cell - 1], radius=int(cell * 1.4), fill=bg)
            d.rounded_rectangle([x + 2 * cell, y + 2 * cell, x + 5 * cell - 1, y + 5 * cell - 1], radius=cell, fill=fg)
    return img.resize((size, size), Image.NEAREST) if W != size else img


def add_logo(img, logo_path, bg, frac):
    logo = Image.open(logo_path).convert("RGBA")
    W = img.width
    box = int(W * frac)
    logo.thumbnail((int(box * 0.82), int(box * 0.82)), Image.LANCZOS)
    pad = Image.new("RGBA", (box, box), (0, 0, 0, 0))
    ImageDraw.Draw(pad).rounded_rectangle([0, 0, box - 1, box - 1], radius=box // 5, fill=bg + (255,))
    pad.alpha_composite(logo, ((box - logo.width) // 2, (box - logo.height) // 2))
    out = img.convert("RGBA")
    out.alpha_composite(pad, ((W - box) // 2, (W - box) // 2))
    return out.convert("RGB")


def verify(img, expected):
    try:
        import zxingcpp
    except ImportError:
        print("تنبيه: zxing-cpp مو مثبت، ما فحصت القراءة")
        return True
    ok = True
    for s in (img.width, 300, 160):  # نفحصه كبير وصغير (مثل لما ينطبع صغير)
        res = zxingcpp.read_barcodes(img.resize((s, s), Image.LANCZOS))
        got = res[0].text if res else None
        good = got == expected
        ok &= good
        print(f"  فحص {s}px: {'ينقرا' if good else 'ما ينقرا!'}")
    return ok


def main():
    ap = argparse.ArgumentParser(description="باركود QR بهوية الزبون")
    ap.add_argument("data", nargs="?", help="الرابط أو النص")
    ap.add_argument("out")
    ap.add_argument("--wa", help="رقم واتساب مع رمز الدولة")
    ap.add_argument("--msg", help="رسالة جاهزة للواتساب")
    ap.add_argument("--wifi", help="اسم شبكة الواي فاي")
    ap.add_argument("--password", default="")
    ap.add_argument("--fg", default="#0A1633")
    ap.add_argument("--bg", default="#FFFFFF")
    ap.add_argument("--logo")
    ap.add_argument("--logo-size", type=float, default=0.22, help="نسبة اللوقو من العرض (لا تزيد عن 0.28)")
    ap.add_argument("--dots", action="store_true", help="نقاط دائرية بدل المربعات")
    ap.add_argument("--size", type=int, default=1200)
    a = ap.parse_args()

    fg, bg = hex2rgb(a.fg), hex2rgb(a.bg)
    if abs(lum(fg) - lum(bg)) < 0.45:
        print("تنبيه: التباين بين اللونين ضعيف، ممكن ما ينقرا. خل الباركود غامق والخلفية فاتحة.")
    if lum(fg) > lum(bg):
        print("تنبيه: باركود فاتح على خلفية غامقة، بعض الكاميرات ما تقراه.")

    q = build(a)
    # النص اللي المفروض ينقرا
    if a.wa:
        expected = "https://wa.me/" + a.wa.lstrip("+") + ("?text=" + urllib.parse.quote(a.msg) if a.msg else "")
    elif a.wifi:
        expected = None
    else:
        expected = a.data

    img = render(q, a.size, fg, bg, a.dots)
    if a.logo:
        img = add_logo(img, a.logo, bg, min(a.logo_size, 0.28))
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    q.save(str(out.with_suffix(".svg")), scale=10, dark=a.fg, light=a.bg, border=4)
    print("طلع:", out, "و", out.with_suffix(".svg"), "(الـSVG بدون لوقو ولا نقاط)")
    if expected is not None:
        if not verify(img, expected):
            sys.exit("الباركود ما ينقرا في كل المقاسات: صغر اللوقو أو قوّ التباين.")
    else:
        import zxingcpp
        print("  فحص:", "ينقرا" if zxingcpp.read_barcodes(img) else "ما ينقرا!")


if __name__ == "__main__":
    main()
