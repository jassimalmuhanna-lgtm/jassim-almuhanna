#!/usr/bin/env python3
"""vectorize.py: يحول لوقو الزبون (PNG أو JPG، حتى لو واطي الدقة) لـ SVG
يتكبر بدون ما يتكسر، ويطلع ألوان الهوية (hex) وصورة مقارنة قبل وبعد.

مجاني وعلى الجهاز: vtracer (رخصة MIT أو Apache-2.0) + Pillow. بلا نت ولا مفتاح.

التثبيت (مرة وحدة):
    python3 -m venv ~/.cache/vector-venv
    ~/.cache/vector-venv/bin/pip install vtracer pillow

الاستخدام:
    ~/.cache/vector-venv/bin/python tools/vectorize.py لوقو.png
    ~/.cache/vector-venv/bin/python tools/vectorize.py لوقو.jpg -o طلع/ --colors 4
    ~/.cache/vector-venv/bin/python tools/vectorize.py خط.png --bw          # أبيض وأسود (توقيع، ختم)

الخيارات:
    --colors N   كم لون في اللوقو (الافتراضي 6). قللها للوقوات البسيطة عشان تطلع أنظف.
    --bw         لوقو لون واحد (ختم، توقيع، خط يد).
    --keep-bg    لا تشيل الخلفية البيضا (الافتراضي يشيلها إذا الصورة بلا شفافية).
    --no-preview بلا صورة مقارنة.

يطلع: اسم.svg + اسم_palette.txt (ألوان hex) + اسم_compare.png (قبل | بعد).
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile

try:
    import vtracer
    from PIL import Image, ImageDraw
except ImportError:
    sys.exit("ناقص vtracer أو Pillow. شغل بـ ~/.cache/vector-venv/bin/python (شوف أول الملف).")


def prep(path, colors, bw, keep_bg):
    """يكبر الصورة الصغيرة، يشيل الخلفية البيضا، ويقلل الألوان عشان التتبع ينظف."""
    im = Image.open(path)
    im = im.convert("RGBA")
    w, h = im.size
    # الصور الصغيرة نكبرها قبل التتبع: الحواف تطلع أنعم
    scale = 1
    while max(w, h) * scale < 1200 and scale < 8:
        scale *= 2
    if scale > 1:
        im = im.resize((w * scale, h * scale), Image.LANCZOS)

    alpha = im.getchannel("A")
    has_alpha = alpha.getextrema()[0] < 250
    rgb = im.convert("RGB")

    if not has_alpha and not keep_bg:
        # الخلفية = لون الزوايا الأربع إذا كانت فاتحة وقريبة من بعض
        W, H = rgb.size
        corners = [rgb.getpixel(p) for p in [(2, 2), (W - 3, 2), (2, H - 3), (W - 3, H - 3)]]
        avg = tuple(sum(c[i] for c in corners) // 4 for i in range(3))
        spread = max(max(abs(c[i] - avg[i]) for i in range(3)) for c in corners)
        if spread < 20:
            # نشيل الخلفية اللي متصلة بأطراف الصورة بس (flood fill)، عشان الكتابة
            # اللي لونها نفس الخلفية داخل اللوقو ما تنشال
            from PIL import ImageChops
            tol = 38
            bgimg = Image.new("RGB", rgb.size, avg)
            diff = ImageChops.difference(rgb, bgimg).convert("L")
            near = diff.point(lambda v: 0 if v < tol else 255)
            for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
                if near.getpixel(p) == 0:
                    ImageDraw.floodfill(near, p, 128)
            a = near.point(lambda v: 0 if v == 128 else 255)
            alpha = a
            has_alpha = True

    if bw:
        g = rgb.convert("L")
        # الحبر = الغامق، والباقي شفاف
        ink = g.point(lambda v: 255 if v < 140 else 0)
        if has_alpha:
            ink = Image.composite(ink, Image.new("L", ink.size, 0), alpha.point(lambda v: 255 if v > 127 else 0))
        out = Image.new("RGBA", rgb.size, (0, 0, 0, 0))
        out.paste((0, 0, 0, 255), mask=ink)
        return out, scale, ["#000000"]

    hard = alpha.point(lambda v: 255 if v > 127 else 0)
    # نختار الألوان من اللوقو نفسه بس (مو من الخلفية الشفافة)، بطريقة تحافظ على الألوان القليلة الحية
    W, H = rgb.size
    small = rgb.resize((max(1, W // 4), max(1, H // 4)), Image.NEAREST)
    smask = hard.resize(small.size, Image.NEAREST)
    gd = (lambda im: im.get_flattened_data()) if hasattr(small, "get_flattened_data") else (lambda im: im.getdata())
    pix = [p for p, m in zip(gd(small), gd(smask)) if m] or list(gd(small))
    sample = Image.new("RGB", (len(pix), 1))
    sample.putdata(pix)
    pal_img = sample.quantize(colors=colors, method=Image.Quantize.MAXCOVERAGE, kmeans=8, dither=Image.Dither.NONE)
    q = rgb.quantize(palette=pal_img, dither=Image.Dither.NONE).convert("RGB")
    out = q.convert("RGBA")
    out.putalpha(hard)

    # الألوان المستخدمة فعلاً (داخل اللوقو بس) مرتبة من الأكثر
    counts = {}
    qa = q.load()
    ha = hard.load()
    step = max(1, (W * H) // 200000)
    i = 0
    for y in range(H):
        for x in range(W):
            i += 1
            if i % step or not ha[x, y]:
                continue
            counts[qa[x, y]] = counts.get(qa[x, y], 0) + 1
    total = sum(counts.values()) or 1
    pal = ["#%02X%02X%02X" % c for c, n in sorted(counts.items(), key=lambda kv: -kv[1]) if n / total > 0.01]
    return out, scale, pal


def trace(img, bw):
    if bw:
        cfg = vtracer.Config.bw()
    else:
        cfg = vtracer.Config(clustering="color", hierarchical="stacked", mode="spline",
                             filter_speckle=8, color_precision=8, layer_difference=8,
                             corner_threshold=60, length_threshold=4.0, splice_threshold=45,
                             path_precision=2)
    data = img.tobytes()
    return cfg.convert_pixels(data, img.width, img.height)


def render_svg(svg_path, png_path, w, h):
    """يرسم الـ SVG بكروم عشان نشوفه (للمقارنة بس)."""
    chrome = shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser")
    if not chrome:
        return False
    with tempfile.TemporaryDirectory() as td:
        html = os.path.join(td, "v.html")
        with open(html, "w") as f:
            f.write(f'<html><body style="margin:0;background:#fff">'
                    f'<img src="file://{os.path.abspath(svg_path)}" style="width:{w}px;height:{h}px;display:block"></body></html>')
        r = subprocess.run([chrome, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                            "--allow-file-access-from-files", f"--window-size={w},{h}",
                            f"--screenshot={os.path.abspath(png_path)}", "file://" + html],
                           capture_output=True, timeout=60)
    return r.returncode == 0 and os.path.exists(png_path)


def compare(src, svg_png, pal, out):
    a = Image.open(src).convert("RGBA")
    b = Image.open(svg_png).convert("RGBA")
    H = 600
    a = a.resize((max(1, a.width * H // a.height), H), Image.NEAREST)
    b = b.resize((a.width, H), Image.LANCZOS)
    sw = 60
    canvas = Image.new("RGB", (a.width * 2 + 60, H + 40 + sw), "white")
    bg = Image.new("RGBA", a.size, "white")
    canvas.paste(Image.alpha_composite(bg, a).convert("RGB"), (20, 20))
    canvas.paste(Image.alpha_composite(bg, b).convert("RGB"), (a.width + 40, 20))
    d = ImageDraw.Draw(canvas)
    for i, c in enumerate(pal[:12]):
        x = 20 + i * (sw + 10)
        d.rectangle([x, H + 30, x + sw, H + 30 + sw - 10], fill=c, outline="#999")
    canvas.save(out)


def main():
    ap = argparse.ArgumentParser(description="لوقو PNG/JPG ← SVG + ألوان الهوية")
    ap.add_argument("image")
    ap.add_argument("-o", "--out", default=None, help="مجلد الطلع (الافتراضي جنب الصورة)")
    ap.add_argument("--colors", type=int, default=6)
    ap.add_argument("--bw", action="store_true")
    ap.add_argument("--keep-bg", action="store_true")
    ap.add_argument("--no-preview", action="store_true")
    a = ap.parse_args()

    outdir = a.out or os.path.dirname(os.path.abspath(a.image))
    os.makedirs(outdir, exist_ok=True)
    base = os.path.join(outdir, os.path.splitext(os.path.basename(a.image))[0])

    img, scale, pal = prep(a.image, max(2, a.colors), a.bw, a.keep_bg)
    svg = trace(img, a.bw)
    # نخلي الـ viewBox بالمقاس الأصلي عشان يتكبر ويتصغر عادي
    W, H = img.size
    if "viewBox" not in svg[:400]:
        svg = svg.replace(f'width="{W}" height="{H}"',
                          f'width="{W // scale}" height="{H // scale}" viewBox="0 0 {W} {H}"', 1)
    with open(base + ".svg", "w") as f:
        f.write(svg)
    with open(base + "_palette.txt", "w") as f:
        f.write("\n".join(pal) + "\n")

    kb = os.path.getsize(base + ".svg") / 1024
    paths = svg.count("<path")
    print(f"SVG: {base}.svg  ({paths} شكل، {kb:.0f} كيلو، تكبير التتبع x{scale})")
    print("ألوان الهوية: " + "  ".join(pal))
    if paths > 400:
        print("تنبيه: الأشكال وايد، يمكن الصورة فيها تدرج أو ظل. جرب --colors أقل.")

    if not a.no_preview:
        tmp = base + "_svg.png"
        w0, h0 = W // scale, H // scale
        f = 800 / max(w0, h0)
        if render_svg(base + ".svg", tmp, int(w0 * f), int(h0 * f)):
            compare(a.image, tmp, pal, base + "_compare.png")
            os.remove(tmp)
            print(f"مقارنة: {base}_compare.png")
        else:
            print("ما قدرت أسوي صورة المقارنة (كروم مو موجود).")


if __name__ == "__main__":
    main()
