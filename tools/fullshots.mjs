// Full-page screenshots for review. Usage: node tools/fullshots.mjs <outdir> page[,page] [widths]
import { mkdirSync } from 'node:fs';
import { launch, BASE, sleep } from './pw.mjs';
const [out, list = 'index.html', ws = '1440,390'] = process.argv.slice(2);
mkdirSync(out, { recursive: true });
const b = await launch();
for (const w of ws.split(',').map(Number)) {
  const ctx = await b.newContext(w < 700 ? { viewport: { width: w, height: 844 }, deviceScaleFactor: 1, isMobile: true, hasTouch: true } : { viewport: { width: w, height: 900 } });
  for (const u of list.split(',')) {
    const p = await ctx.newPage();
    await p.goto(`${BASE}/${u}`, { waitUntil: 'load' });
    await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 80)); } scrollTo(0, 0); });
    await sleep(1200); await p.evaluate(() => document.querySelectorAll('[data-reveal]').forEach((e) => e.classList.add('in')));
    await p.screenshot({ path: `${out}/${w}-${u.replace('/', '_').replace('.html', '')}.png`, fullPage: true });
    await p.close();
  }
  await ctx.close();
}
await b.close();
