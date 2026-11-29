"""Render a compact summary from the raw, single-file Vitest commands."""
import re
from pathlib import Path
e=Path(__file__).resolve().parents[1]
def read(p):
    return re.sub(r'\x1b\[[0-9;]*[a-zA-Z]','',p.read_text(errors='replace'))
def table(paths):
    rows=[]; passes=0; fails=0
    for p in sorted(paths):
        s=read(p); c=re.search(r'^command=(.+)$',s,re.M).group(1)
        test=re.search(r'(\S+\.test\.tsx?)(?: |$)',c).group(1)
        pkg=re.search(r'cwd=.*/packages/(\S+)',s).group(1)
        counts=re.search(r'^\s*Tests\s+([^\n]+)',s,re.M)
        rc=re.search(r'^exit=(\d+)$',s,re.M).group(1)
        counts=counts.group(1).strip() if counts else 'suite failed before assertions'
        if m:=re.search(r'(\d+) passed',counts): passes+=int(m.group(1))
        if rc!='0': fails+=1
        counts=counts.replace(" | ", ", ")
        rows.append(f'| {pkg} | `{test}` | {counts} | {rc} | [Output]({p.relative_to(e)}) |')
    return (f'{passes} tests passed in {len(rows)} file invocations. {fails} invocations exited nonzero.\n\n'
        +'| Workspace | Test file | Vitest output | Exit | Command and log |\n| --- | --- | --- | --- | --- |\n'+'\n'.join(rows)+'\n')
text='# Single-file contracts\n\n## Pinned candidate\n\n'+table((e/'logs').glob('*test.ts*.log'))
text+='\n## Original upstream assertions\n\nByte-identical #10944 files were run in the candidate table. For changed files, the original blob was loaded alongside the candidate modules, with the temporary copy removed after each invocation. [File mapping](logs/upstream-unit.log)\n\n'+table((e/'upstream-unit').glob('*.log'))
(e/'TESTS.md').write_text(text)
