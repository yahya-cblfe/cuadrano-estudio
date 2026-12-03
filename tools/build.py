#!/usr/bin/env python3
"""Build the Cuadrano Estudio static site: src/ -> site/ (Spanish) + site/ca/ (Catalan).

Template syntax (see ARCHITECTURE.md):
  [[texto en castellano‖text en català]]   bilingual text, may span lines
  {{> name}}                                include src/partials/name.html
  {{root}}                                  relative path to the site root ("" or "../")
  {{lang}} {{page}} {{alt}} {{title}} {{desc}} {{canonical}} {{url_es}} {{url_ca}} {{year}}
  {{cur:page.html}}                         -> aria-current="page" when building that page
  {{#api}}...{{/api}} / {{^api}}...{{/api}}  kept only when FORM_ENDPOINT is set / empty
  {{form_endpoint}}                         the contact Worker URL (FORM_ENDPOINT)
Stdlib only. Idempotent: wipes and rewrites site/.
"""
import hashlib, os
import re
import shutil
import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
OUT = ROOT / "site"
# Canonical origin for <link rel=canonical>/hreflang/sitemap. Change if deployed at cuadrano.com/estudio/.
SITE_URL = "https://estudio.cuadrano.com/"
# Contact form endpoint: the deployed Cloudflare Worker (worker/, see FORM-STATUS.md), e.g.
# "https://estudio-form.<account-subdomain>.workers.dev/contact". While empty, the form keeps the
# old behaviour (opens the visitor's mail app). The FORM_ENDPOINT env var overrides it (local tests).
FORM_ENDPOINT = "https://estudio-form.cuadrano.workers.dev/contact"
FORM_ENDPOINT = os.environ.get("FORM_ENDPOINT", FORM_ENDPOINT).strip()
if FORM_ENDPOINT and not re.fullmatch(r"https://[\w.-]+/contact|http://(127\.0\.0\.1|localhost):\d+/contact", FORM_ENDPOINT):
    raise SystemExit(f"FORM_ENDPOINT must look like https://<host>/contact, got {FORM_ENDPOINT!r}")

# Owner data for the legal pages (aviso legal, privacidad). Yahya fills these in; while a value still starts with
# "[" the build prints a warning, and the page shows the bracketed placeholder.
OWNER = {
    "name": "Yahya El Hmidi Yousfi",      # full legal name of the autónomo
    "nif": "42355311Y",
    "address": "17600 Figueres (Girona), España",        # postal address for notices
    "mail_provider": "Cloudflare (enrutamiento de correo) y Google (Gmail)",  # who hosts the estudio@cuadrano.com mailbox (e.g. the email service)
}
LEGAL_UPDATED = ("3 de diciembre de 2026", "3 de desembre de 2026")

PAGES = {
    "index.html": (
        ("Cuadrano Estudio · Soluciones de IA, software y webs 3D para negocios · Figueres",
         "Cuadrano Estudio · Solucions d'IA, programari i webs 3D per a negocis · Figueres"),
        ("Soluciones de IA para negocios del Empordà: asistentes y chatbots, automatización de reservas, citas, documentos y facturas, herramientas a medida, software y webs 3D premium. Estudio local en Figueres.",
         "Solucions d'IA per a negocis de l'Empordà: assistents i xatbots, automatització de reserves, cites, documents i factures, eines a mida, programari i webs 3D prèmium. Estudi local a Figueres."),
    ),
    "soluciones-ia.html": (
        ("Soluciones IA: AgroIA, ElectricistIA, IA local y Cuadrano · Cuadrano Estudio",
         "Solucions IA: AgroIA, ElectricistIA, IA local i Cuadrano · Cuadrano Estudio"),
        ("Nuestros productos de IA: AgroIA para el campo, ElectricistIA para instaladores, IA agéntica y lectura de facturas 100 % en tu ordenador, y Cuadrano para autónomos. Pide una demo.",
         "Els nostres productes d'IA: AgroIA per al camp, ElectricistIA per a instal·ladors, IA agèntica i lectura de factures 100 % al teu ordinador, i Cuadrano per a autònoms. Demana una demo."),
    ),
    "webs-3d.html": (
        ("Webs 3D premium · Cuadrano Estudio", "Webs 3D prèmium · Cuadrano Estudio"),
        ("Webs animadas con 3D real (three.js), imágenes 4K renderizadas por nosotros y rendimiento cuidado para móvil.",
         "Webs animades amb 3D real (three.js), imatges 4K renderitzades per nosaltres i rendiment cuidat per al mòbil."),
    ),
    "recepcionista-ia.html": (
        ("Asistentes y recepcionista con IA · Cuadrano Estudio", "Assistents i recepcionista amb IA · Cuadrano Estudio"),
        ("Un chat que responde 24/7 con la información de tu negocio y pasa las citas y reservas a tu equipo. Recepcionista telefónica con voz natural, bajo petición.",
         "Un xat que respon 24/7 amb la informació del teu negoci i passa les cites i reserves al teu equip. Recepcionista telefònica amb veu natural, sota petició."),
    ),
    "camara-mesas.html": (
        ("Cámara de ocupación de mesas · Cuadrano Estudio", "Càmera d'ocupació de taules · Cuadrano Estudio"),
        ("Saber qué mesas están libres de un vistazo, sin guardar imágenes ni vídeo. Pensada para restaurantes del Empordà.",
         "Saber quines taules són lliures d'un cop d'ull, sense guardar imatges ni vídeo. Pensada per a restaurants de l'Empordà."),
    ),
    "recorridos-3d.html": (
        ("Recorridos 3D · Cuadrano Estudio", "Recorreguts 3D · Cuadrano Estudio"),
        ("Recorridos 3D para obra nueva, villas, masías y hoteles: renders en Blender Cycles, vídeo y visor interactivo en el navegador. Tres conceptos creados por nosotros.",
         "Recorreguts 3D per a obra nova, vil·les, masies i hotels: renders a Blender Cycles, vídeo i visor interactiu al navegador. Tres conceptes creats per nosaltres."),
    ),
    "visor-3d.html": (
        ("Visor 3D · Cuadrano Estudio", "Visor 3D · Cuadrano Estudio"),
        ("Recorrido 3D interactivo de un concepto creado por Cuadrano Estudio.", "Recorregut 3D interactiu d'un concepte creat per Cuadrano Estudio."),
    ),
    "privacidad.html": (
        ("Política de privacidad · Cuadrano Estudio", "Política de privadesa · Cuadrano Estudio"),
        ("Quién trata tus datos, para qué, con qué base legal, durante cuánto tiempo, con qué proveedores y cómo ejercer tus derechos.",
         "Qui tracta les teves dades, per a què, amb quina base legal, durant quant de temps, amb quins proveïdors i com exercir els teus drets."),
    ),
    "aviso-legal.html": (
        ("Aviso legal · Cuadrano Estudio", "Avís legal · Cuadrano Estudio"),
        ("Datos del titular de esta web (art. 10 LSSI-CE) y condiciones de uso.",
         "Dades del titular d'aquest web (art. 10 LSSI-CE) i condicions d'ús."),
    ),
    "cookies.html": (
        ("Política de cookies · Cuadrano Estudio", "Política de galetes · Cuadrano Estudio"),
        ("Esta web no instala cookies ni usa analítica, publicidad ni rastreadores. Te explicamos qué comprobamos.",
         "Aquest web no instal·la galetes ni fa servir analítica, publicitat ni rastrejadors. T'expliquem què hem comprovat."),
    ),
    "creditos.html": (
        ("Créditos y licencias · Cuadrano Estudio", "Crèdits i llicències · Cuadrano Estudio"),
        ("Origen y licencia de los modelos 3D, texturas, imágenes, tipografías y software de esta web.",
         "Origen i llicència dels models 3D, textures, imatges, tipografies i programari d'aquest web."),
    ),
    "404.html": (
        ("Página no encontrada · Cuadrano Estudio", "Pàgina no trobada · Cuadrano Estudio"),
        ("Esta página no existe.", "Aquesta pàgina no existeix."),
    ),
}

BI = re.compile(r"\[\[(.*?)‖(.*?)\]\]", re.S)
INC = re.compile(r"\{\{>\s*([\w-]+)\s*\}\}")
CUR = re.compile(r"\{\{cur:([\w.-]+)\}\}")
API_ON = re.compile(r"\{\{#api\}\}(.*?)\{\{/api\}\}", re.S)
API_OFF = re.compile(r"\{\{\^api\}\}(.*?)\{\{/api\}\}", re.S)


def render(text: str, lang: str, page: str) -> str:
    for _ in range(4):  # nested includes
        text = INC.sub(lambda m: (SRC / "partials" / f"{m.group(1)}.html").read_text(), text)
    i = 0 if lang == "es" else 1
    title, desc = (p[i] for p in PAGES[page])
    pub = "" if page == "index.html" else page
    url_es, url_ca = SITE_URL + pub, SITE_URL + "ca/" + pub
    vals = {
        "root": "" if lang == "es" else "../",
        "lang": lang,
        "page": page,
        "alt": (f"ca/{page}" if lang == "es" else f"../{page}").replace("index.html", "") or "./",
        "title": title,
        "desc": desc,
        "canonical": url_es if lang == "es" else url_ca,
        "url_es": url_es,
        "url_ca": url_ca,
        "year": str(datetime.date.today().year),
        "form_endpoint": FORM_ENDPOINT,
        "site": SITE_URL,
        "owner_name": OWNER["name"],
        "owner_nif": OWNER["nif"],
        "owner_address": OWNER["address"],
        "mail_provider": OWNER["mail_provider"],
        "legal_updated": LEGAL_UPDATED[i],
    }
    text = API_ON.sub(lambda m: m.group(1) if FORM_ENDPOINT else "", text)
    text = API_OFF.sub(lambda m: "" if FORM_ENDPOINT else m.group(1), text)
    text = CUR.sub(lambda m: 'aria-current="page"' if m.group(1) == page else "", text)
    text = BI.sub(lambda m: m.group(1 + i), text)
    # every inline icon gets intrinsic 24px size, so a stale/missing stylesheet can never blow an icon up to full width
    text = re.sub(r'<svg(?![^>]*\swidth=)([^>]*viewBox="0 0 24 24")', r'<svg width="24" height="24"\1', text)
    # cache-busting: asset URLs carry a content hash (GitHub Pages caches CSS/JS for 10 min, browsers longer)
    for k, v in vals.items():
        text = text.replace("{{" + k + "}}", v)
    # cache-busting: every local asset URL (CSS, JS, images, films, models) carries its own content hash,
    # so a changed file always gets a new URL (GitHub Pages caches 10 min, browsers longer). Fonts are left
    # alone so the preload URL keeps matching the @font-face URL in site.css.
    text = ASSET_URL.sub(lambda m: m.group(0) + "?v=" + file_v(m.group(1)), text)
    left = re.findall(r"\{\{[^}]*\}\}|\[\[|‖", text)
    if left:
        raise SystemExit(f"unresolved template tokens in {lang}/{page}: {left[:5]}")
    return text


ASSET_URL = re.compile(r"assets/([\w./-]+\.(?:css|js|webp|avif|jpg|jpeg|png|svg|mp4|webm|glb|json|ico))(?![\w?])")
_FV = {}


def file_v(rel: str) -> str:
    if rel not in _FV:
        f = SRC / "static" / "assets" / rel
        _FV[rel] = hashlib.sha1(f.read_bytes()).hexdigest()[:8] if f.exists() else "0"
    return _FV[rel]


def media_version() -> str:
    """one hash over the media the viewers fetch at run time (walk GLB/JSON/sky, panoramas)"""
    h = hashlib.sha1()
    for d in ("walk", "casa"):
        for f in sorted((SRC / "static" / "assets" / d).rglob("*")):
            if f.is_file():
                h.update(f.name.encode()); h.update(str(f.stat().st_size).encode()); h.update(f.read_bytes()[:65536])
    return h.hexdigest()[:8]


def asset_version() -> str:
    h = hashlib.sha1()
    for f in sorted((SRC / "static" / "assets").glob("*.*")):
        if f.suffix in (".css", ".js"):
            h.update(f.read_bytes())
    return h.hexdigest()[:10]


ASSET_V = asset_version()
MEDIA_V = media_version()


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    # dynamic module imports carry the same version, so walk3d/hero3d update with the page
    for js in (OUT / "assets").glob("*.js"):
        t = js.read_text()
        t2 = re.sub(r"import\('\./(\w+)\.js'\)", lambda m: f"import('./{m.group(1)}.js?v={ASSET_V}')", t)
        # run-time media fetched by the viewers: `...<name>.glb` -> `...<name>.glb?v=<media hash>`
        t2 = re.sub(r"\.(glb|json|jpg|webp)`", lambda m: f".{m.group(1)}?v={MEDIA_V}`", t2)
        if t2 != t:
            js.write_text(t2)
    for page in PAGES:
        src = (SRC / "pages" / page).read_text()
        for lang in ("es", "ca"):
            dest = OUT / page if lang == "es" else OUT / "ca" / page
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(render(src, lang, page))
    # sitemap (404 excluded)
    urls = []
    for page in PAGES:
        if page in ("404.html", "visor-3d.html"):
            continue
        pub = "" if page == "index.html" else page
        urls += [SITE_URL + pub, SITE_URL + "ca/" + pub]
    today = datetime.date.today().isoformat()
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
        + "</urlset>\n"
    )
    shutil.copy(ROOT / "LICENSES.md", OUT / "LICENSES.md")
    n = sum(1 for _ in OUT.rglob("*.html"))
    todo = [k for k, v in OWNER.items() if v.startswith("[")]
    if todo:
        print(f"WARNING: legal placeholders still to fill in tools/build.py OWNER: {', '.join(todo)}")
    print(f"built {n} pages into {OUT.relative_to(ROOT)}/ · contact form: {FORM_ENDPOINT or 'mailto (no FORM_ENDPOINT)'}")


if __name__ == "__main__":
    main()
