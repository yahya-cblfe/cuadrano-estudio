// Records the 3D-website showcase clips for webs-3d.html (run 5). System Chromium + SwiftShader, 1440x900.
// Needs: built site on :8830 (./serve-local.sh; or env SITE), product-3d dist on :4174 (or env P3D). Output: raw webm + start offset per clip.
// Usage: node tools/showcase/record.mjs <outdir> [clip...]
// English cuts: LANG_REC=en SITE=http://127.0.0.1:8840 P3D=http://127.0.0.1:8840/demos/ceramica-3d/ node tools/showcase/record.mjs /tmp/rec-en/raw ceramica aceite restaurante bodega clinica-dental
//   then tools/showcase/encode.sh /tmp/rec-en/raw -en  (-> <name>-en.*; casa is an external Spanish-only demo, no EN cut)
import { mkdirSync, renameSync, writeFileSync } from 'node:fs';
import { launch, sleep } from '../pw.mjs';
const OUT = process.argv[2] || '/tmp/rec/raw'; mkdirSync(OUT, { recursive: true });
const only = process.argv.slice(3);
const MOCK = new URL('./mock.html', import.meta.url).href;
const P3D = process.env.P3D || 'http://127.0.0.1:4174/';
const SITE = process.env.SITE || 'http://127.0.0.1:8830';
const EN = process.env.LANG_REC === 'en';
const L = EN ? { honey: 'Honey', blue: 'Cobalt', measure: 'Measure', white: 'Off-white', jug: 'Càntir', q: '&lang=en' }
  : { honey: 'Miel', blue: 'Azul', measure: 'Medidas', white: 'Blanco', jug: 'Botijo', q: '' };
const smooth = async (p, dy, ms) => p.evaluate(async ([dy, ms]) => { const y0 = scrollY, t0 = performance.now(); await new Promise((r) => { const f = (t) => { const k = Math.min(1, (t - t0) / ms), e = k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2; scrollTo(0, y0 + dy * e); k < 1 ? requestAnimationFrame(f) : r(); }; requestAnimationFrame(f); }); }, [dy, ms]);
const drag = async (p, x, y, dx, ms) => { await p.mouse.move(x, y); await p.mouse.down(); const n = Math.round(ms / 30); for (let i = 1; i <= n; i++) { await p.mouse.move(x + dx * i / n, y + Math.sin(i / n * Math.PI) * 10); await sleep(30); } await p.mouse.up(); };
const glide = async (p, x0, y0, x1, y1, ms) => { const n = Math.round(ms / 30); for (let i = 1; i <= n; i++) { await p.mouse.move(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n); await sleep(30); } };
const clickText = async (p, sel, text) => { const el = p.locator(sel, { hasText: text }).first(); const bb = await el.boundingBox(); await glide(p, 900, 600, bb.x + bb.width / 2, bb.y + bb.height / 2, 500); await el.click(); };

const CLIPS = {
  // hero: fictional ceramics shop, 3D product page: rotate, change glaze, measurements
  ceramica: { url: `${P3D}?p=gerro&v=verd&s=gran${L.q}`, warm: 7000, run: async (p) => {
    await sleep(800); await drag(p, 520, 450, -260, 1600); await sleep(500);
    await clickText(p, '#swatches button', L.honey); await sleep(1300);
    await clickText(p, '#swatches button', L.blue); await sleep(1300);
    await clickText(p, '#btn-measure', L.measure); await sleep(1800);
    await clickText(p, '#swatches button', L.white); await sleep(1200);
  } },
  aceite: { url: `${P3D}?p=ampolla${L.q}`, warm: 7000, run: async (p) => {
    await sleep(600); await drag(p, 520, 450, 240, 1500); await sleep(500);
    await clickText(p, '#swatches button', 'Argudell'); await sleep(1500);
    await clickText(p, '#thumbs button', L.jug); await sleep(2200);
    await drag(p, 520, 450, -220, 1400); await sleep(900);
  } },
  casa: { url: 'https://yahya-cblfe.github.io/demos-3d/casa-emporda/', warm: 7000, run: async (p) => {
    await sleep(600); await drag(p, 900, 300, -420, 2400); await sleep(400);
    const at = p.getByText(/atardecer/i).first(); const bb = await at.boundingBox();
    await glide(p, 900, 300, bb.x + bb.width / 2, bb.y + bb.height / 2, 600); await at.click(); await sleep(1600);
    await drag(p, 600, 300, 380, 2200); await sleep(1200);
  } },
  ...Object.fromEntries(['restaurante', 'bodega', 'clinica-dental'].map((k) => [k, { url: `${MOCK}?k=${k}&site=${encodeURIComponent(SITE)}${L.q}`, warm: 2500, run: async (p) => {
    await sleep(2200); await glide(p, 700, 500, 140, 790, 700); await sleep(500);
    await smooth(p, 900, 2200); await sleep(900); await smooth(p, 700, 1800); await sleep(800); await smooth(p, -1600, 1600); await sleep(600);
  } }])),
};

const b = await launch();
const log = {};
for (const [name, c] of Object.entries(CLIPS)) {
  if (only.length && !only.includes(name)) continue;
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, recordVideo: { dir: OUT, size: { width: 1440, height: 900 } } });
  await ctx.addInitScript(() => addEventListener('DOMContentLoaded', () => {
    const c = document.createElement('div'); c.style.cssText = 'position:fixed;z-index:2147483647;left:0;top:0;width:22px;height:22px;margin:-11px 0 0 -11px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(20,20,20,.75);box-shadow:0 2px 8px rgba(0,0,0,.3);pointer-events:none;transform:translate(-99px,-99px);transition:width .12s,height .12s';
    document.documentElement.appendChild(c);
    addEventListener('mousemove', (e) => { c.style.transform = `translate(${e.clientX}px,${e.clientY}px)`; }, true);
    addEventListener('mousedown', () => { c.style.background = 'rgba(181,84,47,.6)'; }, true);
    addEventListener('mouseup', () => { c.style.background = 'rgba(255,255,255,.55)'; }, true);
  }));
  const p = await ctx.newPage(); const t0 = Date.now();
  await p.goto(c.url, { waitUntil: 'load' }); await sleep(c.warm);
  await p.mouse.move(900, 600);
  const start = (Date.now() - t0) / 1000; await c.run(p); const end = (Date.now() - t0) / 1000;
  const v = p.video(); await ctx.close(); renameSync(await v.path(), `${OUT}/${name}.webm`);
  log[name] = { start, end }; console.log(name, start.toFixed(1), end.toFixed(1));
}
writeFileSync(`${OUT}/times.json`, JSON.stringify(log, null, 1));
await b.close();
