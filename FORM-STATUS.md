# FORM-STATUS: "Cuéntanos tu negocio" contact form (2026-12-03)

## Summary

The backend is built and tested locally, but it is **not deployed**. Wrangler is not logged in on this machine, and I did not try to obtain Cloudflare or Resend credentials. Until the steps below are done, the live form behaves exactly as before: it opens the visitor's mail app. So nothing is broken in the meantime.

## What was built

- **`worker/`**: Cloudflare Worker `estudio-form` (wrangler 4.170.0, pinned as a devDependency).
  - `POST /contact` accepts JSON from site.js, or a normal urlencoded form post when JS is off.
  - **Validation:** name (≤100) and business (≤120) are required. The contact must be an email or a phone with 9–15 digits. Type ≤60, interests ≤12 × 80, message ≤3000, body ≤16 KB. Control characters are stripped, and newlines are removed from single-line fields.
  - **Spam:**
    - Hidden honeypot field `web`. A bot that fills it gets a fake `{"ok":true}` and nothing is sent.
    - Per-IP rate limit (`CF-Connecting-IP`): a Cloudflare Rate Limiting binding allows 5 per 60 s (`[[ratelimits]]` in `wrangler.toml`), plus a per-isolate fallback of 5 per 10 min.
  - **CORS:** only `https://estudio.cuadrano.com` (`ALLOWED_ORIGIN` var). Preflight from any other origin gets 403, and a POST with any other or missing `Origin` gets 403.
  - **Sending:** the email goes to `estudio@cuadrano.com` through the Resend HTTP API, from `Cuadrano Estudio <estudio@cuadrano.com>`. `reply_to` is the visitor's address when they give an email; if they give a phone there is no reply_to, and the email says so. The key is read only from `env.RESEND_API_KEY` and is never logged. With no key the Worker answers `503 not_configured` and sends nothing.
  - **No-JS path:** the Worker answers with a 303 redirect back to `/#form-ok`, `/#form-invalid` or `/#form-error` (or `/ca/#…`). Static notes in the form are revealed by CSS `:target`.
  - **Route:** `https://estudio-form.<account-subdomain>.workers.dev/contact`. I did not use `estudio.cuadrano.com/api/contact`, because a Worker route needs the `estudio` record proxied (orange cloud), and that is a DNS change. DNS, SSL mode and Pages `https_enforced` (still `false`) were not touched.
- **Frontend** (`src/static/assets/site.js`, `site.css`, `src/pages/index.html`):
  - Progressive `fetch` with a 15 s timeout. The button is disabled while sending, and the status is shown inline in the page language:
    - ES: "¡Recibido! Te contestamos en menos de 24 h."
    - CA: "Rebut! Et responem en menys de 24 h."
  - Errors, rate limits and network failures show a message plus an `estudio@cuadrano.com` mailto link with the message already written.
  - Bad phone/email input is caught in the browser before sending.
  - The design is unchanged.
- **Build switch** (`tools/build.py`): `FORM_ENDPOINT = ""`. While it is empty, the build produces the old mailto form, the old form copy and the old privacy wording. Once it is set, the build produces the Worker form ("Enviar consulta") and the privacy page paragraph that names Cloudflare and Resend as processors. This uses the new `{{#api}}…{{/api}}` / `{{^api}}…{{/api}}` template blocks.
- **`_headers`** (Cloudflare Pages only; GitHub Pages ignores it): the CSP now allows `connect-src` and `form-action` to `https://*.workers.dev`.

## Tests run (local, no key, nothing sent)

- `worker/test/smoke.sh` against `npx wrangler dev`: **17/17 passed**. It covers:
  - preflight from the allowed origin and from another origin
  - POST from another origin, GET, and an unknown path
  - missing or invalid fields, a short phone, a message that is too long, bad JSON, and the wrong content type
  - the honeypot (fake 200, and the log shows `{"evt":"honeypot"}` with no send attempt)
  - valid email and phone submissions, which return 503 `not_configured`
  - no-JS 303 redirects for ES and CA
  - the 6th request from one IP getting 429, while another IP is not limited
- `worker/test/form-e2e.mjs`: Playwright against a build with the endpoint set to the local Worker, **all 19 checks passed**, ES and CA. It covers:
  - client-side blocking of a bad contact
  - a real 503 from the Worker showing the error message and the mailto fallback
  - the button disabled while sending and re-enabled after
  - mocked success showing the exact ES/CA confirmation, then the form resets
  - a mocked 429 and a network error
  - no page errors
  - with JS off: a form POST is redirected to `/ca/#form-error` and the note is visible
  - the honeypot is off-screen
- The default build (no endpoint) still opens the mail app with no page errors.
- Live site: https://estudio.cuadrano.com/ and `/ca/` return 200 over http and https.
- No test email was sent, because nothing is deployed and there is no key.

## Steps for Yahya

0. **In Resend:** the domain `cuadrano.com` must be verified (its SPF/DKIM DNS records added), or Resend will reject `from: estudio@cuadrano.com`. Create an API key with "Sending access".
1. Log in, store the key and deploy (from the repo root):
   ```bash
   cd worker
   npm install
   npx wrangler login
   npx wrangler secret put RESEND_API_KEY   # paste the Resend key when prompted; answer "y" if it offers to create the Worker
   npx wrangler deploy                      # prints https://estudio-form.<your-subdomain>.workers.dev
   ```
   If the account has no workers.dev subdomain yet, `wrangler deploy` asks you to choose one.
2. Send one test submission. Replace `<your-subdomain>`; it should answer `{"ok":true}` and an email should arrive at estudio@cuadrano.com:
   ```bash
   curl -s -X POST https://estudio-form.<your-subdomain>.workers.dev/contact \
     -H 'Origin: https://estudio.cuadrano.com' -H 'Content-Type: application/json' \
     -d '{"nombre":"TEST Yahya","negocio":"TEST","contacto":"estudio@cuadrano.com","mensaje":"Prueba del formulario","lang":"es","consent":true}'
   ```
   If it says `send_failed`, run `npx wrangler tail` while repeating the test; the Resend error, usually an unverified domain, is logged there.
3. Point the site at the Worker, rebuild and publish (from the repo root):
   ```bash
   sed -i 's|^FORM_ENDPOINT = ""|FORM_ENDPOINT = "https://estudio-form.<your-subdomain>.workers.dev/contact"|' tools/build.py
   python3 tools/build.py        # should print: contact form: https://estudio-form…/contact
   git add -A tools/build.py site && git commit -m "Contact form: use the estudio-form Worker" && git push origin main
   ```
4. After the Pages deploy (`gh run list --workflow pages.yml -L 1`), send the form once from https://estudio.cuadrano.com/#contacto and check the email. Its "Responder" button should reply to the visitor.

To run the local tests again: `cd worker && npx wrangler dev --port 8787`, then `bash test/smoke.sh`. The steps for the browser test are at the top of `worker/test/form-e2e.mjs`.

## Update 2026-12-03 (finish pass): privacy consent

- The form now has a required checkbox, "He leído y acepto la política de privacidad", with a link to the policy. The Worker rejects submissions without it: JSON needs `"consent":true`, and the no-JS form post sends `privacidad=1`. It returns a `400 validation` error with `fields:["consent"]`. The email records "Consentimiento (política de privacidad): sí · <timestamp>".
- In mailto mode, the email body ends with the same acceptance line.
- The tests are updated: `worker/test/smoke.sh` passes 18/18 (including a new "no consent → invalid" case), and `worker/test/form-e2e.mjs` passes 19/19.

## Notes

- **Privacy text:** once the endpoint is set, the privacy page says the form forwards the message by email through Cloudflare and Resend, acting as processors, and that the web does not store it. Please check that wording is right for you; Resend is a US provider.
- **Rate-limit scope:** the binding counts per Cloudflare location, and the fallback counts per Worker isolate. That is fine for a contact form, but it is not a global guarantee.
- **Logs:** Worker logs (observability is enabled) record only outcomes such as `sent`, `honeypot`, `not_configured` or `send_failed` with the Resend status. They never record form contents or the key.

Status: needs Yahya (see steps)
