# STATUS: Cuadrano Estudio website (2026-12-02)

## What was built

- **`ARCHITECTURE.md`** (written and committed before any code): a static site plus a stdlib Python generator, vendored three.js, relative URLs, and a mobile performance budget.
- **`site/`**: the static build, ready for Cloudflare Pages with no build step. It is 4.0 MB in total, including the 3D models and video loops.
  - Spanish at `site/`, Catalan at `site/ca/`. This is a real per-page language toggle (static pages with `hreflang`), not a JS swap.
  - `index.html` (one-page): hero with real-time 3D, 5 services (premium 3D websites; AI chat receptionist; AI phone receptionist marked "Próximamente · bajo petición"; table-occupancy camera; automation), sectors (clinics, dentists, vets, restaurants, hotels, wineries), how it works (3 steps), demo gallery, principles, FAQ (7 questions, including privacy/GDPR, "what if I'm not interested", and "adapted to your taste"), and a contact form that composes a `mailto:estudio@cuadrano.com` email.
  - The demo gallery has 8 of our own Blender renders and loops, renamed to generic sectors ("Clínica dental", "Restaurante de arroces", "Bodega y vinos"…). It also has animated example panels: a chat conversation ending in "petición enviada al equipo · pendiente de confirmar", a live floor plan showing free/occupied tables, and a phone-voice waveform.
  - Subpages: `webs-3d.html`, `recepcionista-ia.html` (chat + phone, `#telefono`), `camara-mesas.html` (privacy checklist: nothing stored, no facial recognition) and `privacidad.html`. Also `404.html`, `sitemap.xml`, `robots.txt`, `_headers` (cache + security headers/CSP for Cloudflare Pages) and `LICENSES.md`.
- **Hero 3D** (`site/assets/hero3d.js`): a glass "cuadrado" with a warm core, orbited by 4 GLBs (tooth, wine glass, lemon, ball) from the CC0/own-work set in `demos-leads-20261201`. It reuses the site2 core patterns. It is GPU-light: DPR is capped, there are no shadows or post-processing, it pauses when off-screen or the tab is hidden, and it runs at 30 fps on phones. It only loads after `load` + idle on desktop and after the first interaction on phones. It is skipped under reduced-motion, Save-Data or low memory. A pre-rendered poster (from the same scene) shows first.
- **`tools/build.py`** rebuilds `site/` from `src/` (`[[es‖ca]]` bilingual templates). **`tools/poster.mjs`** re-renders the hero posters. **`tools/shots.mjs`** takes the screenshots. Playwright uses the system Chromium with SwiftShader, so it runs on the CPU and the GPU is never used.
- **`serve-local.sh`**: `python3 -m http.server --bind 127.0.0.1 8830`, loopback only. Open http://127.0.0.1:8830/ (Catalan: `/ca/`).
- **`screenshots/`**: desktop (1440×900) and mobile (390×844 @2x) shots, the first viewport (`*-top.png`) and the full page (`*-full.jpg`), for home ES, home CA and the 4 subpages.

## Checks run

- Lighthouse 12, mobile preset (local server, no compression/CDN):
  - `/` → Performance 99 · Accessibility 100 · Best Practices 100 · SEO 100 (LCP 2.0 s, TBT 0 ms, CLS 0)
  - `/ca/` → 99 · 100 · 100 · 100
  - `/recepcionista-ia.html` → 100 · 100 · 100 · 100
- Lighthouse desktop preset on `/`: Performance 86 · Accessibility 100 · Best Practices 100 · SEO 100. The 260 ms TBT comes from three.js plus WebGL running on **software** rendering (SwiftShader) in this test. The brief's target is mobile ≥ 90, which is met.
- Playwright found no JS errors or console errors on any page, at either viewport. There is no horizontal overflow at 360 px or 390 px.
- Content check on the output: no prospect or business names, no personal name, no prices or offers, no testimonials, clients, awards or tax claims, and no forbidden word.

## Notes / decisions for review

- The canonical, hreflang and sitemap URLs assume `https://estudio.cuadrano.com/`. If the site goes to `cuadrano.com/estudio/`, change `SITE_URL` in `tools/build.py` and in `src/static/robots.txt`, then rebuild. All in-page links are relative, so they work in either location.
- Contact form: since 2026-12-03 there is a Cloudflare Worker backend in `worker/`. The site switches to it once `FORM_ENDPOINT` is set in `tools/build.py`; until then the form opens the visitor's mail app. See `FORM-STATUS.md`.
- The FAQ states that the business is the data controller and we are the processor "con el contrato que corresponde". Please make sure that contract (DPA) exists before launch.
- The phone receptionist is always labelled "Próximamente / disponible bajo petición".
- `404.html` uses relative asset paths, so on a deeply nested missing URL it renders unstyled. This is harmless and can be changed to absolute paths once the final base path is known.
- Git commits use the author "Cuadrano Estudio <estudio@cuadrano.com>", because the local git identity is the placeholder "Tu Nombre".
- At build time nothing was deployed or pushed (see Publishing below). There were no DNS changes and no emails. No secrets were read.

## Publishing (2026-12-02)

- **Repo (public):** https://github.com/yahya-cblfe/cuadrano-estudio (branch `main`; normal push, no force).
- **GitHub Pages:** deployed from `./site` by the Actions workflow `.github/workflows/pages.yml` (runs on pushes that touch `site/**`, or manually). The first deploys succeeded.
- **github.io URL:** https://yahya-cblfe.github.io/cuadrano-estudio/ — because the custom domain is set, this URL now **301-redirects to http://estudio.cuadrano.com/**. That means the site is only reachable once the DNS record below exists.
- **Custom domain:** `site/CNAME` (and `src/static/CNAME`, so rebuilds keep it) = `estudio.cuadrano.com`; the Pages custom domain was set to `estudio.cuadrano.com` via `gh api`.
- **DNS record needed (Cloudflare zone `cuadrano.com`, not touched by me):**

  | Type | Name | Target | Proxy | TTL |
  |---|---|---|---|---|
  | `CNAME` | `estudio` | `yahya-cblfe.github.io` | **DNS only (grey cloud)** | Auto |

  Keep it DNS-only at least until GitHub has issued the certificate. With the orange-cloud proxy on, the Let's Encrypt check usually fails. If proxying is turned on later, set Cloudflare SSL/TLS to **Full (strict)**.
- **HTTPS:** not enforced yet. On 2026-12-02 the record did not exist (Cloudflare DoH returned NXDOMAIN), and `PUT …/pages https_enforced=true` returned "The certificate does not exist yet". Once the DNS record is live and the cert is issued (usually 15 min to a few hours), run:
  `gh api -X PUT repos/yahya-cblfe/cuadrano-estudio/pages -F https_enforced=true`
  To check the cert first: `gh api repos/yahya-cblfe/cuadrano-estudio/pages --jq .https_certificate`
- **Final QA done before pushing:**
  - No `.env`, keys or tokens in the repo; there was only a pattern scan, no secret files were read. A `.gitignore` now covers secrets, raw renders/archives and logs.
  - The repo is about 14 MB and the site 4 MB, all compressed media (mp4 ≤ 230 KB, webp, GLB ≤ 640 KB).
  - None of the 96 prospect names or slugs from `demos-leads-20261201` appear anywhere in the repo.
  - The renders and video frames were checked visually: no logos or signage.
  - The internal agent task files (`CLAUDE_TASK.md`, `CLAUDE_PUBLISH.md`, `publish-watch.sh`) were untracked and ignored. They do remain in the first commit's history.
- **Note:** GitHub Pages ignores `site/_headers` (that file is for Cloudflare Pages), so the CSP and security headers listed there are not sent on GitHub Pages. Caching follows GitHub defaults (10 min).

Status: published

## Repositioning (2026-12-02)

Goal: present Cuadrano Estudio as AI solutions for businesses in general, not "only AI receptionists".

- **Done (working tree, ES + CA):**
  - Meta title and description (`tools/build.py` PAGES, also used for `og:*` and the new JSON-LD `description`).
  - Hero: "Soluciones de IA, software y webs 3D para tu negocio." / "Solucions d'IA, programari i webs 3D per al teu negoci."
  - Nav: Soluciones IA · Webs 3D · Demos · Preguntas. It is kept to 4 short items, no wider than the old nav, so the topbar still fits at 901 px.
  - Services: 8 cards. Assistants and chatbots; 3D/premium webs and custom software; bookings and appointments; documents and invoices; AI phone receptionist (still "Próximamente", on request); occupancy analytics with camera; custom AI tools; integrations. The sectors list also has shops and offices.
  - FAQ: 9 questions. New: "¿Solo hacéis recepcionistas con IA?" and documents/invoices, which explicitly says no tax or accounting advice and that it does not replace the gestoría. The privacy, booking and existing-software answers were broadened.
  - Contact form: new interest checkboxes and business types. The footer tagline and services links, the receptionist page title and kicker, the how-it-works step 1 and the demos lead were also updated.
  - No prices, clients, stats or tax claims were added. Contact stays estudio@cuadrano.com.
- **Build + checks (2026-12-03):** `python3 tools/build.py` output matched the hand-synced `site/` byte for byte (only the sitemap `lastmod` dates changed). Screenshots were refreshed with `node tools/shots.mjs` (no page errors, desktop and mobile).
- **Committed** separately from the contact-form work and pushed to `main` (normal push).
- **Deployed (2026-12-03):** Pages run 47061737424 succeeded. https://estudio.cuadrano.com/ and `/ca/` serve the new copy (checked over http and https; `https_enforced` left false).

Status: repositioned

## Finish pass (2026-12-03)

The legal pages (aviso legal, privacidad, cookies, créditos), the Recorridos 3D page with 3 walkable concept scenes, the new 3D logo, the favicon set, the manifest and an absolute OG image were added. The details are in `FINISH-PLAN.md` (architecture, 3D source audit, legal placeholders) and `FINISH-STATUS.md` (checks, deploy, what is left for Yahya).
