#!/usr/bin/env python3
"""يضغط صور الموقع (بنرات، صور أقسام، صور منتجات) لـ WebP خفيف، ويصغر العريض، ويشيل بيانات الصورة (مثل موقع GPS من الآيفون).

مجاني، على الجهاز، Pillow بس. يطلع جدول بالحجم قبل وبعد.

أمثلة:
  python3 tools/web_images.py بنر.png -o طلع/
  python3 tools/web_images.py مجلد/ -o طلع/ --max 1600 --quality 80
  python3 tools/web_images.py مجلد/ -o طلع/ --avif      # AVIF بعد (أخف، بس مو كل المتصفحات القديمة)
"""
import argparse
import sys
from pathlib import Path

from PIL import Image, ImageOps

try:
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass

EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".tif", ".tiff", ".bmp"}


def main():
    ap = argparse.ArgumentParser(description="ضغط صور الموقع لـ WebP")
    ap.add_argument("inputs", nargs="+")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--max", type=int, default=1600, help="أقصى عرض أو طول بالبكسل (الافتراضي 1600)")
    ap.add_argument("--quality", type=int, default=80)
    ap.add_argument("--lossless", action="store_true", help="بدون فقد (للوقو والرسومات)")
    ap.add_argument("--avif", action="store_true", help="يطلع نسخة AVIF بعد")
    a = ap.parse_args()

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    files = []
    for i in a.inputs:
        p = Path(i)
        files += sorted(f for f in p.iterdir() if f.suffix.lower() in EXTS) if p.is_dir() else [p]

    before = after = 0
    for f in files:
        im = ImageOps.exif_transpose(Image.open(f))
        im.thumbnail((a.max, a.max), Image.LANCZOS)
        keep_alpha = im.mode in ("RGBA", "LA", "P") and im.convert("RGBA").getchannel("A").getextrema()[0] < 255
        im = im.convert("RGBA" if keep_alpha else "RGB")
        dst = out / (f.stem + ".webp")
        im.save(dst, "WEBP", quality=a.quality, method=6, lossless=a.lossless)  # بدون exif = بدون GPS
        b, s = f.stat().st_size, dst.stat().st_size
        before += b
        after += s
        line = f"{f.name}: {b // 1024}KB -> {s // 1024}KB ({im.size[0]}x{im.size[1]})"
        if a.avif:
            av = out / (f.stem + ".avif")
            im.save(av, "AVIF", quality=max(30, a.quality - 20))
            line += f" | avif {av.stat().st_size // 1024}KB"
        print(line)
    if files:
        print(f"المجموع: {before // 1024}KB -> {after // 1024}KB (وفرنا {100 - 100 * after // max(1, before)}%)")
    else:
        sys.exit("ما لقيت صور.")


if __name__ == "__main__":
    main()
