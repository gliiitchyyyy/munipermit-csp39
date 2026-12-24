import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync, existsSync } from 'node:fs';
const text = path => readFileSync(new URL(path, import.meta.url),'utf8');
test('PWA manifest is installable and uses standalone window', () => {
  const m=JSON.parse(text('../public/manifest.webmanifest'));
  assert.equal(m.display,'standalone');
  assert.equal(m.start_url,'/');
  assert.ok(m.icons.some(x => x.type==='image/png'));
  assert.ok(m.icons.some(x => x.type==='image/svg+xml'));
});
test('iOS home screen metadata and touch icon exist', () => {
  const html=text('../index.html');
  assert.match(html,/apple-mobile-web-app-capable/);
  assert.match(html,/viewport-fit=cover/);
  assert.match(html,/rel="apple-touch-icon"/);
  assert.ok(existsSync(new URL('../public/apple-touch-icon.png',import.meta.url)));
});
test('service worker never intercepts authenticated APIs or cross-origin calls', () => {
  const sw=text('../public/sw.js');
  assert.match(sw,/request\.method!=='GET'/);
  assert.match(sw,/url\.origin!==self\.location\.origin/);
  assert.match(sw,/url\.pathname\.startsWith\('\/api\/'\)/);
  assert.match(sw,/request\.headers\.has\('Authorization'\)/);
  assert.match(sw,/request\.mode==='navigate'/);
  assert.match(sw,/cache:'no-store'/);
  assert.match(sw,/\/assets\//);
});
test('offline fallback contains no personal account information', () => {
  const offline=text('../public/offline.html');
  assert.match(offline,/You're offline/);
  assert.doesNotMatch(offline,/sessionStorage|localStorage|token/i);
});
