    expect(hostGuest.partition).toBe(expectedHost);
    try {
    const popupUrl=targetUrl+"?profile-popup";
    const view=page.locator('webview[data-paseo-browser-id="'+hostGuest.browserId+'"]');
    await view.evaluate((v,url)=>v.executeJavaScript('Boolean(window.open('+JSON.stringify(url)+',"probe-child","width=320"))',true),popupUrl);
    const popupExpr = `
      const e=process.mainModule.require('electron');
      const wc=e.webContents.getAllWebContents().find(w=>w.getURL()===${JSON.stringify(popupUrl)});
      if (!wc) return null;
      const same=wc.session===e.session.fromPartition(${JSON.stringify(expectedHost)});
      return wc.executeJavaScript("({cookie:document.cookie,marker:localStorage.getItem('partition_marker'),ws:document.getElementById('ws-result')?.textContent})").then(v=>({...v,same,id:wc.id}));
    `;
    await expect.poll(()=>inspect(popupExpr),{timeout:15000}).toMatchObject({same:true,cookie:"account=Alice",marker:"from-host-partition",ws:"WS_OK:ack:hello-tunnel"});
    const popup=await inspect(popupExpr);
    record("popup",popup);
    await inspect("process.mainModule.require('electron').BrowserWindow.fromWebContents(process.mainModule.require('electron').webContents.fromId("+popup.id+")).close(); return true;");
    } catch(error) { record("popupError",String(error)); }
    try {
    const agentId=await createCallerAgent(remoteDaemonPort,"wks-remote-proxy");
    const client=await connectBrowserToolClient(remoteDaemonPort,agentId);
    try {
      const opened=await callBrowserTool(client,"browser_new_tab",{url:targetUrl+"?agent"});
      const browserId=opened.browserId;
      await expect.poll(()=>readGuestState(page,{browserId}),{timeout:20000}).toMatchObject({partition:expectedHost,cookie:"account=Alice",marker:"from-host-partition",wsResult:"WS_OK:ack:hello-tunnel"});
      record("agent",{browserId,...await readGuestState(page,{browserId})});
      await callBrowserTool(client,"browser_close_tab",{browserId});
    } finally { await client.close(); }
    } catch(error) { record("agentError",String(error)); }
