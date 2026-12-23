#!/usr/bin/env python3
"""carousel_split.py: صورة عريضة وحدة ← كاروسيل انستا «متصل» (الصورة تكمل من سلايد لسلايد لما تسحب).

ينفع لـ: صورة بانوراما لطاولة الأسر المنتجة في المعرض، صورة جماعية للصف، تصميم طويل لعرض المحل،
أو خط زمني (قبل وبعد) يمشي على كذا سلايد.

مجاني: Pillow بس. بلا نت.
- يحسب عدد السلايدات بروحه من عرض الصورة (أو حدده بـ --n).
- إذا الصورة أقصر من المطلوب، يقص من النص بس بدون ما يمط شي، والباقي خلفية مغبشة من نفس الصورة.
- يطلع: slide_01.jpg ... + _preview.jpg (كل السلايدات جنب بعض مع فواصل عشان تشوف وين القص يطيح).
- --avoid يحذرك إذا خط القص يطيح على شي مهم (مثل وجه أو كلام)، تعطيه أماكن بالنسبة 0..1 مفصولة بفاصلة.

أمثلة:
  python3 tools/carousel_split.py بانوراما.jpg -o كاروسيل/
  python3 tools/carousel_split.py تصميم.png -o كاروسيل/ --n 4 --size 1080x1080
  python3 tools/carousel_split.py معرض.jpg -o طلع/ --avoid 0.5,0.62
"""
import argparse, os, sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps


def main():
    ap = argparse.ArgumentParser(description="صورة عريضة ← كاروسيل متصل")
    ap.add_argument("image")
    ap.add_argument("-o", "--out", default="carousel_out")
    ap.add_argument("--size", default="1080x1350", help="مقاس السلايد (1080x1350 أو 1080x1080)")
    ap.add_argument("--n", type=int, default=0, help="عدد السلايدات (0 = أوتوماتيك، الحد ٢٠)")
    ap.add_argument("--avoid", default="", help="أماكن مهمة بالعرض (0..1) نحذر إذا القص يطيح عليها")
    ap.add_argument("--png", action="store_true", help="PNG بدل JPG")
    a = ap.parse_args()

    W, H = map(int, a.size.lower().split("x"))
    im = ImageOps.exif_transpose(Image.open(a.image)).convert("RGB")
    scale = H / im.height
    sw = round(im.width * scale)
    n = a.n or max(2, min(20, round(sw / W)))
    total = n * W
    big = im.resize((sw, H), Image.LANCZOS)
    if sw >= total:  # أعرض من اللازم: نقص الزيادة من الطرفين بالتساوي
        x0 = (sw - total) // 2
        strip = big.crop((x0, 0, x0 + total, H))
    else:  # أقصر: الصورة في النص فوق نسخة مغبشة منها
        bg = ImageOps.fit(im, (total // 8, H // 8)).filter(ImageFilter.GaussianBlur(6)).resize((total, H))
        bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.25)
        bg.paste(big, ((total - sw) // 2, 0))
        strip = bg
        print(f"تنبيه: الصورة ما تكفي {n} سلايدات كاملة، عبينا الأطراف بخلفية مغبشة. جرب --n {max(2, sw // W)}")

    os.makedirs(a.out, exist_ok=True)
    ext = "png" if a.png else "jpg"
    for i in range(n):
        s = strip.crop((i * W, 0, (i + 1) * W, H))
        p = os.path.join(a.out, f"slide_{i + 1:02d}.{ext}")
        s.save(p, quality=93, subsampling=0) if ext == "jpg" else s.save(p)

    # تحذير القص: إذا مكان مهم قريب من خط القص (أقل من ٤٪ من عرض السلايد)
    if a.avoid:
        crop_x0 = (sw - total) / 2  # بإحداثيات الصورة المكبرة
        for v in a.avoid.split(","):
            x = float(v) * sw - crop_x0
            for k in range(1, n):
                if abs(x - k * W) < W * 0.04:
                    print(f"تحذير: المكان {v} يطيح على القص بين سلايد {k} و{k + 1}. حرّك بـ --n أو قص الصورة شوي.")

    # صورة مراجعة: السلايدات مصغرة مع فواصل بيضا
    th = 360
    tw = round(W * th / H)
    gap = 10
    prev = Image.new("RGB", (n * tw + (n + 1) * gap, th + 2 * gap), "white")
    for i in range(n):
        s = strip.crop((i * W, 0, (i + 1) * W, H)).resize((tw, th))
        prev.paste(s, (gap + i * (tw + gap), gap))
        ImageDraw.Draw(prev).text((gap + i * (tw + gap) + 8, gap + 6), str(i + 1), fill="white",
                                  stroke_width=2, stroke_fill="black")
    prev.save(os.path.join(a.out, "_preview.jpg"), quality=90)
    print(f"تم: {n} سلايدات {W}×{H} في {a.out} (+ _preview.jpg)")


if __name__ == "__main__":
    main()
