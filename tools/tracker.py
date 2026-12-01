#!/usr/bin/env python3
"""لوحة طلبات بسيطة: ملف CSV واحد + صفحة board.md تنقرا من الآيفون (GitHub). مجاني، بدون نت.

الملفات: jassim/jlab/tracker/orders.csv (البيانات) و jassim/jlab/tracker/board.md (اللوحة).
الحالات: جديد ← شغال ← مراجعة ← تسليم ← خلص.

أمثلة:
  python3 tools/tracker.py add "موشن لوقو" --client "مخبز الريف" --phone 3xxxxxxx --due 2026-12-05 --brand jlab
  python3 tools/tracker.py move 3 شغال
  python3 tools/tracker.py note 3 "يبي اللون أغمق"
  python3 tools/tracker.py list            (يطلع كل شي مو خالص)
  python3 tools/tracker.py list --all
كل أمر يحدّث board.md أوتوماتيك. --brand: jlab أو roza أو jassim.
"""
import argparse, csv, datetime, os, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "jassim", "jlab", "tracker")
CSV = os.path.join(ROOT, "orders.csv")
BOARD = os.path.join(ROOT, "board.md")
FIELDS = ["id", "تاريخ", "الشغلة", "الزبون", "الرقم", "البراند", "التسليم", "الحالة", "ملاحظات"]
STATES = ["جديد", "شغال", "مراجعة", "تسليم", "خلص"]


def load():
    if not os.path.exists(CSV):
        return []
    with open(CSV, encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def save(rows):
    os.makedirs(ROOT, exist_ok=True)
    with open(CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, FIELDS)
        w.writeheader()
        w.writerows(rows)
    today = datetime.date.today().isoformat()
    out = [f"# لوحة الطلبات (آخر تحديث {today})", ""]
    for st in STATES[:-1]:
        items = [r for r in rows if r["الحالة"] == st]
        out.append(f"## {st} ({len(items)})")
        for r in sorted(items, key=lambda r: r["التسليم"] or "9999"):
            late = " **متأخر!**" if r["التسليم"] and r["التسليم"] < today else ""
            out.append(f"- **#{r['id']} {r['الشغلة']}**: {r['الزبون'] or '-'} | تسليم {r['التسليم'] or '-'}{late}"
                       + (f" | {r['ملاحظات']}" if r["ملاحظات"] else ""))
        out.append("")
    done = [r for r in rows if r["الحالة"] == "خلص"]
    out.append(f"## خلص ({len(done)})")
    for r in done[-10:]:
        out.append(f"- #{r['id']} {r['الشغلة']}: {r['الزبون'] or '-'}")
    with open(BOARD, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")


def find(rows, i):
    for r in rows:
        if r["id"] == str(i):
            return r
    sys.exit(f"ما لقيت رقم {i}")


def main():
    p = argparse.ArgumentParser()
    sp = p.add_subparsers(dest="cmd", required=True)
    a = sp.add_parser("add"); a.add_argument("task"); a.add_argument("--client", default="")
    a.add_argument("--phone", default=""); a.add_argument("--due", default="")
    a.add_argument("--brand", default="jlab"); a.add_argument("--note", default="")
    m = sp.add_parser("move"); m.add_argument("id"); m.add_argument("state", choices=STATES)
    n = sp.add_parser("note"); n.add_argument("id"); n.add_argument("text")
    l = sp.add_parser("list"); l.add_argument("--all", action="store_true")
    args = p.parse_args()
    rows = load()
    if args.cmd == "add":
        nid = max([int(r["id"]) for r in rows] + [0]) + 1
        rows.append({"id": str(nid), "تاريخ": datetime.date.today().isoformat(), "الشغلة": args.task,
                     "الزبون": args.client, "الرقم": args.phone, "البراند": args.brand,
                     "التسليم": args.due, "الحالة": "جديد", "ملاحظات": args.note})
        print(f"انضاف #{nid}")
    elif args.cmd == "move":
        find(rows, args.id)["الحالة"] = args.state
        print(f"#{args.id} صار {args.state}")
    elif args.cmd == "note":
        r = find(rows, args.id)
        r["ملاحظات"] = (r["ملاحظات"] + " / " if r["ملاحظات"] else "") + args.text
    elif args.cmd == "list":
        for r in rows:
            if args.all or r["الحالة"] != "خلص":
                print(f"#{r['id']} [{r['الحالة']}] {r['الشغلة']} | {r['الزبون']} | {r['التسليم']}")
        return
    save(rows)


if __name__ == "__main__":
    main()
