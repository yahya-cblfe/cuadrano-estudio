# FINISH-STATUS: estudio.cuadrano.com (2026-12-03)

Plan and source audit: [FINISH-PLAN.md](FINISH-PLAN.md). Asset licences: [LICENSES.md](LICENSES.md).

## Deployed

- Commit `2053e9d` ("Finish: legal pages, 3D walkthroughs, 3D logo, favicons, SEO basics") was pushed to `main`. The Pages workflow run `47071247238` succeeded.
- Commit `d6907a4` (also deployed successfully) removes the contact form's `action="mailto:…"`. This was found on the live site; see Lighthouse below.
- DNS, Cloudflare SSL and GitHub Pages `https_enforced` (still `false`) were not changed.

## Live site checks (https://estudio.cuadrano.com and http://)

| Check | Result |
|---|---|
| HTTP status, **http and https** | 200 for all 15 ES and CA pages tested (home, recorridos-3d, aviso-legal, privacidad, cookies, creditos; the 3 service pages in ES only), the 3 walk GLBs (2.7, 2.6 and 3.1 MB), the walk JSON, `walk3d.js`, `logo.svg`, `logo-1024.png`, `favicon.ico`, `manifest.webmanifest`, `og.jpg`, `sitemap.xml`, `robots.txt` and `LICENSES.md`. An unknown URL returns 404 with the styled 404 page. |
| `BASE=https://estudio.cuadrano.com node tools/check.mjs` | **ALL CHECKS PASSED**. 20 pages (10 ES + 10 CA) were checked on desktop at 1440 px and mobile at 360 px. No console errors, failed requests or third-party requests. No horizontal overflow. One `h1` per page and no images without alt. No cookies, localStorage or sessionStorage. No placeholder, lorem ipsum or "coming soon" text. 54 internal links and anchors are OK. |
| Contact form (live, ES + CA) | Without consent it is blocked by the required checkbox. With consent it opens `mailto:estudio@cuadrano.com` with the message and "He leído y acepto la política de privacidad" / "He llegit i accepto la política de privadesa". |
| 3D walkthroughs (live) | The GLBs are not requested until "Entrar" is clicked. Masia, habitación and villa all load, walk (3–5.7 m in the test) using the keyboard on desktop and the on-screen pad on mobile, switch day/night, change viewpoint and exit cleanly. |
| Worker (local `wrangler dev`) | `worker/test/smoke.sh` passed 18/18 and `worker/test/form-e2e.mjs` passed 19/19. Both now include the consent requirement. |

### Lighthouse

Scores are performance / accessibility / best-practices / SEO.

| Page | Mobile | Desktop |
|---|---|---|
| Home (live, after fix `d6907a4`) | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| Recorridos 3D (live) | 100 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |
| Home CA, privacidad, aviso-legal (local) | 98–99 / 100 / 100 / 100 | 100 / 100 / 100 / 100 |

\* The first live run scored best-practices 79 (mobile) / 78 (desktop) on the home page. On HTTPS, Chrome flags a form whose `action` is `mailto:` as mixed content. The visible form already sends through JavaScript, so the `mailto:` action was only a fallback for browsers without JavaScript. It was removed. Without JavaScript the form is now hidden and the email link next to it is shown instead. Fixed in commit `d6907a4`. After the Pages deploy, the live home page scores 100 in every category (table above).

## What was done

- **Functional:** every page, link, anchor and language switch works in ES and CA. "Próximamente" (phone receptionist) was changed to "Bajo petición / Sota petició", matching the existing copy. `FORM_ENDPOINT` is still empty, so the form uses the mailto path. The Worker code is ready and now also requires and records consent.
- **Legal:** new Aviso legal (LSSI art. 10). The Privacidad page was rewritten: responsible party, purposes and legal bases, 12-month retention, processors (GitHub Pages, Cloudflare, Resend in the US under SCCs, and the mail provider), rights, the AEPD, and minors. New Cookies page: the audit found no cookies or storage, so there is **no banner**. New Créditos page. The footer links all of them on every page, in both languages. A required consent checkbox links to the policy.
- **3D portfolio:** the "Recorridos 3D / Recorreguts 3D" page has three generic concept scenes, built with our own Blender code and CC0 Poly Haven assets. The GLBs use meshopt and WebP, load on click, and fall back to stills when there is no WebGL, low memory or Save-Data. All 25 leads-3d sites and the 4 tours3d venues were excluded (reasons in FINISH-PLAN.md).
- **Logo:** an isometric 3D mark, delivered as SVG, 1024 PNG (dark background), transparent 1024 PNG, a full favicon set and maskable icons, in `site/assets/brand/`. It is used in the header. The OG image was regenerated with it. `LOGO-pfp.png` was copied to `~/Documents/ai-jobs/cuadrano-estudio/LOGO-pfp.png`.

## Notes

- **LOGO-pfp.png was overwritten.** Before this pass, that file held a "Relieve" logo made in another session. As the task required, it now holds this pass's logo. The other session's options are still in the untracked `logo-3d/` folder (for example `logo-3d/cuadrano-3d-2-relieve.png`), which I did not touch or commit.
- **Processors:** GitHub, Cloudflare and Resend include their data processing terms (DPA) in their terms of service. Keep the accounts under those terms. The mailbox provider for estudio@cuadrano.com should also have a DPA.
- Untracked `https-watch.log`, `https-watch.sh` and `logo-3d/` were left alone.

Status: needs Yahya (list)
1. Fill in the legal data in `tools/build.py` → `OWNER`: full name, NIF, postal address, and the company that hosts the estudio@cuadrano.com mailbox. Then run `python3 tools/build.py` and push. Until then, Aviso legal and Privacidad show the visible placeholders `[NOMBRE TITULAR]`, `[NIF]`, `[DIRECCIÓN]` and `[PROVEEDOR DE CORREO]`.
2. Deploy the contact-form Worker following FORM-STATUS.md, then set `FORM_ENDPOINT`. Until then the form opens the visitor's mail app.
3. Optional: choose the profile logo. `LOGO-pfp.png` is now the new isometric mark, and the alternatives are in `logo-3d/`.

---

# FINISH 2: Soluciones IA, figures, chosen logo, polish (2026-12-03)

Commit `76374c0` was pushed to `main`. Pages run `47076177432` succeeded and the site was verified live.

## Live checks (https://estudio.cuadrano.com)

| Check | Result |
|---|---|
| HTTP | 200 for `/`, `/ca/`, `/soluciones-ia.html`, `/ca/soluciones-ia.html`, product screenshots, `logo.svg`, `icon.svg`, `favicon.ico`, `og.jpg`, manifest. Also 200 over http. The removed old logo `logo-shadow.svg` returns 404. |
| `BASE=https://estudio.cuadrano.com node tools/check.mjs` | **ALL CHECKS PASSED**: 22 pages (11 ES + 11 CA) on desktop and mobile. 78 internal links/anchors OK. No console errors, third-party requests, overflow, cookies or storage. Form (ES/CA) and the 3 walkthroughs OK. |
| Overflow at 375 / 768 / 1280 px (local, 20 pages each) | none |
| "Pide una demo" | `./?demo=<product>#contacto` opens the form with that product ticked (tested in CA). |
| Lighthouse live (perf / a11y / best practices / SEO) | Home mobile 100/100/100/100, desktop 100/100/100/100. Soluciones IA mobile 100/100/100/100, desktop 100/100/100/100. CA home mobile 100/100/100/100. (Local runs before deploy scored 97–100.) |

## What changed

- **New page "Soluciones IA / Solucions IA"** (`soluciones-ia.html`, ES and CA). It is in the nav, footer and sitemap. Each of the 5 products has a benefit-led card, a "Para quién / Per a qui" line, a "Pide una demo" CTA and a real screenshot. The home page has a 5-card teaser and the form has a new "Demo de un producto" row.
  - **AgroIA:** source `agro/repo` README, `app/calculators.py`, `knowledge.py`. Claims: 8 calculators, article lookup with BOE/EUR-Lex links (14 consolidated norms plus 2 EU regulations), parcel fertiliser plan export, deadline calendar. The AI answer is **not** claimed: without a model it shows literal passages.
  - **ElectricistIA:** source `~/electricista-rebt` README, `calc/`, `obra.py`. Claims: REBT lookup, ITC-BT-19/25 calculations, single-line diagram, MTD. Quotes exist only on the unmerged branch `ai/claude-team-20261125`, so they are tagged **"En pruebas"**. It says it covers only the REBT.
  - **IA agéntica local:** source `local-ai-kit` (Calaix) README and ARCHITECTURE. Claims: local Ollama model, no internet after the model download, document Q&A with sources in ES/CA, 12 tools with confirm/undo/audit, arithmetic done in code. Windows support and speed are not claimed.
  - **Facturas IA local:** source the public `local-invoice-ai` repo README, which the page links to. No accuracy figures are used (they are measured on fictional documents only). Carries "Estimación, confírmalo con tu gestor".
  - **Cuadrano:** source the public `showcase-repos/cuadrano` README; links to cuadrano.com. Carries "Estimación, confírmalo con tu gestor" and says it does not file taxes, replace the gestor or calculate the cuota de autónomos.
  - **Screenshots:** real captures from each project's own screenshot folder, cropped to WebP in `assets/products/`.
    - The ElectricistIA crop removes the client name.
    - In Facturas, the issuer/NIF fields of the two `real*` sample cards are blurred. They are fictional per the repo, but blurred as a precaution.
    - Cuadrano shows its "Datos de ejemplo" demo mode.
    - No AI or stock images. No "barber" anywhere.
  - `facturas-app` was not read. No `.env`, credentials, tokens, `.db` or `datos/` were opened.
- **Figures block "En cifras / En xifres"** (home): 3D keycap cards in the logo's cream and copper, with icons and counters that animate once (static under reduced-motion; the real number is in the HTML). Only verifiable figures:
  - **25** demo websites: `demos-leads-20261201/READY.txt` lists 25, and all 25 have an `index.html`.
  - **5** own AI products: this page.
  - **3** 3D walkthroughs: `recorridos-3d.html`.
  - **24/7** chat assistant: a design property of the service.
  - **2** languages on the site: ES/CA. I scoped this to the website because AgroIA and ElectricistIA are Spanish-only.
  - **0** cookies or trackers: the cookie audit.
- **Logo:** Yahya's `LOGO-gravatar.jpg` is now THE logo.
  - `tools/logo.py` recreates it as SVG: `logo.svg` (tiles only) for the header and footer, and `icon.svg` / `favicon.svg` / `icon-maskable.svg`.
  - It renders the favicons (16/32/48, .ico), icon-192/512 and maskable-512. `apple-touch-icon.png` and `logo-1024.png` are resized straight from the JPG.
  - The OG image was re-rendered with it.
  - The old variants (`logo-shadow.svg`, `logo-pfp.svg`, `apple-touch-icon.svg`) were removed from the site.
- **Design polish (all pages, ES and CA):**
  - The accent palette moved from gold/teal to the logo's copper/cream; the hero 3D lights were retinted and the posters re-rendered.
  - Hero CTAs are larger ("Pide una demo" plus "Ver soluciones IA").
  - Headings use `text-wrap: balance`, with tighter section rhythm.
  - Paper-section links and kickers got higher contrast.
  - Subtle hover lift on cards and screenshots, and a floating logo on the products hero. All motion is off under reduced-motion.
- **Before/after screenshots:** `site-review/before/` and `site-review/after/`, desktop 1440 and mobile 390, top and full page.
- **Qwen prep:** `qwen-help/` had only `BRIEF.md` and a log. `products.md`, `stats.md` and `review.md` were never written, so there was nothing to use. All facts above were checked directly against the sources instead. Typos and broken links were covered by `check.mjs` and by reading the new copy.

Status: needs Yahya (list)
1. Still open from before: fill in `OWNER` in `tools/build.py` (name, NIF, address, mail provider) for Aviso legal and Privacidad.
2. Still open from before: deploy the form Worker (FORM-STATUS.md) and set `FORM_ENDPOINT`. Until then "Pide una demo" opens the visitor's mail app with the product ticked.
3. Check the product claims you'd rather not make public yet. In particular:
   - ElectricistIA quotes are shown as "En pruebas" (branch not merged).
   - AgroIA's assistant is described as citing articles, not as a working LLM.
