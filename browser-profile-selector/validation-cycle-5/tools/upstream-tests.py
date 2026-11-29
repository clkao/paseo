"""Restore #10944 assertions alongside the current production modules, one file at a time."""
from pathlib import Path
import os
import subprocess as sp
e=Path(__file__).resolve().parents[1]
root=Path("/home/exedev/worktrees/browser-profile-selector")
for name in sp.check_output(["git","show","--name-only","--pretty=","6d2db423d"],cwd=root,text=True).splitlines():
    if not name.endswith(".test.ts"):
        continue
    original=sp.check_output(["git","show","6d2db423d:"+name],cwd=root)
    if (root/name).read_bytes()==original:
        print("identical",name,flush=True)
        continue
    # Relative fixture imports resolve in the original directory. A unique suffix
    # leaves the committed tests present and untouched.
    dest=root/name.replace(".test.ts",".validator-upstream.test.ts")
    pkg=root.joinpath(*Path(name).parts[:2])
    log="upstream-unit/"+name.replace("/","_")
    (e/"upstream-unit").mkdir(exist_ok=True)
    with dest.open("xb") as f:
        f.write(original)
    try:
        res=sp.run([str(e/"tools/run"),log,"upstream-unit","/usr/bin/xvfb-run","-a","../../node_modules/.bin/vitest","run",os.path.relpath(dest,pkg),"--bail=1","--reporter=verbose"],cwd=pkg)
    finally:
        dest.unlink()
    print(res.returncode,name,flush=True)
    if (e/"logs/disk-stop").exists():
        raise SystemExit("disk stop")
