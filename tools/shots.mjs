// 1440 / 768 / 390 screenshots of every page in ES and CA (+ overflow check). Usage: node tools/shots.mjs [outdir]
import { mkdirSync } from 'node:fs';
import { launch, BASE, sleep } from './pw.mjs';
const OUT = process.argv[2] || 'screenshots';
mkdirSync(OUT, { recursive: true });
const NAMES = ['index', 'soluciones-ia', 'webs-3d', 'recorridos-3d', 'recepcionista-ia', 'camara-mesas', 'privacidad', 'aviso-legal', 'cookies', 'creditos', '404'];
const PAGES = NAMES.flatMap((n) => { const f = n === 'index' ? '' : `${n}.html`; return [[`es-${n}`, `/${f}`], [`ca-${n}`, `/ca/${f}`], [`en-${n}`, `/en/${f}`]]; });
const VPS = { w1440: { viewport: { width: 1440, height: 900 }, deviceScaleFactor: 1 }, w768: { viewport: { width: 768, height: 1024 }, deviceScaleFactor: 1, hasTouch: true }, w390: { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } };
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
    await p.goto(BASE + path, { waitUntil: 'load' }); await sleep(1500);
    const over = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
    if (over > 1) errors.push(`${vpName} ${name}: horizontal overflow ${over}px`);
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
