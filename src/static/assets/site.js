// Cuadrano Estudio · site.js: small progressive enhancements. Everything works without it.
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const ca = document.documentElement.lang === 'ca';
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

// ---- gallery loops: load + play only while visible
if (!reduced) {
  const vio = new IntersectionObserver((es) => {
    for (const e of es) {
      const v = e.target.querySelector('video');
      if (!v) continue;
      if (e.isIntersecting) {
        if (!v.src) { v.src = v.dataset.src; v.addEventListener('playing', () => e.target.classList.add('playing'), { once: true }); }
        v.play().catch(() => {});
      } else v.pause();
    }
  }, { threshold: 0.35 });
  $$('.demo, [data-loop]').forEach((f) => vio.observe(f));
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
if (form) form.addEventListener('submit', (e) => {
  e.preventDefault();
  if (!form.reportValidity()) return;
  const d = new FormData(form);
  const L = ca
    ? { s: 'Consulta des del web', n: 'Nom', b: 'Negoci', t: 'Tipus', c: 'Contacte', i: "M'interessa", m: 'Missatge', ok: "S'ha obert el teu programa de correu. Si no s'obre, escriu-nos a estudio@cuadrano.com." }
    : { s: 'Consulta desde la web', n: 'Nombre', b: 'Negocio', t: 'Tipo', c: 'Contacto', i: 'Me interesa', m: 'Mensaje', ok: 'Se ha abierto tu programa de correo. Si no se abre, escríbenos a estudio@cuadrano.com.' };
  const body = [
    `${L.n}: ${d.get('nombre')}`, `${L.b}: ${d.get('negocio')}`, `${L.t}: ${d.get('tipo')}`, `${L.c}: ${d.get('contacto')}`,
    `${L.i}: ${d.getAll('interes').join(', ') || '-'}`, '', `${L.m}:`, d.get('mensaje') || '-',
  ].join('\n');
  const url = `mailto:estudio@cuadrano.com?subject=${encodeURIComponent(`${L.s} · ${d.get('negocio')}`)}&body=${encodeURIComponent(body)}`;
  location.href = url;
  const st = $('[data-status]', form); if (st) st.textContent = L.ok;
});

// ---- hero 3D: loaded late so it never delays first paint (see ARCHITECTURE.md §2)
const stage = $('[data-hero3d]');
if (stage) {
  const q = new URLSearchParams(location.search);
  const force = q.has('3d');
  const coarse = matchMedia('(max-width: 760px), (pointer: coarse)').matches;
  const saveData = navigator.connection?.saveData;
  const lowMem = (navigator.deviceMemory ?? 8) <= 2;
  const ok = force || (!reduced && !saveData && !lowMem);
  const start = () => import('./hero3d.js').then((m) => m.mountHero(stage, { mobile: coarse, poster: q.has('poster') })).catch((e) => console.warn('[hero3d]', e));
  if (ok) {
    if (coarse && !force) {
      // phones: wait for the first interaction, so a passive visit never pays for WebGL
      const evs = ['pointerdown', 'touchstart', 'scroll', 'keydown'];
      const go = () => { evs.forEach((ev) => removeEventListener(ev, go)); start(); };
      evs.forEach((ev) => addEventListener(ev, go, { once: true, passive: true }));
    } else {
      const idle = window.requestIdleCallback || ((f) => setTimeout(f, 200));
      const kick = () => idle(start, { timeout: 2500 });
      document.readyState === 'complete' ? kick() : addEventListener('load', kick, { once: true });
    }
  }
}
