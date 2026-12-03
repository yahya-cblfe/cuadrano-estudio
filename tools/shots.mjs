// Desktop + mobile screenshots of every page (ES and CA home). Usage: node tools/shots.mjs [outdir]
import { mkdirSync } from 'node:fs';
import { launch, BASE, sleep } from './pw.mjs';
const OUT = process.argv[2] || 'screenshots';
mkdirSync(OUT, { recursive: true });
const PAGES = [['index', '/'], ['ca-index', '/ca/'], ['soluciones-ia', '/soluciones-ia.html'], ['ca-soluciones-ia', '/ca/soluciones-ia.html'], ['webs-3d', '/webs-3d.html'], ['recorridos-3d', '/recorridos-3d.html'], ['recepcionista-ia', '/recepcionista-ia.html'], ['camara-mesas', '/camara-mesas.html'], ['privacidad', '/privacidad.html'], ['aviso-legal', '/aviso-legal.html'], ['cookies', '/cookies.html'], ['creditos', '/creditos.html']];
const VPS = { desktop: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }, mobile: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } };
import { execFileSync } from 'node:child_process';
// Full-page capture by scrolling one viewport at a time and stitching with ImageMagick
// (Chromium's single-shot fullPage tiles/repeats beyond the GPU texture limit under SwiftShader).
async function fullShot(p, out) {
  await p.evaluate(() => { document.documentElement.style.scrollBehavior = 'auto'; });
  const vh = await p.evaluate(() => innerHeight), H = await p.evaluate(() => document.documentElement.scrollHeight);
  const parts = [];
  for (let y = 0, i = 0; y < H; y += vh, i++) {
    await p.evaluate((y) => { scrollTo(0, y); const t = document.querySelector('[data-topbar]'); if (t) t.style.visibility = y ? 'hidden' : ''; }, y);
    await sleep(350);
    const f = `${out}.part${String(i).padStart(3, '0')}.png`;
    const rest = H - y;
    await p.screenshot({ path: f, clip: rest < vh ? { x: 0, y: vh - rest, width: await p.evaluate(() => innerWidth), height: rest } : undefined });
    parts.push(f);
  }
  execFileSync('magick', [...parts, '-append', out]);
  execFileSync('rm', parts);
  await p.evaluate(() => { scrollTo(0, 0); const t = document.querySelector('[data-topbar]'); if (t) t.style.visibility = ''; });
}
const b = await launch();
const errors = [];
for (const [vpName, opts] of Object.entries(VPS)) {
  const ctx = await b.newContext(opts);
  for (const [name, path] of PAGES) {
    const p = await ctx.newPage();
    p.on('pageerror', (e) => errors.push(`${vpName} ${name}: ${e.message}`));
    p.on('console', (m) => { if (m.type() === 'error') errors.push(`${vpName} ${name} console: ${m.text()}`); });
    // ?3d forces the hero 3D on phones too (normally it waits for the first touch/scroll)
    await p.goto(BASE + path + (name.endsWith('index') ? '?3d' : ''), { waitUntil: 'load' });
    if (name.endsWith('index')) { await p.waitForFunction(() => document.querySelector('.hero-stage.live'), null, { timeout: 60000 }).catch(() => errors.push(`${vpName} ${name}: 3D not live`)); await sleep(2500); }
    await p.screenshot({ path: `${OUT}/${vpName}-${name}-top.png` });
    await p.evaluate(() => { document.querySelectorAll('[data-reveal],.msg').forEach((e) => e.classList.add('in')); document.querySelectorAll('.typing').forEach((e) => e.remove()); });
    // walk the page so lazy images and loops load
    const h = await p.evaluate(() => document.body.scrollHeight);
    for (let y = 0; y < h; y += 700) { await p.evaluate((y) => scrollTo(0, y), y); await sleep(120); }
    await p.evaluate(() => scrollTo(0, 0)); await sleep(800);
    await fullShot(p, `${OUT}/${vpName}-${name}-full.jpg`);
    console.log('shot', vpName, name);
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no page errors');
