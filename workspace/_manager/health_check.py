"""Skill-manager health check for the skills home (the folder that holds _manager).

Checks every local marketplace and plugin:
  - marketplace.json / plugin.json parse and point at real folders
  - each SKILL.md has frontmatter with name + description, name matches folder
  - Windows paths quoted in SKILL.md / README.md (in `backticks` or "quotes") exist
  - plugins in marketplaces are registered + enabled in ~/.claude/settings.json
  - plugin folders that no marketplace lists (dormant)
Prints a report; exit code 1 if any ERROR. Read-only: it never changes files.
Usage: python health_check.py [--json]
"""
import json, os, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = Path.home() / ".claude" / "settings.json"
SKIP_DIRS = {"node_modules", ".git", "tests", "downloads"}
PATH_RE = re.compile(r'[`"]([A-Za-z]:\\[^`"\n*<>|?]+)[`"]')

_ign = ROOT / "_manager" / "ignore_paths.txt"  # one path per line: example/output paths that need not exist
IGNORE = {l.strip().lower() for l in _ign.read_text(encoding="utf-8").splitlines()
          if l.strip() and not l.startswith("#")} if _ign.exists() else set()

issues = []  # (level, where, message)
def add(level, where, msg): issues.append((level, str(where), msg))

def load_json(p):
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as e:
        add("ERROR", p, f"invalid JSON: {e}")
        return None

def frontmatter(text):
    if not text.startswith("---"):
        return None
    end = text.find("\n---", 3)
    if end < 0:
        return None
    fm = {}
    for line in text[3:end].splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm

def check_paths(file):
    text = file.read_text(encoding="utf-8", errors="replace")
    for m in PATH_RE.finditer(text):
        p = m.group(1).rstrip(".,;: ").replace("\\\\", "\\")
        if "<" in p or "%" in p or "..." in p or p.lower() in IGNORE:
            continue
        if not Path(p).exists():
            add("WARN", file, f"path not found: {p}")

settings = load_json(SETTINGS) if SETTINGS.exists() else {}
settings = settings or {}
known = settings.get("extraKnownMarketplaces", {})
enabled = settings.get("enabledPlugins", {})
listed_plugin_dirs = set()

for mp_file in ROOT.glob("*/.claude-plugin/marketplace.json"):
    mp_root = mp_file.parent.parent
    mp = load_json(mp_file)
    if not mp:
        continue
    mp_name = mp.get("name")
    if mp_name not in known:
        add("WARN", mp_file, f"marketplace '{mp_name}' not registered in settings.json")
    if (mp_root / "README.md").exists():
        check_paths(mp_root / "README.md")
    for pl in mp.get("plugins", []):
        pdir = (mp_root / pl.get("source", "")).resolve()
        listed_plugin_dirs.add(pdir)
        key = f"{pl.get('name')}@{mp_name}"
        if not pdir.is_dir():
            add("ERROR", mp_file, f"plugin source missing: {pdir}")
            continue
        pj = pdir / ".claude-plugin" / "plugin.json"
        meta = load_json(pj) if pj.exists() else add("ERROR", pdir, "no .claude-plugin/plugin.json")
        if meta and meta.get("name") != pl.get("name"):
            add("ERROR", pj, f"name '{meta.get('name')}' != marketplace entry '{pl.get('name')}'")
        if not enabled.get(key):
            add("INFO", key, "plugin not enabled in settings.json")
        if (pdir / ".mcp.json").exists():
            mcp = load_json(pdir / ".mcp.json") or {}
            for name, srv in mcp.get("mcpServers", {}).items():
                cmd = srv.get("command", "")
                if re.match(r"^[A-Za-z]:\\", cmd) and not Path(cmd).exists():
                    add("ERROR", pdir / ".mcp.json", f"MCP '{name}' command missing: {cmd}")
        for sk in sorted((pdir / "skills").glob("*/SKILL.md")):
            text = sk.read_text(encoding="utf-8", errors="replace")
            fm = frontmatter(text)
            if not fm:
                add("ERROR", sk, "missing YAML frontmatter")
                continue
            if not fm.get("description"):
                add("ERROR", sk, "frontmatter has no description")
            if fm.get("name") and fm["name"] != sk.parent.name:
                add("WARN", sk, f"name '{fm['name']}' != folder '{sk.parent.name}'")
            if len(text) > 40000:
                add("WARN", sk, f"large SKILL.md ({len(text)} chars) - consider moving detail to reference files")
            check_paths(sk)

for mp_root in ROOT.glob("*/plugins/*"):
    if mp_root.is_dir() and mp_root.resolve() not in listed_plugin_dirs:
        add("INFO", mp_root, "plugin folder not listed in any marketplace (dormant)")

if "--json" in sys.argv:
    print(json.dumps([dict(level=l, where=w, msg=m) for l, w, m in issues], indent=1))
else:
    order = {"ERROR": 0, "WARN": 1, "INFO": 2}
    for l, w, m in sorted(issues, key=lambda i: order[i[0]]):
        print(f"[{l}] {w}: {m}")
    n = sum(1 for i in issues if i[0] == "ERROR")
    print(f"\n{n} error(s), {sum(1 for i in issues if i[0]=='WARN')} warning(s), {sum(1 for i in issues if i[0]=='INFO')} info")
sys.exit(1 if any(i[0] == "ERROR" for i in issues) else 0)
