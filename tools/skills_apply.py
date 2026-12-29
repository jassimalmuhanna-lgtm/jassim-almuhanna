#!/usr/bin/env python3
"""Apply the skills dashboard to .claude/settings.json.

usage: python3 tools/skills_apply.py [id ...]     ids = every banned item (none = all on)
id prefixes: s- project skill, p- claude.ai plugin, c- connected service
Only entries this script manages are changed; other settings are kept.
"""
import json, pathlib, re, sys

root = pathlib.Path(__file__).resolve().parent.parent
page = (root / "jassim/dashboard/index.html").read_text()
known = set(re.findall(r'\["([spc]-[^"]+)"', page))
banned = set(sys.argv[1:])
if banned - known:
    sys.exit(f"unknown ids: {sorted(banned - known)}")

f = root / ".claude/settings.json"
cfg = json.loads(f.read_text()) if f.exists() else {}
skills = cfg.setdefault("skillOverrides", {})
plugins = cfg.setdefault("enabledPlugins", {})
perms = cfg.setdefault("permissions", {})
deny = perms.setdefault("deny", [])
for i in sorted(known):
    kind, name = i[0], i[2:]
    if kind == "c":
        rule = "mcp__" + name
        if rule in deny:
            deny.remove(rule)
        if i in banned:
            deny.append(rule)
    else:
        target, key, off = (skills, name, "off") if kind == "s" else (plugins, name + "@synced", False)
        target.pop(key, None)
        if i in banned:
            target[key] = off
if not deny:
    del perms["deny"]
for k in ("skillOverrides", "enabledPlugins", "permissions"):
    if not cfg[k]:
        del cfg[k]
f.write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")
print("banned:", sorted(banned) or "none")
