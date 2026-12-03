// Posters + stills for recorridos-3d.html, captured from the real viewer (walk3d.js) under SwiftShader.
// Usage: node tools/walk-shots.mjs [outdir=src/static/assets/walk]  (needs the local server: ./serve-local.sh)
import { writeFileSync, mkdirSync } from 'node:fs';
import { execFileSync } from 'node:child_process';
import { launch, BASE, sleep } from './pw.mjs';
const OUT = process.argv[2] || 'src/static/assets/walk';
mkdirSync(OUT, { recursive: true });
const SHOTS = {
  masia: [['entrada', false, 1280], ['porche', false, 640], ['patio', true, 640]],
  habitacion: [['entrada', false, 1280], ['cama', false, 640], ['balcon', false, 640]],
  villa: [['llegada', false, 1280], ['piscina', false, 640], ['salon', false, 640]],
};
const only = process.argv[3]?.split(',');
const b = await launch();
const p = await b.newPage({ viewport: { width: 1400, height: 900 }, deviceScaleFactor: 1 });
const errs = [];
p.on('pageerror', (e) => errs.push(e.message));
p.on('console', (m) => { if (m.type() === 'error' || m.type() === 'warning') errs.push(m.text()); });
await p.goto(`${BASE}/recorridos-3d.html`, { waitUntil: 'load' });
for (const [id, shots] of Object.entries(SHOTS)) {
  if (only && !only.includes(id)) continue;
  await p.evaluate((id) => {
    const s = document.querySelector(`[data-walk="${id}"] .walk-stage`);
    s.dataset.shot = '1'; s.style.cssText = 'position:fixed;left:0;top:0;width:1280px;height:720px;aspect-ratio:auto;z-index:99;border-radius:0';
    s.querySelector('[data-walk-go]').click();
  }, id);
  await p.waitForFunction((id) => document.querySelector(`[data-walk="${id}"] .walk-stage.live`), id, { timeout: 180000 });
  for (const [i, [view, night, w]] of shots.entries()) {
    const url = await p.evaluate(async ([id, view, night]) => {
      const s = document.querySelector(`[data-walk="${id}"] .walk-stage`);
      s.__walk.setNight(night); s.__walk.view(view);
      await new Promise((r) => setTimeout(r, 400)); s.__walk.render();
      return s.__walk.canvas.toDataURL('image/png');
    }, [id, view, night]);
    const png = `/tmp/walk-${id}-${i + 1}.png`;
    writeFileSync(png, Buffer.from(url.split(',')[1], 'base64'));
    execFileSync('magick', [png, '-resize', `${w}x${Math.round(w * 9 / 16)}^`, '-gravity', 'center', '-extent', `${w}x${Math.round(w * 9 / 16)}`, '-quality', '78', `${OUT}/${id}-${i + 1}.webp`]);
    console.log('shot', id, i + 1, view, night ? 'night' : 'day');
  }
  await p.evaluate((id) => { const s = document.querySelector(`[data-walk="${id}"] .walk-stage`); s.dispatchEvent(new CustomEvent('walk:exit', { bubbles: true })); s.style.cssText = ''; delete s.dataset.shot; }, id);
  await sleep(300);
}
console.log(errs.length ? 'ERRORS:\n' + errs.join('\n') : 'no console errors');
await b.close();
