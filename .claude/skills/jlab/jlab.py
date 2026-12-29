#!/usr/bin/env python3
"""شغل JLab متوزع على فروع المستودع. هالسكربت يلقاه ويجيبه بأحدث نسخة.

  jlab.py                 الأعمال كلها: التاريخ والاسم والفرع (الأحدث أول)
  jlab.py status          أحدث نسخة من سجل الشغل status.md من كل الفروع
  jlab.py get اسم [...]   يجيب شغل من jassim/jlab (مثال: jlab.py get istanbul-break)
ما يكتب فوق شي موجود، وما يسوي commit.
"""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

BASE = "jassim/jlab/"
STATUS = ".claude/skills/jlab/status.md"

def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, errors="replace").stdout

ROOT = Path(git("rev-parse", "--show-toplevel").strip())
git("-C", str(ROOT), "fetch", "-q", "origin", "+refs/heads/*:refs/remotes/origin/*")
REFS = [r for r in git("for-each-ref", "--format=%(refname)", "refs/remotes/origin").split() if not r.endswith("/HEAD")]

def when(ref, path):
    return int(git("-C", str(ROOT), "log", "-1", "--format=%ct", ref, "--", path).strip() or 0)

def newest(path, refs):
    return max(((when(r, path), r) for r in refs), default=(0, None))

BOXES = ("reels", "carousels", "clients", "projects", "marketing", "daily", "brand")   # مجلدات فيها أكثر من شغل

def works():
    found = {}                       # name -> {tree hash: ref}
    for ref in REFS:
        out = git("-C", str(ROOT), "ls-tree", ref, BASE, *(BASE + b + "/" for b in BOXES))
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            if path[len(BASE):] not in BOXES:
                found.setdefault(path[len(BASE):], {}).setdefault(meta.split()[2], ref)
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda kv: (*newest(BASE + kv[0], kv[1].values()), kv[0], len(kv[1])), found.items()))
    return sorted(res, reverse=True)

def day(ts):
    import datetime
    return datetime.date.fromtimestamp(ts).isoformat()

args = sys.argv[1:]
if not args:
    for ts, ref, name, versions in works():
        here = "هني" if (ROOT / BASE / name).exists() else "نجيبه"
        note = f"  ({versions} نسخ مختلفة)" if versions > 1 else ""
        print(f"{day(ts)}  {name}  [{here}]  {ref.split('origin/', 1)[1]}{note}")
elif args[0] == "status":
    refs = [r for r in REFS if git("-C", str(ROOT), "ls-tree", r, STATUS)]
    ts, ref = newest(STATUS, refs)
    local = when("HEAD", STATUS)
    if ref is None or local >= ts:
        print("# المصدر: هالمحادثة\n" + (ROOT / STATUS).read_text())
    else:
        print(f"# المصدر: {ref.split('origin/', 1)[1]} ({day(ts)})\n" + git("-C", str(ROOT), "show", f"{ref}:{STATUS}"))
elif args[0] == "get" and args[1:]:
    allw = {w[2]: w for w in works()}
    bad = False
    for name in args[1:]:
        if name not in allw:
            near = [n for n in allw if name.lower() in n.lower()]
            print(f"ما لقيت: {name}" + (f" (قريب: {', '.join(near)})" if near else "")); bad = True
        elif (ROOT / BASE / name).exists():
            print(f"موجود: {BASE + name}")
        else:
            ref = allw[name][1]
            r = subprocess.run(["git", "-C", str(ROOT), "restore", f"--source={ref}", "--worktree", "--", ":(literal)" + BASE + name], capture_output=True, text=True)
            print(f"وصل: {BASE + name}  <- {ref.split('origin/', 1)[1]}" if r.returncode == 0 else f"فشل: {name}: {r.stderr.strip()}")
            bad |= r.returncode != 0
    sys.exit(bad)
else:
    sys.exit(__doc__)
