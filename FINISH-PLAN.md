# FINISH-PLAN: estudio.cuadrano.com (2026-12-03)

The plan was written before any code. Sections marked *(result)* were filled in at the end.

## Architecture: what stays and what is added

The stack stays the same: static HTML from `src/` → `tools/build.py` (stdlib Python) → `site/` (ES at the root, CA under `/ca/`), deployed by GitHub Pages on every push to `main`. A full rewrite is not justified. Everything below is added inside that pipeline, so one `python3 tools/build.py` still rebuilds the whole site.

| Need | Choice | Why |
|---|---|---|
| Legal pages | New templates `aviso-legal.html`, `privacidad.html` (rewritten), `cookies.html`, `creditos.html` (the licences as an HTML page) | Same bilingual `[[es‖ca]]` templates, so ES and CA stay in sync. The footer partial links all of them on every page. |
| Owner data | Constants `OWNER_*` in `tools/build.py`, defaulting to visible placeholders `[NOMBRE TITULAR]`, `[NIF]`, `[DIRECCIÓN]` | Yahya fills them in one place and rebuilds. The build prints a warning while any placeholder is left. |
| Consent | A required checkbox on the contact form, linking to the privacy policy. It is checked in the browser, and the Worker also gets `consent` | RGPD art. 7: consent must be demonstrable. In mailto mode the email body also says "Acepto la política de privacidad". |
| Cookies | Audit the HTML, JS and network requests (Playwright: `document.cookie`, `localStorage`, third-party requests). If nothing non-essential is found, there is no banner, and the page says so | LSSI art. 22.2 only requires consent for non-essential storage. |
| 3D walkthroughs | New page `recorridos-3d.html` ("Recorridos 3D" / "Recorreguts 3D"), plus a teaser section on the home page and a nav item | A separate page keeps three.js and the GLBs out of the home page budget. |
| 3D runtime | Reuse the vendored three.js r170. New module `assets/walk3d.js`: first-person walk (drag to look, WASD/arrows, on-screen arrows and tap-to-walk on touch), viewpoint chips, simple 2D collision from a per-scene JSON, a static shadow map rendered once, and a render loop that pauses when off-screen or idle | One engine for all scenes. Rendering only on change keeps the GPU idle. |
| Lazy loading | Each scene card shows a poster (WebP). three.js and the GLB load **only when the visitor presses "Entrar"**. The poster images use `loading="lazy"` | A passive visit (and Lighthouse) never downloads WebGL code or models. |
| Mobile fallback | Touch controls when WebGL is available. With no WebGL, low memory, Save-Data or reduced motion, the poster and a strip of stills are shown, with a note | It always shows something meaningful. |
| 3D assets | **New, generic concept scenes built by us** with a Blender Python script (`tools/blender/scenes.py`): our own procedural geometry, CC0 Poly Haven textures, and a few CC0 Poly Haven models. Exported to GLB, then compressed with `@gltf-transform/cli` (meshopt + WebP textures ≤ 1k) | Licences are clean by construction. Nothing comes from any real business (see the audit below). Meshopt plus WebP gives small files and a 20 KB decoder. KTX2 was not used because `toktx` is not installed; WebP is the allowed alternative. |
| Logo | Isometric, extruded take on the existing mark (rounded square frame with the "sun" square in the corner), drawn as a hand-written SVG with face shading and gradients (`tools/logo.py` generates it). Rendered with `rsvg-convert` / ImageMagick to PNG 1024 (dark background, for the profile picture), a transparent PNG, a favicon set (16/32/48 ICO, 180 apple-touch, 192/512 manifest, SVG) and the OG image | It is vector, so it stays sharp at every size. It keeps the brand colours (`--sun`, `--sea`, ink). |
| SEO basics | Absolute `og:image` (1200×630 with the new logo), `twitter:card`, `manifest.webmanifest`, favicon set, sitemap including the new pages, robots.txt | These are what Lighthouse and the social cards check. |
| QA | `tools/check.mjs` (Playwright): crawls every ES/CA page and checks internal links/anchors, console errors, overflow at 360 px, cookies/storage and third-party requests. Lighthouse mobile + desktop on the main pages | Same tools as before (system Chromium, SwiftShader, so the GPU is not used). |

## 3D source audit (READ ONLY sources)

### `~/Documents/ai-jobs/leads-3d-20261202/sites/*` (25 sites): **all excluded**
Every site there is a demo for one named real business (Mas Terrats, Mas Cufí, Mas Salvi, Castell d'Empordà, Can Clotas, Cal Sastre…). The 3D comes from that business's Cadastre parcel, its ICGC orthophoto, its own photos or its logo (see that folder's `ARCHITECTURE.md` §2). Even the "procedural" pieces (arched window wall, haima, LOVE letters, wine rack) were modelled by eye from a specific business's photos. None of it is generic, so nothing is copied.

### `~/Documents/tours3d/*` (4 venue tours): **scene models excluded, generic CC0 inputs reused**
| Source | Decision | Reason |
|---|---|---|
| `mas-jofre/site/assets/venue.glb` | Excluded | A portrait of Mas Jofre (frozen prospect): its defence tower, El Mas + La Pahissa layout, named suites. |
| `mas-xibeques` venue | Excluded | Built from Mas Xibeques' own description (frozen prospect): cane pergola, tennis-court carpa, lake, 8 rooms + 2 annexes. |
| `prime-palau` houses | Excluded | Traced from Prime Nordisk's published floor plans and unit table (frozen prospect). |
| `horta-rahola` hotel and room | Excluded | Modelled after Hotel Horta d'en Rahola's photos (frozen prospect). |
| `mas-gelabert-src.tgz` | Not used | Mas Gelabert is on the "never contact" list. |
| Hotel Empordà viewer (`~/hotel-emporda-threejs`) | Not used | Hotel Empordà is a frozen prospect, and it is outside the allowed sources. |
| Poly Haven CC0 **textures** (1k: old_stone_wall, clay_roof_tiles_02, terracotta_floor_tiles, white_plaster_02, weathered_brown_planks, leafy_grass, gravelly_sand, rough_linen, oak_veneer_01, concrete_pavers_02…) from `*/assets/tex*` | **Reused** (copied into `media-src/`, which is git-ignored, then compressed into the GLBs) | CC0 1.0, generic material scans, no business link. Fetched from api.polyhaven.com by `prime-palau/blender/fetch.py`. |
| Poly Haven CC0 **models** from `prime-palau/assets/ph/`: dining_chair_02, potted_plant_02, side_table_01, coffee_table_round_01, ceramic_vase_01, modern_arm_chair_01, outdoor_table_chair_set_01 | **Reused**, decimated (≤ 6k tris each) | CC0 1.0, generic furniture and plants. All of them are listed in `LICENSES.md`. The sofa, beds and lamps are our own geometry. |
| Procedural vegetation idea (`*/blender/veg.py`, our own code) | Rewritten in a lighter form for the web | Our own code, generic Mediterranean species, no business link. |

Each new scene is presented unbranded as a **concept**, with no real place name.

## Legal placeholders for Yahya *(fill in `tools/build.py` → `OWNER`, then `python3 tools/build.py`)*

| Placeholder | `OWNER` key | Where it shows | What to put |
|---|---|---|---|
| `[NOMBRE TITULAR]` | `name` | Aviso legal (titular), Privacidad (responsable) | Full legal name of the autónomo |
| `[NIF]` | `nif` | Aviso legal, Privacidad | NIF |
| `[DIRECCIÓN]` | `address` | Aviso legal, Privacidad | Postal address for notices (it can be a professional address) |
| `[PROVEEDOR DE CORREO]` | `mail_provider` | Privacidad, processors table | The company that hosts the estudio@cuadrano.com mailbox (it is a processor too). I don't know who it is, and I didn't look for it on the PC. |

The email `estudio@cuadrano.com` is already public and is used as the contact address. The build prints a warning while any placeholder is still there. Nothing was invented, and no personal data was looked up.

## Results *(result)*

- **Pages:** 10 per language (20 in total): home, webs-3d, **recorridos-3d (new)**, recepcionista-ia, camara-mesas, privacidad (rewritten), **aviso-legal (new)**, **cookies (new)**, **creditos (new)**, and 404 (now with `<base>`, so it is styled at any depth).
- **3D scenes built:** `masia` (exterior courtyard, porch, festoons, olive trees, cypress avenue), `habitacion` (vaulted room, stone wall, balcony over a sea bay), `villa` (garden, pool, open living room you can walk into). The GLBs are 2.7 / 2.6 / 3.1 MB with meshopt geometry and WebP textures (normals ≤ 512 px, others ≤ 1024 px).
- **Included / excluded:** the scenes are new and our own. They use only CC0 Poly Haven textures and models, listed in `LICENSES.md` and on `creditos.html`. Excluded: all 25 leads-3d sites and the 4 tours3d venues (reasons in the table above).
- **"Próximamente" removed:** the phone receptionist badge now reads "Bajo petición / Sota petició", which matches the existing copy ("Disponible bajo petición"). The brief rules out "coming soon".
- Full QA and deploy results are in FINISH-STATUS.md.
