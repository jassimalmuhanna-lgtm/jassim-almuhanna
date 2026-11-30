#!/usr/bin/env python3
"""تفريغ كلام فيديو أو صوت بالعربي مع توقيت تقريبي لكل جملة (Gemini Flash، مجاني).

الاستخدام:
  python3 tools/transcribe.py ملف.mp4
  python3 tools/transcribe.py ملف.mp4 --expect "النص المتوقع"
  python3 tools/transcribe.py ملف.mp4 --json        (يطلع JSON بس)

يطلع الصوت بـ ffmpeg (mp3 أحادي 16kHz) ويرسله لـ Gemini.
البروكسي يحط المفتاح، "proxy-injected" مجرد مكان فاضي. لا تحط مفتاح هني.
"""
import argparse, base64, difflib, json, os, re, subprocess, sys, tempfile, time, urllib.request, urllib.error

MODELS = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash gemini-3.1-flash-lite").split()
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"

PROMPT = """فرّغ الكلام المنطوق في هالملف الصوتي حرفياً بالعربي (اللهجة مثل ما هي، بدون تصحيح ولا ترجمة).
قسّمه لجمل، ولكل جملة عط وقت البداية والنهاية بالثواني (تقريبي).
رجّع JSON بس بهالشكل:
{"language": "ar", "segments": [{"start": 0.0, "end": 1.5, "text": "..."}]}
إذا ما في كلام، رجّع segments فاضية."""


def extract_audio(src, dst):
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-vn", "-ac", "1", "-ar", "16000",
                        "-b:a", "48k", dst], capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(dst) or os.path.getsize(dst) == 0:
        sys.exit("ما قدرت أطلع الصوت (الملف ما فيه صوت؟): " + r.stderr.strip()[:300])


def ask_gemini(audio_path):
    data = base64.b64encode(open(audio_path, "rb").read()).decode()
    body = json.dumps({
        "contents": [{"parts": [{"inline_data": {"mime_type": "audio/mp3", "data": data}},
                                {"text": PROMPT}]}],
        "generationConfig": {"response_mime_type": "application/json", "temperature": 0},
    }).encode()
    last = ""
    for m in MODELS:
        for attempt in range(3):
            req = urllib.request.Request(URL.format(m), data=body, method="POST", headers={
                "Content-Type": "application/json", "x-goog-api-key": "proxy-injected"})
            try:
                with urllib.request.urlopen(req, timeout=180) as resp:
                    d = json.load(resp)
                txt = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
                txt = re.sub(r"^```(json)?|```$", "", txt.strip()).strip()
                out = json.loads(txt)
                out["model"] = m
                return out
            except urllib.error.HTTPError as e:
                last = f"{m}: HTTP {e.code} {e.read()[:200]!r}"
                if e.code in (400, 404, 429):
                    break  # الموديل مو موجود أو خلص حده المجاني، جرب اللي بعده
            except Exception as e:  # noqa
                last = f"{m}: {e}"
            time.sleep(3 * (attempt + 1))
    sys.exit("Gemini ما رد على أي موديل. آخر خطأ: " + last)


def norm(s):
    s = re.sub(r"[ً-ْـ]", "", s)            # تشكيل وتطويل
    s = s.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ة", "ه").replace("ى", "ي")
    s = re.sub(r"[^\w\s]", " ", s)                          # ترقيم
    return s.split()


def compare(heard, expected):
    a, b = norm(expected), norm(heard)
    sm = difflib.SequenceMatcher(None, a, b)
    diffs = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        exp, got = " ".join(a[i1:i2]), " ".join(b[j1:j2])
        if op == "replace":
            diffs.append(f"- متوقع «{exp}» بس انسمع «{got}»")
        elif op == "delete":
            diffs.append(f"- ناقص: «{exp}»")
        else:
            diffs.append(f"- زايد: «{got}»")
    return round(sm.ratio() * 100), diffs


def fmt(t):
    t = float(t or 0)
    return f"{int(t // 60):02d}:{t % 60:04.1f}"


def main():
    ap = argparse.ArgumentParser(description="تفريغ كلام عربي مع توقيت")
    ap.add_argument("file")
    ap.add_argument("--expect", help="النص المتوقع للمقارنة")
    ap.add_argument("--json", action="store_true", help="يطلع JSON بس")
    args = ap.parse_args()
    if not os.path.exists(args.file):
        sys.exit("الملف مو موجود: " + args.file)

    with tempfile.TemporaryDirectory() as tmp:
        audio = os.path.join(tmp, "a.mp3")
        extract_audio(args.file, audio)
        res = ask_gemini(audio)

    segs = res.get("segments", [])
    full = " ".join(s.get("text", "") for s in segs).strip()
    if args.expect:
        score, diffs = compare(full, args.expect)
        res["match_percent"], res["diffs"] = score, diffs
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return

    print(f"== التفريغ ({res.get('model')}) ==")
    if not segs:
        print("ما في كلام مسموع.")
    for s in segs:
        print(f"[{fmt(s.get('start'))} - {fmt(s.get('end'))}] {s.get('text', '').strip()}")
    if args.expect:
        print(f"\n== المقارنة: التطابق {res['match_percent']}% ==")
        print("\n".join(res["diffs"]) if res["diffs"] else "مطابق، ما في فروقات.")


if __name__ == "__main__":
    main()
