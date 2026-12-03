// Browser test of the contact form against a local Worker (no key → nothing is ever sent).
// 1) cd worker && npx wrangler dev --port 8787 --ip 127.0.0.1 --var ALLOWED_ORIGIN:http://127.0.0.1:8830
// 2) FORM_ENDPOINT=http://127.0.0.1:8787/contact python3 tools/build.py && ./serve-local.sh
// 3) node worker/test/form-e2e.mjs     (then rebuild without FORM_ENDPOINT before committing site/)
import { launch, BASE, sleep } from '../../tools/pw.mjs';

const b = await launch();
let fail = 0;
const ok = (name, cond, extra = '') => { console.log(`${cond ? 'PASS' : 'FAIL'}  ${name}${extra ? ` → ${extra}` : ''}`); if (!cond) fail++; };
const fill = async (p, contact = 'prueba@example.com') => {
  await p.fill('#f-name', 'Prueba');
  await p.fill('#f-biz', 'Bar Prueba');
  await p.fill('#f-contact', contact);
  await p.check('input[name=interes] >> nth=0');
  await p.fill('#f-msg', 'TEST local, no se envía');
  await p.check('input[name=privacidad]');
};
const status = (p) => p.$eval('[data-status]', (e) => ({ t: e.textContent, s: e.dataset.state, a: e.querySelector('a')?.getAttribute('href') || '' }));

for (const [path, lang] of [['/', 'es'], ['/ca/', 'ca'], ['/en/', 'en']]) {
  const ctx = await b.newContext({ viewport: { width: 1280, height: 900 } });
  const p = await ctx.newPage();
  const errs = []; p.on('pageerror', (e) => errs.push(String(e)));
  let posts = 0; p.on('request', (r) => { if (r.url().endsWith('/contact') && r.method() === 'POST') posts++; });
  await p.goto(BASE + path + '#contacto');

  // a) client-side validation: a bad contact never reaches the Worker
  await fill(p, 'hola');
  await p.click('form button[type=submit]');
  await sleep(300);
  ok(`${lang} bad contact blocked client-side`, posts === 0 && !(await p.$eval('#f-contact', (e) => e.validity.valid)));

  // b) real local Worker without key → 503 → error + mailto fallback, button re-enabled
  await p.fill('#f-contact', '+34 600 000 000');
  await p.evaluate(() => { // record whether the button ever becomes disabled (local Worker answers in ~10 ms)
    const btn = document.querySelector('form button[type=submit]'); window.__dis = false;
    new MutationObserver(() => { if (btn.disabled) window.__dis = true; }).observe(btn, { attributes: true });
  });
  await p.click('form button[type=submit]');
  await p.waitForFunction(() => document.querySelector('[data-status]').dataset.state === 'error', null, { timeout: 8000 }).catch(() => {});
  let s = await status(p);
  ok(`${lang} worker 503 → error message + mailto link`, s.s === 'error' && s.a.startsWith('mailto:estudio@cuadrano.com?subject='), s.t);
  ok(`${lang} button disabled while sending, enabled after`, (await p.evaluate(() => window.__dis)) && !(await p.$eval('form button[type=submit]', (e) => e.disabled)));

  // c) mocked success → localized confirmation + form reset
  await p.route('**/contact', (r) => r.request().method() === 'POST'
    ? r.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': BASE }, body: '{"ok":true}' })
    : r.continue());
  await p.click('form button[type=submit]');
  await p.waitForFunction(() => document.querySelector('[data-status]').dataset.state === 'ok', null, { timeout: 5000 }).catch(() => {});
  s = await status(p);
  const want = { ca: 'Rebut! Et responem en menys de 24 h.', en: 'Received! We\'ll reply within 24 hours.' }[lang] || '¡Recibido! Te contestamos en menos de 24 h.';
  ok(`${lang} success message`, s.t === want, s.t);
  ok(`${lang} form reset after success`, (await p.inputValue('#f-name')) === '');

  // d) mocked 429 → rate-limit message with fallback
  await p.unroute('**/contact');
  await p.route('**/contact', (r) => r.request().method() === 'POST'
    ? r.fulfill({ status: 429, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': BASE }, body: '{"ok":false,"error":"rate_limited"}' })
    : r.continue());
  await fill(p);
  await p.click('form button[type=submit]');
  await p.waitForFunction(() => document.querySelector('[data-status]').dataset.state === 'error', null, { timeout: 5000 }).catch(() => {});
  s = await status(p);
  ok(`${lang} 429 → rate-limit message`, /seguidos|seguits|in a row/.test(s.t) && s.a.startsWith('mailto:'), s.t);

  // e) network failure → error + fallback
  await p.unroute('**/contact');
  await p.route('**/contact', (r) => r.abort());
  await fill(p);
  await p.click('form button[type=submit]');
  await p.waitForFunction(() => document.querySelector('[data-status]').dataset.state === 'error', null, { timeout: 5000 }).catch(() => {});
  s = await status(p);
  ok(`${lang} network error → message + mailto`, /No hem|No hemos|couldn't send/.test(s.t) && s.a.startsWith('mailto:'), s.t);
  ok(`${lang} no page errors`, errs.length === 0, errs.join(' | '));
  if (lang === 'es') await p.screenshot({ path: '/tmp/form-error.png', clip: await (await p.$('form')).boundingBox() });
  await ctx.close();
}

// f) JS disabled: plain form POST → Worker → 303 back to the page; the :target note is visible
{
  const ctx = await b.newContext({ javaScriptEnabled: false, viewport: { width: 1280, height: 900 } });
  const p = await ctx.newPage();
  await p.goto(BASE + '/ca/#contacto');
  await fill(p);
  await Promise.all([p.waitForNavigation(), p.click('form button[type=submit]')]);
  const vis = await p.$eval('#form-error', (e) => getComputedStyle(e).display !== 'none').catch(() => false);
  ok('no-JS post → redirected back with visible note', p.url().endsWith('/ca/#form-error') && vis, p.url());
  ok('no-JS other notes stay hidden', await p.$eval('#form-ok', (e) => getComputedStyle(e).display === 'none'));
  ok('honeypot is not visible', await p.$eval('.hp', (e) => e.getBoundingClientRect().left < -1000));
  await ctx.close();
}
await b.close();
console.log(fail ? `---- ${fail} failed` : '---- all passed');
process.exit(fail ? 1 : 0);
