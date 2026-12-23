#!/usr/bin/env python3
"""slideshow.py: صور الزبون ← ريل ذكريات بحركة Ken Burns (زوم وتحريك ناعم) وانتقالات وموسيقى ولوقو.

ينفع لـ: فيديو ذكريات نهاية الفصل للمدرسات، تخرج الروضة، منتجات الأسر المنتجة في المعرض،
وأي زبون عنده صور بس وما عنده فيديو.

مجاني وعلى الجهاز: Pillow + numpy + ffmpeg (موجودين)، والانتقالات والمؤثرات من transitions.py.
الصورة اللي مقاسها مو طولي ما تنقص: تنحط كاملة فوق نسخة مغبشة منها (مثل ستوري انستا).

أمثلة:
  python3 tools/slideshow.py صور/ -o ذكريات.mp4 --title "ذكريات الفصل الأول" --sub "صف ثالث ب"
  python3 tools/slideshow.py 1.jpg 2.jpg 3.jpg -o ريل.mp4 --per 2.5 --type whip,zoom,lightleak --sfx \
      --music موسيقى.mp3 --end "شكراً معلمتي" --outro jassim/jlab/brand/jlab-intro-3s.mp4
  python3 tools/slideshow.py صور/ -o بوست.mp4 --size 1080x1350
الخيارات المهمة:
  --per ثواني لكل صورة (2.8)، --type أسماء انتقالات transitions.py، --sfx مؤثر على كل انتقال،
  --music ملف موسيقى (يتقص على طول الفيديو ويختفي بنعومة)، --font خط للعنوان،
  --color لون حد العنوان، --outro فيديو اللوقو في الآخر (يتوسط على خلفية --bg).
"""
import argparse, glob, math, os, subprocess, sys, tempfile

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import transitions  # noqa: E402

DEFAULT_FONT = os.path.join(ROOT, "jassim/jlab/fonts/lalezar/Lalezar-Regular.ttf")
EXTS = (".jpg", ".jpeg", ".png", ".webp", ".heic", ".bmp")


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def load(path):
    if path.lower().endswith(".heic"):
        try:
            import pillow_heif
            pillow_heif.register_heif_opener()
        except ImportError:
            sys.exit("صور HEIC تبي pillow-heif (موجودة في ~/.cache/rembg-venv)")
    im = Image.open(path)
    im = ImageOps.exif_transpose(im)  # صور الآيفون تطلع معدولة
    return im.convert("RGB")


def compose(im, W, H, over=1.15):
    """يسوي لوحة أكبر من الفريم بشوي (عشان الزوم ما يكبّر ويخرب الدقة)."""
    cw, ch = int(W * over), int(H * over)
    ar_t, ar_i = cw / ch, im.width / im.height
    if abs(ar_i / ar_t - 1) < 0.18:  # قريبة من المقاس: نعبي الشاشة كلها
        return ImageOps.fit(im, (cw, ch), Image.LANCZOS)
    bg = ImageOps.fit(im, (cw // 4, ch // 4), Image.BILINEAR).filter(ImageFilter.GaussianBlur(12))
    bg = bg.resize((cw, ch), Image.BILINEAR)
    bg = Image.blend(bg, Image.new("RGB", bg.size, (0, 0, 0)), 0.35)
    fg = ImageOps.contain(im, (int(cw * 0.94), int(ch * 0.94)), Image.LANCZOS)
    # ظل خفيف تحت الصورة
    sh = Image.new("L", (cw, ch), 0)
    x, y = (cw - fg.width) // 2, (ch - fg.height) // 2
    ImageDraw.Draw(sh).rounded_rectangle([x + 8, y + 14, x + fg.width + 8, y + fg.height + 14], 24, fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    bg.paste((0, 0, 0), (0, 0), sh)
    mask = Image.new("L", fg.size, 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, fg.width - 1, fg.height - 1], 22, fill=255)
    bg.paste(fg, (x, y), mask)
    return bg


def text_layer(W, H, title, sub, font, color, pos="bottom"):
    """طبقة شفافة فيها العنوان بالعربي (Pillow + raqm يشبك الحروف صح)."""
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    if not title and not sub:
        return lay
    d = ImageDraw.Draw(lay)
    # تدرج غامق تحت الكلام عشان ينقرا فوق أي صورة
    grad = np.linspace(0, 1, H // 3) ** 1.6
    g = (grad * 190).astype(np.uint8)
    band = Image.fromarray(np.repeat(g[:, None], W, axis=1), "L")
    if pos == "top":
        band = band.transpose(Image.FLIP_TOP_BOTTOM)
        lay.paste((0, 0, 0, 255), (0, 0), band)
    else:
        lay.paste((0, 0, 0, 255), (0, H - H // 3), band)
    y = H * (0.80 if pos == "bottom" else 0.12)
    for txt, size in ((title, int(W * 0.105)), (sub, int(W * 0.06))):
        if not txt:
            continue
        s = size
        while True:
            f = ImageFont.truetype(font, s, layout_engine=ImageFont.Layout.RAQM)
            bb = d.textbbox((0, 0), txt, font=f, direction="rtl", language="ar")
            if bb[2] - bb[0] <= W * 0.88 or s < 30:
                break
            s -= 4
        tw = bb[2] - bb[0]
        d.text(((W - tw) / 2 - bb[0], y - bb[1]), txt, font=f, fill=(255, 255, 255, 255),
               direction="rtl", language="ar", stroke_width=max(3, s // 16), stroke_fill=color + (255,))
        y += (bb[3] - bb[1]) + s * 0.35
    return lay


def ease(x):
    return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))


def render_clip(canvas, out, W, H, dur, fps, mode, overlay=None, text_in=0.4):
    """Ken Burns: زوم وتحريك ناعم بدقة أقل من البكسل (affine) عشان ما يرجف."""
    cw, ch = canvas.size
    n = int(round(dur * fps))
    # كل وضع: (زوم البداية، زوم النهاية، حركة x، حركة y) والزوم 1 = اللوحة كلها
    z0, z1, dx, dy = {
        "in": (1.0, 1.12, 0.0, -0.02), "out": (1.12, 1.0, 0.0, 0.02),
        "left": (1.08, 1.08, 0.05, 0.0), "right": (1.08, 1.08, -0.05, 0.0),
        "up": (1.06, 1.1, 0.0, 0.05),
    }[mode]
    base = cw / W  # كم بكسل من اللوحة لكل بكسل في الفريم لما الزوم 1
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(fps), "-i", "-", "-c:v", "libx264", "-crf", "16",
                          "-preset", "fast", "-pix_fmt", "yuv420p", out], stdin=subprocess.PIPE)
    for i in range(n):
        t = ease(i / max(n - 1, 1))
        z = z0 + (z1 - z0) * t
        sc = base / z
        cx = cw / 2 + dx * cw * (t - 0.5)
        cy = ch / 2 + dy * ch * (t - 0.5)
        a = (sc, 0, cx - sc * W / 2, 0, sc, cy - sc * H / 2)
        fr = canvas.transform((W, H), Image.AFFINE, a, resample=Image.BILINEAR)
        if overlay is not None:
            k = ease((i / fps - 0.15) / text_in)
            if k > 0:
                o = overlay if k >= 1 else Image.fromarray(
                    (np.asarray(overlay) * np.array([1, 1, 1, k])).astype(np.uint8), "RGBA")
                fr.paste(o, (0, 0), o)
        p.stdin.write(fr.tobytes())
    p.stdin.close()
    if p.wait():
        sys.exit("ffmpeg فشل في تركيب الصورة")


def main():
    ap = argparse.ArgumentParser(description="صور ← ريل ذكريات")
    ap.add_argument("inputs", nargs="+", help="صور أو مجلد")
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--per", type=float, default=2.8, help="ثواني لكل صورة")
    ap.add_argument("--type", default="fade,zoom,lightleak,shape-circle", help="انتقالات transitions.py")
    ap.add_argument("--tdur", type=float, default=0.5, help="طول الانتقال")
    ap.add_argument("--sfx", action="store_true")
    ap.add_argument("--music")
    ap.add_argument("--music-vol", type=float, default=0.5)
    ap.add_argument("--title")
    ap.add_argument("--sub")
    ap.add_argument("--end", help="كلمة على آخر صورة")
    ap.add_argument("--font", default=DEFAULT_FONT)
    ap.add_argument("--color", default="#FF7A1A", help="لون حد الكلام")
    ap.add_argument("--leak", default="#FF7A1A")
    ap.add_argument("--outro", help="فيديو لوقو يلتصق في الآخر")
    ap.add_argument("--bg", default="auto", help="خلفية اللوقو إذا مقاسه مختلف (auto = لون زاوية الفيديو نفسه)")
    a = ap.parse_args()

    W, H = map(int, a.size.lower().split("x"))
    files = []
    for x in a.inputs:
        if os.path.isdir(x):
            files += sorted(f for f in glob.glob(os.path.join(x, "*")) if f.lower().endswith(EXTS))
        else:
            files.append(x)
    if len(files) < 2:
        sys.exit("أبي صورتين على الأقل")
    tmp = tempfile.mkdtemp(prefix="slideshow_")
    col = hex_rgb(a.color)
    modes = ["in", "left", "out", "right", "up"]
    clips = []
    for i, f in enumerate(files):
        canvas = compose(load(f), W, H)
        ov = None
        if i == 0 and (a.title or a.sub):
            ov = text_layer(W, H, a.title, a.sub, a.font, col)
        elif i == len(files) - 1 and a.end:
            ov = text_layer(W, H, a.end, None, a.font, col)
        c = os.path.join(tmp, f"c{i:03d}.mp4")
        dur = a.per + (a.tdur if 0 < i < len(files) - 1 else a.tdur / 2)
        render_clip(canvas, c, W, H, dur, a.fps, modes[i % len(modes)], ov)
        clips.append(c)
        print(f"  صورة {i + 1}/{len(files)} ✓")

    joined = os.path.join(tmp, "joined.mp4")
    transitions.build(clips, joined, a.type.split(","), a.tdur, (W, H), a.fps, a.leak, sfx=a.sfx)
    cur = joined

    if a.outro:
        outro = os.path.join(tmp, "outro.mp4")
        if a.bg == "auto":  # ناخذ لون زاوية فيديو اللوقو عشان الحواف ما تبين
            px = subprocess.run(["ffmpeg", "-v", "error", "-i", a.outro, "-frames:v", "1", "-vf",
                                 "crop=8:8:4:4,scale=1:1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                                capture_output=True).stdout
            r, g, b = tuple(px[:3]) if len(px) >= 3 else (10, 22, 51)
        else:
            r, g, b = hex_rgb(a.bg)
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a.outro, "-f", "lavfi", "-i",
                        "anullsrc=r=48000:cl=stereo", "-filter_complex",
                        f"[0:v]scale={W}:{H}:force_original_aspect_ratio=decrease,"
                        f"pad={W}:{H}:(ow-iw)/2:(oh-ih)/2:color=0x{r:02x}{g:02x}{b:02x},fps={a.fps},"
                        f"format=yuv420p,setsar=1[v];"
                        f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo[a]",
                        "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "16", "-c:a", "aac",
                        "-shortest", outro], check=True)
        cat = os.path.join(tmp, "cat.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cur, "-i", outro, "-filter_complex",
                        "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]", "-map", "[v]", "-map", "[a]",
                        "-c:v", "libx264", "-crf", "17", "-c:a", "aac", cat], check=True)
        cur = cat

    if a.music:
        total = transitions.probe(cur)[0]
        mixed = os.path.join(tmp, "mixed.mp4")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cur, "-stream_loop", "-1", "-i", a.music,
                        "-filter_complex",
                        f"[1:a]atrim=0:{total:.3f},afade=t=in:d=0.6,afade=t=out:st={max(total - 1.5, 0):.3f}:d=1.5,"
                        f"volume={a.music_vol}[m];[0:a][m]amix=inputs=2:normalize=0:duration=first[a]",
                        "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", mixed],
                       check=True)
        cur = mixed

    # آخر خطوة: علو الصوت -14 LUFS مثل انستا (إذا في صوت فعلي)
    if a.music or a.sfx or a.outro:
        subprocess.run([os.path.join(HERE, "loudnorm.sh"), cur, a.out], check=True,
                       stdout=subprocess.DEVNULL)
    else:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", cur, "-c", "copy", "-movflags", "+faststart",
                        a.out], check=True)
    print("تم:", a.out, f"({transitions.probe(a.out)[0]:.1f} ثانية)")


if __name__ == "__main__":
    main()
