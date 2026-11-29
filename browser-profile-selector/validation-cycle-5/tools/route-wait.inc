    const inspect = expression => evaluateDesktopWindow(inspectorPort,expression);
    const observed = {};
    function record(name, value) {
      observed[name] = value;
      writeJson(path.join(artifactDir,"observations.json"),observed);
      console.log(name,JSON.stringify(value));
    }
    // Hold both real per-profile resolveProxy results at the Electron session boundary.
    const hash = (await import('node:crypto')).createHash;
    const hex = s => hash("sha256").update(s).digest("hex");
    const sid="e2e-remote-host", wid="wks-remote-proxy", pid="project-"+wid;
    const identity = (...parts) => hex(JSON.stringify(["v1",...parts])).slice(0,32);
    const local="persist:paseo-project-"+identity("project",sid,pid)+"-ws-"+identity("workspace",sid,pid,wid);
    const upstream="persist:paseo-browser-host-"+hex(sid).slice(0,16);
    const expectedHost=upstream+"-profile-"+hex(local).slice(0,32);
    await inspect(`
      const s = process.mainModule.require('electron').session.fromPartition(${JSON.stringify(expectedHost)});
      const original = s.resolveProxy.bind(s);
      global.probeChecks = [];
      const held = new Promise(resolve => global.probeRelease = resolve);
      s.resolveProxy = async url => {
        const result = await original(url);
        global.probeChecks.push({url, result});
        await held;
        return result;
      };
      return true;
    `);
    const opened = openNewBrowserTabAndNavigate(page,targetUrl);
    // Keep navigation pending at the hidden picker while the main-process check is held.
    opened.catch(()=>{});
    try {
      await expect.poll(()=>inspect('return global.probeChecks.length'),{timeout:45000}).toBe(2);
      const status = page.getByTestId("browser-proxy-status").and(page.locator(":visible")).first();
      await expect(status).toBeVisible();
      const mounted=()=>page.locator('webview').count();
      expect(await mounted()).toBe(0);
      await delay(400);
      const count=await mounted();
      expect(count).toBe(0);
      record("held",{checks:await inspect('return global.probeChecks'),count,local,upstream,expectedHost});
    } finally {
      await inspect('global.probeRelease(); return true;');
      await opened;
    }
