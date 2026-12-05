// Cuadrano Estudio · site.js: small progressive enhancements. Everything works without it.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
// every film ships as H.264 .mp4 + VP9 .webm (smaller); take the WebM where the browser plays it
const webm = (() => { try { return document.createElement('video').canPlayType('video/webm; codecs="vp9"') === 'probably'; } catch { return false; } })();
const vsrc = (u) => (webm && u ? u.replace(/\.mp4(\?|$)/, '.webm$1') : u);
const LANG = ['ca', 'en'].includes(document.documentElement.lang) ? document.documentElement.lang : 'es';
const ca = LANG === 'ca';
const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

// ---- top bar becomes solid after scrolling
const bar = $('[data-topbar]');
if (bar) {
  const f = () => bar.classList.toggle('solid', scrollY > 24);
  addEventListener('scroll', f, { passive: true }); f();
}

// ---- reveal on scroll
const io = new IntersectionObserver((es) => {
  for (const e of es) if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); }
}, { threshold: 0.12, rootMargin: '0px 0px -6% 0px' });
$$('[data-reveal]').forEach((el, i) => { el.style.transitionDelay = `${(i % 4) * 70}ms`; io.observe(el); });

// ---- films and loops: load + play only while visible, each with a visible pause/play button (WCAG 2.2.2).
// A visitor's own choice wins: once paused by hand, a film stays paused; with reduced motion nothing starts by
// itself, but the button still lets the visitor start (and load) a film on purpose.
const VCTL = { es: ['Pausar el vídeo', 'Reproducir el vídeo', 'Pausa', 'Play'], ca: ['Atura el vídeo', 'Reprodueix el vídeo', 'Pausa', 'Play'], en: ['Pause the video', 'Play the video', 'Pause', 'Play'] }[LANG];
const ICO_PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';
const ICO_PLAY = '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4v16l13-8z"/></svg>';
// phones / Save-Data get the lighter cut when one exists (data-src-m); `mq` is the "small screen" query for that film
function loadVideo(box, v, mq = '(max-width: 900px)') {
  if (!v.dataset.src || v.getAttribute('src')) return;
  v.src = vsrc((v.dataset.srcM && (matchMedia(mq).matches || navigator.connection?.saveData)) ? v.dataset.srcM : v.dataset.src);
  v.addEventListener('playing', () => box.classList.add('playing'), { once: true });
}
function addVideoControl(box, v, mq) {
  if (!v || box.querySelector(':scope > .vctl, :scope .vctl')) return;
  const b = document.createElement('button');
  b.type = 'button'; b.className = 'vctl';
  const sync = () => {
    const on = !v.paused && !v.ended;
    b.innerHTML = (on ? ICO_PAUSE : ICO_PLAY) + `<span>${on ? VCTL[2] : VCTL[3]}</span>`;
    b.setAttribute('aria-label', on ? VCTL[0] : VCTL[1]);
  };
  b.addEventListener('click', () => {
    if (v.paused) { box.dataset.user = 'play'; loadVideo(box, v, mq); v.play().catch(() => {}); }
    else { box.dataset.user = 'pause'; v.pause(); }
  });
  v.addEventListener('play', sync); v.addEventListener('pause', sync); sync();
  (box.querySelector('.bframe-view') || box).append(b);
}
const autoBoxes = $$('.demo, [data-loop], [data-autoplay]');
autoBoxes.forEach((f) => addVideoControl(f, f.querySelector('video')));
if (!reduced) {
  const vio = new IntersectionObserver((es) => {
    for (const e of es) {
      const v = e.target.querySelector('video');
      if (!v) continue;
      if (e.isIntersecting) {
        if (e.target.dataset.user === 'pause') continue;
        loadVideo(e.target, v);
        v.play().catch(() => {});
      } else v.pause();
    }
  }, { threshold: 0.35 });
  autoBoxes.forEach((f) => vio.observe(f));
}

// ---- pointer spotlight on cards
if (matchMedia('(pointer: fine)').matches) {
  addEventListener('pointermove', (e) => {
    const c = e.target.closest?.('[data-spot]');
    if (!c) return;
    const r = c.getBoundingClientRect();
    c.style.setProperty('--mx', `${e.clientX - r.left}px`); c.style.setProperty('--my', `${e.clientY - r.top}px`);
  }, { passive: true });
}

// ---- example chat plays once when visible
const chat = $('[data-chat]');
if (chat && !reduced) {
  const msgs = $$('.msg', chat), typing = $('.typing', chat);
  const run = async () => {
    const wait = (ms) => new Promise((r) => setTimeout(r, ms));
    for (const m of msgs) {
      if (m.classList.contains('a') || m.classList.contains('sys')) { typing.classList.add('on'); m.before(typing); await wait(900); typing.classList.remove('on'); }
      m.classList.add('in'); await wait(650);
    }
  };
  new IntersectionObserver((es, o) => { if (es[0].isIntersecting) { o.disconnect(); run(); } }, { threshold: 0.4 }).observe(chat);
} else if (chat) $$('.msg', chat).forEach((m) => m.classList.add('in'));

// ---- floor plan: tables change state slowly (illustrative)
for (const svg of $$('.floor')) {
  const panel = svg.closest('.panel, section') || document;
  const t = $$('[data-t]', svg), free = $('[data-free]', panel), busy = $('[data-busy]', panel);
  const count = () => { const b = t.filter((x) => x.classList.contains('busy')).length; if (free) free.textContent = t.length - b; if (busy) busy.textContent = b; };
  count();
  if (!reduced) setInterval(() => {
    if (document.hidden) return;
    const x = t[Math.floor(Math.random() * t.length)];
    x.classList.toggle('busy'); x.classList.toggle('free'); count();
  }, 2400);
}

// ---- contact form -> mailto with a readable body
const form = $('[data-mailform]');
if (form) {
  const ep = form.dataset.endpoint; // set at build time once the contact Worker is deployed
  const st = $('[data-status]', form);
  const btn = $('button[type=submit]', form);
  const contact = form.elements.contacto;
  const MAIL = 'estudio@cuadrano.com';
  const L = LANG === 'en'
    ? { s: 'Enquiry from the website', n: 'Name', b: 'Business', t: 'Type', c: 'Contact', i: 'Interested in', m: 'Message',
        opened: 'Your email app should have opened. If it didn\'t, write to us at estudio@cuadrano.com.',
        sending: 'Sending…', ok: 'Received! We\'ll reply within 24 hours.',
        err: 'We couldn\'t send your message. Please try again or email us directly: ',
        rate: 'You\'ve sent several messages in a row. Please wait a few minutes or email us directly: ',
        invalid: 'Please check: ', badContact: 'Enter a phone number (at least 9 digits) or a valid email address.',
        consentL: 'Privacy', consentY: 'I have read and accept the privacy policy',
        f: { nombre: 'your name', negocio: 'the business', tipo: 'the type of business', contacto: 'the phone or email', mensaje: 'the message (max. 3,000 characters)', consent: 'the privacy checkbox' } }
    : ca
    ? { s: 'Consulta des del web', n: 'Nom', b: 'Negoci', t: 'Tipus', c: 'Contacte', i: "M'interessa", m: 'Missatge',
        opened: "S'ha obert el teu programa de correu. Si no s'obre, escriu-nos a estudio@cuadrano.com.",
        sending: 'Enviant…', ok: 'Rebut! Et responem en menys de 24 h.',
        err: 'No hem pogut enviar el missatge. Torna-ho a provar o escriu-nos directament: ',
        rate: 'Has enviat diversos missatges seguits. Espera uns minuts o escriu-nos directament: ',
        invalid: 'Revisa les dades: ', badContact: 'Escriu un telèfon (mínim 9 xifres) o un correu vàlid.',
        consentL: 'Privadesa', consentY: "He llegit i accepto la política de privadesa",
        f: { nombre: 'el teu nom', negocio: 'el negoci', tipo: 'el tipus de negoci', contacto: 'el telèfon o correu', mensaje: 'el missatge (màx. 3000 caràcters)', consent: 'la casella de privadesa' } }
    : { s: 'Consulta desde la web', n: 'Nombre', b: 'Negocio', t: 'Tipo', c: 'Contacto', i: 'Me interesa', m: 'Mensaje',
        opened: 'Se ha abierto tu programa de correo. Si no se abre, escríbenos a estudio@cuadrano.com.',
        sending: 'Enviando…', ok: '¡Recibido! Te contestamos en menos de 24 h.',
        err: 'No hemos podido enviar el mensaje. Prueba de nuevo o escríbenos directamente: ',
        rate: 'Has enviado varios mensajes seguidos. Espera unos minutos o escríbenos directamente: ',
        invalid: 'Revisa los datos: ', badContact: 'Escribe un teléfono (mínimo 9 cifras) o un email válido.',
        consentL: 'Privacidad', consentY: 'He leído y acepto la política de privacidad',
        f: { nombre: 'tu nombre', negocio: 'el negocio', tipo: 'el tipo de negocio', contacto: 'el teléfono o email', mensaje: 'el mensaje (máx. 3000 caracteres)', consent: 'la casilla de privacidad' } };
  // same rule as the Worker: an email, or a phone number with 9–15 digits
  const okContact = (v) => {
    if (/^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[a-z]{2,}$/i.test(v)) return true;
    const n = v.replace(/\D/g, '').length;
    return /^\+?[\d\s().-]{7,24}$/.test(v) && n >= 9 && n <= 15;
  };
  if (contact) contact.addEventListener('input', () => contact.setCustomValidity(''));
  const mailtoUrl = (d) => {
    const body = [
      `${L.n}: ${d.get('nombre')}`, `${L.b}: ${d.get('negocio')}`, `${L.t}: ${d.get('tipo')}`, `${L.c}: ${d.get('contacto')}`,
      `${L.i}: ${d.getAll('interes').join(', ') || '-'}`, '', `${L.m}:`, d.get('mensaje') || '-',
      '', `${L.consentL}: ${L.consentY}.`,
    ].join('\n');
    return `mailto:${MAIL}?subject=${encodeURIComponent(`${L.s} · ${d.get('negocio')}`)}&body=${encodeURIComponent(body)}`;
  };
  const say = (state, text, d) => {
    if (!st) return;
    st.dataset.state = state;
    st.textContent = text;
    if (d) { // failure: offer the mail app as a fallback, with the message already written
      const a = document.createElement('a');
      a.href = mailtoUrl(d); a.textContent = MAIL;
      st.append(a, '.');
    }
  };
  form.addEventListener('submit', async (e) => {
    e.preventDefault();
    if (contact) contact.setCustomValidity(okContact(contact.value.trim()) ? '' : L.badContact);
    if (!form.reportValidity()) return;
    const d = new FormData(form);
    if (!ep) { location.href = mailtoUrl(d); say('ok', L.opened); return; } // no Worker configured yet
    if (form.dataset.busy) return;
    form.dataset.busy = '1';
    btn.disabled = true; btn.setAttribute('aria-busy', 'true');
    say('sending', L.sending);
    const payload = {};
    for (const k of ['nombre', 'negocio', 'tipo', 'contacto', 'mensaje', 'lang', 'web']) payload[k] = (d.get(k) || '').toString();
    payload.interes = d.getAll('interes');
    payload.consent = d.get('privacidad') === '1';
    try {
      const r = await fetch(ep, {
        method: 'POST', mode: 'cors', credentials: 'omit',
        headers: { 'Content-Type': 'application/json', Accept: 'application/json' },
        body: JSON.stringify(payload),
        signal: AbortSignal.timeout ? AbortSignal.timeout(15000) : undefined,
      });
      const j = await r.json().catch(() => ({}));
      if (r.ok && j.ok) { say('ok', L.ok); form.reset(); }
      else if (r.status === 400 && j.error === 'validation' && j.fields?.length) say('error', L.invalid + j.fields.map((k) => L.f[k] || k).join(', ') + '.');
      else if (r.status === 429) say('error', L.rate, d);
      else say('error', L.err, d);
    } catch {
      say('error', L.err, d);
    } finally {
      delete form.dataset.busy;
      btn.disabled = false; btn.removeAttribute('aria-busy');
    }
  });
}

// ---- hero film: starts after the page has loaded (the poster is the LCP), never by itself with reduced motion / Save-Data
const hv = $('[data-hero-video]');
if (hv) {
  const v = $('video', hv);
  addVideoControl(hv, v, '(max-width: 760px)');
  if (!reduced && !navigator.connection?.saveData) {
    const start = () => { if (hv.dataset.user === 'pause') return; loadVideo(hv, v, '(max-width: 760px)'); v.play().catch(() => {}); };
    const idle = window.requestIdleCallback || ((f) => setTimeout(f, 300));
    const kick = () => idle(start, { timeout: 2000 });
    document.readyState === 'complete' ? kick() : addEventListener('load', kick, { once: true });
    new IntersectionObserver((es) => { for (const e of es) if (v.getAttribute('src') && hv.dataset.user !== 'pause') (e.isIntersecting ? v.play().catch(() => {}) : v.pause()); }).observe(hv);
  }
}

// ---- 3D viewers: first-person walk (GLB) or 360° rooms (panoramas), loaded only on demand
const SCN = $('#viewer-scenes') ? JSON.parse($('#viewer-scenes').textContent) : null;
const hasGL = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; } })();
const coarse = matchMedia('(max-width: 760px), (pointer: coarse)').matches;
const VW = LANG === 'en'
  ? { load: 'Loading…', pct: 'Loading the model', fail: 'This device can\'t display the 3D view. Here is an image of the scene instead.' }
  : ca
  ? { load: 'Carregant…', pct: 'Carregant el model', fail: "Aquest dispositiu no pot mostrar el 3D. Aquí tens una imatge de l'escena." }
  : { load: 'Cargando…', pct: 'Cargando el modelo', fail: 'Este dispositivo no puede mostrar el 3D. Aquí tienes una imagen de la escena.' };
function viewerFallback(stage, sc) {
  const d = document.createElement('div'); d.className = 'viewer-fallback';
  const im = document.createElement('img'); im.src = sc.poster; im.alt = '';
  const p = document.createElement('p'); p.textContent = VW.fail;
  d.append(im, p); stage.append(d);
}
// resolves to the mounted viewer ({dispose}) or null when the device can't show 3D
async function mountViewer(stage, id) {
  const sc = SCN[id], msg = $('[data-walk-load]', stage);
  if (!hasGL || (navigator.deviceMemory ?? 8) <= 2) { viewerFallback(stage, sc); return null; }
  msg.hidden = false; msg.textContent = VW.load; stage.classList.add('loading');
  const lang = LANG;
  try {
    const v = sc.kind === 'pano'
      ? await import('./pano360.js?v=b456e80e96').then((m) => m.mountPano(stage, { rooms: sc.rooms, lang, mobile: coarse }))
      : await import('./walk3d.js?v=b456e80e96').then((m) => m.mountWalk(stage, { id, lang, mobile: coarse, onProgress: (f) => { msg.textContent = `${VW.pct} · ${Math.round(f * 100)}${LANG === 'en' ? '' : ' '}%`; } }));
    msg.hidden = true; stage.classList.remove('loading'); stage.classList.add('live');
    stage.querySelector('canvas')?.focus({ preventScroll: true });
    return v;
  } catch (e) {
    console.warn('[viewer]', e); msg.hidden = true; stage.classList.remove('loading'); viewerFallback(stage, sc); return null;
  }
}

// full-screen page: visor-3d.html?s=<scene>
const viewer = $('[data-viewer]');
if (viewer && SCN) {
  const q = new URLSearchParams(location.search).get('s');
  const id = SCN[q] ? q : 'casa';
  document.title = `${SCN[id].title} · Cuadrano Estudio`;
  $('[data-viewer-title]').textContent = SCN[id].title;
  const stage = $('.walk-stage', viewer);
  stage.addEventListener('walk:exit', () => { location.href = `${viewer.dataset.back}#${id}`; });
  mountViewer(stage, id);
}

// large inline viewer with scene tabs (recorridos-3d.html#visor)
const iv = $('[data-inline-viewer]');
if (iv && SCN) {
  let id = 'casa', cur = null, busy = false;
  const poster = $('.walk-poster', iv), go = $('[data-go]', iv), desc = $('[data-vdesc]'), full = $('[data-vfull]');
  const reset = () => {
    cur?.dispose?.(); cur = null;
    iv.classList.remove('live', 'loading');
    $$('.viewer-fallback', iv).forEach((n) => n.remove());
  };
  const start = async () => {
    if (busy) return; busy = true;
    const want = id; const v = await mountViewer(iv, want); busy = false;
    if (want !== id) { v?.dispose?.(); iv.classList.remove('live'); return; } // tab changed while loading
    cur = v;
  };
  const pick = (next, run) => {
    if (next === id && !run) return;
    id = next; reset();
    poster.src = SCN[id].poster; if (desc) desc.textContent = SCN[id].desc; if (full) full.href = `visor-3d.html?s=${id}`;
    $$('[data-vtabs] [role=tab]').forEach((b) => b.setAttribute('aria-selected', String(b.dataset.scene === id)));
    if (run) start();
  };
  $$('[data-vtabs] [role=tab]').forEach((b) => b.addEventListener('click', () => pick(b.dataset.scene, iv.classList.contains('live'))));
  go.addEventListener('click', start);
  iv.addEventListener('walk:exit', () => reset());
}

// gallery filter (recorridos-3d.html#galeria)
const gf = $('[data-gfilter]');
if (gf) gf.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  $$('button', gf).forEach((x) => x.setAttribute('aria-pressed', String(x === b)));
  const f = b.dataset.f;
  $$('[data-gal] .gcard').forEach((c) => { c.hidden = f !== '*' && !c.dataset.k.split(' ').includes(f); });
});

// ---- language suggestion (never a redirect): the browser prefers another of our languages -> offer this same page
// in it, worded in that language. Hidden for the rest of the session once dismissed or after any switcher click.
const LBK = 'cq-lang';
const lbSeen = (set) => { try { if (set) sessionStorage.setItem(LBK, '1'); return !!sessionStorage.getItem(LBK); } catch { return false; } };
$$('.lang a[hreflang], .foot-bottom a[hreflang]').forEach((a) => a.addEventListener('click', () => lbSeen(true)));
const lbWant = (() => { // first browser language we have an answer for; anything else (fr, de, …) reads English best
  for (const l of navigator.languages?.length ? navigator.languages : [navigator.language || '']) {
    const p = l.toLowerCase().split('-')[0];
    if (p === 'ca' || p === 'en') return p;
    if (['es', 'gl', 'eu'].includes(p)) return 'es';
  }
  return navigator.languages?.length || navigator.language ? 'en' : null; // no language at all: suggest nothing
})();
const lbTo = lbWant && $(`.lang a[hreflang="${lbWant}"]`); // the header switcher already links to this page in each language
if (bar && lbTo && lbWant !== LANG && !/404\.html$/.test(lbTo.pathname) && !lbSeen()) { // 404: language is swapped by path
  const T = {
    es: ['Sugerencia de idioma', 'Esta página también está en castellano.', 'Ver en castellano', 'Cerrar'],
    ca: ["Suggeriment d'idioma", 'Aquesta pàgina també està en català.', 'Veure-la en català', 'Tanca'],
    en: ['Language suggestion', 'This page is also available in English.', 'View in English', 'Close'],
  }[lbWant];
  const lb = document.createElement('div');
  lb.className = 'lb'; lb.lang = lbWant; lb.setAttribute('role', 'region'); lb.setAttribute('aria-label', T[0]);
  lb.innerHTML = `<div class="wrap"><div class="lb-in"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.6 3.8 9s-1.3 6.4-3.8 9c-2.5-2.6-3.8-5.6-3.8-9S9.5 5.6 12 3z"/></svg><p>${T[1]}</p><a href="${lbTo.getAttribute('href')}" hreflang="${lbWant}">${T[2]}</a><button type="button" aria-label="${T[3]}"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div></div>`;
  $('a', lb).addEventListener('click', () => lbSeen(true));
  $('button', lb).addEventListener('click', () => {
    const had = lb.contains(document.activeElement);
    lbSeen(true); lb.remove();
    if (had) $('.lang a[aria-current]')?.focus(); // keyboard users land back on the language switcher
  });
  bar.after(lb);
  addEventListener('pageshow', (e) => { if (e.persisted && lbSeen()) lb.remove(); }); // Back from the other language (bfcache)
}

// mobile menu
const mb = $('[data-menu]');
if (mb) {
  const nav = $('#nav');
  const set = (o) => { mb.setAttribute('aria-expanded', String(o)); document.body.classList.toggle('menu-open', o); };
  mb.addEventListener('click', () => set(mb.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', (e) => { if (e.target.closest('a')) set(false); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape') set(false); });
}

// product demo clips (soluciones-ia): small muted loops, fetched and played only while on screen
const clips = $$('video[data-clip]');
clips.forEach((v) => addVideoControl(v.closest('figure') || v.parentElement, v));
if (clips.length && !reduced) {
  const cio2 = new IntersectionObserver((es) => {
    for (const e of es) {
      const box = e.target.closest('figure') || e.target.parentElement;
      if (box.dataset.user === 'pause') continue;
      e.isIntersecting ? e.target.play().catch(() => {}) : e.target.pause();
    }
  }, { threshold: 0.3 });
  clips.forEach((v) => cio2.observe(v));
}

// ---- figures: count up once when visible (the real number is already in the HTML)
const nums = $$('[data-count]');
if (nums.length && !reduced) {
  const cio = new IntersectionObserver((es) => {
    for (const e of es) {
      if (!e.isIntersecting) continue;
      cio.unobserve(e.target);
      const el = e.target, end = +el.dataset.count, t0 = performance.now(), dur = 1100 + end * 12;
      const step = (t) => { const k = Math.min(1, (t - t0) / dur); el.textContent = Math.round(end * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); };
      el.textContent = '0'; requestAnimationFrame(step);
    }
  }, { threshold: 0.6 });
  nums.forEach((n) => cio.observe(n));
}

// ---- "Pide una demo" links (?demo=<product>#contacto) pre-tick that product in the form
const demo = new URLSearchParams(location.search).get('demo');
if (demo) { const box = $(`input[data-demo="${CSS.escape(demo)}"]`); if (box) box.checked = true; }
