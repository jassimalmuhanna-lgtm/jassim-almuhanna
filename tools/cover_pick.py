#!/usr/bin/env python3
"""يختار أحسن ٣ لقطات من فيديو تصلح غلاف للريل (Cover)، ويطلعها بمقاس الغلاف.

مجاني وعلى الجهاز (OpenCV + موديل الوجوه YuNet نفس `reframe.py`). بلا مفتاح ولا Claude.

كيف يختار:
  - الوضوح (ما فيها رجفة ولا ضبابية)
  - الإضاءة (مو مظلمة ولا محروقة)
  - فيها وجه واضح وكبير (إذا الفيديو فيه ناس)، والوجه مو طالع برا الإطار
  - ما ياخذ ٣ لقطات من نفس الثانية (يفرقها على طول الفيديو)
  - يتجاهل أول وآخر نص ثانية (عادة فيها انتقال أو لوقو)

التثبيت: نفس بيئة `reframe.py` (~/.cache/reframe-venv).

الاستخدام:
  ~/.cache/reframe-venv/bin/python tools/cover_pick.py ريل.mp4
  ~/.cache/reframe-venv/bin/python tools/cover_pick.py ريل.mp4 -o أغلفة/ --top 5 --size 1080x1350

يطلع: cover_1.jpg ... وصورة مقارنة covers_sheet.jpg، والوقت لكل وحدة (عشان تختاره في انستا).
"""
import argparse, os, sys

import cv2
import numpy as np

YUNET = os.path.expanduser("~/.cache/reframe-models/yunet.onnx")


def fit_cover(img, w, h):
    ih, iw = img.shape[:2]
    s = max(w / iw, h / ih)
    r = cv2.resize(img, (int(np.ceil(iw * s)), int(np.ceil(ih * s))), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4)
    y, x = (r.shape[0] - h) // 2, (r.shape[1] - w) // 2
    return r[y:y + h, x:x + w]


def main():
    ap = argparse.ArgumentParser(description="أحسن لقطات للغلاف")
    ap.add_argument("video")
    ap.add_argument("-o", "--out", default=None)
    ap.add_argument("--top", type=int, default=3)
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--fps", type=float, default=4.0, help="كم لقطة نفحص بالثانية")
    a = ap.parse_args()

    out = a.out or os.path.splitext(a.video)[0] + "_covers"
    os.makedirs(out, exist_ok=True)
    ow, oh = (int(v) for v in a.size.lower().split("x"))

    cap = cv2.VideoCapture(a.video)
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    if n <= 0:
        sys.exit("ما قدرت أقرا الفيديو")
    det = None
    if os.path.exists(YUNET):
        det = cv2.FaceDetectorYN.create(YUNET, "", (320, 320), 0.7, 0.3, 20)
    step = max(1, int(round(fps / a.fps)))
    skip = int(fps * 0.5)
    rows = []
    i = 0
    while True:
        if not cap.grab():
            break
        if i % step == 0 and skip <= i <= n - skip:
            ok, f = cap.retrieve()
            if not ok:
                break
            sm = cv2.resize(f, (480, int(480 * f.shape[0] / f.shape[1])), interpolation=cv2.INTER_AREA)
            g = cv2.cvtColor(sm, cv2.COLOR_BGR2GRAY)
            sharp = cv2.Laplacian(g, cv2.CV_64F).var()
            mean = g.mean()
            clip = ((g < 8).mean() + (g > 247).mean())
            face = 0.0
            if det is not None:
                det.setInputSize((sm.shape[1], sm.shape[0]))
                _, faces = det.detect(sm)
                if faces is not None and len(faces):
                    fx, fy, fw, fh = faces[np.argmax(faces[:, 2] * faces[:, 3])][:4]
                    inside = fx > 2 and fy > 2 and fx + fw < sm.shape[1] - 2 and fy + fh < sm.shape[0] - 2
                    face = min(1.0, (fw * fh) / (sm.shape[0] * sm.shape[1]) * 6) * (1.0 if inside else 0.4)
            rows.append([i, sharp, mean, clip, face, f])
        i += 1
    cap.release()
    if not rows:
        sys.exit("الفيديو قصير وايد")

    sharp = np.array([r[1] for r in rows])
    s_sharp = np.clip(sharp / sharp.max(), 0, 1) ** 0.5
    s_light = np.array([1 - min(1, abs(r[2] - 125) / 110) for r in rows])
    s_clip = np.array([1 - min(1, r[3] * 4) for r in rows])
    s_face = np.array([r[4] for r in rows])
    has_faces = s_face.max() > 0.05
    score = 0.45 * s_sharp + 0.2 * s_light + 0.1 * s_clip + (0.25 * s_face if has_faces else 0.25 * s_sharp)

    gap = max(fps * 1.0, n / (a.top * 3))
    chosen = []
    for k in np.argsort(-score):
        if all(abs(rows[k][0] - rows[c][0]) >= gap for c in chosen):
            chosen.append(k)
        if len(chosen) == a.top:
            break
    thumbs = []
    for rank, k in enumerate(chosen, 1):
        img = fit_cover(rows[k][5], ow, oh)
        p = os.path.join(out, f"cover_{rank}.jpg")
        cv2.imwrite(p, img, [cv2.IMWRITE_JPEG_QUALITY, 93])
        t = rows[k][0] / fps
        print(f"{rank}. {p}  الوقت {t:.1f} ث  الدرجة {score[k]:.2f}"
              f" (وضوح {s_sharp[k]:.2f}، إضاءة {s_light[k]:.2f}، وجه {s_face[k]:.2f})")
        th = cv2.resize(img, (270, int(270 * oh / ow)))
        cv2.putText(th, f"{rank}  {t:.1f}s", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (26, 122, 255), 2)
        thumbs.append(th)
    cv2.imwrite(os.path.join(out, "covers_sheet.jpg"), np.hstack(thumbs))
    print("صورة المقارنة:", os.path.join(out, "covers_sheet.jpg"))


if __name__ == "__main__":
    main()
