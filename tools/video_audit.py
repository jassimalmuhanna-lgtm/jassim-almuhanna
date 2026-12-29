#!/usr/bin/env python3
"""أداة تدقيق الفيديو (مجانية): تفحص أي فيديو قبل النشر.

Usage:
  python3 tools/video_audit.py VIDEO [--brand roza|jassim|auto] [--context "السكربت أو الكابشن"] [--out DIR]

What it does:
  1. Technical checks locally with ffmpeg (size, length, sound, loudness, silence, black frames).
  2. Watches the video with Gemini Flash (free key, injected by the proxy) and scores it:
     virality score /100, hook, second-by-second retention guess, brand, text, language, sound, invented offers.
  3. Writes report.json + report.md (short Arabic points) + card.png (score card) into --out.
No paid credits are used.
"""
import argparse, json, os, re, subprocess, sys, time, urllib.request, urllib.error, html

API = "https://generativelanguage.googleapis.com"
KEY_HDR = {"x-goog-api-key": "proxy-injected"}  # the cloud proxy swaps in the real key
MODELS = os.environ.get("GEMINI_MODEL", "gemini-3.8-flash gemini-3.1-flash-lite").split()
HERE = os.path.dirname(os.path.abspath(__file__))

BRANDS = {
    "roza": {
        "name": "كوخ روزا (@rozahut.bh)",
        "rules": "Kids/newborn clothes shop from Turkey, high quality, Aali Bahrain. Audience: mothers. "
                 "Colors: dark teal #0F5C63, peach #F2A9A0, light mint #BFE3E0/#A9D9D6, cream bg #FFF9F2. "
                 "Font: Baloo Bhaijaan 2 (rounded, bold). Style: soft, childlike, calm, small hearts and stars, rounded cards, "
                 "logo = small house inside a circle. Tone: warm Bahraini/Gulf dialect to mothers, no exaggeration. "
                 "Female warm Gulf voice. CTA should be WhatsApp order or visit in Aali. Must NOT use navy+orange personal-brand look.",
        "colors": ("#0F5C63", "#F2A9A0", "#BFE3E0", "#FFF9F2"),
    },
    "jassim": {
        "name": "جاسم المهنا / JLab (@jassim.almuhanna)",
        "rules": "Personal brand making promo videos for shops and projects. Colors: navy and orange. "
                 "Style: fast, energetic, punchy cuts. Mascot Mr. J (3D cartoon, orange beret, round glasses, goatee, "
                 "headphones on neck, paint-splashed denim overalls with JLab logo) if present must stay on-model. "
                 "Must NOT use the Kookh Roza teal/peach/mint baby-shop look.",
        "colors": ("#0B1B3A", "#FF7A1A", "#2A3F6B", "#F4F6FB"),
    },
}

PROMPT = """You are a strict short-form video reviewer (Instagram Reels / TikTok) for a Gulf-Arabic audience.
Watch the whole video carefully (frames AND audio). Brand to check: {brand_name}
Brand rules: {brand_rules}
{brand_auto}
Extra context from the creator (script/caption, may be empty): {context}
Technical facts measured with ffmpeg: {tech}

Judge like a viewer scrolling fast. Return ONLY JSON, all human-facing text in short simple Gulf Arabic (one short line each):
{{
 "brand_detected": "roza" | "jassim" | "other",
 "score": int 0-100 (overall chance to perform well; be honest, average reels ~55-70),
 "hook_score": int 0-100 (first 2 seconds: does it stop the scroll?),
 "verdict": "one line",
 "retention": [{{"t": seconds int, "pct": estimated % of viewers still watching, "note": "why (short)"}}] (one point every ~3s from 0 up to the LAST second of the video ({dur}s), first is 100),
 "drop_points": [{{"t": seconds, "why": "short", "fix": "short"}}],
 "brand_issues": ["..."],
 "text_issues": ["cut-off text, reversed/broken Arabic letters, text outside safe area, too small, on screen too short to read, spelling"],
 "language_issues": ["wrong dialect, awkward phrasing, spelling mistakes in Arabic"],
 "audio": {{"voice": bool, "music": bool, "sfx": bool, "notes": "short"}},
 "claims_to_confirm": ["any price, discount, offer, date or promise shown or said, that the owner must confirm"],
 "good": ["up to 3 strong points"],
 "fixes": ["top 3 most important fixes, most impactful first, concrete"]
}}
Rules: do not invent problems; if fine, use empty lists. Every reel must have real sound effects (whoosh/pop/ding) on motion, flag if missing.
"""


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def tech_checks(path):
    t = {"issues": []}
    p = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
             "-of", "json", path])
    info = json.loads(p.stdout or "{}")
    streams = info.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    dur = float(info.get("format", {}).get("duration", 0) or 0)
    t["duration"] = round(dur, 1)
    if v:
        w, h = int(v["width"]), int(v["height"])
        num, den = (v.get("r_frame_rate", "0/1").split("/") + ["1"])[:2]
        fps = round(float(num) / float(den or 1), 1) if float(den or 1) else 0
        t.update(width=w, height=h, fps=fps)
        ratio = h / w if w else 0
        if abs(ratio - 16 / 9) > 0.02 and abs(ratio - 1.25) > 0.02:
            t["issues"].append(f"المقاس {w}×{h} مو 9:16 ولا 4:5")
        if w < 1080:
            t["issues"].append(f"الدقة {w}×{h} أقل من 1080، الأفضل 1080×1920")
        if fps and fps < 24:
            t["issues"].append(f"الفريمات {fps} قليلة (الأفضل 30)")
    else:
        t["issues"].append("ما في صورة فيديو")
    if dur and dur > 90:
        t["issues"].append(f"الطول {dur:.0f} ثانية، طويل على الريلز")
    if not a:
        t["audio"] = False
        t["issues"].append("الفيديو بدون صوت أبد")
    else:
        t["audio"] = True
        e = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "ebur128", "-f", "null", "-"]).stderr
        m = re.findall(r"I:\s+(-?[\d.]+) LUFS", e)
        if m:
            lufs = float(m[-1]); t["lufs"] = lufs
            if lufs < -20: t["issues"].append(f"الصوت واطي ({lufs:.0f} LUFS)، ارفعه لحوالي -14")
            if lufs > -9: t["issues"].append(f"الصوت عالي وايد ({lufs:.0f} LUFS)")
        s = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-af", "silencedetect=n=-45dB:d=1.2", "-f", "null", "-"]).stderr
        sil = [(float(x), float(y)) for x, y in re.findall(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", s)]
        gaps = [f"{e_-d:.0f}ث" for e_, d in sil if e_ < dur - 0.5]
        if gaps: t["issues"].append("سكوت أكثر من ثانية عند: " + "، ".join(gaps[:4]))
    b = run(["ffmpeg", "-hide_banner", "-nostats", "-i", path, "-vf", "blackdetect=d=0.4:pix_th=0.08", "-an", "-f", "null", "-"]).stderr
    blacks = [float(x) for x in re.findall(r"black_start:([\d.]+)", b)]
    blacks = [x for x in blacks if x < dur - 1.0]  # a fade-out at the very end is fine
    if blacks: t["issues"].append("شاشة سودة عند: " + "، ".join(f"{x:.0f}ث" for x in blacks[:4]))
    if blacks and blacks[0] < 0.3: t["issues"].append("الفيديو يبدأ بشاشة سودة، يخرب الهوك")
    return t


def http(method, url, data=None, headers=None, timeout=300):
    req = urllib.request.Request(url, data=data, method=method, headers={**KEY_HDR, **(headers or {})})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.headers, r.read()


def upload(path):
    size = os.path.getsize(path)
    mime = "video/quicktime" if path.lower().endswith(".mov") else "video/mp4"
    h, _ = http("POST", f"{API}/upload/v1beta/files", json.dumps({"file": {"display_name": "audit"}}).encode(), {
        "X-Goog-Upload-Protocol": "resumable", "X-Goog-Upload-Command": "start",
        "X-Goog-Upload-Header-Content-Length": str(size), "X-Goog-Upload-Header-Content-Type": mime,
        "Content-Type": "application/json"})
    up = h["X-Goog-Upload-URL"]
    with open(path, "rb") as f:
        _, body = http("POST", up, f.read(), {"X-Goog-Upload-Offset": "0", "X-Goog-Upload-Command": "upload, finalize"})
    fobj = json.loads(body)["file"]
    for _ in range(60):
        if fobj.get("state") == "ACTIVE": return fobj
        if fobj.get("state") == "FAILED": sys.exit("Gemini ما قدر يقرا الفيديو")
        time.sleep(3)
        _, body = http("GET", f"{API}/v1beta/{fobj['name']}")
        fobj = json.loads(body)
    sys.exit("Gemini طوّل في تجهيز الفيديو")


def ask_gemini(fobj, prompt):
    body = json.dumps({"contents": [{"parts": [{"file_data": {"mime_type": fobj["mimeType"], "file_uri": fobj["uri"]}},
                                               {"text": prompt}]}],
                       "generationConfig": {"responseMimeType": "application/json", "temperature": 0.3}}).encode()
    last = ""
    for m in MODELS:
        for attempt in range(2):
            try:
                _, r = http("POST", f"{API}/v1beta/models/{m}:generateContent", body, {"Content-Type": "application/json"}, timeout=60)
                d = json.loads(r)
                txt = "".join(p.get("text", "") for p in d["candidates"][0]["content"]["parts"])
                txt = re.sub(r"^```(json)?|```$", "", txt.strip()).strip()
                out = json.loads(txt); out["_model"] = m
                return out
            except TimeoutError:
                last = f"{m} معلّق"; break  # موديل معلّق: روح للبديل على طول
            except (OSError, KeyError, json.JSONDecodeError) as e:
                if isinstance(getattr(e, "reason", None), TimeoutError):
                    last = f"{m} معلّق"; break
                last = str(e)[:200]; time.sleep(4 * (attempt + 1))
    sys.exit("Gemini ما رد: " + last)


def merge(ai, tech):
    score = int(ai.get("score", 0))
    penalty = 0
    for i in tech["issues"]:
        penalty += 8 if ("بدون صوت" in i or "سودة" in i) else 3
    ai["score_raw"] = score
    ai["score"] = max(0, min(100, score - min(penalty, 25)))
    ai["tech"] = tech
    return ai


def color_for(v):
    return "#2ECC71" if v >= 85 else ("#F5B041" if v >= 70 else "#E74C3C")


def ret_color(p):
    return "#2ECC71" if p >= 70 else ("#F5B041" if p >= 50 else "#E74C3C")


def label_for(v):
    return "قوي" if v >= 85 else ("متوسط، يبي تعديل" if v >= 70 else "يبي شغل قبل النشر")


def write_md(r, path, video):
    L = [f"# تدقيق: {os.path.basename(video)}", "",
         f"- **العلامة: {r['score']}/100** ({label_for(r['score'])})",
         f"- **الهوك (أول ثانيتين): {r.get('hook_score', '?')}/100**",
         f"- الحكم: {r.get('verdict', '')}",
         f"- الموديل: {r.get('_model', '?')}", ""]
    def sec(title, items):
        items = [x for x in items if x]
        if items: L.extend([f"## {title}"] + [f"- {x}" for x in items] + [""])
    sec("أهم ٣ تصليحات", r.get("fixes", [])[:3])
    sec("وين الناس يقلبون", [f"{d['t']}ث: {d['why']} ← {d['fix']}" for d in r.get("drop_points", [])])
    sec("مشاكل تقنية", r["tech"]["issues"])
    sec("الهوية", r.get("brand_issues", []))
    sec("النصوص على الشاشة", r.get("text_issues", []))
    sec("الكلام واللهجة", r.get("language_issues", []))
    au = r.get("audio", {})
    if au: sec("الصوت", [f"فويس {'✓' if au.get('voice') else '✗'} · موسيقى {'✓' if au.get('music') else '✗'} · مؤثرات {'✓' if au.get('sfx') else '✗'}", au.get("notes", "")])
    sec("لازم تأكدها أنت (أسعار/عروض)", r.get("claims_to_confirm", []))
    sec("الحلو فيه", r.get("good", []))
    open(path, "w").write("\n".join(L))


def write_card(r, path, brand_key):
    c1, c2, c3, bg = BRANDS.get(brand_key, {"colors": ("#14213D", "#3A506B", "#5BC0BE", "#FFFFFF")})["colors"]
    sc, hk = r["score"], int(r.get("hook_score", 0))
    ret = r.get("retention", []) or [{"t": 0, "pct": 100}]
    dur = max(1, max(p["t"] for p in ret))
    W, H = 900, 300
    pts = [(p["t"] / dur * W, H - p["pct"] / 100 * H) for p in ret]
    poly = " ".join(f"{x:.0f},{y:.0f}" for x, y in pts)
    area = f"0,{H} " + poly + f" {W},{H}"
    dots = "".join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="7" fill="{ret_color(p["pct"])}"/>' for (x, y), p in zip(pts, ret))
    step = max(1, -(-len(ret) // 8))
    show = ret[::step] if ret[::step][-1] is ret[-1] else ret[::step][:7] + [ret[-1]]
    ticks = "".join(f'<div class="tk"><b style="color:{ret_color(p["pct"])}">{p["pct"]}%</b><span>{p["t"]}ث</span></div>' for p in show)
    fixes = "".join(f"<li>{html.escape(str(f))}</li>" for f in r.get("fixes", [])[:3])
    font = os.path.join(HERE, "..", ".claude/skills/ui-cards-motion/template/fonts/BalooBhaijaan2.ttf")
    page = f"""<!doctype html><html dir="rtl"><head><meta charset="utf-8"><style>
@font-face{{font-family:B;src:url('file://{font}')}}
*{{box-sizing:border-box;margin:0}}
body{{width:1080px;height:1920px;font-family:B,sans-serif;color:#fff;
background:radial-gradient(900px 700px at 80% 10%,{c3}55,transparent),radial-gradient(900px 900px at 10% 95%,{c2}44,transparent),{c1};
padding:110px 80px;display:flex;flex-direction:column;gap:46px}}
h1{{font-size:64px;line-height:1.2}} .sub{{font-size:34px;opacity:.75}}
.row{{display:flex;gap:36px}}
.box{{flex:1;border-radius:40px;background:#ffffff14;border:4px solid {color_for(sc)};padding:36px;text-align:center}}
.big{{font-size:190px;line-height:1;color:{color_for(sc)}}} .big small{{font-size:56px;color:#fff9}}
.mid{{font-size:120px;line-height:1;color:{color_for(hk)}}} .lab{{font-size:34px;letter-spacing:2px;opacity:.85}}
.chart{{border-radius:40px;background:#00000030;padding:40px}}
.tks{{display:flex;justify-content:space-between;margin-top:20px;direction:ltr}} .tk{{text-align:center;font-size:26px}} .tk b{{display:block;font-size:34px}}
ul{{font-size:40px;line-height:1.5;padding-right:44px}} li{{margin-bottom:14px}}
.tag{{display:inline-block;font-size:40px;padding:8px 28px;border-radius:24px;background:{color_for(sc)};color:#111}}
</style></head><body>
<div><h1>تدقيق الفيديو</h1><div class="sub">{re.sub(r"(@[\w.]+)", r"<bdi>\1</bdi>", html.escape(BRANDS[brand_key]['name'] if brand_key in BRANDS else 'فيديو عام'))}</div></div>
<div class="row"><div class="box"><div class="lab">VIRAL SCORE</div><div class="big">{sc}<small>/100</small></div>
<div class="tag">{label_for(sc)}</div></div>
<div class="box" style="border-color:{color_for(hk)};flex:.7"><div class="lab">الهوك</div><div class="mid">{hk}</div><div class="lab">أول ثانيتين</div></div></div>
<div class="chart"><div class="lab" style="margin-bottom:20px">كم واحد باقي يشوف</div>
<svg viewBox="0 0 {W} {H}" width="100%" style="overflow:visible;direction:ltr"><defs><linearGradient id="g" x1="0" x2="1">
<stop offset="0" stop-color="#2ECC71"/><stop offset=".6" stop-color="#F5B041"/><stop offset="1" stop-color="#E74C3C"/></linearGradient></defs>
<polygon points="{area}" fill="url(#g)" opacity=".35"/><polyline points="{poly}" fill="none" stroke="url(#g)" stroke-width="8"/>{dots}</svg>
<div class="tks">{ticks}</div></div>
<div><div class="lab" style="margin-bottom:16px">أهم التصليحات</div><ul>{fixes}</ul></div>
</body></html>"""
    hp = path.replace(".png", ".html"); open(hp, "w").write(page)
    js = ("const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"
          "const p=await b.newPage({viewport:{width:1080,height:1920}});"
          f"await p.goto('file://{hp}');await p.waitForTimeout(400);await p.screenshot({{path:'{path}'}});await b.close();}})();")
    rr = run(["node", "-e", js])
    if rr.returncode: print("card failed:", rr.stderr[:300], file=sys.stderr)
    os.remove(hp)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("--brand", default="auto", choices=["auto", "roza", "jassim"])
    ap.add_argument("--context", default=""); ap.add_argument("--out", default="")
    a = ap.parse_args()
    video = os.path.abspath(a.video)
    out = os.path.abspath(a.out) if a.out else os.path.join(os.path.dirname(video), "audit_" + os.path.splitext(os.path.basename(video))[0])
    os.makedirs(out, exist_ok=True)
    print("١/٣ فحص تقني…", file=sys.stderr)
    tech = tech_checks(video)
    if a.brand == "auto":
        bname = "decide yourself: Kookh Roza OR Jassim personal brand (rules for both below)"
        brules = "ROZA: " + BRANDS["roza"]["rules"] + "\nJASSIM: " + BRANDS["jassim"]["rules"]
        bauto = "First decide which brand this video belongs to, then check it against that brand only."
    else:
        bname, brules, bauto = BRANDS[a.brand]["name"], BRANDS[a.brand]["rules"], ""
    print("٢/٣ Gemini يشوف الفيديو…", file=sys.stderr)
    small = os.path.join(out, "_small.mp4")  # نسخة خفيفة للرفع، الفحص التقني على الأصل
    c = run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf", "scale=720:-2", "-c:v", "libx264", "-crf", "26",
             "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", small])
    fobj = upload(small if c.returncode == 0 else video)
    if os.path.exists(small): os.remove(small)
    ai = ask_gemini(fobj, PROMPT.format(dur=tech.get("duration", 0), brand_name=bname, brand_rules=brules, brand_auto=bauto,
                                        context=a.context or "(none)", tech=json.dumps(tech, ensure_ascii=False)))
    try: http("DELETE", f"{API}/v1beta/{fobj['name']}")
    except Exception: pass
    r = merge(ai, tech)
    brand = a.brand if a.brand != "auto" else r.get("brand_detected", "other")
    r["brand"] = brand
    print("٣/٣ التقرير والكرت…", file=sys.stderr)
    json.dump(r, open(os.path.join(out, "report.json"), "w"), ensure_ascii=False, indent=1)
    write_md(r, os.path.join(out, "report.md"), video)
    write_card(r, os.path.join(out, "card.png"), brand)
    print(open(os.path.join(out, "report.md")).read())
    print(f"\n[files] {out}/report.md  {out}/card.png", file=sys.stderr)


if __name__ == "__main__":
    main()
