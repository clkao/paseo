// Replay the profile journey, updating only its obsolete Settings navigation label.
import { registerHooks } from 'node:module';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const file = name => pathToFileURL(resolve('packages/desktop/e2e', name)).href;
const fixture = file('browser-profiles.electron.mjs');
registerHooks({load(url,ctx,next) {
  const result=next(url,ctx);
  if (url!==fixture) return result;
  const source=Buffer.from(result.source).toString();
  const old='.getByRole("button", { name: "Browser", exact: true })';
  if (source.split(old).length!==2) throw new Error('Settings locator changed');
  return {...result,source:source.replace(old,old.replace('"Browser"','"Chat & panes"'))};
}});
process.env.PASEO_DESKTOP_BROWSER_PROFILES_ONLY='1';
await import(file('browser-tabs.e2e.mjs'));
