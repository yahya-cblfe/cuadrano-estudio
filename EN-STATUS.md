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
- **SEO:** every page in all three languages has `canonical` (itself), `hreflang` es/ca/en plus `x-default` → EN (changed in the review pass, see §5), and `og:locale` `en_GB` on EN. `sitemap.xml` lists all three URLs per page, with `xhtml:link` alternates.
- **English variety:** British spelling (the studio is in the EU). Prices are not shown on the Spanish site, so there was nothing to convert.
- **Legal:** a faithful translation with the same `OWNER` data. `OWNER_EN` in build.py only re-words the address ("Spain") and the mail provider ("email routing"); the data are identical. Each EN legal page (privacy, cookies and legal notice) carries a note that the Spanish version prevails, with a link to it.

## 2. What changed

**Build (`tools/build.py`)**
- `LANGS = ("es", "ca", "en")`. Every page is written to `site/`, `site/ca/` and `site/en/` (36 pages + `ca/404`, `en/404`).
- Markers with fewer than three segments fail the build. The `{{#en}}` / `{{^en}}` blocks are new.
- New tokens: `{{url_en}}`, plus `{{href_es}}` / `{{href_ca}}` / `{{href_en}}` for the switcher. The old `{{alt}}` token is gone.
- `PAGES` holds title and description triples. The English titles and descriptions are written for search, not translated word for word.
- `OWNER_EN` (wording only) and `LEGAL_UPDATED` now include "3 December 2026".
- `sitemap.xml` lists ES/CA/EN for every page, with `xhtml:link` hreflang alternates and x-default → EN.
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

## 5. Review pass (same day, lead review + two Opus reviewers)

The first pass was already live and solid. This pass looked for what an international visitor would still trip over. Two independent reviewers compared every English string with the Spanish: one on the legal pages, one on everything else.

**Verdicts**
- **Legal pages:** faithful. No omissions, additions or changed meaning (legal bases, 12-month retention, processors, transfers, rights, AEPD, cookie names and durations, jurisdiction all match). Three wording fixes only ("we do not carry out profiling", "contracts for one of our solutions", a bracket tidy-up in credits).
- **Other pages:** no added claims and no client or prospect names. The problems were polish, listed below.

**Fixed**
- **404 under `/en/` and `/ca/` was Spanish.** GitHub Pages serves the root `404.html` for every missing URL, so a broken English link showed the Spanish page (this was already true for Catalan). The 404 now swaps in the right language from the path, URL unchanged. Tested for `/x`, `/en/x`, `/ca/x/y`, `/en/deep/x`. Screenshot: `1440-en_404-swapped.jpg`.
- **`x-default` now points to English** (head and sitemap). It is what search engines show to visitors whose language is none of es/ca/en, and English serves them better than Spanish. One line each in `src/partials/head.html` and `tools/build.py` if you prefer ES.
- **English share image.** `og.jpg` has Spanish text baked in, so English links previewed in Spanish. `node tools/og/og.mjs en` now produces `og-en.jpg` (same design, "Figueres · Spain", English tagline) and EN pages use it.
- **Language switcher contrast.** Inactive ES/CA/EN were hard to read over the bright hero; they now use the same colour as the nav links.
- **Spain-only products now say so.** AgroIA, ElectricistIA, Local invoice AI and Cuadrano only make sense for Spanish regulations and tax, which the English did not say. Added one EN-only sentence on the AI page, "in Spain" on the "Who it's for" lines, and the home card now reads "Invoices and IVA (Spanish VAT) estimates for freelancers and sole traders in Spain." This narrows the claims, it doesn't add any.
- **Spanish-language media is labelled.** The restaurant, winery, dental and new-build examples on 3D websites now say "(Site in Spanish.)" / "(Demo in Spanish.)", the AI page says interfaces and captions in the recordings are in Spanish, and the product link reads "cuadrano.com (in Spanish)".
- **Copy that assumed a local reader.** "a phone call or a short walk away" → "an email or a call away"; "in person in Figueres" → "in person if you're near Figueres"; "We come to your business" → "If you're nearby, we come to you"; hero kicker "Figueres, Spain".
- **Small corrections:** "stockroom" → "your supplier" (almacén), "net amount" → "taxable amount" (base), "without sending images anywhere" → "off-site" (the English was stronger than the Spanish), "A small studio" → "A studio" (Spanish doesn't say small).
- **Consistency:** one name for the house ("Casa Empordà"), one gloss each for BOE and REBT, IVA and masia glossed once per page, "estate agents", "100%", "Request a demo", "Live" badge, "free roam", "professional firms", plus about fifteen phrases that read as translated.

**Checks (re-run on this build):** `qa4.mjs` ES/CA/EN × 1440 + 390: **QA4 PASSED** (36 pages × 2 widths). `check.mjs`: **ALL CHECKS PASSED** (156 internal links, form in es/ca/en, viewers on desktop and mobile incl. EN). Screenshots in `site-review/run7/` were regenerated. Spanish and Catalan segments are byte-identical to before, apart from the shared 404 script, x-default and the switcher colour.

**For Yahya to decide**
- **Say "we work remotely" or not.** The Spanish site never says it, so under the no-new-claims rule the English doesn't either; it only stops implying you must be near Figueres. If remote work for clients abroad is the plan, add one sentence to the Spanish site and I'll mirror it in English. This is the biggest remaining gap for the stated goal.
- **Privacy policy and Google Analytics (Spanish source, so also EN).** Analytics is covered in the cookie policy, but the privacy policy's processor table has no Google row, there is no purpose/legal-basis row for analytics (consent), and nothing on Google's transfers outside the EEA. Also: `_ga` is described as distinguishing visitors "de forma anónima" (it is pseudonymous), and the mail provider's location column is "—". Legal text, so not changed here.
- **Languages claim.** "Spanish and Catalan as standard" (3D websites) was left as in Spanish. If English is also standard, say so on the Spanish site first.
- Still open from §4: Worker redeploy for no-JS EN posts; ceramics demo is ES/CA only. Not changed: `manifest.webmanifest` is Spanish (`lang: es`), and JSON-LD `areaServed` is "Empordà" in all languages.

## 6. Second review pass (2026-12-03, lead + two Opus agents)

Starting point: the site was live and passing QA, with one unfinished, uncommitted piece in the worktree (the language-suggestion pill). I judged the highest-value remaining work to be (a) getting foreign visitors who land on the Spanish page over to English, (b) an independent test of that pill before shipping it, and (c) the English "machine layer" nobody had audited. One Opus agent reviewed the pill in a real browser at 9 widths and 5 browser locales (read-only); another audited and fixed the machine layer.

**Most serious finding: the mobile menu button was off-screen on 360 and 375 px phones (all three languages).**
- Cause: the three-language pill from run 7 made the header 402 px wide. The bar clips its overflow, so it never showed as page overflow and QA at 390 px missed it. At 320 px the EN link was cut off too.
- Fix (`site.css`): below 400 px the brand name, gaps and switcher padding tighten; below 360 px only the logo mark shows (the link keeps its "Cuadrano Estudio, home" label). Measured at 320, 340, 360, 375 and 390 px in ES/CA/EN: everything is on screen.
- `check.mjs` now asserts this at 320 to 900 px, so it can't come back unnoticed.

**New: language suggestion pill** (`site.js`, `site.css`)
- If the browser prefers another of the site's languages, a small pill under the top bar offers the same page in it, worded in that language ("View in English", "Ver en castellano", "Veure-la en català"). It is never a redirect. Browsers in any other language (fr, de…) on ES/CA pages are offered English.
- It is hidden for the rest of the tab session after dismissing it or clicking any language link. That uses `sessionStorage` key `cq-lang`, written only on that click: no cookie, no localStorage. It is not shown on the 404 page or the full-screen 3D viewer.
- Fixed after the review: the full-width version covered the breadcrumb at 641 to about 720 px, so the compact version now applies up to 860 px; it is removed if the page comes back from the browser's Back cache; a browser reporting no language gets no suggestion; the close button has a larger tap area.
- Checked and fine: no layout shift or overflow, doesn't block clicks beside it, hidden under the open mobile menu, clear of the cookie banner, focus order and screen-reader labels, reduced motion.
- Not tested: real Safari/Firefox (the Back-cache fix is reasoned, not observed), a real screen reader.

**English machine layer**
- **Manifest:** EN pages linked the Spanish `manifest.webmanifest`. The build now writes `site/en/manifest.webmanifest` (`lang: en`, English description translated from the Spanish, same icons) and EN pages link it.
- **Screen readers:** "Memoria Técnica de Diseño" and "autónomo" in English text are now marked `lang="es"`.
- **Viewer loading text:** English shows "42%" instead of "42 %".
- **Clean, no change needed:** JSON-LD, titles, meta and og/twitter tags, every `alt`/`aria-label`/`title`/`placeholder`, the no-JS message, all JS strings (form, viewers), viewer JSON names. A script checked canonical, hreflang (es/ca/en/x-default, reciprocal) and the sitemap for all 36 pages: all consistent.
- Spanish and Catalan pages changed only in the `site.js`/`site.css` version hashes.

**Checks on the final build:** `qa4.mjs`: **QA4 PASSED** (36 pages × 2 widths, 156 local URLs). `check.mjs`: **ALL CHECKS PASSED** (156 links, form in es/ca/en, pill per locale, header fit and pill layout at 320 to 900 px, viewers on desktop and mobile incl. EN). New screenshots in `site-review/run7/`: `1440-es_langbar.jpg`, `390-es_langbar.jpg`, `390-en_langbar-es.jpg`, `360-en_header-langbar-es.jpg`, `320-es_header-langbar.jpg`, `700-en_creditos-langbar-es.jpg`.

**Live site (before this push):** `/en/` pages, sitemap, `og-en.jpg` and robots return 200 and match main.

**New points for Yahya**
- **Cloudflare Email Obfuscation is on.** The live site rewrites every `estudio@cuadrano.com` to "[email protected]" until a Cloudflare script runs, so crawlers and no-JS visitors never see the address (including in the privacy page's table). Switch it off in the Cloudflare dashboard (Scrape Shield) if you want the address readable. Not in the repo.
- **Cookie policy and `cq-lang`.** The policy lists the `cq-consent` key but not the new session-only `cq-lang`. Nothing in it is made false, but it is incomplete. Also already inexact before today: "Si las rechazas, no se instala nada" (rejecting still saves `cq-consent`). Legal text, so not changed; one sentence in each language would cover both.
- **Pill dismissal is per tab.** A Catalan reader with a Spanish-language browser sees "Ver en castellano" again in each new tab. Remembering it longer needs localStorage, which belongs in the cookie policy first.
- **Catalan still uses the Spanish manifest** (same one-step fix as English if wanted).
- Still open from §5: the "we work remotely" sentence, Google in the privacy policy, the languages claim, Worker redeploy, ceramics demo in ES/CA only.

## 7. Third pass (2026-12-03, lead + one Opus agent): the 3D websites page is now English end to end

Starting point: an unfinished, uncommitted piece from an interrupted pass (the ceramics demo in English and a Catalan manifest). I reviewed it, re-ran QA on a fresh server, and committed it. The biggest remaining gap for an international visitor was then the English 3D websites page: five of its six screen recordings showed Spanish interfaces and the captions apologised for it. An Opus agent re-recorded them; I reviewed the result and fixed one bug I found in the demo myself.

**Ceramics demo in English** (`demos/ceramica-3d/?lang=en`)
- The demo now has ES · CA · EN. English covers every product, option, hotspot, button, aria-label, the page title and description, and prices use the en-GB format ("€68.00"). An unknown `lang` still falls back to Spanish.
- The English copy translates the Spanish: same products, prices and facts, nothing added.
- The source is the separate `product-3d` project, which was **not** modified. The change lives here as `tools/demos/ceramica-3d-en.patch`, with rebuild steps in `tools/demos/README.md`. The patch applies cleanly to upstream commit `63b8985`, and its 25 tests pass.
- **Bug fixed (also affected ES/CA, and was live before this run):** on phones the "For your online shop" block made the whole demo page 927 px wide, so it scrolled sideways. It is now 390 px at 390 and 320 px at 320. The site QA never loaded the demo page, which is why it was missed.

**English screen recordings** (`assets/webs3d/*-en.{mp4,webm,webp}`)
- Re-recorded in English with the same choreography and encode settings as the Spanish ones: the ceramics shop, the olive-oil product page, and the restaurant, winery and dental-clinic examples. All are 11 to 12 s and under 0.9 MB each.
- The three example sites come from `tools/showcase/mock.html`, which now has an English table (`?lang=en`). Same fictional names, prices and facts as the Spanish.
- English pages use the `-en` files; Spanish and Catalan pages are byte-identical to before. The English home page uses the English ceramics still.
- The "(Recording in Spanish…)" and "(Site in Spanish.)" notes are gone from those five captions. The sixth, "New build (concept)", keeps "(Demo in Spanish.)": it is the external Casa Empordà demo, which is Spanish only.
- To re-record: `LANG_REC=en SITE=http://127.0.0.1:<port> P3D=<demo url> node tools/showcase/record.mjs /tmp/rec-en/raw`, then `tools/showcase/encode.sh /tmp/rec-en/raw -en`. CPU only (SwiftShader).

**Catalan manifest:** `/ca/` pages now link their own `manifest.webmanifest` (`lang: ca`), built the same way as the English one.

**Checks on the final build** (fresh server; `build.py` recreates `site/`, so a server started before a build serves the old files)
- `qa4.mjs`: **QA4 PASSED** (36 pages × 2 widths, 174 local URLs).
- `check.mjs`: **ALL CHECKS PASSED**.
- Ceramics demo at 390 and 320 px in EN and 390 px in ES: no sideways scroll, no console errors.
- Not done: the Spanish recording path was not re-run after the recorder gained its language option (the Spanish labels and defaults are unchanged). The English ceramics clips were recorded from the demo copy inside the built site, not from the upstream dev server.

Screenshots in `site-review/run7/`: `1440-en_webs-3d-clips.jpg`, `390-en_webs-3d-clips.jpg`, `clip-en-<name>.jpg` (one frame per English clip), `1440-en_demo-ceramica.jpg`, `1440-en_demo-ceramica-embed.jpg`, `390-en_demo-ceramica.jpg`.

**Still open for Yahya** (unchanged from §5 and §6, all need your decision or your access)
- One sentence saying the studio works remotely, on the Spanish site first. Still the biggest gap for the stated goal.
- Google Analytics in the privacy policy (processor row, legal basis, transfers), and the `cq-lang` key in the cookie policy.
- "Spanish and Catalan as standard" on 3D websites: say so in Spanish first if English is standard too.
- Worker redeploy for no-JS posts from `/en/`.
- Cloudflare Email Obfuscation hides the address from crawlers and no-JS visitors.
- The Casa Empordà demo (separate `demos-3d` site) is Spanish only; an English version needs that project.
- The recordings on the AI solutions page show the real products, whose interfaces are Spanish. They stay labelled as such.

Status: done, third pass applied (see §7; pushed to main; Worker redeploy optional, for no-JS EN posts)
