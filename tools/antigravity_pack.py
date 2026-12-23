#!/usr/bin/env python3
"""Build a ready-to-open Google Antigravity folder (zip) from our skills and rules.

Usage: python3 tools/antigravity_pack.py OUT_DIR
Layout: .agents/skills/<name>/SKILL.md + AGENTS.md. Skills added to the Claude account
(not in this public repo) are included only in the zip; do not commit the output.
"""
import json, re, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SYNCED = Path.home() / ".claude/plugins/synced"
ACCOUNT_SKILLS = """arabic-voiceover-free video-sfx-toolkit khaleeji-voiceover magic-ui
hyperframes-lite frontend-design handoff grill-me find-skills kookh-roza-instagram-designer
insta-me reels-rhythm-script animated-video-cover caveman omniout""".split()

PREFACE = """# قواعد Antigravity (اقرأها أول)
- رد دايماً باللهجة الخليجية، قصير، وخطوة وحدة كل مرة.
- مهاراتنا في `.agents/skills/`. قبل أي شغلة شوف المهارة المناسبة واقرأ `SKILL.md` مالها وامش عليها.
- عندي شغلين، لا تخلطهم: **كوخ روزا** (تركوازي وخوخي ونعناعي، للأمهات) و**شغلي الشخصي JLab / جاسم المهنا** (كحلي وبرتقالي، سريع وحماسي). إذا مو واضح اسألني.
- وين ما ينكتب "Claude" تحت، المقصود أنت. وإذا مهارة تذكر أداة مو عندك، قول لي واستخدم بديل مجاني.
- سكربتات Gemini تبي `GEMINI_API_KEY` في إعدادات الجهاز. لا تطلب مني ألصقه في الشات.

"""

def adapt(text):
    text = text.replace("jassim/jlab/mr-j/mr-j-sheet.jpg", ".agents/skills/mr-j/mr-j-sheet.jpg")
    return text.replace(".claude/skills/", ".agents/skills/").replace("AskUserQuestion", "multiple-choice questions")

out = Path(sys.argv[1]).resolve() / "jassim-antigravity"
if out.exists():
    sys.exit(f"{out} already exists; remove it first")
skills = out / ".agents/skills"
skills.mkdir(parents=True)

sources = {p.parent.name: p.parent for p in (REPO / ".claude/skills").glob("*/SKILL.md")}
found = {p.parent.name: p.parent for p in SYNCED.glob("*/*/skills/*/SKILL.md")}
for name in ACCOUNT_SKILLS:
    if name in found:
        sources.setdefault(name, found[name])
    else:
        print("MISSING account skill:", name)

for name, src in sorted(sources.items()):
    dst = skills / name
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__", "node_modules"))
    licence = src.parent.parent / "LICENSE"
    if name in ACCOUNT_SKILLS and licence.exists():
        shutil.copy(licence, dst / "LICENSE")
    for f in dst.rglob("*.md"):
        f.write_text(adapt(f.read_text("utf-8")), "utf-8")
    # Quote plain descriptions: a ": " inside one breaks strict YAML readers.
    md = dst / "SKILL.md"
    md.write_text(re.sub(r"^description: (?![\"'|>])(.+)$", lambda m: "description: " + json.dumps(m[1].strip(), ensure_ascii=False),
                         md.read_text("utf-8"), count=1, flags=re.M), "utf-8")
    head = re.match(r"---\n(.*?)\n---", (dst / "SKILL.md").read_text("utf-8"), re.S)
    if not head or "name:" not in head[1] or "description:" not in head[1]:
        sys.exit(f"bad frontmatter: {name}")

(out / "AGENTS.md").write_text(PREFACE + adapt((REPO / "CLAUDE.md").read_text("utf-8")), "utf-8")
(out / "tools").mkdir()
shutil.copy(REPO / "tools/gemini_flash.sh", out / "tools/")
shutil.copytree(REPO / "kookh-roza", out / "kookh-roza")
print(len(sources), "skills:", *sorted(sources))
print(shutil.make_archive(str(out), "zip", out.parent, out.name))
