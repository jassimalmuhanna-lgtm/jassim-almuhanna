#!/usr/bin/env python3
"""كابشن كلمة بكلمة بالعربي على الجهاز (faster-whisper، رخصة MIT، بلا مفتاح ولا نت بعد أول تحميل).

يطلع ٣ ملفات جنب الفيديو (أو في --out):
  اسم.srt          كابشن عادي (كل سطر كم كلمة)
  اسم.words.srt    كلمة كلمة (للكابشن اللي يتلون مع الكلام)
  اسم.captions.json بصيغة Remotion/HyperFrames: [{text,startMs,endMs,timestampMs,confidence}]

التثبيت أول مرة (مجاني):
  python3 -m venv ~/.cache/editkit-venv && ~/.cache/editkit-venv/bin/pip install faster-whisper auto-editor

الاستخدام:
  ~/.cache/editkit-venv/bin/python tools/captions_local.py فيديو.mp4
  ~/.cache/editkit-venv/bin/python tools/captions_local.py فيديو.mp4 --model small --words 4 --out طلع/

الموديلات: turbo (الافتراضي، أدق، ~١.٦ جيجا أول مرة) أو small (أسرع وأخف).
السرعة على جهازنا (بلا كرت شاشة): turbo تقريباً بنفس طول المقطع، small أسرع بمرتين.
ملاحظة: الإملاء أحياناً يلزق كلمتين (مثل «هنيتلقون»)، فالزتني أو بوخلف يراجعون النص قبل التسليم.
"""
import argparse, json, os, subprocess, sys


def load_audio(path):
    import numpy as np
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vn", "-ac", "1", "-ar", "16000",
                        "-f", "s16le", "-"], capture_output=True)
    if r.returncode != 0 or not r.stdout:
        sys.exit("ما قدرت أطلع الصوت من الملف: " + r.stderr.decode(errors="ignore")[:300])
    return np.frombuffer(r.stdout, np.int16).astype(np.float32) / 32768.0


def ts(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"


def write_srt(path, items):
    with open(path, "w", encoding="utf-8") as f:
        for i, (a, b, t) in enumerate(items, 1):
            f.write(f"{i}\n{ts(a)} --> {ts(b)}\n{t}\n\n")


def main():
    p = argparse.ArgumentParser(description="كابشن كلمة بكلمة بالعربي على الجهاز")
    p.add_argument("src")
    p.add_argument("--model", default="turbo", help="turbo أو small أو medium")
    p.add_argument("--lang", default="ar")
    p.add_argument("--words", type=int, default=4, help="كم كلمة في كل سطر بالـ srt العادي")
    p.add_argument("--out", default=None, help="مجلد الطلعة (الافتراضي: جنب الملف)")
    a = p.parse_args()

    try:
        from faster_whisper import WhisperModel
    except ImportError:
        sys.exit("faster-whisper مو مثبت. شوف طريقة التثبيت في أول الملف.")

    audio = load_audio(a.src)
    model = WhisperModel(a.model, device="cpu", compute_type="int8")
    segs, _ = model.transcribe(audio, language=a.lang, word_timestamps=True, vad_filter=True,
                               condition_on_previous_text=False)

    words = []
    for s in segs:
        for w in (s.words or []):
            t = w.word.strip()
            if t:
                words.append((w.start, w.end, t, w.probability))
    if not words:
        sys.exit("ما لقيت كلام في الملف.")

    out = a.out or os.path.dirname(os.path.abspath(a.src))
    os.makedirs(out, exist_ok=True)
    base = os.path.join(out, os.path.splitext(os.path.basename(a.src))[0])

    write_srt(base + ".words.srt", [(s, e, t) for s, e, t, _ in words])
    lines, chunk = [], []
    for w in words:  # سطر جديد إذا امتلى أو إذا في سكتة أطول من ٠٫٦ ثانية
        if chunk and (len(chunk) >= max(1, a.words) or w[0] - chunk[-1][1] > 0.6):
            lines.append((chunk[0][0], chunk[-1][1], " ".join(x[2] for x in chunk)))
            chunk = []
        chunk.append(w)
    if chunk:
        lines.append((chunk[0][0], chunk[-1][1], " ".join(x[2] for x in chunk)))
    write_srt(base + ".srt", lines)
    caps = [{"text": (" " if i else "") + t, "startMs": int(s * 1000), "endMs": int(e * 1000),
             "timestampMs": int((s + e) / 2 * 1000), "confidence": round(pr, 3)}
            for i, (s, e, t, pr) in enumerate(words)]
    with open(base + ".captions.json", "w", encoding="utf-8") as f:
        json.dump(caps, f, ensure_ascii=False, indent=1)

    print(" ".join(w[2] for w in words))
    print(f"\n{len(words)} كلمة. الملفات: {base}.srt و.words.srt و.captions.json")


if __name__ == "__main__":
    main()
