// Renders tools/og/og.html (site fonts + new logo) to src/static/assets/og.jpg (1200×630), or with `en` the
// English card to og-en.jpg. Usage: node tools/og/og.mjs [en]
import { launch } from '../pw.mjs';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
const here = fileURLToPath(new URL('.', import.meta.url));
const en = process.argv[2] === 'en';
const b = await launch();
const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
await p.goto('file://' + here + 'og.html' + (en ? '?lang=en' : '')); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
await p.screenshot({ path: '/tmp/og.png' });
await b.close();
const out = en ? 'og-en.jpg' : 'og.jpg';
execFileSync('magick', ['/tmp/og.png', '-quality', '86', here + '../../src/static/assets/' + out]);
console.log(out + ' written');
