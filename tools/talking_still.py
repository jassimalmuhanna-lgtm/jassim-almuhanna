#!/usr/bin/env python3
"""talking_still.py: يحوّل صورة ثابتة + صوت لفيديو "يتكلم" على الجهاز، مجاني بلا مفتاح ولا نت.

وش يسوي:
- حركة فم (فتح وسكّر الحنك) على قد علو الصوت، بتشويه ناعم للفك + فتحة فم غامقة.
- هزة راس خفيفة مع الكلام، ونفَس (زوم بطيء) عشان الصورة ما تبين جامدة.
- مو ذكاء اصطناعي: ما يطلع حروف دقيقة، بس يكفي للقطات القصيرة والكوميدي (قطاوة، كرتون، صور AI).

يحتاج: numpy وopencv-python وffmpeg (كلهم موجودين).

مثال:
  python3 tools/talking_still.py صورة.jpg صوت.wav طلع.mp4 --mouth 408,323 --mouth-w 30
  python3 tools/talking_still.py صورة.jpg صوت.wav طلع.mp4 --mouth 408,323 --preview   # يطلع صورة فيها مكان الفم بس
خيارات:
  --mouth X,Y     نص الشفايف بإحداثيات الصورة الأصلية (بالبكسل)
  --mouth-w W     عرض الفم بالبكسل (الافتراضي 30)
  --open K        قد شنو يفتح الفم كنسبة من عرضه (الافتراضي 0.45)
  --head X,Y      نص الراس للهزة (الافتراضي: فوق الفم شوي)
  --bob K         قوة هزة الراس بالدرجات (الافتراضي 2.0، و0 يطفيها)
  --head-r K      نص قطر الراس كمضاعف لعرض الفم (الافتراضي 4)
  --zoom Z        زوم النفَس من 1 إلى Z طول المقطع (الافتراضي 1.04)
  --size WxH      مقاس الطلعة (الافتراضي 1080x1920)
  --fps N         (الافتراضي 30)
  --mouth-color C لون داخل الفم (الافتراضي #2a1214)
  --lag S         يأخر حركة الفم بالثواني (الافتراضي 0)
"""
import argparse, subprocess, sys
import numpy as np
import cv2


def audio_env(path, fps, lag=0.0):
    sr = 16000
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    dur = len(a) / sr
    n = int(np.ceil(dur * fps))
    hop = sr / fps
    env = np.zeros(n, np.float32)
    for i in range(n):
        s = int(i * hop); e = int(s + hop * 1.5)
        seg = a[s:e]
        env[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
    ref = np.percentile(env[env > 0], 95) if np.any(env > 0) else 1
    env = np.clip(env / (ref + 1e-9), 0, 1.2)
    gate = 0.12
    env = np.clip((env - gate) / (1 - gate), 0, 1)
    # تنعيم: يفتح بسرعة ويسكر أبطأ، مثل الكلام الطبيعي
    out = np.zeros_like(env); v = 0
    for i, x in enumerate(env):
        v = v + (x - v) * (0.75 if x > v else 0.45)
        out[i] = v
    sh = int(round(lag * fps))
    if sh > 0:
        out = np.concatenate([np.zeros(sh, np.float32), out])[:n]
    return out, dur


def cover(img, W, H):
    h, w = img.shape[:2]
    s = max(W / w, H / h)
    nw, nh = int(round(w * s)), int(round(h * s))
    r = cv2.resize(img, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
    x0, y0 = (nw - W) // 2, (nh - H) // 2
    return r[y0:y0 + H, x0:x0 + W], s, x0, y0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("image"); p.add_argument("audio"); p.add_argument("out")
    p.add_argument("--mouth", required=True)
    p.add_argument("--mouth-w", type=float, default=30)
    p.add_argument("--open", type=float, default=0.45)
    p.add_argument("--head")
    p.add_argument("--bob", type=float, default=2.0)
    p.add_argument("--head-r", type=float, default=4.0)
    p.add_argument("--zoom", type=float, default=1.04)
    p.add_argument("--size", default="1080x1920")
    p.add_argument("--fps", type=int, default=30)
    p.add_argument("--lag", type=float, default=0.0)
    p.add_argument("--mouth-color", default="#2a1214")
    p.add_argument("--preview", action="store_true")
    a = p.parse_args()

    W, H = map(int, a.size.lower().split("x"))
    src = cv2.imread(a.image)
    if src is None:
        sys.exit("ما قدرت أفتح الصورة")
    base, s, x0, y0 = cover(src, W, H)
    mx, my = [float(v) for v in a.mouth.split(",")]
    mx, my = mx * s - x0, my * s - y0
    mw = a.mouth_w * s
    if a.head:
        hx, hy = [float(v) for v in a.head.split(",")]; hx, hy = hx * s - x0, hy * s - y0
    else:
        hx, hy = mx, my - mw * 1.6

    if a.preview:
        pv = base.copy()
        cv2.ellipse(pv, (int(mx), int(my)), (int(mw / 2), int(mw * 0.2)), 0, 0, 360, (0, 0, 255), 2)
        cv2.circle(pv, (int(hx), int(hy)), 6, (0, 255, 0), -1)
        cv2.imwrite(a.out if a.out.endswith((".png", ".jpg")) else a.out + ".png", pv)
        print("المعاينة جاهزة: الأحمر الفم، والأخضر نص الراس")
        return

    env, dur = audio_env(a.audio, a.fps, a.lag)
    n = len(env)
    ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
    # منطقة الفك: تحت خط الشفايف، وتخف كل ما بعدنا
    dx = (xs - mx) / (mw * 1.1)
    dyb = (ys - my) / (mw * 1.6)
    fall = np.exp(-(dx ** 2) * 2.2) * np.where(ys >= my, np.exp(-np.maximum(dyb, 0) ** 2 * 1.5), 0)
    fall = cv2.GaussianBlur(fall.astype(np.float32), (0, 0), max(1.0, mw * 0.08))
    max_open = mw * a.open
    hmask = np.zeros((H, W), np.float32)
    cv2.circle(hmask, (int(hx), int(hy)), int(mw * a.head_r), 1.0, -1)
    hmask = cv2.GaussianBlur(hmask, (0, 0), mw * a.head_r * 0.35)[..., None]
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
                             "-r", str(a.fps), "-i", "-", "-i", a.audio, "-map", "0:v", "-map", "1:a",
                             "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                             "-c:a", "aac", "-b:a", "192k", "-shortest", a.out], stdin=subprocess.PIPE)
    rng = np.random.default_rng(7)
    ph = rng.uniform(0, 6.28, 3)
    for i in range(n):
        t = i / a.fps
        o = env[i] * max_open
        # ١) الفك ينزل
        mapy = ys - fall * o
        f = cv2.remap(base, xs, mapy, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        # ٢) فتحة الفم الغامقة
        if o > 0.6:
            mask = np.zeros((H, W), np.float32)
            cv2.ellipse(mask, (int(mx), int(my + o * 0.45)), (max(1, int(mw * 0.36)), max(1, int(o * 0.5))),
                        0, 0, 360, 1.0, -1, lineType=cv2.LINE_AA)
            mask = cv2.GaussianBlur(mask, (0, 0), max(0.8, mw * 0.05))[..., None]
            hx_ = a.mouth_color.lstrip("#"); dark = np.array([int(hx_[4:6], 16), int(hx_[2:4], 16), int(hx_[0:2], 16)], np.float32)
            f = (f.astype(np.float32) * (1 - mask * 0.92) + dark * mask * 0.92).astype(np.uint8)
        # ٣) هزة الراس + النفَس
        ang = a.bob * (0.6 * env[i] * np.sin(t * 7.0 + ph[0]) + 0.35 * np.sin(t * 1.3 + ph[1]))
        z = 1 + (a.zoom - 1) * (i / max(1, n - 1)) + 0.004 * np.sin(t * 2.1 + ph[2])
        R = mw * a.head_r
        M = cv2.getRotationMatrix2D((hx, hy + R * 0.9), ang, 1.0)
        rot = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        f = (rot.astype(np.float32) * hmask + f.astype(np.float32) * (1 - hmask)).astype(np.uint8)
        M2 = cv2.getRotationMatrix2D((W / 2, H / 2), 0, z)
        f = cv2.warpAffine(f, M2, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        proc.stdin.write(f.tobytes())
    proc.stdin.close(); proc.wait()
    print(f"خلص: {a.out} ({dur:.1f} ثانية، {n} فريم)")


if __name__ == "__main__":
    main()
