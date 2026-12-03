# Embedded demos

## ceramica-3d (Terrissa Daró, `src/static/demos/ceramica-3d/`)

This is the compiled build of the separate project `/home/yss/Documents/ai-jobs/product-3d` (Vite + TypeScript, upstream commit `63b8985`) with one local patch, `ceramica-3d-en.patch`. The patch adds English (`?lang=en`) alongside ES and CA:

- `Lang` type, URL parsing and en-GB price format in `src/config.ts`
- the `en` table in `src/i18n.ts`
- `en` copy for every product field in `src/catalog.json`
- an EN button, plus i18n-driven aria-labels and meta description, in `index.html` and `src/main.ts`
- a phone header rule in `src/styles.css`, and a fix for the "For your online shop" block, which made the whole page 927 px wide on phones (also in ES/CA)
- tests in `tests/config.test.ts`

Unknown or missing `lang` still falls back to `es`. The upstream project was **not** modified; the patch only lives here.

The GLB models in `models/` are the upstream ones, byte for byte. Never re-run the upstream `models` pipeline (Blender) for this.

### Rebuild

```sh
SRC=/home/yss/Documents/ai-jobs/product-3d
WORK=/tmp/ceramica-en-src
rsync -a --exclude node_modules --exclude dist --exclude work "$SRC"/ "$WORK"/
cp -a "$SRC"/node_modules "$WORK"/        # or: (cd "$WORK" && npm ci)
cd "$WORK" && patch -p1 < /path/to/site/tools/demos/ceramica-3d-en.patch
npm test && npm run build                 # tsc --noEmit + vitest + vite build (base "./")
D=/path/to/site/src/static/demos/ceramica-3d
rm -f "$D"/assets/index-*.js "$D"/assets/index-*.css
cp dist/index.html "$D"/ && cp dist/assets/* "$D"/assets/
diff -r dist "$D"                         # must be empty
```

Copying `node_modules` (rather than symlinking it) keeps the Vite and Vitest caches out of the upstream project.

If upstream changes later, the patch may need rebasing. Regenerate it with `diff -ruN -x node_modules -x dist -x work <upstream copy> <patched copy>`, using `a/` and `b/` path prefixes.
