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

SECRET = re.compile(r"AIza[\w-]{30}|gh[pousr]_\w{20}|github_pat_\w{20}|sk-[\w-]{20}|AKIA\w{16}|BEGIN[A-Z ]* PRIVATE KEY")
HIDDEN = re.compile("[\u202a-\u202e\u2066-\u2069\U000e0000-\U000e007f]")
for f in (root / "plugins/community/skills").rglob("*"):
    if f.is_dir():
        continue
    rel = f.relative_to(root).as_posix()
    if f.suffix != ".md":
        errors.append(f"{rel}: community skills may contain only .md files")
        continue
    text = f.read_text(encoding="utf-8")
    if SECRET.search(text):
        errors.append(f"{rel}: looks like it contains a secret")
    if HIDDEN.search(text):
        errors.append(f"{rel}: contains hidden characters")
for skill in (root / "plugins/community/skills").glob("*"):
    if not (skill / "AUTHOR.md").exists():
        errors.append(f"{skill.name}: AUTHOR.md is missing")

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
