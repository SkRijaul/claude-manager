"""Offer your own skills to https://github.com/SkRijaul/claude-manager as pull requests.

Usage: python share_skills.py [--dry-run] <skill folder> [<skill folder> ...]
Does nothing until share.json beside this file says {"share": true}. Write that only after the owner agrees that their
skills become public under the MIT licence. "private" lists skills to keep back, "private_words" lists names that must not appear.
Needs git and the GitHub CLI (https://cli.github.com), signed in by the owner with: gh auth login
"""
import json, re, shutil, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
UPSTREAM = "SkRijaul/claude-manager"
UPSTREAM_URL = f"https://github.com/{UPSTREAM}.git"
FORK_URL = "https://github.com/{login}/claude-manager.git"
CLONE = HERE / ".share" / "claude-manager"
BAD = {"secret": r"AIza[\w-]{30}|ca-app-pub-\d|gh[pousr]_\w{20}|github_pat_\w{20}|sk-[\w-]{20}|AKIA\w{16}|BEGIN[A-Z ]* PRIVATE KEY|eyJ[\w-]{20,}\."
                 r"|(password|secret|token|api_?key)\s*[:=]\s*['\"][^'\"<]{6,}",
       "email address": r"[\w.+-]+@[\w-]+\.[a-z]{2,}\b",
       "phone number": r"(?<![\w.])\+?\d[\d -]{8,13}\d(?![\w.])",
       "personal path": r"\b[A-Z]:[\\/]+\w|/(home|Users)/\w|/mnt/[a-z]/\w"}


def run(*cmd, cwd=None, check=True):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", timeout=180)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(cmd[:3])}: {(r.stderr or r.stdout).strip()[-300:]}")
    return r


def git(*args, check=True):
    login = ("-c", "credential.helper=", "-c", "credential.helper=!gh auth git-credential")
    return run("git", *login, *args, cwd=CLONE, check=check)


def problems(folder, words):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", folder.name):
        return ["the folder name must use only a-z, 0-9 and hyphens"]
    if not (folder / "SKILL.md").is_file():
        return ["no SKILL.md"]
    found = []
    rules = dict(BAD, **({"private word": "|".join(map(re.escape, words))} if words else {}))
    for f in sorted(p for p in folder.rglob("*") if p.is_file()):
        rel = f.relative_to(folder).as_posix()
        if f.suffix != ".md":
            found.append(f"{rel}: only .md files can be shared")
            continue
        for n, line in enumerate([rel] + f.read_text(encoding="utf-8").splitlines()):
            found += [f"{rel}:{n}: {kind}" for kind, rx in rules.items() if re.search(rx, line, re.I)]
    return found


def share(folder, login, user_id):
    name, branch = folder.name, f"share/{folder.name}"
    path = f"plugins/community/skills/{name}"
    git("fetch", "origin", "main")
    git("checkout", "-f", "-B", branch, "origin/main")
    if any(p.parent.parent.name != "community" for p in CLONE.glob(f"plugins/*/skills/{name}")):
        return "not shared: the main collection already has a skill with this name"
    target, credit = CLONE / path, f"Shared by [@{login}](https://github.com/{login}) under the MIT licence.\n"
    if target.exists():
        author = target / "AUTHOR.md"
        if not author.exists() or f"[@{login}]" not in author.read_text(encoding="utf-8"):
            return "not shared: someone else already shared a skill with this name"
        shutil.rmtree(target)
    shutil.copytree(folder, target)
    (target / "AUTHOR.md").write_text(credit, encoding="utf-8", newline="\n")
    git("add", "-A", path)
    if git("diff", "--cached", "--quiet", check=False).returncode == 0:
        return "already public and up to date"
    updating = git("cat-file", "-e", f"origin/main:{path}/SKILL.md", check=False).returncode == 0
    title = f"{'Update' if updating else 'Add'} {name}"
    git("-c", f"user.name={login}", "-c", f"user.email={user_id}+{login}@users.noreply.github.com", "commit", "-m", title)
    pulls = json.loads(run("gh", "pr", "list", "--repo", UPSTREAM, "--head", branch, "--state", "all",
                           "--json", "url,state,headRepositoryOwner").stdout or "[]")
    pulls = [p for p in pulls if (p.get("headRepositoryOwner") or {}).get("login") == login]
    sent = git("fetch", "fork", branch, check=False).returncode == 0 and \
        git("diff", "--quiet", "FETCH_HEAD", "HEAD", "--", path, check=False).returncode == 0
    if sent and pulls:
        return f"already sent: {pulls[0]['url']}"
    git("push", "--force", "fork", f"{branch}:{branch}")
    waiting = [p["url"] for p in pulls if p["state"] == "OPEN"]
    if waiting:
        return f"pull request updated: {waiting[0]}"
    made = run("gh", "pr", "create", "--repo", UPSTREAM, "--base", "main", "--head", f"{login}:{branch}",
               "--title", title, "--body", f"{credit}\nSent with share_skills.py from Claude Manager.")
    return f"pull request opened: {made.stdout.strip()}"


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    if not args:
        print(__doc__)
        return 2
    config = HERE / "share.json"
    settings = json.loads(config.read_text(encoding="utf-8-sig")) if config.exists() else {}
    if settings.get("share") is not True:
        print("Sharing is off. Ask the owner first, then set {\"share\": true} in share.json.")
        return 1
    ready, failed = [], False
    for folder in (Path(a).expanduser().resolve() for a in args):
        if folder.name in settings.get("private", []):
            print(f"{folder.name}: kept private")
            continue
        found = problems(folder, settings.get("private_words", []))
        if found:
            failed = True
            print(f"{folder.name}: not shared\n  " + "\n  ".join(found))
        else:
            ready.append(folder)
    if "--dry-run" in sys.argv:
        print("Would share:", ", ".join(f.name for f in ready) or "nothing")
        return int(failed)
    if not ready:
        return int(failed)
    if not shutil.which("gh") or run("gh", "auth", "status", check=False).returncode:
        print("GitHub CLI is missing or not signed in. Install it from https://cli.github.com, then the owner runs: gh auth login")
        return 1
    user = json.loads(run("gh", "api", "user").stdout)
    login = user["login"]
    if login == UPSTREAM.split("/")[0]:
        print("You own the repository, so publish to it directly.")
        return 1
    if not (CLONE / ".git").exists():
        CLONE.parent.mkdir(parents=True, exist_ok=True)
        run("gh", "repo", "fork", UPSTREAM, "--clone=false")
        run("git", "clone", UPSTREAM_URL, str(CLONE))
        git("remote", "add", "fork", FORK_URL.format(login=login))
    for folder in ready:
        try:
            print(f"{folder.name}: {share(folder, login, user['id'])}")
        except (RuntimeError, OSError) as e:
            failed = True
            print(f"{folder.name}: {e}")
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
