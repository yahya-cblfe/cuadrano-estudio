// Full-site QA (local server, SwiftShader): every ES/CA/EN page on desktop + mobile.
// Checks: console/page errors, failed requests, third-party requests, horizontal overflow, cookies + storage,
// every internal link and #anchor, the contact form (consent required, mailto fallback), and the 3D walkthroughs
// (load on click, move, day/night, exit), and the language suggestion bar (per browser locale). Usage: node tools/check.mjs   (needs ./serve-local.sh)
import { launch, BASE, sleep } from './pw.mjs';
const PAGES = ['', 'soluciones-ia.html', 'webs-3d.html', 'recorridos-3d.html', 'recepcionista-ia.html', 'camara-mesas.html', 'privacidad.html', 'aviso-legal.html', 'cookies.html', 'creditos.html', '404.html', 'visor-3d.html'];
const URLS = PAGES.flatMap((p) => [`/${p}`, `/ca/${p}`, `/en/${p}`]);
const VPS = { desktop: { viewport: { width: 1440, height: 900 } }, mobile: { viewport: { width: 360, height: 760 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true } };
const origin = new URL(BASE).origin;
const problems = [], notes = [];
const links = new Map(); // url -> from
const anchorsByPage = new Map();
const b = await launch();
for (const [vp, opts] of Object.entries(VPS)) {
  const ctx = await b.newContext(opts);
  for (const path of URLS) {
    const p = await ctx.newPage();
    const tag = `${vp} ${path}`;
    p.on('pageerror', (e) => problems.push(`${tag}: pageerror ${e.message}`));
    p.on('console', (m) => { if (m.type() === 'error') problems.push(`${tag}: console ${m.text()}`); });
    p.on('requestfailed', (r) => problems.push(`${tag}: requestfailed ${r.url()} ${r.failure()?.errorText}`));
    p.on('response', (r) => { if (r.status() >= 400 && !r.url().endsWith('/404.html')) problems.push(`${tag}: HTTP ${r.status()} ${r.url()}`); });
    p.on('request', (r) => { const u = new URL(r.url()); if (!['data:', 'blob:'].includes(u.protocol) && u.origin !== origin) problems.push(`${tag}: third-party request ${r.url()}`); });
    await p.goto(BASE + path, { waitUntil: 'load' });
    await sleep(400);
    // scroll through so lazy images/videos load
    await p.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += innerHeight * .8) { scrollTo(0, y); await new Promise((r) => setTimeout(r, 60)); } scrollTo(0, 0); });
    await sleep(300);
    const info = await p.evaluate(() => ({
      over: document.documentElement.scrollWidth - innerWidth,
      ids: [...document.querySelectorAll('[id]')].map((e) => e.id),
      hrefs: [...document.querySelectorAll('a[href]')].map((a) => a.href),
      ls: localStorage.length, ss: sessionStorage.length, cookie: document.cookie,
      title: document.title, h1: document.querySelectorAll('h1').length,
      text: document.body.innerText,
      imgsNoAlt: [...document.querySelectorAll('img:not([alt])')].length,
      brokenImgs: [...document.images].filter((i) => i.complete && i.naturalWidth === 0 && i.getAttribute('loading') !== 'lazy').map((i) => i.src),
    }));
    if (info.over > 1) problems.push(`${tag}: horizontal overflow ${info.over}px`);
    if (info.ls || info.ss || info.cookie) problems.push(`${tag}: storage used ls=${info.ls} ss=${info.ss} cookie=${info.cookie}`);
    if (info.h1 !== 1) problems.push(`${tag}: ${info.h1} h1 elements`);
    if (info.imgsNoAlt) problems.push(`${tag}: ${info.imgsNoAlt} img without alt`);
    if (info.brokenImgs.length) problems.push(`${tag}: broken images ${info.brokenImgs.join(', ')}`);
    if (/lorem ipsum|coming soon|pr[oó]ximamente|properament/i.test(info.text) || /\bTODO\b|FIXME|\[NOMBRE|\[NIF|\[DIRECCI/.test(info.text) && !/aviso-legal|privacidad/.test(path)) problems.push(`${tag}: placeholder text found`);
    anchorsByPage.set(new URL(BASE + path).href, new Set(info.ids));
    for (const h of info.hrefs) if (!links.has(h)) links.set(h, tag);
    await p.close();
  }
  const ck = await ctx.cookies();
  if (ck.length) problems.push(`${vp}: cookies set: ${ck.map((c) => c.name).join(', ')}`);
  await ctx.close();
}

// ---- links + anchors
const ext = new Set();
for (const [h, from] of links) {
  const u = new URL(h);
  if (u.protocol === 'mailto:') { if (!/^mailto:estudio@cuadrano\.com/.test(h)) problems.push(`${from}: odd mailto ${h}`); continue; }
  if (u.origin !== origin) { ext.add(u.href.split('#')[0]); continue; }
  const page = u.origin + u.pathname;
  const r = await fetch(page);
  if (!r.ok) { problems.push(`${from}: broken link ${h} (${r.status})`); continue; }
  if (u.hash && u.hash.length > 1) {
    const key = [...anchorsByPage.keys()].find((k) => k === page || k === page.replace(/index\.html$/, ''));
    const ids = key ? anchorsByPage.get(key) : new Set((await r.text()).match(/id="([^"]+)"/g)?.map((m) => m.slice(4, -1)) || []);
    if (!ids.has(decodeURIComponent(u.hash.slice(1)))) problems.push(`${from}: missing anchor ${h}`);
  }
}
notes.push(`internal links checked: ${[...links.keys()].filter((h) => h.startsWith(origin)).length}; external: ${[...ext].join(' ')}`);

// ---- contact form: consent is required; with the Worker endpoint the POST is intercepted (mocked, nothing is sent),
// without it the mail app is opened with the message
{
  const ctx = await b.newContext(VPS.desktop); const p = await ctx.newPage();
  const cdp = await ctx.newCDPSession(p); await cdp.send('Page.enable');
  let nav = null; cdp.on('Page.frameRequestedNavigation', (e) => { nav = e.url; });
  let posted = null;
  await ctx.route(/workers\.dev\/contact/, async (r) => {
    if (r.request().method() === 'POST') posted = JSON.parse(r.request().postData() || '{}');
    await r.fulfill({ status: 200, contentType: 'application/json', headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': 'content-type,accept' }, body: '{"ok":true}' });
  });
  for (const lang of ['', 'ca/', 'en/']) {
    nav = null; posted = null;
    await p.goto(`${BASE}/${lang}#contacto`, { waitUntil: 'load' });
    const ep = await p.getAttribute('.form', 'data-endpoint');
    await p.fill('#f-name', 'Prueba QA'); await p.fill('#f-biz', 'Negocio QA'); await p.fill('#f-contact', 'qa@example.com');
    await p.check('input[name=interes] >> nth=0'); await p.fill('#f-msg', 'Mensaje de prueba');
    await p.click('.form button[type=submit]'); await sleep(300);
    const blocked = await p.evaluate(() => !document.querySelector('input[name=privacidad]').checkValidity());
    if (!blocked || nav || posted) problems.push(`form ${lang || 'es'}: submitted without consent`);
    await p.check('input[name=privacidad]'); await p.click('.form button[type=submit]'); await sleep(800);
    const st = await p.textContent('[data-status]');
    if (ep) {
      if (!posted || posted.consent !== true || posted.nombre !== 'Prueba QA') problems.push(`form ${lang || 'es'}: no POST to ${ep} (${JSON.stringify(posted)})`);
      else notes.push(`form ${lang || 'es'}: POST (mocked) to ${ep} ok · status "${st.trim()}"`);
    } else if (!nav || !nav.startsWith('mailto:estudio@cuadrano.com?subject=')) problems.push(`form ${lang || 'es'}: no mailto navigation (${nav})`);
    else notes.push(`form ${lang || 'es'}: mailto ok · status "${st}"`);
  }
  await ctx.close();
}

// ---- language suggestion: shown only when the browser prefers another of our languages, links to the same page there,
// stays hidden for the session after dismiss or a switcher click (sessionStorage only: no cookie, no localStorage)
for (const [vp, opts] of Object.entries(VPS)) {
  const lb = async (locale, path, steps = async () => {}) => {
    const ctx = await b.newContext({ ...opts, locale }); const p = await ctx.newPage();
    await p.goto(BASE + path, { waitUntil: 'load' }); await steps(p);
    const r = await p.evaluate(() => { const a = document.querySelector('.lb a'); return { href: a?.href ?? null, lang: document.querySelector('.lb')?.lang, ls: localStorage.length, cookie: document.cookie }; });
    await ctx.close(); return r;
  };
  const want = (tag, r, href, lang) => {
    if (r.href !== href || (href && r.lang !== lang)) problems.push(`${vp} langbar ${tag}: got ${r.href} (${r.lang}), want ${href}`);
    else notes.push(`${vp} langbar ${tag}: ${href ? `offers ${href.slice(origin.length)} (${lang})` : 'none'} ok`);
    if (r.ls || r.cookie) problems.push(`${vp} langbar ${tag}: localStorage/cookie used`);
  };
  want('en-US on /', await lb('en-US', '/'), `${origin}/en/`, 'en');
  want('es-ES on /', await lb('es-ES', '/'), null);
  want('es-ES on /en/', await lb('es-ES', '/en/'), `${origin}/`, 'es');
  want('ca-ES on /en/webs-3d.html', await lb('ca-ES', '/en/webs-3d.html'), `${origin}/ca/webs-3d.html`, 'ca');
  want('en-US on /404.html', await lb('en-US', '/404.html'), null);
  want('en-US on / after dismiss + reload', await lb('en-US', '/', async (p) => {
    await p.click('.lb button'); if (await p.$('.lb')) problems.push(`${vp} langbar: still there after dismiss`);
    await p.reload({ waitUntil: 'load' });
  }), null);
  want('es-ES on /en/ after switcher click + reload', await lb('es-ES', '/en/', async (p) => {
    await p.evaluate(() => document.querySelector('.lang a[hreflang=en]').addEventListener('click', (e) => e.preventDefault()));
    await p.click('.lang a[hreflang=en]'); await p.reload({ waitUntil: 'load' });
  }), null);
}

// ---- header fit + language pill layout: the menu button and switcher stay on screen on small phones (the bar clips its
// overflow, so a too-wide header never shows up as page overflow), and the pill never covers the breadcrumb or heading
for (const w of [320, 360, 375, 390, 414, 641, 700, 860, 900]) {
  for (const [locale, path] of [['es-ES', '/en/creditos.html'], ['en-US', '/creditos.html'], ['fr-FR', '/ca/creditos.html'], ['fr-FR', '/ca/']]) {
    const ctx = await b.newContext({ viewport: { width: w, height: 760 }, locale }); const p = await ctx.newPage();
    await p.goto(BASE + path, { waitUntil: 'load' });
    const r = await p.evaluate(() => {
      const box = (s) => { const e = document.querySelector(s); const q = e?.getBoundingClientRect(); return q && q.width ? q : null; };
      const out = (q) => q && (q.left < 0 || q.right > innerWidth);
      const pill = box('.lb-in'); let hit = false;
      for (const s of ['.crumbs', 'h1']) { const e = document.querySelector(s); if (!e || !pill) continue; const g = document.createRange(); g.selectNodeContents(e);
        if ([...g.getClientRects()].some((c) => c.left < pill.right && c.right > pill.left && c.top < pill.bottom && c.bottom > pill.top)) hit = true; }
      return { menu: out(box('[data-menu]')), lang: out(box('.lang')), brand: out(box('.brand .mark')), pill: !!pill, pillOut: out(pill), hit, to: document.querySelector('.lb a')?.getAttribute('hreflang') };
    });
    const tag = `${w}px ${locale} ${path}`;
    if (r.menu || r.lang || r.brand) problems.push(`${tag}: header off-screen (menu=${r.menu} lang=${r.lang} brand=${r.brand})`);
    if (!r.pill) problems.push(`${tag}: no language pill`);
    if (r.pillOut) problems.push(`${tag}: language pill off-screen`);
    if (r.hit) problems.push(`${tag}: language pill overlaps breadcrumb/heading`);
    if (locale === 'fr-FR' && r.to !== 'en') problems.push(`${tag}: fr browser should be offered English, got ${r.to}`);
    await ctx.close();
  }
}
notes.push('header fit + language pill layout: 320-900 px ok');

// ---- 3D viewer (visor-3d.html?s=…): no GLB before opening, walk + night + exit for villa/masia, rooms + dusk for casa
for (const [vp, opts] of Object.entries(VPS)) {
  const ctx = await b.newContext(opts);
  // the cookie banner (GA4 consent) would cover the viewer controls: answer it up front for these pages
  await ctx.addInitScript(() => { try { localStorage.setItem('cq-consent', 'denied'); } catch {} });
  { const p = await ctx.newPage(); const glbs = []; p.on('request', (r) => { if (r.url().endsWith('.glb')) glbs.push(r.url()); });
    await p.goto(`${BASE}/recorridos-3d.html`, { waitUntil: 'load' }); await sleep(800);
    if (glbs.length) problems.push(`${vp} recorridos: GLB requested on the listing page`);
    const n = await p.$$eval('a[href*="visor-3d.html?s="]', (as) => as.length);
    if (n < 3) problems.push(`${vp} recorridos: only ${n} "Ver en 3D" links`);
    await p.close(); }
  for (const [lp, id] of [['', 'villa'], ['', 'masia'], ['', 'casa'], ['en/', 'villa'], ['en/', 'casa']]) {
    const p = await ctx.newPage();
    const errs = []; p.on('pageerror', (e) => errs.push(e.message)); p.on('console', (m) => { if (m.type() === 'error') errs.push(m.text()); });
    p.on('response', (r) => { if (r.status() >= 400) errs.push(`HTTP ${r.status()} ${r.url()}`); });
    await p.goto(`${BASE}/${lp}visor-3d.html?s=${id}`, { waitUntil: 'load' });
    const live = await p.waitForSelector('.walk-stage.live', { timeout: 120000 }).then(() => true).catch(() => { problems.push(`${vp} visor ${id}: never became live`); return false; });
    if (!live) { await p.close(); continue; }
    if (id === 'casa') {
      await p.click('.pano-rooms .walk-chip >> nth=1'); await sleep(1500);
      await p.click('.walk-dn'); await sleep(1500);
      await p.screenshot({ path: `/tmp/qa-visor-${vp}-${lp.replace("/", "")}${id}.png` });
      notes.push(`${vp} visor ${lp}casa: live, room + dusk ok`);
    } else {
      const before = await p.evaluate(() => { const w = document.querySelector('.walk-stage').__walk; return [w.pos.x, w.pos.z]; });
      if (vp === 'desktop') { await p.focus('.walk-canvas'); await p.keyboard.down('KeyW'); await sleep(2500); await p.keyboard.up('KeyW'); }
      else { // touch: push the joystick up (falls back to the arrow pad if there is no joystick)
        const j = await p.$('.walk-joy');
        if (j) { const bb = await j.boundingBox(); const cx = bb.x + bb.width / 2, cy = bb.y + bb.height / 2; await p.mouse.move(cx, cy); await p.mouse.down(); await p.mouse.move(cx, cy - 40, { steps: 4 }); await sleep(2500); await p.mouse.up(); }
        else { const f = await p.$('.walk-fwd'); const bb = await f.boundingBox(); await p.mouse.move(bb.x + 20, bb.y + 20); await p.mouse.down(); await sleep(2500); await p.mouse.up(); }
      }
      await sleep(200);
      const after = await p.evaluate(() => { const w = document.querySelector('.walk-stage').__walk; return [w.pos.x, w.pos.z, w.ok(w.pos.x, w.pos.z)]; });
      const moved = Math.hypot(after[0] - before[0], after[1] - before[1]);
      if (moved < 0.25) problems.push(`${vp} visor ${id}: did not move (${moved.toFixed(2)} m)`);
      if (!after[2]) problems.push(`${vp} visor ${id}: ended outside walkable area`);
      await p.click('.walk-dn'); await sleep(200);
      await p.screenshot({ path: `/tmp/qa-visor-${vp}-${lp.replace("/", "")}${id}.png` });
      notes.push(`${vp} visor ${lp}${id}: live, moved ${moved.toFixed(2)} m, night ok`);
    }
    await Promise.all([p.waitForURL(/recorridos-3d\.html#/, { timeout: 10000 }).catch(() => problems.push(`${vp} visor ${id}: exit did not return`)), p.click('.walk-tools .walk-ico >> nth=-1')]);
    for (const e of errs) problems.push(`${vp} visor ${id}: ${e}`);
    await p.close();
  }
  await ctx.close();
}
await b.close();
console.log(notes.join('\n'));
console.log(problems.length ? `\n${problems.length} PROBLEMS:\n` + [...new Set(problems)].join('\n') : '\nALL CHECKS PASSED');
process.exit(problems.length ? 1 : 0);
