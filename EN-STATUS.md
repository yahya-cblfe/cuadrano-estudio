# EN-STATUS: English version of estudio.cuadrano.com (run 7, 2026-12-03)

## 1. Approach (decided before coding)

**Choice: a third inline segment, `[[castellano‖català‖English]]`, in the same templates.**

I compared two options.

| Option | For | Against |
|---|---|---|
| **A. Third segment `[[es‖ca‖en]]`** (chosen) | One template per page, so ES/CA/EN can never drift apart structurally (a new section, link or image lands in all three). The build already works this way for ES/CA. The English text sits next to the Spanish it renders, so reviews and edits are easy. | Long legal pages get long markers. |
| B. Per-page English overrides (`src/pages-en/*.html` or a strings file keyed by id) | English could be restructured freely. | Duplicated markup; every future layout change must be made twice; a key file hides the context; nothing forces EN to stay complete. |

Option A has a hard guarantee: `tools/build.py` now **refuses any marker that doesn't have exactly three segments**. An untranslated string makes the build fail ("marker needs 3 segments") instead of shipping Spanish text on an English page. "Native, not literal" copy is still possible, because each segment is free text (the English is rewritten, not word-for-word). For the few things that exist only in English (the "Spanish version prevails" note on legal pages, `value=` attributes that must stay Spanish for the studio's inbox), there is a small `{{#en}}…{{/en}}` / `{{^en}}…{{/en}}` block.

The other decisions:

- **URLs:** `/en/<same-file>.html` (e.g. `/en/webs-3d.html`). The file names are the Spanish slugs, the same as `/ca/`. This keeps every relative link (`./`, `../`) working unchanged, keeps the 1:1 hreflang mapping trivial, and keeps the site working under a sub-path. English slugs could be added later as redirects, but they aren't needed for SEO, since hreflang plus `<html lang="en">` is what counts.
- **Switcher:** the header pill is now three links, **ES · CA · EN**, each pointing to the same page in that language (`{{href_es}}`, `{{href_ca}}`, `{{href_en}}`), with `hreflang`, `lang` and `aria-current`. The footer has the same three links.
- **SEO:** every page in all three languages has `canonical` (itself), `hreflang` es/ca/en plus `x-default` → ES, and `og:locale` `en_GB` on EN. `sitemap.xml` lists all three URLs per page, with `xhtml:link` alternates.
- **English variety:** British spelling (the studio is in the EU). Prices are not shown on the Spanish site, so there was nothing to convert.
- **Legal:** a faithful translation with the same `OWNER` data. `OWNER_EN` in build.py only re-words the address ("Spain") and the mail provider ("email routing"); the data are identical. Each EN legal page (privacy, cookies and legal notice) carries a note that the Spanish version prevails, with a link to it.

## 2. What changed

**Build (`tools/build.py`)**
- `LANGS = ("es", "ca", "en")`. Every page is written to `site/`, `site/ca/` and `site/en/` (36 pages + `ca/404`, `en/404`).
- Markers with fewer than three segments fail the build. The `{{#en}}` / `{{^en}}` blocks are new.
- New tokens: `{{url_en}}`, plus `{{href_es}}` / `{{href_ca}}` / `{{href_en}}` for the switcher. The old `{{alt}}` token is gone.
- `PAGES` holds title and description triples. The English titles and descriptions are written for search, not translated word for word.
- `OWNER_EN` (wording only) and `LEGAL_UPDATED` now include "3 December 2026".
- `sitemap.xml` lists ES/CA/EN for every page, with `xhtml:link` hreflang alternates and x-default → ES.
- `tools/i18n/en_merge.py` is the extract/merge helper used to add the English segments. `tools/i18n/check_page.py <page>` renders one page in all three languages without writing to `site/`.

**Templates**
- All 12 pages and 6 partials now have `[[es‖ca‖en]]` markers (about 700). A few shared ES/CA strings that weren't markers ("Webs 3D", "Clínica dental", "NIF") are now markers too.
- **Header:** the language pill is three links, **ES · CA · EN** (`hreflang`, `lang`, `aria-current`). The footer has the same three links.
- **Head:** `hreflang="en"` alternate. `og:locale` is `en_GB` on EN.
- **Cookie banner:** English text ("Reject" / "Accept" / "Learn more" → `en/cookies.html`). It is the same GA4 Consent Mode v2 code, so GA loads on EN only after "Accept".
- **Legal pages (EN):**
  - Privacy, cookies and legal notice are faithful translations with the same owner data. Spanish law names get an English gloss (LSSI-CE, GDPR, AEPD).
  - Each of those three pages opens with: "This is an English translation provided for convenience. If there is any discrepancy, the Spanish version prevails." with a link to the Spanish page.
  - Credits is translated, and licence names, authors and URLs are unchanged.
- **Contact form (EN):**
  - Same Worker endpoint and fields.
  - Labels and placeholders are in English, but the `value`s the studio receives stay Spanish ("Reservas y citas", "Restaurante"…), so the inbox stays consistent.
  - `site.js` has English status and validation messages, and an English mailto fallback.
- **3D viewers:** `walk3d.js` and `pano360.js` have English UI strings. The walkthrough viewpoints have `en` names in `walk/*.json` and in `tools/blender/scenes.py`, so a future re-export keeps them; no re-render was needed. The 360° room names are in English too.

**Fixes to the Spanish/Catalan site found while translating** (they were false since GA4 was added in b1463e4):
- The cookies page meta description said "no instala cookies ni usa analítica". It now says analytics cookies are used only if accepted.
- The home FAQ said "esta web no usa cookies ni analítica". It now says "solo usa cookies de analítica si las aceptas".
- The privacy lead said "esta web no te sigue". It now says "solo mide las visitas si aceptas las cookies de analítica".

**Layout:** at 1440 the nav labels wrapped onto two lines. This was already happening in ES ("Webs / 3D") and the three-language pill made it worse.
- Nav links are now `white-space: nowrap`.
- On desktop the logo is the home link, so "Home/Inicio" shows only in the mobile menu.
- Between 1041 and 1240 px the top-bar "Request a demo" button hides; the nav still has Contact.
- Checked at 1041, 1100, 1180, 1241, 1300, 1440 and 1920 px in all three languages: one line, no overlap, no overflow.

**Worker (`worker/src/index.js`):** `lang=en` is accepted, so no-JS posts from `/en/` redirect back to `/en/#form-…`, and the email header says "(EN)". **This needs a redeploy by Yahya** (`cd worker && npx wrangler deploy`). Until then, the normal JS form already works from EN: the live Worker treats `en` like `es`. The only difference is that a no-JS visitor would land on the Spanish home page after sending.

**QA tooling:**
- `qa4.mjs`, `check.mjs` and `shots.mjs` now cover `/en/`.
- `check.mjs` answers the cookie banner before the 3D-viewer section. Since GA4 was added, the banner covered the viewer chips and the check timed out; that was already broken before this run.
- `check.mjs` also runs the EN viewers (villa, casa).

## 3. Checks run (all local, SwiftShader, no GPU)

- `tools/qa4.mjs`, ES/CA/EN × 1440 + 390: **QA4 PASSED** (36 pages × 2 widths, 151 local URLs checked; no oversized icons, no visible honeypot, no console errors, no overflow, no broken refs).
- `tools/check.mjs`: **ALL CHECKS PASSED**.
  - 156 internal links and anchors checked.
  - The form (with a mocked POST) works in es/ca/en; EN shows "Received! We'll reply within 24 hours.".
  - 3D viewers: villa, masia and casa (ES) and villa and casa (EN) went live, moved, and switched night/dusk on desktop and mobile.
- `worker/test/smoke.sh` against local `wrangler dev`: **19/19** (new: no-JS EN redirect → `/en/#form-invalid`).
- `worker/test/form-e2e.mjs` against the local Worker: **all passed** for es, ca and en (client validation, 503/429/network-error messages with mailto fallback, success + reset, no-JS notes, honeypot hidden). No key was used, and nothing was sent.
- A scan of the rendered EN pages for leftover Spanish found only "Memoria Técnica de Diseño", an official document name that is glossed in English.

Screenshots: `site-review/run7/` (`1440-en_*.jpg`, `390-en_*.jpg` plus the ES/CA ones, and `visor-1440-en-villa.jpg`).

## 4. Notes and open points for Yahya

- **Ceramics demo** (`demos/ceramica-3d`, a compiled bundle): it only supports ES/CA. The EN page opens it in Spanish and the caption says "(Demo in Spanish.)". Translating it needs its source project.
- **Worker redeploy** for the EN no-JS redirect (see above).
- **Copy choices to review:**
  - British spelling.
  - "autónomos" → "freelancers and sole traders".
  - Spanish terms keep a short gloss ("BOE (Spain's Official State Gazette)", "REBT (Spain's low-voltage electrical regulations)", "IVA (Spanish VAT)").
  - Product names: "Local agentic AI" and "Local invoice AI" (matching the `local-invoice-ai` repo).
- **Privacy (EN):** the data-rights mail link uses the subject "Data protection" instead of "Protección de datos".
- **No new claims:** no prices are shown (the Spanish site shows none), no clients or prospects are named, and nothing says the studio has international clients. The copy says "based in Figueres, Spain".
- **English slugs** (`/en/3d-websites.html`…) were not added. The Spanish file names are kept on purpose (see §1).

Status: done (pushed to main; Worker redeploy optional, for no-JS EN posts)
