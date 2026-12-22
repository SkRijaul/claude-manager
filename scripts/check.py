"""Check manifests, skill frontmatter, relative links and Python syntax."""
import json, re, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
errors = []

market = json.loads((root / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
for plugin in market["plugins"]:
    folder = root / plugin["source"]
    meta = json.loads((folder / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    if meta["name"] != plugin["name"]:
        errors.append(f"{folder.name}: plugin.json and marketplace.json names differ")
    for skill in sorted(folder.glob("skills/*")):
        doc = skill / "SKILL.md"
        front = re.match(r"---\n(.*?)\n---\n", doc.read_text(encoding="utf-8"), re.S) if doc.exists() else None
        if not front:
            errors.append(f"{skill.name}: SKILL.md or its frontmatter is missing")
            continue
        name = re.search(r"^name: *(.+)$", front[1], re.M)
        if not name or name[1].strip() != skill.name:
            errors.append(f"{skill.name}: name does not match the folder")
        if not re.search(r"^description: *\S", front[1], re.M):
            errors.append(f"{skill.name}: no description")

for doc in root.rglob("*.md"):
    for link in re.findall(r"\]\(([^)#\s]+)", doc.read_text(encoding="utf-8")):
        if "://" not in link and not (doc.parent / link).exists():
            errors.append(f"{doc.relative_to(root)}: broken link {link}")

for script in root.rglob("*.py"):
    try:
        compile(script.read_text(encoding="utf-8"), str(script), "exec")
    except SyntaxError as e:
        errors.append(f"{script.relative_to(root)}: {e}")

print("\n".join(errors) or "ok")
sys.exit(bool(errors))
