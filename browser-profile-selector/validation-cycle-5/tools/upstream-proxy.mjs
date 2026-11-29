// Run the unedited #10944 E2E blob at its normal import location against the candidate app.
import { registerHooks } from 'node:module';
import { execFileSync } from 'node:child_process';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
const file = 'packages/desktop/e2e/browser-proxy.e2e.mjs';
const fixture = pathToFileURL(resolve(file)).href;
const source = execFileSync('git',['show','6d2db423d:'+file],{encoding:'utf8'});
registerHooks({load(url,context,next){
  if (url === fixture) return {format:'module',source,shortCircuit:true};
  return next(url,context);
}});
await import(fixture);
