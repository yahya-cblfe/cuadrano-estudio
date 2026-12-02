// Renders the hero 3D scene once (desktop + phone framing) and saves transparent PNG stills for the posters.
import { writeFileSync } from 'node:fs';
import { launch, BASE, sleep } from './pw.mjs';
const b = await launch();
for (const [name, vp] of [['hero-poster', { width: 1920, height: 1080 }], ['hero-poster-m', { width: 390, height: 700 }]]) {
  const p = await b.newPage({ viewport: vp, deviceScaleFactor: name.endsWith('-m') ? 2 : 1 });
  p.on('console', (m) => m.type() !== 'log' && console.log(name, m.type(), m.text()));
  await p.goto(`${BASE}/?3d&poster`, { waitUntil: 'load' });
  await p.waitForFunction(() => window.__poster, null, { timeout: 120000 });
  const data = await p.evaluate(() => window.__poster);
  writeFileSync(`/tmp/ce/${name}.png`, Buffer.from(data.split(',')[1], 'base64'));
  console.log('saved', name);
  await p.close();
}
await b.close();
