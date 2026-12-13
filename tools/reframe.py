#!/usr/bin/env python3
"""يحول فيديو عرضي (16:9) لريل طولي 1080×1920 (أو بوست 1080×1350) والقص يتبع الوجه.

مجاني وعلى الجهاز، بلا مفتاح ولا نت بعد أول تحميل:
  - OpenCV (رخصة Apache 2.0)
  - موديل الوجوه YuNet من opencv_zoo (رخصة MIT، ٢٣٠ كيلو). إذا مو موجود يستخدم Haar اللي داخل OpenCV.

وش يسوي:
  1. يلقى الوجوه ٥ مرات بالثانية، ويختار الوجه الأساسي (الأكبر، ويتمسك فيه لين يتغير المشهد).
  2. يلقى القطعات (تغير المشهد) عشان ما تنزلق الكاميرا من لقطة للثانية.
  3. لكل لقطة: إذا الوجه ثابت تقريباً يثبت القص (شكل كاميرا على ترايبود)،
     وإذا يتحرك يلحقه بنعومة. إذا في وجهين ويتسعون في القص، يحطهم ثنينهم.
  4. لقطة بلا وجه: قص في النص، أو --no-face blur يحط الفريم كامل فوق خلفية مغبشة.
  5. يرجع الصوت الأصلي كما هو.

التثبيت أول مرة (مجاني):
  python3 -m venv ~/.cache/reframe-venv && ~/.cache/reframe-venv/bin/pip install opencv-python-headless numpy
  mkdir -p ~/.cache/reframe-models && curl -L -o ~/.cache/reframe-models/yunet.onnx \\
    https://media.githubusercontent.com/media/opencv/opencv_zoo/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
  (sha256 الصح: 8f2383e4dd3cfbb4553ea8718107fc0423210dc964f9f4280604804ed2552fa4)

الاستخدام:
  ~/.cache/reframe-venv/bin/python tools/reframe.py عرضي.mp4 ريل.mp4
  ~/.cache/reframe-venv/bin/python tools/reframe.py عرضي.mp4 بوست.mp4 --size 1080x1350
  ~/.cache/reframe-venv/bin/python tools/reframe.py عرضي.mp4 ريل.mp4 --mode follow --no-face blur --debug

الخيارات:
  --mode auto|follow|static  auto (الافتراضي) يقرر لكل لقطة، follow يلحق دايماً، static يثبت كل لقطة.
  --no-face center|blur      وش يسوي في اللقطة اللي ما فيها وجه.
  --headroom 0.38            وين ينحط الوجه عمودياً لما المصدر أطول من القص (نسبة من فوق).
  --debug                    يطلع جنب الفيديو صورة فيها مسار القص على لقطات من الفيديو.
"""
import argparse, os, subprocess, sys, json

import cv2
import numpy as np

YUNET = os.path.expanduser("~/.cache/reframe-models/yunet.onnx")
DET_W = 640          # نصغر الفريم لهالعرض قبل البحث عن الوجه (أسرع)
SAMPLE_FPS = 5.0     # كم مرة بالثانية ندور الوجه


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,r_frame_rate,nb_frames:format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit("ما قدرت أقرا الفيديو: " + r.stderr[:300])
    j = json.loads(r.stdout)
    s = j["streams"][0]
    num, den = s["r_frame_rate"].split("/")
    fps = float(num) / float(den or 1)
    has_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                                "stream=index", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout.strip() != ""
    return int(s["width"]), int(s["height"]), fps, float(j["format"].get("duration", 0)), has_audio


class FaceFinder:
    def __init__(self):
        self.kind = "haar"
        if os.path.exists(YUNET):
            try:
                self.det = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.6, 0.3, 50)
                self.kind = "yunet"
            except Exception:
                pass
        if self.kind == "haar":
            self.det = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

    def find(self, small):
        """يرجع قائمة (x, y, w, h, score) بإحداثيات الصورة الصغيرة."""
        h, w = small.shape[:2]
        if self.kind == "yunet":
            self.det.setInputSize((w, h))
            _, faces = self.det.detect(small)
            if faces is None:
                return []
            return [(f[0], f[1], f[2], f[3], float(f[-1])) for f in faces]
        gray = cv2.equalizeHist(cv2.cvtColor(small, cv2.COLOR_BGR2GRAY))
        faces = self.det.detectMultiScale(gray, 1.1, 6, minSize=(24, 24))
        return [(x, y, fw, fh, 1.0) for (x, y, fw, fh) in faces]


def analyse(path, W, H, fps):
    """يمر على الفيديو مرة: يطلع الوجوه في اللقطات المختارة وعلامات تغير المشهد."""
    cap = cv2.VideoCapture(path)
    finder = FaceFinder()
    step = max(1, int(round(fps / SAMPLE_FPS)))
    scale = DET_W / W
    samples = []      # (frame_idx, faces[in full-res coords])
    cuts = [0]
    prev_hist = None
    i = 0
    while True:
        ok = cap.grab()
        if not ok:
            break
        if i % step == 0:
            ok, frame = cap.retrieve()
            if not ok:
                break
            small = cv2.resize(frame, (DET_W, int(round(H * scale))), interpolation=cv2.INTER_AREA)
            hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
            hist = cv2.calcHist([hsv], [0, 1], None, [32, 32], [0, 180, 0, 256])
            cv2.normalize(hist, hist)
            if prev_hist is not None and cv2.compareHist(prev_hist, hist, cv2.HISTCMP_CORREL) < 0.6:
                cuts.append(i)
            prev_hist = hist
            faces = [(x / scale, y / scale, fw / scale, fh / scale, s) for (x, y, fw, fh, s) in finder.find(small)]
            samples.append((i, faces))
        i += 1
    cap.release()
    return samples, cuts, i, finder.kind


def pick_target(faces, prev, crop_w, W):
    """يختار مركز القص من الوجوه: الوجه الأكبر، ويفضل اللي قريب من اللي قبل. وجهين يتسعون؟ يحطهم ثنينهم."""
    if not faces:
        return None
    faces = sorted(faces, key=lambda f: f[2] * f[3], reverse=True)
    big = faces[0]
    if prev is not None:
        # إذا في وجه قريب من السابق وحجمه مو أصغر بوايد، نتمسك فيه (ما نقفز بين الناس)
        near = min(faces, key=lambda f: abs(f[0] + f[2] / 2 - prev[0]))
        if near[2] * near[3] > 0.5 * big[2] * big[3] and abs(near[0] + near[2] / 2 - prev[0]) < crop_w * 0.5:
            big = near
    cx, cy = big[0] + big[2] / 2, big[1] + big[3] / 2
    # وجه ثاني مهم (حجمه ٦٠٪ أو أكثر) ويتسع ويا الأول في القص؟ نوسط على الثنين
    for f in faces[1:3]:
        if f[2] * f[3] >= 0.6 * big[2] * big[3]:
            lo = min(big[0], f[0]) - big[2] * 0.3
            hi = max(big[0] + big[2], f[0] + f[2]) + big[2] * 0.3
            if hi - lo <= crop_w:
                cx = (lo + hi) / 2
                cy = (cy + f[1] + f[3] / 2) / 2
            break
    return (cx, cy, big[3])


def smooth(arr, win):
    if len(arr) < 3 or win < 2:
        return arr
    win = min(win, len(arr))
    k = np.hanning(win + 2)[1:-1]
    k /= k.sum()
    pad = win // 2
    a = np.pad(arr, (pad, win - 1 - pad), mode="edge")
    return np.convolve(a, k, mode="valid")


def plan_path(samples, cuts, n_frames, W, H, crop_w, crop_h, mode, headroom):
    """يرجع لكل فريم: (x0, y0) للقص، وهل فيه وجه (عشان خيار blur)."""
    cut_set = sorted(set(cuts)) + [n_frames]
    xs = np.full(n_frames, W / 2.0)
    ys = np.full(n_frames, H / 2.0)
    has_face = np.zeros(n_frames, bool)
    report = []
    for a, b in zip(cut_set[:-1], cut_set[1:]):
        seg = [(fi, f) for fi, f in samples if a <= fi < b]
        pts, prev = [], None
        for fi, faces in seg:
            t = pick_target(faces, prev, crop_w, W)
            if t is not None:
                prev = t
                pts.append((fi, t[0], t[1]))
        if len(pts) < max(1, 0.3 * len(seg)):
            report.append((a, b, "بلا وجه"))
            continue
        fi_arr = np.array([p[0] for p in pts], float)
        cx = np.array([p[1] for p in pts], float)
        cy = np.array([p[2] for p in pts], float)
        frames = np.arange(a, b)
        spread = cx.max() - cx.min()
        m = mode
        if m == "auto":
            m = "static" if spread < crop_w * 0.18 else "follow"
        if m == "static":
            sx = np.full(len(frames), np.median(cx))
            sy = np.full(len(frames), np.median(cy))
        else:
            # نعبي الفراغات، وبعدين نعم الحركة (نافذة ~١٫٢ ثانية من العينات)
            cx_s = smooth(cx, int(SAMPLE_FPS * 1.2))
            cy_s = smooth(cy, int(SAMPLE_FPS * 1.2))
            sx = np.interp(frames, fi_arr, cx_s)
            sy = np.interp(frames, fi_arr, cy_s)
            # منطقة ميتة: ما نحرك الكاميرا على كل رعشة صغيرة
            dead = crop_w * 0.04
            out = sx.copy()
            for k in range(1, len(out)):
                d = sx[k] - out[k - 1]
                out[k] = out[k - 1] + (d - np.sign(d) * dead) * 0.25 if abs(d) > dead else out[k - 1]
            sx = smooth(out, 9)
        xs[a:b], ys[a:b] = sx, sy
        has_face[a:b] = True
        report.append((a, b, "ثابت" if m == "static" else "يلحق"))
    x0 = np.clip(xs - crop_w / 2, 0, W - crop_w)
    y0 = np.clip(ys - crop_h * headroom, 0, H - crop_h)
    return x0, y0, has_face, report


def blur_fill(frame, out_w, out_h):
    h, w = frame.shape[:2]
    s_bg = max(out_w / w, out_h / h)
    bg = cv2.resize(frame, (int(w * s_bg) + 1, int(h * s_bg) + 1))
    by, bx = (bg.shape[0] - out_h) // 2, (bg.shape[1] - out_w) // 2
    bg = cv2.GaussianBlur(bg[by:by + out_h, bx:bx + out_w], (0, 0), 30)
    bg = (bg * 0.6).astype(np.uint8)
    s_fg = min(out_w / w, out_h / h)
    fg = cv2.resize(frame, (int(w * s_fg), int(h * s_fg)), interpolation=cv2.INTER_AREA)
    oy, ox = (out_h - fg.shape[0]) // 2, (out_w - fg.shape[1]) // 2
    bg[oy:oy + fg.shape[0], ox:ox + fg.shape[1]] = fg
    return bg


def render(path, out, W, H, fps, has_audio, x0, y0, has_face, crop_w, crop_h, out_w, out_h, no_face, crf):
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "bgr24",
           "-s", f"{out_w}x{out_h}", "-r", f"{fps:.6f}", "-i", "-"]
    if has_audio:
        cmd += ["-i", path, "-map", "0:v", "-map", "1:a", "-c:a", "aac", "-b:a", "192k", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "medium", "-crf", str(crf), "-pix_fmt", "yuv420p",
            "-movflags", "+faststart", out]
    ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(path)
    n = len(x0)
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        k = min(i, n - 1)
        if no_face == "blur" and not has_face[k]:
            img = blur_fill(frame, out_w, out_h)
        else:
            x, y = int(round(x0[k])), int(round(y0[k]))
            crop = frame[y:y + crop_h, x:x + crop_w]
            interp = cv2.INTER_LANCZOS4 if out_w > crop_w else cv2.INTER_AREA
            img = cv2.resize(crop, (out_w, out_h), interpolation=interp)
        ff.stdin.write(img.tobytes())
        i += 1
    cap.release()
    ff.stdin.close()
    if ff.wait() != 0:
        sys.exit("ffmpeg فشل وهو يكتب الفيديو")


def debug_sheet(path, out_png, x0, y0, crop_w, crop_h, n):
    cap = cv2.VideoCapture(path)
    picks = np.linspace(0, n - 1, 8).astype(int)
    tiles = []
    for p in picks:
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(p))
        ok, f = cap.read()
        if not ok:
            continue
        x, y = int(x0[p]), int(y0[p])
        cv2.rectangle(f, (x, y), (x + crop_w, y + crop_h), (26, 122, 255), max(3, f.shape[1] // 200))
        tiles.append(cv2.resize(f, (480, int(480 * f.shape[0] / f.shape[1]))))
    cap.release()
    if not tiles:
        return
    while len(tiles) % 2:
        tiles.append(np.zeros_like(tiles[0]))
    rows = [np.hstack(tiles[i:i + 2]) for i in range(0, len(tiles), 2)]
    cv2.imwrite(out_png, np.vstack(rows))


def main():
    ap = argparse.ArgumentParser(description="فيديو عرضي لريل طولي يتبع الوجه")
    ap.add_argument("src")
    ap.add_argument("out")
    ap.add_argument("--size", default="1080x1920", help="مقاس الطالع، مثل 1080x1920 أو 1080x1350")
    ap.add_argument("--mode", default="auto", choices=["auto", "follow", "static"])
    ap.add_argument("--no-face", default="center", choices=["center", "blur"])
    ap.add_argument("--headroom", type=float, default=0.38)
    ap.add_argument("--crf", type=int, default=18)
    ap.add_argument("--debug", action="store_true")
    a = ap.parse_args()

    out_w, out_h = (int(v) for v in a.size.lower().split("x"))
    W, H, fps, dur, has_audio = probe(a.src)
    target = out_w / out_h
    if W / H <= target + 0.01:
        sys.exit("الفيديو أصلاً طولي أو بنفس النسبة، ما يحتاج reframe.")
    crop_h = H
    crop_w = int(round(H * target)) // 2 * 2
    print(f"المصدر {W}x{H} @ {fps:.2f} ({dur:.1f} ث) ← قص {crop_w}x{crop_h} ← {out_w}x{out_h}")
    if out_h > crop_h * 1.05:
        print(f"تنبيه: القص بيتكبر {out_h / crop_h:.2f} مرة. فيديو 4K أو 1440 يطلع أوضح من 1080.")

    samples, cuts, n, kind = analyse(a.src, W, H, fps)
    print(f"كاشف الوجوه: {kind} · فريمات: {n} · لقطات: {len(cuts)}")
    x0, y0, has_face, report = plan_path(samples, cuts, n, W, H, crop_w, crop_h, a.mode, a.headroom)
    for s, e, how in report:
        print(f"  لقطة {s / fps:6.1f}–{e / fps:6.1f} ث: {how}")
    render(a.src, a.out, W, H, fps, has_audio, x0, y0, has_face, crop_w, crop_h, out_w, out_h, a.no_face, a.crf)
    print("خلص:", a.out)
    if a.debug:
        png = os.path.splitext(a.out)[0] + "_path.png"
        debug_sheet(a.src, png, x0, y0, crop_w, crop_h, n)
        print("صورة المسار:", png)


if __name__ == "__main__":
    main()
