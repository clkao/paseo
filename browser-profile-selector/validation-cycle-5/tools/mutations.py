"""Run single, reversible production changes against focused committed tests."""
import hashlib
import os
from pathlib import Path
import subprocess as sp
import sys

root = Path("/home/exedev/worktrees/browser-profile-selector")
evidence = Path(__file__).resolve().parents[1]
out = evidence / "mutations"
out.mkdir(exist_ok=True)
app = "packages/app/src/desktop/browser/"
desktop = "packages/desktop/src/features/"
catalog = desktop + "browser-profile-catalog"
data = desktop + "browser-profile"
store = app + "store/state"
profiles = app + "profiles"
agent = app + "automation/handler"
register = desktop + "browser-webviews/index"
popup = desktop + "browser-webviews/window-open"
host = desktop + "browser-proxy/internal/partition"
manager = desktop + "browser-proxy/internal/proxy-manager"
pane = app + "proxy/internal/use-host-browser-proxy"
cases = [
    ("ac1", store, '{ ...browser, isLoading: false, lastError: null }', '{ ...browser, profile: "invalid", isLoading: false, lastError: null }', store, "retains tab phase"),
    ("ac2", catalog, '.concat(group ? workspaceNames : [])', '.concat([])', catalog, "reserves the project"),
    ("ac3", agent, 'localPartition: await profilePartition(profile)', 'localPartition: "persist:paseo-shared-other"', agent, "second workspace"),
    ("ac4", profiles, 'JSON.stringify(["v1", ...parts])', 'JSON.stringify(["v2", ...parts])', profiles, "uses stable"),
    ("ac5", store, 'existing.phase === "pristine"', 'existing.phase !== "locked"', store, "retains tab phase"),
    ("ac6", register, 'isLocalBrowserPartition(partition) ||','(partition === "persist:paseo-browser" && isLocalBrowserPartition(partition)) ||', register, "admits only complete"),
    ("ac7", data, 'name !== "paseo-browser" &&', '!name.startsWith("paseo-project-") && name !== "paseo-browser" &&', data, "opens only on-disk"),
    ("nfc1", catalog, 'name.normalize("NFC").trim()', 'name.trim()', catalog, "canonically equivalent"),
    ("nfc2", profiles, 'name.normalize("NFC").trim()', 'name.trim()', profiles, "qualifies the automatic"),
    ("nfc3", catalog, 'let slug = base;', 'if (siblings.some(row => row.slug === base)) return { ok: false, code: "duplicate" };\n    let slug = base;', catalog, "canonically equivalent"),
    ("route-isolation", manager, 'const pending = entry.configuredProfiles.get(partition);', 'if (entry.profilePartitions.size || entry.configuredProfiles.size) throw new Error("Only one profile supported");\n    const pending = entry.configuredProfiles.get(partition);', manager, "verifies each profile"),
    ("route-pill", pane, 'partition: localPartition,', 'partition: localPartition + "-other",', pane, "switches the fixed profile"),
    ("route-default", host, 'if (localPartition === "persist:paseo-browser") return host;', 'if (localPartition === "persist:paseo-browser") return host + "-default";', host, "produces deterministic"),
    ("route-clear", data, 'name !== "paseo-browser" &&', '!name.includes("-profile-") && name !== "paseo-browser" &&', data, "disk discovery includes closed"),
    ("route-popup", popup, 'session: openerSession,', 'session: null as TSession,', popup, "inherits the opener"),
    ("route-agent", agent, 'ensureResidentBrowserWebview({ browserId, workspaceId, partition, url: normalizedUrl });', 'ensureResidentBrowserWebview({ browserId, workspaceId, partition: partition + "-unused", url: normalizedUrl });', agent, "remote agent browser_new_tab prepares"),
    ("route-wait", pane, 'if (hasPreparedHostPartition(proxyStatusSnapshot)) {', 'if (proxyStatusSnapshot) {', pane, "switches the fixed profile"),
]
for name, module, old, new, test, pattern in cases:
    if len(sys.argv)>1 and name not in sys.argv[1:]:
        continue
    path = root / (module + ".ts")
    original = path.read_bytes()
    assert original == sp.check_output(["git", "show", "HEAD:" + module + ".ts"], cwd=root)
    source = original.decode()
    assert source.count(old) == 1, (name, old)
    pkg = root.joinpath(*Path(module).parts[:2])
    runner = str(evidence / "tools/run")
    test_file = os.path.relpath(root / (test + ".test.ts"), pkg)
    try:
        path.write_text(source.replace(old,new))
        (out / (name+".diff")).write_bytes(sp.check_output(["git","diff","--",path],cwd=root))
        result = sp.run([runner, "mutations/"+name, "mutants",
            "/usr/bin/xvfb-run","-a","../../node_modules/.bin/vitest","run",test_file,
            "-t",pattern,"--bail=1","--reporter=verbose"],cwd=pkg)
    finally:
        path.write_bytes(original)
        assert path.read_bytes() == original
    print(name,"exit",result.returncode,"restored",hashlib.sha256(original).hexdigest(),flush=True)
    if (evidence / "logs/disk-stop").exists():
        sys.exit("disk stop")
