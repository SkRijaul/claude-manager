"""Find and clear leftover temporary files on Windows. No installs, no admin rights.
  python disk_care.py [--builds] [--big] show free space and what could go (changes nothing); --big adds emulators and Gradle, slow
  python disk_care.py clean              delete the "leftovers" list
  python disk_care.py clean --builds     also delete build output of app projects untouched for 30 days
Only kinds of files named in LEFTOVERS are ever deleted, only when nothing changed in them for a while and no program has them
open. Everything else is listed for a person to decide. Settings (optional): disk_care.json in the laptop-health log folder:
{"temp": ["D:/path/tmp"], "projects": ["D:/path/apps"], "keep": ["name"]}"""
import json, os, re, shutil, stat, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def log_folder():
    """the manager's workspace when there is one, else a folder in the user's home"""
    places = [p / "_manager" for p in Path(__file__).resolve().parents] + [Path("<skills-home>/_manager")]
    return next((p / "laptop-health" for p in places if p.is_dir()), Path.home() / ".laptop-health")


LOG = Path(os.environ.get("LAPTOP_GUARD_DIR") or log_folder())
HOME, LOCAL = Path.home(), Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData/Local"))
DAY, NOW = 86400, time.time()
# name pattern (whole name), kind, days without change, what it is
LEFTOVERS = [
    (r"(ldpdf-|fbpost_|photoquiz_|road-)\w{8}", "dir", .5, "PDF and image maker work folders"),
    (r"chk-\w{8}", "empty", .5, "empty check folders"),
    (r"tmp\w{8}", "dir", .5, "Python work folders"),
    (r"flutter_tools\.\w+", "dir", .5, "Flutter work folders"),
    (r"scoped_dir\d+_\d+", "dir", .5, "browser work folders"),
    (r"[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}\.tmp", "file", .5, "browser download leftovers (.tmp)"),
]
SCRATCH = 14   # days before an old Claude scratch folder counts as a leftover
OLD_BUILD = 30


def look(path):
    """bytes, newest change; links and junctions are never followed"""
    total = newest = 0
    todo = [path]
    while todo:
        p = todo.pop()
        try:
            s = os.lstat(p)
            if stat.S_ISDIR(s.st_mode) and not os.path.isjunction(p):
                newest = max(newest, s.st_mtime)
                todo += [e.path for e in os.scandir(p)]
            else:
                total += s.st_size
                newest = max(newest, s.st_mtime)
        except OSError:
            newest = NOW          # cannot be read, so treat it as in use
    return total, newest


def settings():
    f = LOG / "disk_care.json"
    return json.loads(f.read_text(encoding="utf-8-sig")) if f.exists() else {}


def leftovers(cfg):
    keep, found = set(cfg.get("keep", [])), []
    for root in {Path(os.path.realpath(p)) for p in [LOCAL / "Temp", *cfg.get("temp", [])] if os.path.isdir(p)}:
        for e in os.scandir(root):
            if e.name in keep or e.is_symlink() or e.is_junction():
                continue
            for rx, kind, days, what in LEFTOVERS:
                if re.fullmatch(rx, e.name) and e.is_dir() == (kind != "file"):
                    if kind != "empty" or not any(os.scandir(e.path)):
                        found.append((e.path, days, what))
                    break
    scratch = LOCAL / "Temp/claude/s"
    if scratch.is_dir():
        found += [(e.path, SCRATCH, "old Claude scratch folders") for e in os.scandir(scratch) if e.is_dir() and e.name not in keep]
    return found


def builds(cfg):
    """build and .dart_tool folders of projects nobody has touched; skipped when a release package is inside"""
    found = []
    for root in cfg.get("projects", []):
        for app in (p for p in Path(root).iterdir() if (p / "pubspec.yaml").exists() and p.name not in cfg.get("keep", [])):
            source = max((look(str(app / d))[1] for d in ("lib", "android/app/src", "pubspec.yaml") if (app / d).exists()), default=NOW)
            release = [f for f in (app / "build").rglob("*") if f.suffix in (".apk", ".aab") and "debug" not in f.name]
            if NOW - source > OLD_BUILD * DAY and not release:
                found += [(str(app / d), OLD_BUILD, f"build output: {app.name}") for d in ("build", ".dart_tool") if (app / d).is_dir()]
    return found


def measure(items):
    with ThreadPoolExecutor(4) as pool:
        sizes = pool.map(look, [i[0] for i in items])
        return [(p, what, size) for (p, days, what), (size, newest) in zip(items, sizes) if NOW - newest > days * DAY]


def remove(path):
    """rename first: Windows refuses when a program has something open inside, and then nothing is touched"""
    gone = path + ".deleting"
    try:
        os.rename(path, gone)
    except OSError:
        return False
    def unlock(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    try:
        shutil.rmtree(gone, onexc=unlock) if os.path.isdir(gone) else os.remove(gone)
    except OSError:
        pass
    return not os.path.exists(gone)


def show(title, items):
    groups = {}
    for _, what, size in items:
        n, t = groups.get(what, (0, 0))
        groups[what] = n + 1, t + size
    print(f"{title}: {sum(i[2] for i in items) / 2**30:.2f} GB")
    for what, (n, t) in sorted(groups.items(), key=lambda g: -g[1][1]):
        print(f"  {t / 2**20:8.0f} MB  {n:5} x {what}")


def drives():
    return {d: round(shutil.disk_usage(d).free / 2**30, 1) for d in ("C:/", "D:/") if os.path.isdir(d)}


def main():
    cfg, before = settings(), drives()
    print("free GB:", before)
    left = measure(leftovers(cfg))
    old = measure(builds(cfg)) if "--builds" in sys.argv else []
    show("Leftovers", left)
    if old:
        show("Old build output (comes back with the next build)", old)
    if "clean" not in sys.argv:
        for p, what in ((HOME / ".android/avd", "emulator, holds its own apps and data"), (HOME / ".gradle/caches", "Gradle cache, needed for builds")):
            if p.is_dir() and "--big" in sys.argv:
                size, newest = look(str(p))
                print(f"Ask first: {size / 2**30:.1f} GB  {p}  ({what}; last change {(NOW - newest) / DAY:.0f} days ago)")
        return
    done = [i for i in left + old if remove(i[0])]
    freed = sum(i[2] for i in done) / 2**30
    print(f"deleted {len(done)} items, {freed:.2f} GB; {len(left) + len(old) - len(done)} in use and left alone; free GB: {drives()}")
    LOG.mkdir(parents=True, exist_ok=True)
    with open(LOG / "disk-care.log", "a", encoding="utf-8") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M')} {len(done)} items {freed:.2f} GB, before {before}, after {drives()}\n")


if __name__ == "__main__":
    main()
