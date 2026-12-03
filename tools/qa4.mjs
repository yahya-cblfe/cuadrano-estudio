// Pre-deploy QA (run 4, EN since run 7): EVERY page, ES + CA + EN, at 1440 and 390 px. Fails (exit 1) on:
//  - any <svg> icon rendered larger than 64 px (unless it is an intended illustration: svg.floor or [data-illustration])
//  - a visible honeypot (form .hp must be off-screen / zero-size)
//  - console errors or page errors
//  - any same-origin request answering >= 400 or failing, and any local URL referenced in the HTML
//    (src, href, srcset, poster, data-src*, <source>) that does not answer 200 (catches lazy films too)
//  - horizontal overflow
// Usage: BASE=http://127.0.0.1:8830 node tools/qa4.mjs [outdir-for-screenshots]
import { readdirSync, mkdirSync } from 'node:fs';
import { launch, BASE, sleep } from './pw.mjs';

const SHOTS = process.argv[2] || '';
if (SHOTS) mkdirSync(SHOTS, { recursive: true });
const pages = readdirSync(new URL('../site', import.meta.url)).filter((f) => f.endsWith('.html'));
const urls = pages.flatMap((p) => [p, `ca/${p}`, `en/${p}`]);
const VPS = [['1440', { viewport: { width: 1440, height: 900 } }], ['390', { viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true }]];
const fails = [];
const checked = new Map();
const b = await launch();
for (const [vp, opts] of VPS) {
  const ctx = await b.newContext({ ...opts, reducedMotion: 'no-preference' });
  for (const u of urls) {
    const p = await ctx.newPage();
    const tag = `${vp} ${u}`;
    p.on('pageerror', (e) => fails.push(`${tag}: pageerror ${e.message}`));
    p.on('console', (m) => { if (m.type() === 'error') fails.push(`${tag}: console ${m.text()}`); });
    p.on('response', (r) => { if (r.url().startsWith(BASE) && r.status() >= 400) fails.push(`${tag}: ${r.status()} ${r.url()}`); });
    p.on('requestfailed', (r) => { const f = r.failure()?.errorText || ''; if (r.url().startsWith(BASE) && !/ERR_ABORTED/.test(f)) fails.push(`${tag}: failed ${r.url()} ${f}`); });
    await p.goto(`${BASE}/${u}`, { waitUntil: 'load' });
    // scroll through so lazy images, reveals and in-view videos fire
    await p.evaluate(async () => { document.documentElement.style.scrollBehavior = 'auto'; for (let y = 0; y < document.body.scrollHeight; y += 600) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } scrollTo(0, 0); });
    await sleep(500);
    const r = await p.evaluate(() => {
      const out = { icons: [], hp: [], overflow: document.documentElement.scrollWidth - innerWidth, refs: [] };
      for (const s of document.querySelectorAll('svg')) {
        if (s.matches('svg.floor, [data-illustration] svg, svg[data-illustration]')) continue;
        const bb = s.getBoundingClientRect();
        if (bb.width > 64 || bb.height > 64) out.icons.push(`${Math.round(bb.width)}x${Math.round(bb.height)} ${s.outerHTML.slice(0, 90)}`);
      }
      for (const h of document.querySelectorAll('.hp, input[name=web]')) {
        const bb = h.getBoundingClientRect();
        const vis = bb.width > 1 && bb.height > 1 && bb.right > 0 && bb.bottom > 0 && bb.left < innerWidth && getComputedStyle(h).visibility !== 'hidden';
        if (vis) out.hp.push(`${Math.round(bb.left)},${Math.round(bb.top)} ${Math.round(bb.width)}x${Math.round(bb.height)}`);
      }
      const add = (v) => { if (v) out.refs.push(new URL(v, location.href).href); };
      for (const el of document.querySelectorAll('[src],[href],[poster],[data-src],[data-src-m],[srcset]')) {
        if (el.tagName === 'A' && !/\.(webp|jpg|png|mp4|webm|glb|pdf)(\?|$)/.test(el.getAttribute('href') || '')) {
          // page links: checked too, but only same-origin html
          const h = el.getAttribute('href') || '';
          if (h && !/^(mailto:|tel:|https?:|#)/.test(h)) add(h.split('#')[0] || location.href);
          continue;
        }
        for (const a of ['src', 'href', 'poster', 'data-src', 'data-src-m']) { const v = el.getAttribute(a); if (v && !/^(mailto:|tel:|data:|https?:\/\/(?!127))/.test(v)) add(v); }
        const ss = el.getAttribute('srcset'); if (ss) ss.split(',').forEach((x) => add(x.trim().split(/\s+/)[0]));
      }
      // films: the .webm twin of every .mp4 (site.js prefers it where VP9 plays)
      for (const v of [...out.refs]) if (/\.mp4(\?|$)/.test(v)) out.refs.push(v.replace(/\.mp4(\?|$)/, '.webm$1'));
      return out;
    });
    r.icons.forEach((i) => fails.push(`${tag}: oversized icon ${i}`));
    r.hp.forEach((h) => fails.push(`${tag}: honeypot visible at ${h}`));
    if (r.overflow > 1) fails.push(`${tag}: horizontal overflow ${r.overflow}px`);
    for (const ref of r.refs) {
      if (!ref.startsWith(BASE) || checked.has(ref.split('#')[0])) continue;
      const k = ref.split('#')[0];
      const st = await fetch(k, { method: 'HEAD' }).then((x) => x.status).catch(() => 0);
      checked.set(k, st);
      if (st !== 200) fails.push(`${tag}: ref ${st} ${k}`);
    }
    if (SHOTS) await p.screenshot({ path: `${SHOTS}/${vp}-${u.replace('/', '_').replace('.html', '')}.png`, fullPage: false });
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(`qa4: ${urls.length} pages x ${VPS.length} widths, ${checked.size} local URLs checked`);
if (fails.length) { console.log('FAIL\n' + [...new Set(fails)].join('\n')); process.exit(1); }
console.log('QA4 PASSED');
