# ARCHITECTURE: Cuadrano Estudio website (2026-12-02)

Goal: a premium, trustworthy marketing site for **Cuadrano Estudio**, the local digital studio of Cuadrano (cuadrano.com) in Figueres, Empordà. It has one long home page and four short subpages, in Spanish with a Catalan version. It must score Lighthouse ≥ 90 on mobile and deploy later to Cloudflare Pages at either `estudio.cuadrano.com` or `cuadrano.com/estudio`. Nothing is deployed in this task.

## 1. Stack, and why

| Piece | Choice | Why |
|---|---|---|
| Output | **Plain static files** in `site/` (HTML, one CSS file, small ES modules, media) | No server, no database, no secrets. Any static host serves it, and Cloudflare Pages serves it as-is with no build command. Static HTML is the fastest thing to first paint and is fully indexable. |
| Authoring | `src/` templates + **`tools/build.py`** (Python 3 stdlib only) → `site/` | The pages share a header, footer and head. A ~150-line generator removes that duplication without adding npm, a framework or a lock file. Re-running it rebuilds everything, and the built `site/` is committed so deploy needs no build step. |
| Languages | Each text is written inline as `[[es‖ca‖en]]` in the template (English added in run 7, see EN-STATUS.md; the build rejects markers without all three). The build writes Spanish to `site/`, Catalan to `site/ca/` and English to `site/en/` | Two real static pages per URL (good for SEO, `hreflang`, no flash of the wrong language, works without JS). The toggle is a plain link to the same page in the other language. Authoring both languages side by side keeps them in sync, which is the cheap part of "offer Català if cheap". |
| Paths | **Relative URLs only** (`./`, `../`), no absolute `/` | The same build works at the domain root (`estudio.cuadrano.com/`) and under a sub-path (`cuadrano.com/estudio/`). No base-path configuration is needed for either. |
| 3D | **Three.js r170** (MIT), vendored from `demos-leads-20261201/site/vendor`, used only by the hero module. The hero code follows the `site2/` core patterns: capped-DPR renderer, `RoomEnvironment` reflections with no HDRI download, a GLB loader with a procedural fallback, `fitModel`, and a render loop that pauses off-screen | This is the same tested core as the 48 lead demos. Nothing is fetched from a CDN, so the site works offline in front of a client. |
| 3D models | 4 small **CC0 / own-work GLBs** from `demos-leads-20261201/assets/models` (tooth, wine glass, lemon, ball; ≈ 1.5 MB total). Each one stands for a sector we serve | They are already licence-checked and listed in `LICENSES.md`, and they are already optimised (1k textures, no Draco). The credits are carried over into `site/LICENSES.md` and the footer. |
| Demo gallery | Our own **Blender renders and loops** from `demos-leads-20261201/media`: the 1280 px WebP poster plus `loop-small.mp4` (110–230 KB each). Files are **renamed to generic sector names** (`clinica-dental`, `restaurante`, `bodega`…) | They are our own work, so there are no stock or licence issues. The original folders carry prospect names, so they are renamed. No prospect names or logos appear anywhere, and every card is labelled as an illustrative example. |
| Fonts | **Space Grotesk** (display) + **Inter** (text), OFL, self-hosted WOFF2 (≈ 70 KB), `font-display: swap`, the display face preloaded | No Google Fonts request (a privacy plus, and no third-party GDPR question). Two families keep the look consistent. |
| Contact | A `<form>` that builds a **`mailto:estudio@cuadrano.com`** link (subject + body from the fields). With no JS, the plain `mailto:` link is still there | There is no backend, so there is no personal data stored on our side and nothing to secure. It can be swapped later for a Cloudflare Pages Function or a form service without changing the markup. |
| Analytics, cookies | **None** | There is no cookie banner to show, and the privacy page can honestly say the site sets no cookies. |
| Local preview | `serve-local.sh` → `python3 -m http.server --bind 127.0.0.1` | ES modules need http rather than `file://`. It binds to loopback only. |
| QA | Playwright (already installed) for desktop and mobile screenshots. Lighthouse, run on demand through `npx`, for the mobile score | These are the tools already on this PC. |

## 2. Performance budget (Lighthouse ≥ 90 mobile)

The risk for mobile Lighthouse is the 3D. Three.js is about 690 KB minified, and parsing it on a throttled phone CPU is a long task that counts against Total Blocking Time. Mitigations:

1. **LCP is text, not WebGL.** The hero headline is server-rendered HTML in the first viewport. Behind it sits a lightweight poster image (a still of the 3D scene, WebP, about 40 KB), so the hero looks finished before any JS runs.
2. **3D is loaded late and only where it helps.** `hero3d.js` is imported dynamically **after the `load` event + `requestIdleCallback`**. On phones (`pointer: coarse` or ≤ 760 px), or when Save-Data is on, it waits for the **first user interaction** (scroll, touch or pointer), so a passive Lighthouse run never pays for it. When it does load, the canvas fades in over the poster.
3. **No 3D at all** under `prefers-reduced-motion`, without WebGL, or with `deviceMemory ≤ 2`. The poster stays instead.
4. **GPU-light:** DPR is capped (1.25 on mobile, 1.5 on desktop), there are no shadows or post-processing, the loop pauses when the hero is off-screen or the tab is hidden, and the frame rate is capped at 30 fps on mobile. This matters because the PC is shared, and many customers' phones are mid-range.
5. **Videos** in the gallery use `preload="none"` and a poster. They only play (muted, inline, looped) while on screen, through an IntersectionObserver, and they pause when scrolled away. Mobile gets the small MP4 only.
6. **Images:** WebP with explicit `width`/`height` (no CLS) and `loading="lazy"` below the fold.
7. **CSS** is one file (about 15 KB) in the `<head>`. JS is `type="module"` (deferred by default), and there is no framework runtime.

## 3. Information architecture

- `index.html`: the home page. It has the hero (3D), services (5), sectors, how it works (3 steps), a demo gallery (renders and loops plus an example chat), our principles (local, demo first, privacy), FAQ, contact form and footer.
- `webs-3d.html`: premium 3D websites. What "3D, animated, 4K visuals" means in practice, and how we keep them fast.
- `recepcionista-ia.html`: the AI chat receptionist (24/7, requests handed to the team) and the AI phone receptionist (coming soon / available on request).
- `camara-mesas.html`: the table-occupancy camera, built privacy-first (nothing stored).
- `privacidad.html`: the privacy notice for this website (no cookies, mailto only) and how we treat data in our services.
- `LICENSES.md`, `robots.txt`, `sitemap.xml`, `404.html`, `_headers` (Cloudflare Pages caching and security headers).
- Everything above is mirrored under `ca/` and `en/` (same file names; the header switcher is ES · CA · EN).

## 4. Content rules (from the brief)

- It is signed as **the Cuadrano Estudio team**, with no personal names.
- There are no prices, no invented clients, testimonials, awards or numbers, and no tax claims. The gallery uses generic sector names ("Clínica dental", "Restaurante") and is labelled as illustrative examples made by us.
- The phone receptionist is always marked **"Próximamente · disponible bajo petición"**.
- Camera: it analyses the image on the spot and **stores no images or video**. The only output is free/occupied counts.
- AI receptionist: it **answers and collects requests**, and appointments and bookings are **handed to the business's team** to confirm. We don't claim it replaces staff.
- The only contact is `estudio@cuadrano.com`. We make no phone or address claims beyond "Figueres, Empordà".

## 5. Deploy later (not done now)

Cloudflare Pages: project root `site/`, no build command. For `estudio.cuadrano.com`, add a custom domain in Pages. For `cuadrano.com/estudio`, use a Worker route or the main site's `_redirects`/proxy. Both work because all URLs are relative. The `_headers` file sets long cache on `/assets/*` and short cache on HTML. **No DNS change or deploy is part of this task.**
