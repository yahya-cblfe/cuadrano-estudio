// Screenshot the full-screen viewer (visor-3d.html) for each scene. Usage: node tools/viewer-shots.mjs [outdir] [scene,...]
import { mkdirSync } from 'node:fs';
import { launch, BASE, sleep } from './pw.mjs';
const OUT = process.argv[2] || 'site-review/after-v3/viewer';
mkdirSync(OUT, { recursive: true });
const ids = (process.argv[3] || 'casa,villa,masia').split(',');
const b = await launch();
const errs = [];
for (const [vp, opts] of [['desktop', { viewport: { width: 1440, height: 900 } }], ['mobile', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }]]) {
  const ctx = await b.newContext(opts);
  for (const id of ids) {
    const p = await ctx.newPage();
    p.on('pageerror', (e) => errs.push(`${vp} ${id}: ${e.message}`));
    p.on('console', (m) => { if (m.type() === 'error') errs.push(`${vp} ${id}: ${m.text()}`); });
    await p.goto(`${BASE}/visor-3d.html?s=${id}`, { waitUntil: 'load' });
    await p.waitForFunction(() => document.querySelector('.walk-stage.live, .viewer-fallback'), null, { timeout: 240000 }).catch(() => errs.push(`${vp} ${id}: not live`));
    await sleep(4000);
    await p.screenshot({ path: `${OUT}/${vp}-${id}.png` });
    console.log('shot', vp, id);
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(errs.length ? 'ERRORS:\n' + errs.join('\n') : 'no errors');
