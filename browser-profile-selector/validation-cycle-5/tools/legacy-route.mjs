// Instrument only the committed test fixture, keeping candidate application sources intact.
import { registerHooks } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { readFileSync } from 'node:fs';
const dir = resolve('packages/desktop/e2e');
const runner = pathToFileURL(resolve(dir, 'browser-proxy.e2e.mjs')).href;
const tabs = readFileSync(resolve(dir,'browser-tabs.e2e.mjs'),'utf8');
const snippet = (name) => readFileSync(new URL(name,import.meta.url),'utf8');
function between(source,start,end) {
  const a = source.indexOf(start), b = source.indexOf(end,a);
  if (a < 0 || b < 0) throw new Error('Missing fixture anchor '+start);
  return source.slice(a,b);
}
const helpers = [
  between(tabs,'import { experimental_createMCPClient','import { chromium'),
  between(tabs,'function mcpPayload','async function openBrowserWorkspace'),
  between(tabs,'async function createCallerAgent','async function readGuest('),
  between(tabs,'async function evaluateDesktopWindow','async function setWindowHidden'),
].join('\n');
registerHooks({load(url,ctx,next){
  const item=next(url,ctx);
  if (url!==runner) return item;
  let source=Buffer.from(item.source).toString();
  const legacyLauncher=between(source,'  // Click the visible workspace','  if (!unavailable)');
  const selectorJourney=readFileSync(resolve(dir,'browser-profiles.electron.mjs'),'utf8');
  const currentLauncher=between(selectorJourney,'    const launcher =','    await expect(picker())');
  for(const [from,to] of [
    [legacyLauncher,currentLauncher],
    ['    await openNewBrowserTabAndNavigate(page, targetUrl, { profile: "default" });','    const bytesBeforeDefault=secondaryTunnelConn.serverToClientBytes;\n    await openNewBrowserTabAndNavigate(page, targetUrl, { profile: "default" });'],
    ['    const upstreamPartition = hostGuest.partition.split("-profile-")[0];','    const upstreamPartition = hostGuest.partition.split("-profile-")[0]; expect(upstreamPartition).toBe(upstream);'],
    ['    await page.evaluate(() => window.paseoDesktop.browser.clearProfile());', '    expect(secondaryTunnelConn.serverToClientBytes).toBeGreaterThan(bytesBeforeDefault);\n    record("separate", {bytesBeforeDefault,host:await readGuestState(page,{exactPartition:hostGuest.partition}), sharedDefault:await readGuestState(page,{exactPartition:upstreamPartition}), bytes:secondaryTunnelConn});\n    await page.evaluate(() => window.paseoDesktop.browser.clearProfile());'],
    ['    // 3. Old daemon without features.networkTunnel', '    record("afterClear", await Promise.all([upstreamPartition,hostGuest.partition].map(exactPartition=>readGuestState(page,{exactPartition}))));\n    // 3. Old daemon without features.networkTunnel'],
    ['    console.log(\n      JSON.stringify(', '    if(observed.agentError || observed.popupError) throw new Error("Supplemental remote checks failed; see observations.json");\n    console.log(\n      JSON.stringify('],
    ['  } finally {\n    await browser?.close()', '  } catch (error) {\n    const activePage=browser?.contexts()[0]?.pages()?.find(p=>p.url().includes("localhost:")); if(activePage){ await activePage.screenshot({path:path.join(artifactDir,"failure.png")}).catch(()=>{}); fs.writeFileSync(path.join(artifactDir,"failure.txt"),await activePage.locator("body").innerText().catch(()=> "")); } throw error;\n  } finally {\n    await browser?.close()'],
    ['const scriptDir =', helpers+'\nconst scriptDir ='],
    ['await expect(picker).toBeVisible();','await expect(picker).toBeVisible({timeout:60000});'],
    ['mcp: { enabled: false, injectIntoAgents: false', 'mcp: { enabled: true, injectIntoAgents: true'],
    ['    const desktopArgs = [','    const inspectorPort = await reservePort();\n    const desktopArgs = ['],
    ['      devRunner,','      devRunner,\n      "--inspect=127.0.0.1:" + inspectorPort,'],
    ['    await openNewBrowserTabAndNavigate(page, targetUrl);','    await expect.poll(() => readGuestState(page,{exactPartition:expectedHost})).toMatchObject({heading:"Proxied HTTP OK"});'],
    ['    await remoteWsButton.click();','    await remoteWsButton.click();\n'+snippet('route-wait.inc')],
    ['    await page.screenshot({ path: path.join(artifactDir, "01-proxied-host-loaded.png") });',snippet('route-popup-agent.inc')+'\n    await page.screenshot({ path: path.join(artifactDir, "01-proxied-host-loaded.png") });'],
  ]) {
    if (source.split(from).length !== 2) throw new Error('Ambiguous fixture anchor '+from);
    source=source.replace(from,()=>to);
  }
  const clearAt='    await page.evaluate(() => window.paseoDesktop.browser.clearProfile());';
  source=source.replace(clearAt,()=>snippet('legacy-route.inc')+'\n'+clearAt);
  return {...item,source};
}});
await import(runner);
