"""Read a live validation Electron window over its fixture-only loopback CDP socket."""
import glob, os, pathlib, re, subprocess, sys
name=sys.argv[1]; e=pathlib.Path(__file__).resolve().parents[1]; s=pathlib.Path('/tmp/profile-val5-current').read_text().strip()
for d in glob.glob('/proc/[0-9]*'):
    try:
        cmd=(pathlib.Path(d)/'cmdline').read_bytes().replace(bytes(1),b" ").split()
        if not cmd or not cmd[0].endswith(b'/electron') or not any(x.startswith(f'--user-data-dir={s}/{name}/tmp/'.encode()) for x in cmd): continue
        port=re.findall(r'DevTools listening on ws://127.0.0.1:(\d+)',(e/name/'desktop.log').read_text())[-1]
    except (OSError, StopIteration): continue
    script=r"""const {chromium}=require('playwright');(async()=>{const b=await chromium.connectOverCDP('http://127.0.0.1:'+process.argv[1]);for(const p of b.contexts()[0].pages()){console.log(p.url());if(!/^http:\/\/localhost:/.test(p.url()))continue;console.log((await p.locator('body').innerText({timeout:3000})).slice(-6500));await p.screenshot({path:process.argv[2],timeout:5000});}await b.close()})().catch(e=>{console.error(e);process.exitCode=1});"""
    subprocess.run(['sudo','-n','nsenter','--target',d.split('/')[-1],'--net','/usr/bin/setpriv','--reuid=exedev','--regid=exedev','--init-groups','env','-i','PATH=/home/exedev/.local/bin:/usr/bin:/bin',f'HOME={s}/{name}/home','node','-e',script,port,str(e/name/'observer.png')],timeout=14,check=True)
    break
else:
    sys.exit("fixture not running")
