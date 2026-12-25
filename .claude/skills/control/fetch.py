#!/usr/bin/env python3
"""يجيب أدوات ومهارات جاسم من كل فروع المستودع، بأحدث نسخة، مع الملفات اللي تعتمد عليها.

  fetch.py --list            كل الأدوات: هني / في فرع ثاني
  fetch.py اسم [اسم ...]     يجيبها (مثال: fetch.py batch_cards ms-j)
ما يكتب فوق شي موجود، وما يسوي commit.
"""
import re, subprocess, sys
from pathlib import Path

def git(*a, check=True):
    r = subprocess.run(["git", *a], capture_output=True, text=True, errors="replace")
    if check and r.returncode:
        sys.exit(f"git {a[0]}: {r.stderr.strip()}")
    return r.stdout

ROOT = Path(git("rev-parse", "--show-toplevel").strip())
KINDS = (".claude/skills/", ".claude/agents/", "tools/")
SKIP = {"README.md", "__pycache__"}

def catalog():
    """المسار -> الفروع اللي فيها."""
    cat = {}
    for ref in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split():
        if ref.endswith("/HEAD"):
            continue
        for path in git("ls-tree", "--name-only", ref, *KINDS).splitlines():
            if Path(path).name not in SKIP:
                cat.setdefault(path, []).append(ref)
    return cat

def newest(path, refs):
    return max(refs, key=lambda r: int(git("log", "-1", "--format=%ct", r, "--", path).strip() or 0))

def restore(path, ref):
    """يجيب الملف ويخلي git يتجاهله محلياً، لأنه نسخة مؤقتة."""
    git("-C", str(ROOT), "restore", f"--source={ref}", "--worktree", "--", ":(literal)" + path)
    exclude = Path(git("rev-parse", "--path-format=absolute", "--git-path", "info/exclude").strip())
    exclude.parent.mkdir(parents=True, exist_ok=True)
    line = "/" + re.sub(r"([\[\]*?])", r"\\\1", path)
    old = exclude.read_text() if exclude.exists() else ""
    if line not in old.splitlines():
        exclude.write_text(old + ("" if old.endswith("\n") or not old else "\n") + line + "\n")

def text_of(path):
    p = ROOT / path
    files = [p] if p.is_file() else [f for f in p.rglob("*") if f.suffix in {".md", ".py", ".sh", ".js", ".mjs", ".html", ".css"}]
    return "\n".join(f.read_text(errors="ignore") for f in files if f.stat().st_size < 400_000)

def deps(path, cat):
    """أدوات ثانية يناديها الملف، سواء بالمسار الكامل أو بالاسم من نفس المجلد."""
    text = text_of(path)
    for other in cat:
        if other == path or not other.startswith("tools/"):
            continue
        name = Path(other).name
        quoted = Path(path).suffix in {".py", ".sh", ".mjs"} and re.search(r"""["'/]""" + re.escape(name) + r"\b", text)
        imported = name.endswith(".py") and re.search(rf"^\s*(?:from|import) {re.escape(name[:-3])}\b", text, re.M)
        if other in text or quoted or imported:
            yield other

ASSET = re.compile(r"""\bjassim/[^\s"'`()<>{}*]+\.(?:ttf|otf|woff2?|png|jpe?g|svg|mp3|wav|mp4)\b""")

def assets(path):
    """خطوط وصور وأصوات يحتاجها القالب من مجلد jassim/ وهي مو هني."""
    for f in sorted(set(ASSET.findall(text_of(path)))):
        if (ROOT / f).exists():
            continue
        refs = [r for r in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split()
                if not r.endswith("/HEAD") and git("ls-tree", "--name-only", r, "--", ":(literal)" + f, check=False).strip()]
        yield f, (newest(":(literal)" + f, refs) if refs else None)

def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        sys.exit(__doc__)
    git("fetch", "-q", "origin", "+refs/heads/*:refs/remotes/origin/*", check=False)   # بلا نت نكمل على اللي عندنا
    cat = catalog()
    if args[0] == "--list":
        for path in sorted(cat):
            print(("هني      " if (ROOT / path).exists() else "نجيبها   ") + path)
        return
    queue, failed = [], False
    for name in args:
        hits = [p for p in cat if name in (p, Path(p).name, Path(p).stem)]
        if not hits:
            near = [p for p in cat if name.lower() in p.lower()]
            print(f"ما لقيت: {name}" + (f" (قريب منها: {', '.join(near[:6])})" if near else ""))
            failed = True
        queue += hits
    seen = set()
    while queue:
        path = queue.pop(0)
        if path in seen:
            continue
        seen.add(path)
        if (ROOT / path).exists():
            print(f"موجودة   {path}")
        else:
            ref = newest(path, cat[path])
            restore(path, ref)
            print(f"وصلت     {path}  <- {ref.split('origin/', 1)[1]}")
        for f, ref in assets(path):
            if ref:
                restore(f, ref)
                print(f"وصلت     {f}")
            else:
                print(f"تنبيه: {path} يذكر ملف مو موجود في أي فرع: {f}")
        queue += deps(path, cat)
    sys.exit(1 if failed else 0)

main()
