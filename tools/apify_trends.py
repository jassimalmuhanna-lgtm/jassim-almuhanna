#!/usr/bin/env python3
"""apify_trends.py: يجيب أعلى الريلز في مجالنا من انستا وتيك توك عن طريق Apify،
ويطلعها في ملف md للزتني وسمير (رابط، مشاهدات، تفاعل، الهوك).

المفتاح:
- يقرا التوكن من متغير البيئة APIFY_TOKEN (لا تحطه في أي ملف).
- إذا ما في متغير، يرسل الطلب بدون توكن (على أساس البروكسي يحقنه لـ api.apify.com).
- الهوست اللي لازم ينفتح: api.apify.com بس.

التكلفة (الخطة المجانية فيها ٥ دولار رصيد بالشهر):
- كل Actor يحاسب على عدد النتايج تقريباً ١.٧–٢.٣ دولار لكل ١٠٠٠ نتيجة.
- السكربت يحط سقف maxItems لكل طلب، والافتراضي ٣٠ نتيجة لكل منصة = سنتات بس.
- جرب أول بـ --dry-run عشان تشوف وش بيرسل بدون ما يصرف شي.

أمثلة:
  python3 tools/apify_trends.py "إعلانات البحرين" "مطاعم البحرين" "مشاريع منزلية" --dry-run
  python3 tools/apify_trends.py "مطاعم البحرين" --platform ig --limit 20
  python3 tools/apify_trends.py --from-json raw.json --platform tt   # بدون نت، من ملف محفوظ
"""
import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://api.apify.com/v2"
ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / "jassim" / "jlab" / "trends"

# الـ Actors الرسمية/المشهورة في متجر Apify
ACTORS = {
    "ig": "apify~instagram-hashtag-scraper",   # هاشتاقات انستا (بوستات وريلز)
    "tt": "clockworks~tiktok-scraper",         # تيك توك (هاشتاقات وبحث)
}


def to_hashtag(term: str) -> str:
    """«مطاعم البحرين» -> «مطاعم_البحرين» (بدون #)."""
    t = term.strip().lstrip("#")
    return re.sub(r"\s+", "_", t)


def build_input(platform: str, terms, limit: int) -> dict:
    tags = [to_hashtag(t) for t in terms]
    per = max(1, limit // max(1, len(tags)))
    if platform == "ig":
        return {"hashtags": tags, "resultsLimit": per, "resultsType": "reels"}
    return {
        "hashtags": tags,
        "resultsPerPage": per,
        "shouldDownloadVideos": False,
        "shouldDownloadCovers": False,
        "shouldDownloadSubtitles": False,
    }


def run_actor(actor: str, payload: dict, max_items: int, timeout: int) -> list:
    qs = urllib.parse.urlencode({"timeout": timeout, "maxItems": max_items, "clean": "true"})
    url = f"{API}/acts/{actor}/run-sync-get-dataset-items?{qs}"
    headers = {"Content-Type": "application/json"}
    token = os.environ.get("APIFY_TOKEN", "").strip()
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout + 30) as r:
            return json.loads(r.read().decode() or "[]")
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:400]
        msg = {401: "التوكن ناقص أو غلط (APIFY_TOKEN أو البروكسي).",
               402: "الرصيد المجاني خلص لهالشهر.",
               403: "ممنوع: يمكن الـ Actor يبي اشتراك أو التوكن ما عنده صلاحية.",
               408: "الطلب طول؛ قلل --limit أو الكلمات."}.get(e.code, "")
        sys.exit(f"خطأ من Apify {e.code}: {msg}\n{body}")
    except urllib.error.URLError as e:
        sys.exit(f"ما قدرنا نوصل api.apify.com ({e.reason}). لازم الهوست ينفتح في إعدادات الشبكة.")


def _num(*vals) -> int:
    for v in vals:
        if isinstance(v, (int, float)) and v >= 0:
            return int(v)
    return 0


def normalize(platform: str, item: dict):
    if platform == "ig":
        is_video = item.get("type") == "Video" or item.get("productType") == "clips" or item.get("videoUrl")
        if not is_video:
            return None
        views = _num(item.get("videoPlayCount"), item.get("videoViewCount"), item.get("igPlayCount"))
        likes = _num(item.get("likesCount"))
        comments = _num(item.get("commentsCount"))
        shares = 0
        url = item.get("url") or (f"https://www.instagram.com/reel/{item['shortCode']}/" if item.get("shortCode") else "")
        author = item.get("ownerUsername", "")
        caption = item.get("caption") or ""
        when = item.get("timestamp", "")
    else:
        views = _num(item.get("playCount"))
        likes = _num(item.get("diggCount"))
        comments = _num(item.get("commentCount"))
        shares = _num(item.get("shareCount"))
        url = item.get("webVideoUrl") or ""
        author = (item.get("authorMeta") or {}).get("name", "")
        caption = item.get("text") or ""
        when = item.get("createTimeISO") or ""
    if not url:
        return None
    eng = likes + comments + shares
    rate = (eng / views * 100) if views else 0.0
    first_line = next((ln.strip() for ln in caption.splitlines() if ln.strip()), "")
    hook = first_line[:140] + ("…" if len(first_line) > 140 else "")
    return {
        "platform": "انستا" if platform == "ig" else "تيك توك",
        "url": url, "author": author, "views": views, "likes": likes,
        "comments": comments, "shares": shares, "eng": eng, "rate": rate,
        "hook": hook.replace("|", "／"), "date": str(when)[:10],
    }


def fmt(n: int) -> str:
    if n >= 1_000_000:
        return f"{n/1_000_000:.1f}M"
    if n >= 1_000:
        return f"{n/1_000:.1f}K"
    return str(n)


def write_md(rows, terms, out: Path, top: int):
    rows = sorted(rows, key=lambda r: (r["views"], r["eng"]), reverse=True)[:top]
    today = dt.date.today().isoformat()
    lines = [
        f"# أعلى الريلز: {'، '.join(terms)}",
        "",
        f"- التاريخ: {today}",
        f"- عدد النتايج: {len(rows)} (مرتبة بالمشاهدات)",
        "- **التفاعل** = لايك + كومنت + شير، و**النسبة** = التفاعل ÷ المشاهدات.",
        "",
        "| # | المنصة | الحساب | المشاهدات | التفاعل | النسبة | الهوك (أول سطر) | الرابط |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['platform']} | @{r['author']} | {fmt(r['views'])} | {fmt(r['eng'])} | "
                     f"{r['rate']:.1f}% | {r['hook'] or '—'} | [افتح]({r['url']}) |")
    lines += ["", "## للزتني",
              "- خذي أعلى ٥ هوكات، وشوفي وش يتكرر (سؤال؟ رقم؟ قبل وبعد؟).",
              "- النسبة العالية مع مشاهدات قليلة = فكرة تنفع بس ما انتشرت، تستاهل نجربها.", ""]
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(lines), encoding="utf-8")
    return out


def main():
    ap = argparse.ArgumentParser(description="أعلى الريلز من Apify -> ملف md")
    ap.add_argument("terms", nargs="*", help="هاشتاقات أو كلمات (المسافة تصير _)")
    ap.add_argument("--platform", choices=["ig", "tt", "both"], default="both")
    ap.add_argument("--limit", type=int, default=30, help="سقف النتايج لكل منصة (= سقف الصرف)")
    ap.add_argument("--top", type=int, default=15, help="كم ريل يطلع في التقرير")
    ap.add_argument("--timeout", type=int, default=240, help="ثواني لكل طلب (أقصى شي ٣٠٠)")
    ap.add_argument("--out", type=Path, help="مسار ملف md")
    ap.add_argument("--dry-run", action="store_true", help="يطبع الطلب بس، ما يتصل ولا يصرف")
    ap.add_argument("--from-json", type=Path, help="يقرا نتايج محفوظة بدل ما يتصل")
    a = ap.parse_args()

    if not a.terms and not a.from_json:
        ap.error("عطني كلمة أو هاشتاق وحد على الأقل")
    terms = a.terms or [a.from_json.stem]
    platforms = ["ig", "tt"] if a.platform == "both" else [a.platform]
    stamp = dt.date.today().isoformat()
    out = a.out or OUT_DIR / f"{stamp}-apify.md"

    rows = []
    for p in platforms:
        payload = build_input(p, terms, a.limit)
        if a.dry_run:
            print(f"[{p}] POST {API}/acts/{ACTORS[p]}/run-sync-get-dataset-items?maxItems={a.limit}")
            print(json.dumps(payload, ensure_ascii=False, indent=2))
            continue
        if a.from_json:
            items = json.loads(a.from_json.read_text(encoding="utf-8"))
        else:
            print(f"[{p}] يشغل {ACTORS[p]} ...", file=sys.stderr)
            items = run_actor(ACTORS[p], payload, a.limit, min(a.timeout, 300))
            raw = out.with_name(out.stem + f"-{p}-raw.json")
            raw.parent.mkdir(parents=True, exist_ok=True)
            raw.write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
        rows += [r for r in (normalize(p, it) for it in items) if r]

    if a.dry_run:
        print("\n(تجربة بس: ما انرسل شي ولا انصرف رصيد)")
        return
    path = write_md(rows, terms, out, a.top)
    print(f"تم: {path} ({min(len(rows), a.top)} ريل)")


if __name__ == "__main__":
    main()
