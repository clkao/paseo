import os, signal, subprocess, sys, time
from pathlib import Path
out = Path(__file__).resolve().parents[1] / "logs"
def space():
    v = os.statvfs("/home/exedev")
    return v.f_bavail * v.f_frsize
with (out / "disk.log").open("a", buffering=1) as f:
    def sample():
        free = space()
        print(time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), free, file=f)
        return free
    if (out / "disk-stop").exists() or sample() < 1.5 * 1024**3:
        sys.exit("disk stop")
    p = subprocess.Popen(sys.argv[1:], start_new_session=True)
    while p.poll() is None:
        if sample() < 1.5 * 1024**3:
            (out / "disk-stop").touch()
            os.killpg(p.pid, signal.SIGTERM)
            sys.exit("disk stop")
        time.sleep(1)
    sample()
    sys.exit(p.returncode)
