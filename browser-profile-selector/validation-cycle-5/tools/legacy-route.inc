    const legacyId=observed.separate.sharedDefault.browserId;
    const stored=await page.evaluate(id=>{
      const key="workspace-browser-store";
      const data=JSON.parse(localStorage.getItem(key));
      const record=data.state.browsersById[id];
      delete record.profile;
      delete record.phase;
      delete record.routingMode;
      localStorage.setItem(key,JSON.stringify(data));
      return record;
    },legacyId);
    await page.reload();
    await hideDeveloperToasts(page);
    await remoteWsButton.click();
    await page.getByTestId("workspace-tab-browser_"+legacyId).click();
    await expect(label).toHaveText("Shared › default");
    const read=()=>readGuestState(page,{browserId:legacyId});
    await expect.poll(read,{timeout:30000}).toMatchObject({partition:upstream,cookie:"account=Bob",marker:"second",wsResult:"WS_OK:ack:hello-tunnel"});
    record("legacyRestored",{stored,observed:await read(),label:await label.textContent()});
    // The other tab was parked across the renderer reload. Restore it for the test's live-clear check.
    await page.getByTestId("workspace-tab-browser_"+hostGuest.browserId).click();
    await expect.poll(()=>readGuestState(page,{browserId:hostGuest.browserId})).toMatchObject({cookie:"account=Alice"});
