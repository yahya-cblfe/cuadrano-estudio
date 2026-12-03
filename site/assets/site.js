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
if (form) {
  const ep = form.dataset.endpoint; // set at build time once the contact Worker is deployed
  const st = $('[data-status]', form);
  const btn = $('button[type=submit]', form);
  const contact = form.elements.contacto;
  const MAIL = 'estudio@cuadrano.com';
  const L = ca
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

// ---- 3D walkthroughs (recorridos-3d.html): three.js + model load only when the visitor presses "Entrar"
const walks = $$('[data-walk]');
if (walks.length) {
  const gl = (() => { try { const c = document.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; } })();
  const lowMem = (navigator.deviceMemory ?? 8) <= 2;
  const coarse = matchMedia('(max-width: 760px), (pointer: coarse)').matches;
  const W = ca
    ? { load: 'Carregant el recorregut…', pct: 'Carregant el model', fail: "No s'ha pogut carregar el 3D en aquest dispositiu. Al costat tens imatges del recorregut.", no3d: 'Aquest dispositiu no pot mostrar el 3D. Al costat tens imatges del recorregut.' }
    : { load: 'Cargando el recorrido…', pct: 'Cargando el modelo', fail: 'No se ha podido cargar el 3D en este dispositivo. Al lado tienes imágenes del recorrido.', no3d: 'Este dispositivo no puede mostrar el 3D. Al lado tienes imágenes del recorrido.' };
  let active = null; // { stage, api }
  const close = () => {
    if (!active) return;
    const { stage, api } = active; active = null;
    if (document.fullscreenElement === stage) document.exitFullscreen?.();
    api?.dispose(); stage.classList.remove('live', 'loading');
    stage.querySelector('[data-walk-go]')?.focus({ preventScroll: true });
  };
  for (const card of walks) {
    const stage = card.querySelector('.walk-stage'), go = card.querySelector('[data-walk-go]'), msg = card.querySelector('[data-walk-load]');
    const fail = (t) => { msg.hidden = false; msg.dataset.err = ''; msg.textContent = t; stage.classList.remove('loading'); go.hidden = true; };
    if (!gl || lowMem) { fail(W.no3d); continue; }
    stage.addEventListener('walk:exit', close);
    go.addEventListener('click', async () => {
      close();
      const me = { stage, api: null }; active = me;
      stage.classList.add('loading'); msg.hidden = false; delete msg.dataset.err; msg.textContent = W.load;
      try {
        const m = await import('./walk3d.js');
        const api = await m.mountWalk(stage, { id: card.dataset.walk, lang: ca ? 'ca' : 'es', mobile: coarse,
          onProgress: (f) => { msg.textContent = `${W.pct} · ${Math.round(f * 100)} %`; } });
        if (active !== me) { api.dispose(); return; }
        me.api = api; msg.hidden = true; stage.classList.remove('loading'); stage.classList.add('live');
        stage.querySelector('.walk-canvas')?.focus({ preventScroll: true });
      } catch (e) {
        console.warn('[walk3d]', e); if (active === me) active = null; fail(W.fail);
      }
    });
  }
}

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
    if (!force) {
      // wait for the first interaction (on desktop the first mouse move), so a passive visit never pays for
      // WebGL; until then the poster shows a still of the same scene
      const evs = coarse ? ['pointerdown', 'touchstart', 'scroll', 'keydown'] : ['pointermove', 'pointerdown', 'wheel', 'scroll', 'keydown'];
      const go = () => { evs.forEach((ev) => removeEventListener(ev, go)); (window.requestIdleCallback || setTimeout)(start); };
      evs.forEach((ev) => addEventListener(ev, go, { once: true, passive: true }));
    } else {
      const idle = window.requestIdleCallback || ((f) => setTimeout(f, 200));
      const kick = () => idle(start, { timeout: 2500 });
      document.readyState === 'complete' ? kick() : addEventListener('load', kick, { once: true });
    }
  }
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
