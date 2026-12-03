// estudio-form: contact endpoint for estudio.cuadrano.com.
// POST /contact (JSON from site.js, or a plain urlencoded form post when JS is off)
// → validate → honeypot → per-IP rate limit → email to estudio@cuadrano.com via the Resend HTTP API.
// The Resend key is only ever read from env.RESEND_API_KEY (a Worker secret) and never logged or echoed.

const MAX_BODY = 16 * 1024;
const LIMITS = { nombre: 100, negocio: 120, tipo: 60, contacto: 120, interes: 80, mensaje: 3000 };
const MEM_WINDOW_MS = 10 * 60 * 1000; // per-isolate fallback limiter: 5 sends / 10 min / IP
const MEM_MAX = 5;
const memHits = new Map();

const EMAIL_RE = /^[^\s@<>()",;:]+@[^\s@<>()",;:]+\.[a-z]{2,}$/i;
const PHONE_RE = /^\+?[\d\s().-]{7,24}$/;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const allowed = env.ALLOWED_ORIGIN || 'https://estudio.cuadrano.com';
    const origin = request.headers.get('Origin') || '';
    const cors = origin === allowed
      ? { 'Access-Control-Allow-Origin': allowed, 'Vary': 'Origin' }
      : { 'Vary': 'Origin' };

    if (url.pathname !== '/contact') return json({ ok: false, error: 'not_found' }, 404, cors);

    if (request.method === 'OPTIONS') {
      if (origin !== allowed) return new Response(null, { status: 403, headers: cors });
      return new Response(null, {
        status: 204,
        headers: {
          ...cors,
          'Access-Control-Allow-Methods': 'POST, OPTIONS',
          'Access-Control-Allow-Headers': 'Content-Type, Accept',
          'Access-Control-Max-Age': '86400',
        },
      });
    }
    if (request.method !== 'POST') return json({ ok: false, error: 'method' }, 405, { ...cors, Allow: 'POST, OPTIONS' });

    // Browsers always send Origin on cross-origin fetch and on form POSTs; anything else is not our page.
    if (origin !== allowed) return json({ ok: false, error: 'origin' }, 403, cors);

    const wantsJson = (request.headers.get('Accept') || '').includes('application/json')
      || (request.headers.get('Content-Type') || '').includes('application/json');
    const reply = (status, body) => {
      if (wantsJson) return json(body, status, cors);
      // no-JS form post: send the visitor back to the page; #form-ok / #form-invalid / #form-error
      // are static notes in the form that CSS :target reveals (no JS needed to see the result)
      const lang = body.lang === 'ca' || body.lang === 'en' ? `${body.lang}/` : '';
      const flag = body.ok ? 'ok' : body.error === 'validation' ? 'invalid' : 'error';
      return Response.redirect(`${allowed}/${lang}#form-${flag}`, 303);
    };

    // ---- parse (size-capped)
    const len = Number(request.headers.get('Content-Length') || 0);
    if (len > MAX_BODY) return reply(413, { ok: false, error: 'too_large' });
    let raw;
    try { raw = await request.text(); } catch { return reply(400, { ok: false, error: 'bad_body' }); }
    if (raw.length > MAX_BODY) return reply(413, { ok: false, error: 'too_large' });
    let data;
    try { data = parseBody(raw, request.headers.get('Content-Type') || ''); } catch { return reply(400, { ok: false, error: 'bad_body' }); }
    const lang = data.lang === 'ca' || data.lang === 'en' ? data.lang : 'es';

    // ---- honeypot: humans never see the "web" field; bots that fill it get a fake success
    if (str(data.web)) {
      console.log(JSON.stringify({ evt: 'honeypot' }));
      return reply(200, { ok: true, lang });
    }

    // ---- validate
    const f = {
      nombre: clean(data.nombre, LIMITS.nombre),
      negocio: clean(data.negocio, LIMITS.negocio),
      tipo: clean(data.tipo, LIMITS.tipo),
      contacto: clean(data.contacto, LIMITS.contacto),
      interes: [].concat(data.interes ?? []).map((v) => clean(v, LIMITS.interes)).filter(Boolean).slice(0, 12),
      mensaje: cleanMultiline(data.mensaje, LIMITS.mensaje),
    };
    const bad = [];
    if (!f.nombre || str(data.nombre).length > LIMITS.nombre) bad.push('nombre');
    if (!f.negocio || str(data.negocio).length > LIMITS.negocio) bad.push('negocio');
    if (str(data.tipo).length > LIMITS.tipo) bad.push('tipo');
    const isEmail = EMAIL_RE.test(f.contacto);
    const digits = f.contacto.replace(/\D/g, '').length;
    const isPhone = PHONE_RE.test(f.contacto) && digits >= 9 && digits <= 15;
    if (!isEmail && !isPhone) bad.push('contacto');
    if (str(data.mensaje).length > LIMITS.mensaje) bad.push('mensaje');
    // RGPD: the privacy-policy checkbox must be ticked (JSON: consent=true; form post: privacidad=1)
    const consent = data.consent === true || data.consent === 'true' || data.privacidad === '1' || data.privacidad === 'on';
    if (!consent) bad.push('consent');
    if (bad.length) return reply(400, { ok: false, error: 'validation', fields: bad, lang });

    // ---- rate limit per IP (Cloudflare rate-limiting binding + per-isolate fallback)
    const ip = request.headers.get('CF-Connecting-IP') || 'unknown';
    if (env.CONTACT_LIMITER) {
      try {
        const { success } = await env.CONTACT_LIMITER.limit({ key: ip });
        if (!success) return reply(429, { ok: false, error: 'rate_limited', lang });
      } catch (e) { console.log(JSON.stringify({ evt: 'limiter_error', msg: String(e) })); }
    }
    if (!memAllow(ip)) return reply(429, { ok: false, error: 'rate_limited', lang });

    // ---- send
    if (!env.RESEND_API_KEY) {
      console.log(JSON.stringify({ evt: 'not_configured' }));
      return reply(503, { ok: false, error: 'not_configured', lang });
    }
    const L = lang === 'ca'
      ? { h: 'Nova consulta des del web (CA)', n: 'Nom', b: 'Negoci', t: 'Tipus', c: 'Contacte', i: "M'interessa", m: 'Missatge' }
      : { h: `Nueva consulta desde la web (${lang.toUpperCase()})`, n: 'Nombre', b: 'Negocio', t: 'Tipo', c: 'Contacto', i: 'Me interesa', m: 'Mensaje' };
    const text = [
      L.h, '',
      `${L.n}: ${f.nombre}`,
      `${L.b}: ${f.negocio}`,
      `${L.t}: ${f.tipo || '-'}`,
      `${L.c}: ${f.contacto}`,
      `${L.i}: ${f.interes.join(', ') || '-'}`,
      '', `${L.m}:`, f.mensaje || '-',
      '', `Consentimiento (política de privacidad): sí · ${new Date().toISOString()}`,
      isEmail ? '(Responder a este correo contesta directamente al visitante.)' : '(El visitante dejó un teléfono, no un email.)',
    ].join('\n');
    const subject = `Web · ${f.negocio}${f.tipo ? ` (${f.tipo})` : ''} · ${f.nombre}`.slice(0, 180);
    const payload = {
      from: env.MAIL_FROM || 'Cuadrano Estudio <estudio@cuadrano.com>',
      to: [env.MAIL_TO || 'estudio@cuadrano.com'],
      subject,
      text,
      ...(isEmail ? { reply_to: f.contacto } : {}),
    };
    let res;
    try {
      res = await fetch('https://api.resend.com/emails', {
        method: 'POST',
        headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, 'Content-Type': 'application/json' },
        body: JSON.stringify(payload),
      });
    } catch (e) {
      console.log(JSON.stringify({ evt: 'send_error', msg: String(e) }));
      return reply(502, { ok: false, error: 'send_failed', lang });
    }
    if (!res.ok) {
      const detail = (await res.text().catch(() => '')).slice(0, 300);
      console.log(JSON.stringify({ evt: 'send_failed', status: res.status, detail }));
      return reply(502, { ok: false, error: 'send_failed', lang });
    }
    console.log(JSON.stringify({ evt: 'sent', lang }));
    return reply(200, { ok: true, lang });
  },
};

function parseBody(raw, type) {
  if (type.includes('application/json')) {
    const o = JSON.parse(raw);
    if (!o || typeof o !== 'object' || Array.isArray(o)) throw new Error('shape');
    return o;
  }
  if (type.includes('application/x-www-form-urlencoded')) {
    const p = new URLSearchParams(raw);
    const o = {};
    for (const k of new Set(p.keys())) o[k] = k === 'interes' ? p.getAll(k) : p.get(k);
    return o;
  }
  throw new Error('type');
}

const str = (v) => (typeof v === 'string' ? v : v == null ? '' : String(v)).trim();
// single line: drop control chars (incl. CR/LF), collapse whitespace
const clean = (v, max) => str(v).replace(/[\u0000-\u001f\u007f]+/g, ' ').replace(/\s+/g, ' ').trim().slice(0, max);
// keep newlines in the free-text message, drop other control chars
const cleanMultiline = (v, max) => str(v).replace(/\r\n?/g, '\n').replace(/[\u0000-\u0009\u000b-\u001f\u007f]/g, '').slice(0, max);

function memAllow(ip) {
  const now = Date.now();
  const hits = (memHits.get(ip) || []).filter((t) => now - t < MEM_WINDOW_MS);
  if (hits.length >= MEM_MAX) { memHits.set(ip, hits); return false; }
  hits.push(now);
  memHits.set(ip, hits);
  if (memHits.size > 5000) memHits.clear(); // keep the isolate's memory bounded
  return true;
}

function json(body, status, headers = {}) {
  const { lang, ...out } = body; // lang is internal (used for redirects)
  return new Response(JSON.stringify(out), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store', ...headers },
  });
}
