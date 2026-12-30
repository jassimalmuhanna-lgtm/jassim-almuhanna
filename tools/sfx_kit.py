#!/usr/bin/env python3
"""sfx_kit.py: مكتبة مؤثرات صوت جاهزة (SFX Kit من Wyzowl، ٣٢٠ صوت، رخصة CC0: تجاري مسموح بلا ذكر المصدر)
ونحطها على أي فيديو بأمر واحد، كل صوت في وقته بالضبط (كل صوت معاه "نقطة تزامن" محسوبة).

مجاني، على الجهاز، بلا مفتاح. يحتاج ffmpeg بس. المكتبة تنزل مرة وحدة (~٥٥ ميقا) في ~/.cache/sfx-kit.

الأوامر:
  python3 tools/sfx_kit.py install                       # ينزل المكتبة ويتأكد من كل ملف (sha256)
  python3 tools/sfx_kit.py find طباشير                    # يدور صوت بكلمة عربي أو إنجليزي
  python3 tools/sfx_kit.py aliases                       # الأسماء العربية الجاهزة
  python3 tools/sfx_kit.py path طباشير                    # مسار الملف ونقطة التزامن (للأدوات الثانية)
  python3 tools/sfx_kit.py add فيديو.mp4 -o طلع.mp4 --at 0.5=ووش --at 1.2=بوب --at 5.8=لوقو
  python3 tools/sfx_kit.py add فيديو.mp4 -o طلع.mp4 --cuts ووش          # ووش على كل قطع أوتوماتيك
  python3 tools/sfx_kit.py add فيديو.mp4 -o طلع.mp4 --events أحداث.txt  # كل سطر: الثانية الصوت
  --voice: إذا الفيديو فيه كلام، كل صوت ينزل على قد ما المكتبة تنصح عشان ما يغطي الكلام.
  --gain -3: يرفع أو ينزل كل المؤثرات مرة وحدة.

الوقت اللي تعطيه هو "اللحظة" (اللقطة اللي يطيح فيها الشي أو يوصل)، والأداة تبدي الصوت قبلها بنفسها.
"""
import argparse, hashlib, json, os, re, shutil, subprocess, sys, tempfile, zipfile, urllib.request

KIT = os.environ.get("SFX_KIT", os.path.expanduser("~/.cache/sfx-kit"))
URL = "https://codeload.github.com/wyzowl/sfx-kit/zip/refs/heads/main"

# أسماء عربية للحركات اللي نستخدمها وايد في ريلز JLab
ALIASES = {
    "ووش": "whoosh-medium-soft", "ووش_سريع": "whoosh-fast-hard", "ووش_بطيء": "whoosh-slow-medium",
    "سويش": "swish-medium", "زووم": "move-zoom-in", "زووم_طالع": "move-zoom-out",
    "بوب": "pop-medium-in", "ظهور": "pop-small-in", "اختفاء": "pop-small-out", "فقاعة": "pop-medium-bubble",
    "طيحة": "impact-medium-soft", "ضربة": "impact-heavy-hard", "عنوان": "cinematic-drum-big",
    "رايزر": "riser-2s-soft", "رايزر_قصير": "riser-1s-soft", "سحبة": "reverse-whoosh-short-soft",
    "لمعة": "shimmer-short-sparkle", "لمعة_طويلة": "shimmer-medium-bright", "دينق": "tone-ding-mid",
    "خطوة١": "tone-step-1", "خطوة٢": "tone-step-2", "خطوة٣": "tone-step-3", "خطوة٤": "tone-step-4", "خطوة٥": "tone-step-5",
    "طباشير": "writing-chalk-write", "رسم_طباشير": "writing-chalk-draw", "قلم": "writing-pen-write",
    "صح_قلم": "writing-pen-tick", "ماركر": "writing-marker-draw",
    "صح": "notification-success-chime", "غلط": "notification-error-soft", "رسالة": "notification-message-in-soft",
    "كاشير": "money-register", "عملة": "money-coin-drop", "فلوس": "money-coins-pour", "بطاقة": "money-card-tap",
    "احتفال": "celebration-popper", "تصفيق": "celebration-applause-small", "ألعاب_نارية": "celebration-fireworks",
    "كونفيتي": "celebration-confetti", "جرس_محل": "props-shop-bell", "جرس_باب": "props-doorbell",
    "صفحة": "props-page-turn", "مقص": "props-scissors", "علبة": "props-box-open",
    "نقرة": "click-tap-medium", "زر": "click-button-medium", "سحب": "swipe-medium-firm", "كتابة": "keyboard-typing-steady-medium",
    "عداد": "data-countup-medium", "رقم": "data-number-land", "ساعة": "time-clock", "عد_تنازلي": "time-countdown",
    "قلب_كرت": "appear-flip-quick", "سحر": "appear-materialise",
    "لوقو": "sting-warm-short", "لوقو_حماسي": "sting-bold-short", "لوقو_أطفال": "sting-playful-short", "لوقو_فخم": "sting-bright-long",
}
# كلمات بحث عربية ← إنجليزي (لأمر find)
AR_WORDS = {"انتقال": "transition", "حركة": "movement", "ظهور": "appear", "نجاح": "success", "خطأ": "error",
            "كتابة": "writing", "رسم": "drawing", "فلوس": "money", "احتفال": "celebration", "لوقو": "logo",
            "تقنية": "digital", "أرقام": "numbers", "ورق": "paper", "جرس": "bell", "ساعة": "clock",
            "ضربة": "impact", "لمعة": "shimmer", "طباشير": "chalk", "قلم": "pen", "تلفون": "phone", "ماي": "water"}


def die(msg):
    print("✗ " + msg, file=sys.stderr); sys.exit(1)


def load():
    p = os.path.join(KIT, "sounds.json")
    if not os.path.exists(p):
        die(f"المكتبة مو منزلة. شغل: python3 {sys.argv[0]} install")
    d = json.load(open(p, encoding="utf-8"))
    return {s["id"]: s for s in d["sounds"]}


def install(_):
    if os.path.exists(os.path.join(KIT, "sounds.json")):
        print(f"✓ المكتبة موجودة: {KIT}"); return verify()
    tmp = tempfile.mkdtemp(prefix="sfxkit-")
    z = os.path.join(tmp, "kit.zip")
    print("تنزيل SFX Kit (~٥٥ ميقا)...")
    urllib.request.urlretrieve(URL, z)
    with zipfile.ZipFile(z) as f:
        for n in f.namelist():
            rel = n.split("/", 1)[1] if "/" in n else ""
            if not rel or n.endswith("/") or ".." in rel:
                continue
            if not (rel.startswith("sounds/") or rel in ("sounds.json", "LICENSE", "catalogue.md", "GUIDE.md", "README.md")):
                continue
            out = os.path.join(KIT, rel); os.makedirs(os.path.dirname(out), exist_ok=True)
            with f.open(n) as src, open(out, "wb") as dst:
                shutil.copyfileobj(src, dst)
    shutil.rmtree(tmp, ignore_errors=True)
    verify()


def verify():
    S = load(); bad = [i for i, s in S.items()
                       if not os.path.exists(os.path.join(KIT, s["file"])) or
                       hashlib.sha256(open(os.path.join(KIT, s["file"]), "rb").read()).hexdigest() != s["sha256"]]
    if bad: die(f"{len(bad)} ملف خربان: {bad[:5]}")
    print(f"✓ {len(S)} صوت سليمة في {KIT} (رخصة CC0)")


def resolve(name, S):
    sid = ALIASES.get(name, name)
    if sid not in S:
        die(f"ما لقيت صوت اسمه «{name}». جرب: find أو aliases")
    return S[sid]


def find(a):
    S = load(); words = []
    for w in a.words:  # الكلمة العربية ← إنجليزي، والاسم الجاهز ← جزء من اسم الصوت (مثل chalk)
        words.append(AR_WORDS.get(w, w).lower())
        if w in ALIASES: words.append(ALIASES[w].split("-")[1])
    hits = []
    for s in S.values():
        hay = " ".join([s["id"], s["description"], " ".join(s["tags"]), " ".join(s["use_for"])]).lower()
        sc = sum(hay.count(w) for w in words)
        if sc: hits.append((sc, s))
    for _, s in sorted(hits, key=lambda x: -x[0])[:a.n]:
        print(f"{s['id']:34s} {s['duration']:.2f}ث  {s['description'][:80]}")
    if not hits: print("ما لقيت شي. جرب كلمة ثانية (انتقال، ظهور، نجاح، فلوس، طباشير...)")


def scene_cuts(video, th):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", video, "-vf", f"select='gt(scene,{th})',showinfo",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    return [float(m) for m in re.findall(r"pts_time:([\d.]+)", r.stderr)]


def probe(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type",
                        "-of", "json", video], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    return float(j["format"]["duration"]), any(s["codec_type"] == "audio" for s in j.get("streams", []))


def add(a):
    S = load()
    if not os.path.exists(a.video): die(f"ما لقيت الفيديو: {a.video}")
    dur, has_audio = probe(a.video)
    ev = []
    for x in a.at or []:
        t, _, n = x.partition("="); ev.append((float(t), n.strip()))
    if a.events:
        for line in open(a.events, encoding="utf-8"):
            p = line.split("#")[0].split()
            if len(p) >= 2: ev.append((float(p[0]), p[1]))
    if a.cuts:
        cuts = scene_cuts(a.video, a.threshold)
        print(f"لقيت {len(cuts)} قطع: " + ", ".join(f"{c:.2f}" for c in cuts))
        ev += [(c, a.cuts) for c in cuts]
    if not ev: die("ما في ولا صوت. استخدم --at أو --events أو --cuts")
    ev.sort()
    inputs, chains, labels = ["-i", a.video], [], []
    for k, (t, n) in enumerate(ev, 1):
        s = resolve(n, S)
        start = t - s["sync"]["at"]; trim = max(0.0, -start); start = max(0.0, start)
        if start >= dur: print(f"  تخطيت {n} عند {t}ث: بعد نهاية الفيديو"); continue
        g = a.gain + (s.get("under_voiceover_db", 0) if a.voice else 0)
        inputs += ["-i", os.path.join(KIT, s["file"])]
        chains.append(f"[{len(inputs)//2 - 1}:a]aresample=48000,aformat=channel_layouts=stereo,"
                      f"atrim=start={trim:.3f},asetpts=PTS-STARTPTS,volume={g}dB,adelay={int(start*1000)}:all=1[s{k}]")
        labels.append(f"[s{k}]")
        print(f"  {t:6.2f}ث  {s['id']}  (يبدا {start:.2f}ث، {g:+.0f}dB)")
    base = "[0:a]aresample=48000,aformat=channel_layouts=stereo[b]" if has_audio else \
           f"anullsrc=r=48000:cl=stereo,atrim=0:{dur:.3f}[b]"
    fc = ";".join([base] + chains + [f"[b]{''.join(labels)}amix=inputs={len(labels)+1}:normalize=0:duration=first,"
                                     f"alimiter=limit=0.89:level=false[out]"])
    cmd = ["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "0:v", "-map", "[out]",
           "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", a.out]
    r = subprocess.run(cmd)
    if r.returncode: die("ffmpeg فشل")
    print(f"✓ {a.out}  ({len(labels)} صوت). نصيحة: شغل loudnorm.sh بعدها إذا qa_check قال الصوت واطي.")


def path(a):
    """للأدوات الثانية (greeting_video.mjs): يطبع «مسار_الملف<TAB>نقطة_التزامن». ينزل المكتبة إذا مو موجودة."""
    if not os.path.exists(os.path.join(KIT, "sounds.json")):
        with open(os.devnull, "w") as dn:
            so = sys.stdout; sys.stdout = dn
            try: install(None)
            finally: sys.stdout = so
    s = resolve(a.name, load())
    print(f"{os.path.join(KIT, s['file'])}\t{s['sync']['at']}")


def main():
    p = argparse.ArgumentParser(description="مكتبة مؤثرات صوت CC0 وتركيبها على الفيديو")
    sp = p.add_subparsers(dest="cmd", required=True)
    sp.add_parser("install").set_defaults(f=install)
    pa = sp.add_parser("path"); pa.add_argument("name"); pa.set_defaults(f=path)
    sp.add_parser("verify").set_defaults(f=lambda a: verify())
    sp.add_parser("aliases").set_defaults(f=lambda a: [print(f"{k:14s} ← {v}") for k, v in ALIASES.items()])
    f = sp.add_parser("find"); f.add_argument("words", nargs="+"); f.add_argument("-n", type=int, default=10); f.set_defaults(f=find)
    d = sp.add_parser("add"); d.add_argument("video"); d.add_argument("-o", "--out", required=True)
    d.add_argument("--at", action="append", help="الثانية=الصوت، مثل 1.2=بوب")
    d.add_argument("--events", help="ملف: كل سطر «الثانية الصوت»")
    d.add_argument("--cuts", help="صوت يتحط على كل قطع يلقاه أوتوماتيك، مثل ووش")
    d.add_argument("--threshold", type=float, default=0.35, help="حساسية كشف القطع (أقل = أكثر)")
    d.add_argument("--voice", action="store_true", help="نزّل المؤثرات تحت الكلام")
    d.add_argument("--gain", type=float, default=0.0)
    d.set_defaults(f=add)
    a = p.parse_args(); a.f(a)


if __name__ == "__main__":
    main()
