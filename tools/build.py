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
import os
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
FORM_ENDPOINT = ""
FORM_ENDPOINT = os.environ.get("FORM_ENDPOINT", FORM_ENDPOINT).strip()
if FORM_ENDPOINT and not re.fullmatch(r"https://[\w.-]+/contact|http://(127\.0\.0\.1|localhost):\d+/contact", FORM_ENDPOINT):
    raise SystemExit(f"FORM_ENDPOINT must look like https://<host>/contact, got {FORM_ENDPOINT!r}")

PAGES = {
    "index.html": (
        ("Cuadrano Estudio · Soluciones de IA, software y webs 3D para negocios · Figueres",
         "Cuadrano Estudio · Solucions d'IA, programari i webs 3D per a negocis · Figueres"),
        ("Soluciones de IA para negocios del Empordà: asistentes y chatbots, automatización de reservas, citas, documentos y facturas, herramientas a medida, software y webs 3D premium. Estudio local en Figueres.",
         "Solucions d'IA per a negocis de l'Empordà: assistents i xatbots, automatització de reserves, cites, documents i factures, eines a mida, programari i webs 3D prèmium. Estudi local a Figueres."),
    ),
    "webs-3d.html": (
        ("Webs 3D premium · Cuadrano Estudio", "Webs 3D prèmium · Cuadrano Estudio"),
        ("Webs animadas con 3D real (three.js), imágenes 4K renderizadas por nosotros y rendimiento cuidado para móvil.",
         "Webs animades amb 3D real (three.js), imatges 4K renderitzades per nosaltres i rendiment cuidat per al mòbil."),
    ),
    "recepcionista-ia.html": (
        ("Asistentes y recepcionista con IA · Cuadrano Estudio", "Assistents i recepcionista amb IA · Cuadrano Estudio"),
        ("Un chat que responde 24/7 con la información de tu negocio y pasa las citas y reservas a tu equipo. Recepcionista telefónica con voz natural: próximamente.",
         "Un xat que respon 24/7 amb la informació del teu negoci i passa les cites i reserves al teu equip. Recepcionista telefònica amb veu natural: properament."),
    ),
    "camara-mesas.html": (
        ("Cámara de ocupación de mesas · Cuadrano Estudio", "Càmera d'ocupació de taules · Cuadrano Estudio"),
        ("Saber qué mesas están libres de un vistazo, sin guardar imágenes ni vídeo. Pensada para restaurantes del Empordà.",
         "Saber quines taules són lliures d'un cop d'ull, sense guardar imatges ni vídeo. Pensada per a restaurants de l'Empordà."),
    ),
    "privacidad.html": (
        ("Privacidad · Cuadrano Estudio", "Privadesa · Cuadrano Estudio"),
        ("Esta web no usa cookies ni analítica. Cómo tratamos los datos en esta web y en nuestros servicios.",
         "Aquest web no fa servir galetes ni analítica. Com tractem les dades en aquest web i en els nostres serveis."),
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
    }
    text = API_ON.sub(lambda m: m.group(1) if FORM_ENDPOINT else "", text)
    text = API_OFF.sub(lambda m: "" if FORM_ENDPOINT else m.group(1), text)
    text = CUR.sub(lambda m: 'aria-current="page"' if m.group(1) == page else "", text)
    text = BI.sub(lambda m: m.group(1 + i), text)
    for k, v in vals.items():
        text = text.replace("{{" + k + "}}", v)
    left = re.findall(r"\{\{[^}]*\}\}|\[\[|‖", text)
    if left:
        raise SystemExit(f"unresolved template tokens in {lang}/{page}: {left[:5]}")
    return text


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC / "static", OUT)
    for page in PAGES:
        src = (SRC / "pages" / page).read_text()
        for lang in ("es", "ca"):
            dest = OUT / page if lang == "es" else OUT / "ca" / page
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(render(src, lang, page))
    # sitemap (404 excluded)
    urls = []
    for page in PAGES:
        if page == "404.html":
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
    print(f"built {n} pages into {OUT.relative_to(ROOT)}/ · contact form: {FORM_ENDPOINT or 'mailto (no FORM_ENDPOINT)'}")


if __name__ == "__main__":
    main()
