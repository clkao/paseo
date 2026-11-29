# Falsifying the acceptance criteria

Each change was applied individually to production source. The focused test was the committed file at the pinned candidate. Every invocation used Xvfb, `--bail=1` and a single named test. All 17 exited 1 at the indicated behavior. The driver checked the starting bytes against HEAD and restored the original bytes in a finally block before the next case. Commands, test names, assertion diffs and restoration hashes are preserved. [Driver](tools/mutations.py) · [Restorations](logs/mutations.log)

| Criterion | Temporary production change | Observed committed failure |
| --- | --- | --- |
| AC-1 | Save an invalid profile in the persisted record | The rehydrated record had invalid in place of the chosen Work object. [Patch](mutations/ac1.diff) · [Test](mutations/ac1.log) |
| AC-2 | Omit automatic names from the reserved list | Creation succeeded for a project’s existing automatic name. [Patch](mutations/ac2.diff) · [Test](mutations/ac2.log) |
| AC-3 | Give new agent tabs a fixed local partition | A no-URL agent tab in a second workspace attached to the wrong partition. [Patch](mutations/ac3.diff) · [Test](mutations/ac3.log) |
| AC-4 | Change the version in the identity hash | The same input tuple produced different partition strings. [Patch](mutations/ac4.diff) · [Test](mutations/ac4.log) |
| AC-5 | Accept profile writes while the first load is in flight | A late write changed the stored profile. [Patch](mutations/ac5.diff) · [Test](mutations/ac5.log) |
| AC-6 | Admit only the shared default among local partitions | The attachment test rejected a legitimate scoped guest. [Patch](mutations/ac6.diff) · [Test](mutations/ac6.log) |
| AC-7 | Omit project profiles from disk discovery | Two expected on-disk partitions were absent from the clear set. [Patch](mutations/ac7.diff) · [Test](mutations/ac7.log) |
| NFC AC-1 | Remove NFC normalization from catalog comparison | An equivalent spelling was accepted as a new profile. [Patch](mutations/nfc1.diff) · [Test](mutations/nfc1.log) |
| NFC AC-2 | Remove NFC normalization from label comparison | The automatic label lost its Workspace suffix. [Patch](mutations/nfc2.diff) · [Test](mutations/nfc2.log) |
| NFC AC-3 | Reject a folded-slug collision instead of allocating a distinct slug | Creating the second distinct name failed with duplicate. [Patch](mutations/nfc3.diff) · [Test](mutations/nfc3.log) |
| Route isolation | Permit just one profile preparation per host | The manager test could no longer prepare both distinct sessions. [Patch](mutations/route-isolation.diff) · [Test](mutations/route-isolation.log) |
| Route pill | Change the partition resolved for Local | The fixed profile no longer selected its own local session. [Patch](mutations/route-pill.diff) · [Test](mutations/route-pill.log) |
| Route default alias | Suffix the default host partition | The original 16-hex host partition assertion failed. [Patch](mutations/route-default.diff) · [Test](mutations/route-default.log) |
| Route clear | Exclude suffixed host profiles from disk discovery | A closed profile × host session was absent from the clear set. [Patch](mutations/route-clear.diff) · [Test](mutations/route-clear.log) |
| Route popup | Drop the opener session from popup preferences | The popup preference held null in place of the opener session. [Patch](mutations/route-popup.diff) · [Test](mutations/route-popup.log) |
| Route agent | Alter the prepared partition when mounting the guest | The remote agent handler mounted a different session name. [Patch](mutations/route-agent.diff) · [Test](mutations/route-agent.log) |
| Route mount gate | Treat an unprepared status snapshot as ready in the pane | The committed test received ready with an empty partition while expecting connecting. [Patch](mutations/route-wait.diff) · [Test](mutations/route-wait.log) |

## AC-1 Electron restart mutation

Changing only the persisted slug for Shared › Work to a fresh session key left Alice and Bob signed in before restart. On relaunch the committed profile journey read “Signed out”, an empty cookie and first-request cookie, and null local storage for Alice’s original tab. It failed at the after-restart assertion on line 310. This used the committed profile-only entry point and its original test. The first focused mutation attempt stopped at the pre-restart Customer label timeout on line 290. Only the second run reached the targeted assertion. The source was restored after both attempts and all 19 store tests then passed. [Production diff](mutations/ac1-restart.diff) · [First attempt](restart-mutation/command.log) · [Restart assertion](restart-mutation-repeat/command.log) · [Restoration hash](logs/restart-mutation-repeat.log) · [Restored store](logs/restored-store.log)
