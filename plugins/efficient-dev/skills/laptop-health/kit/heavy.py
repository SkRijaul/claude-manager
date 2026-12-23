"""Run one heavy job at a time, at low priority, so the laptop stays usable.
  python heavy.py [--mem 90] [--wait 540] -- <command ...>
Waits until no other heavy job runs and memory use is below --mem percent, then runs the command below normal priority.
Gives up after --wait seconds with exit code 75 and says what is in the way; nothing has been started then."""
import ctypes, json, os, subprocess, sys, time
from pathlib import Path

def log_folder():
    """the manager's workspace when there is one, else a folder in the user's home"""
    places = [p / "_manager" for p in Path(__file__).resolve().parents] + [Path("<skills-home>/_manager")]
    return next((p / "laptop-health" for p in places if p.is_dir()), Path.home() / ".laptop-health")


LOCK = Path(os.environ.get("LAPTOP_GUARD_DIR") or log_folder()) / "heavy.lock"


class Memory(ctypes.Structure):
    _fields_ = [("n", ctypes.c_ulong), ("load", ctypes.c_ulong)] + [(f"x{i}", ctypes.c_ulonglong) for i in range(7)]


def memory():
    m = Memory()
    m.n = ctypes.sizeof(m)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.load


def alive(pid):
    k = ctypes.windll.kernel32
    k.OpenProcess.restype = ctypes.c_void_p
    h = k.OpenProcess(0x00100000, False, pid)     # permission to wait on it only
    if not h:
        return False
    running = k.WaitForSingleObject(ctypes.c_void_p(h), 0) == 0x102
    k.CloseHandle(ctypes.c_void_p(h))
    return running


def take(command):
    """returns None when the turn is ours, else the job that holds it"""
    LOCK.parent.mkdir(parents=True, exist_ok=True)
    try:
        with open(LOCK, "x", encoding="utf-8") as f:
            json.dump({"pid": os.getpid(), "job": command[:80]}, f)
        return None
    except FileExistsError:
        try:
            held = json.loads(LOCK.read_text(encoding="utf-8"))
            if alive(held["pid"]):
                return held["job"]
        except (OSError, ValueError, KeyError):
            if time.time() - LOCK.stat().st_mtime < 5:
                return "a job that is just starting"
        LOCK.unlink(missing_ok=True)
        return take(command)


def main():
    if "--" not in sys.argv:
        sys.exit(__doc__)
    cut = sys.argv.index("--")
    opts, cmd = sys.argv[1:cut], sys.argv[cut + 1:]
    get = lambda name, default: float(opts[opts.index(name) + 1]) if name in opts else default
    limit, end = get("--mem", 90), time.time() + get("--wait", 540)
    line, said = subprocess.list2cmdline(cmd), None
    while True:
        other = take(line)
        why = f"another heavy job is running: {other}" if other else None
        if not why and memory() >= limit:
            why = f"memory is {memory()}% full"
            LOCK.unlink(missing_ok=True)
        if not why:
            break
        if time.time() > end:
            print("NOT STARTED:", why, flush=True)
            sys.exit(75)
        if why.split(":")[0][:12] != said:
            said = why.split(":")[0][:12]
            print("waiting:", why, flush=True)
        time.sleep(5)
    try:
        code = subprocess.run(cmd if len(cmd) > 1 else cmd[0], shell=len(cmd) == 1, creationflags=0x4000).returncode   # below normal, children too
    finally:
        LOCK.unlink(missing_ok=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
