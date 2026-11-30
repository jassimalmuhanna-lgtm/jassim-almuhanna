#!/usr/bin/env python3
"""فحص آلي لفيديو قبل التسليم (مجاني، ffmpeg بس).

الاستخدام:
  python3 tools/qa_check.py فيديو.mp4
  python3 tools/qa_check.py فيديو.mp4 --transcribe [--expect "النص المتوقع"]
  python3 tools/qa_check.py فيديو.mp4 --size 1080x1350   (للبوست)
  python3 tools/qa_check.py فيديو.mp4 --out مجلد/         (مكان الـ contact sheet)

يطلع: المقاس، fps، المدة، الصوت، LUFS والذروة، الصمت الطويل (>1.2ث)،
الشاشة السودا، الفريم الجامد، وcontact sheet (لقطة كل ثانية).
"""
import argparse, json, math, os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(f):
    r = run(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", f])
    if r.returncode != 0:
        sys.exit("ما قدرت أقرا الملف: " + r.stderr[:300])
    return json.loads(r.stdout)


def loudness(f):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af",
             "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r"\{[^{}]*\"input_i\"[^{}]*\}", r.stderr, re.S)
    if not m:
        return None
    d = json.loads(m.group(0))
    return float(d["input_i"]), float(d["input_tp"])


def silences(f, min_len=1.2, noise="-40dB"):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af",
             f"silencedetect=noise={noise}:d={min_len}", "-f", "null", "-"])
    starts = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]
    ends = re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", r.stderr)
    out = []
    for i, s in enumerate(starts):
        if i < len(ends):
            out.append((max(s, 0), float(ends[i][0])))
        else:
            out.append((max(s, 0), None))  # لين آخر الملف
    return out


def video_issues(f):
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-an", "-vf",
             "blackdetect=d=0.3:pix_th=0.10,freezedetect=n=0.003:d=1.5", "-f", "null", "-"])
    black = [(float(a), float(b)) for a, b in
             re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r.stderr)]
    fs = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", r.stderr)]
    fe = [float(x) for x in re.findall(r"freeze_end: ([\d.]+)", r.stderr)]
    freeze = [(s, fe[i] if i < len(fe) else None) for i, s in enumerate(fs)]
    return black, freeze


def contact_sheet(f, out_dir, dur, w, h):
    os.makedirs(out_dir, exist_ok=True)
    n = max(1, math.ceil(dur))
    cols = min(n, 6)
    rows = math.ceil(n / cols)
    tw = 240
    th = int(tw * h / w) if w else 426
    th -= th % 2
    path = os.path.join(out_dir, "contact_sheet.jpg")
    r = run(["ffmpeg", "-y", "-v", "error", "-i", f, "-vf",
             f"fps=1,scale={tw}:{th},drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:"
             f"fontcolor=white:box=1:boxcolor=black@0.6,tile={cols}x{rows}:padding=4:color=white",
             "-frames:v", "1", path])
    if r.returncode != 0:  # بدون drawtext إذا الخط مو متوفر
        r = run(["ffmpeg", "-y", "-v", "error", "-i", f, "-vf",
                 f"fps=1,scale={tw}:{th},tile={cols}x{rows}:padding=4:color=white",
                 "-frames:v", "1", path])
    return path if r.returncode == 0 else None


def t(x):
    return "الآخر" if x is None else f"{x:.1f}ث"


def main():
    ap = argparse.ArgumentParser(description="فحص فيديو قبل التسليم")
    ap.add_argument("file")
    ap.add_argument("--size", default="1080x1920", help="المقاس المطلوب (افتراضي 1080x1920)")
    ap.add_argument("--out", help="مجلد الـ contact sheet (افتراضي مجلد مؤقت)")
    ap.add_argument("--transcribe", action="store_true", help="يشغل transcribe.py بعد")
    ap.add_argument("--expect", help="النص المتوقع (مع --transcribe)")
    a = ap.parse_args()
    if not os.path.exists(a.file):
        sys.exit("الملف مو موجود: " + a.file)

    info = probe(a.file)
    v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
    au = next((s for s in info["streams"] if s["codec_type"] == "audio"), None)
    dur = float(info["format"].get("duration", 0))
    warn = []

    print(f"== فحص: {os.path.basename(a.file)} ==")
    if not v:
        sys.exit("ما في فيديو في الملف.")
    w, h = int(v["width"]), int(v["height"])
    num, den = (v.get("avg_frame_rate") or v.get("r_frame_rate", "0/1")).split("/")
    fps = float(num) / float(den) if float(den) else 0
    want = a.size.lower().replace("×", "x")
    ok = f"{w}x{h}" == want
    print(f"- المقاس: {w}×{h} {'(تمام)' if ok else f'(المطلوب {want})'}")
    if not ok:
        warn.append(f"المقاس {w}×{h} مو {want}")
    print(f"- fps: {fps:.2f}")
    print(f"- المدة: {dur:.1f} ثانية")

    if not au:
        print("- الصوت: ما في صوت!")
        warn.append("الفيديو بلا صوت")
    else:
        print(f"- الصوت: موجود ({au.get('codec_name')}، {au.get('sample_rate')}Hz)")
        ld = loudness(a.file)
        if ld:
            lufs, tp = ld
            note = []
            if lufs < -18: note.append("واطي")
            if lufs > -10: note.append("عالي وايد")
            if tp > -1.0: note.append("الذروة قريبة من التشويش")
            print(f"- مستوى الصوت: {lufs:.1f} LUFS، الذروة {tp:.1f} dBTP "
                  f"{'(تمام، المستهدف حوالي -14)' if not note else '(' + '، '.join(note) + ')'}")
            if note:
                warn.append("مستوى الصوت: " + "، ".join(note))
        sil = silences(a.file)
        if sil:
            print("- صمت طويل (>1.2ث): " + "، ".join(f"{t(s)}→{t(e)}" for s, e in sil))
            warn.append(f"{len(sil)} فترة صمت طويلة")
        else:
            print("- صمت طويل: ما في")

    black, freeze = video_issues(a.file)
    print("- شاشة سودا: " + ("، ".join(f"{t(s)}→{t(e)}" for s, e in black) if black else "ما في"))
    print("- فريم جامد (>1.5ث): " + ("، ".join(f"{t(s)}→{t(e)}" for s, e in freeze) if freeze else "ما في"))
    if black: warn.append(f"{len(black)} شاشة سودا")
    if freeze: warn.append(f"{len(freeze)} فريم جامد (تأكد إذا مقصود)")

    out_dir = a.out or tempfile.mkdtemp(prefix="qa_")
    cs = contact_sheet(a.file, out_dir, dur, w, h)
    print(f"- contact sheet: {cs or 'ما انسوت'}")

    print("\n== الخلاصة ==")
    print("\n".join("- " + x for x in warn) if warn else "- كل شي تمام آلياً. كمل بالقائمة: tools/qa_checklist.md")

    if a.transcribe:
        if not au:
            print("\n(ما في صوت، فما في تفريغ)")
        else:
            print()
            sys.stdout.flush()
            cmd = [sys.executable, os.path.join(HERE, "transcribe.py"), a.file]
            if a.expect:
                cmd += ["--expect", a.expect]
            subprocess.run(cmd)


if __name__ == "__main__":
    main()
