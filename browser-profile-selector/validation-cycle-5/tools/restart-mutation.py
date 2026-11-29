from pathlib import Path
import subprocess as sp
import hashlib
import sys
name = sys.argv[1] if len(sys.argv) > 1 else 'restart-mutation'
e=Path(__file__).resolve().parents[1]
root=Path("/home/exedev/worktrees/browser-profile-selector")
f="packages/app/src/desktop/browser/store/state.ts"
p=root/f
orig=sp.check_output(["git","show","HEAD:"+f],cwd=root)
assert p.read_bytes()==orig
old=b"{ ...browser, isLoading: false, lastError: null }"
new=b'{ ...browser, profile: typeof browser.profile === "object" && browser.profile.slug === "work" ? { ...browser.profile, slug: "work-retired" } : browser.profile, isLoading: false, lastError: null }'
assert orig.count(old)==1
try:
    p.write_bytes(orig.replace(old,new))
    (e/"mutations/ac1-restart.diff").write_bytes(sp.check_output(["git","diff","--",f],cwd=root))
    r=sp.run([str(e/"tools/proxy-run"),name,"env","PASEO_DESKTOP_BROWSER_PROFILES_ONLY=1","PASEO_DESKTOP_BROWSER_E2E_ARTIFACT_DIR="+str(e/name),"npm","run","test:e2e:browser-tabs","--workspace=@getpaseo/desktop"],cwd=root)
finally:
    p.write_bytes(orig)
    assert p.read_bytes()==orig
print("restart mutation exit",r.returncode,"restored SHA256",hashlib.sha256(orig).hexdigest())
