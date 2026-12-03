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
