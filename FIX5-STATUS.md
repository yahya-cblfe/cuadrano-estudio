# Run 5: Webs 3D page now shows 3D websites, not a house walkthrough (2026-12-03)

Yahya's feedback: "on 3D websites, there is a video of a house walkthrough instead of showcases of premium 3D sites". Fixed.

## What changed
- **src/pages/webs-3d.html**
  - The villa walkthrough (assets/walk/villa*) is gone from this page. Walkthroughs are now only on Recorridos 3D (and the home section about it).
  - New hero: a plain explanation of what a 3D website is, plus one screen recording inside a browser-frame mockup: the fictional **Terrissa Daró** ceramics shop (3D product page: rotate, change glaze, measurements), with a **Ver demo** button.
  - New "Ejemplos / Webs 3D en movimiento" grid with 5 more recordings, each in a browser frame with a caption:
    1. Terrissa Daró, oil bottle + càntir configurator → Ver demo (live, `demos/ceramica-3d/?p=ampolla`)
    2. Casa Empordà concept (fictional off-plan sales site from the demos-3d gallery: drag to orbit, day → dusk) → Ver demo (external, demos-3d/casa-emporda/)
    3. Restaurante, 4. Bodega, 5. Clínica dental: fictional business websites built around our own 3D loops (assets/media). Marked "Ejemplo", with no live demo.
  - The old grid of sector render loops was removed (those loops now appear inside the restaurant, bodega and clinic sites). The "what's included" section, FAQ and contact CTA are unchanged. ES and CA both use the `[[es‖ca]]` pattern.
- **src/static/demos/ceramica-3d/**: the product-3d build (`../product-3d/dist`, 2.2 MB, no external requests) is now hosted on the site, so "Ver demo" opens a live demo. CA pages link with `lang=ca`.
- **src/static/assets/webs3d/**: 6 clips × (mp4 H.264 + webm VP9 + webp poster), 1280×800, 11–12 s loops. The largest is casa.webm at 1.7 MB; all are under 2 MB.
- **src/static/assets/site.css**: `.bframe` browser-frame mockup and `.show-grid` (6/2/1 columns), with reduced-motion fallback to the poster.
- **src/pages/index.html**: the home "Webs 3D" service card now uses the ceramics-shop poster instead of a render.
- Cache-busting: every asset URL gets its own content hash from build.py, so the changed site.css and the new clips get new `?v=` values. OWNER and FORM_ENDPOINT are untouched.

## Rules respected
- No real prospects: the demos-3d gallery index lists real venues (Mas Jofre, Mas Xibeques, Horta d'en Rahola, Mas Gelabert, Prime Palau, Hotel Empordà). None of them are used or linked. Only the fictional Casa Empordà concept is used, linked directly.
- The business names in the recordings (Terrissa Daró, Arrossos Ona, Celler Ventós, Clínica Dental Aurora) are fictional. Each recorded site has a "Demo · negocio ficticio" banner. No stock or AI images.
- No icons over 64 px (qa4 checks this).

## How the clips are made (reproducible)
- `tools/showcase/mock.html`: a recording-only mock of a fictional business site (`?k=restaurante|bodega|clinica-dental`). It is not published.
- `tools/showcase/record.mjs`: Playwright + system Chromium (SwiftShader), 1440×900 recordVideo, scripted drags, clicks and scrolls, with a visible cursor dot. Needs the site on :8830 and product-3d/dist on :4174.
- `tools/showcase/encode.sh`: trims, scales to 1280×800, fades, and writes mp4 + webm + webp to src/static/assets/webs3d/.

## QA
- `python3 tools/build.py` → 25 pages.
- `node tools/qa4.mjs` (all pages, ES + CA, 1440 and 390) → **QA4 PASSED** (126 local URLs checked).
- All 6 films load and play on the page (WebM picked, hashed URLs).
- Screenshots: `site-review/run5/` (hero, ejemplos and full page at 1440; hero and ejemplos at 390, ES + CA; the hosted ceramics demo in CA).

## Notes for Yahya
- The Casa Empordà hero has a small overlap bug when scrolled (its Día/Atardecer toggle sits over the header). The recording avoids it, but it's worth fixing in the demos-3d repo.
- If you'd rather keep house-related content off this page entirely, delete the `casa` figure in webs-3d.html. The grid adapts to 4 cards.
