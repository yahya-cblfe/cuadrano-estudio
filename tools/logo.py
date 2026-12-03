#!/usr/bin/env python3
"""Cuadrano Estudio logo: the Cuadrano square mark taken into 3D. A 2×2 grid of isometric square tiles (sea, cream,
cream) with the front-right tile raised as a warm "sun" cube, the same place as the small sun square in the old
flat mark. Pure SVG polygons + gradients (no filters except a soft ground shadow), so it stays crisp at 16 px.
Outputs to src/static/assets/brand/ (+ src/static/favicon.ico) and rasterises with rsvg-convert + ImageMagick.
Usage: python3 tools/logo.py"""
import math, subprocess, shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src/static/assets/brand"
OUT.mkdir(parents=True, exist_ok=True)

C30, S30 = math.cos(math.radians(30)), math.sin(math.radians(30))


def iso(x, y, z):
    return ((x - y) * C30, (x + y) * S30 - z)


S, G = 10.0, 1.7          # tile size, gap
TILES = [  # (x, y, height, palette)  drawn back to front
    (0, 0, 3.2, "sea"),
    (S + G, 0, 3.2, "cream"),
    (0, S + G, 3.2, "cream"),
    (S + G, S + G, 9.4, "sun"),
]
PAL = {  # top (back→front), left face (top→bottom), right face (top→bottom), top-edge highlight
    "sea":   (("#bfe9e3", "#8fd0c9"), ("#6fb8b1", "#4f9690"), ("#4d8f8a", "#376e6a"), "#e3fbf7"),
    "cream": (("#fbf7ef", "#e9e1d2"), ("#d2c8b6", "#b5a993"), ("#a99d88", "#8a7f6c"), "#ffffff"),
    "sun":   (("#ffe2b8", "#f7c27e"), ("#f2b062", "#e2914a"), ("#d9813f", "#b5622c"), "#fff1dc"),
}


def pts(ps, ox, oy, k):
    return " ".join(f"{ox + x * k:.2f},{oy + y * k:.2f}" for x, y in ps)


def mark(ox, oy, k, gid="c"):
    """SVG elements for the mark, origin (ox, oy) in px, scale k px/unit. Returns (defs, body)."""
    defs, body = [], []
    for i, (x, y, h, p) in enumerate(TILES):
        top, left, right, hi = PAL[p]
        a, b, c, d = (x, y), (x + S, y), (x + S, y + S), (x, y + S)
        T = [iso(*a, h), iso(*b, h), iso(*c, h), iso(*d, h)]
        Lf = [iso(*d, h), iso(*c, h), iso(*c, 0), iso(*d, 0)]       # +y face (front-left on screen)
        Rf = [iso(*b, h), iso(*c, h), iso(*c, 0), iso(*b, 0)]       # +x face (front-right on screen)
        for nm, cols, poly, vert in (("t", top, T, False), ("l", left, Lf, True), ("r", right, Rf, True)):
            g = f"{gid}{i}{nm}"
            ys = [oy + q[1] * k for q in poly]
            if vert:
                defs.append(f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="0" y1="{min(ys):.1f}" x2="0" y2="{max(ys):.1f}"><stop offset="0" stop-color="{cols[0]}"/><stop offset="1" stop-color="{cols[1]}"/></linearGradient>')
            else:
                defs.append(f'<linearGradient id="{g}" gradientUnits="userSpaceOnUse" x1="0" y1="{min(ys):.1f}" x2="0" y2="{max(ys):.1f}"><stop offset="0" stop-color="{cols[0]}"/><stop offset="1" stop-color="{cols[1]}"/></linearGradient>')
            body.append(f'<polygon points="{pts(poly, ox, oy, k)}" fill="url(#{g})"/>')
        # crisp light edge along the two front top edges + a faint dark seam on the vertical front edge
        body.append(f'<polyline points="{pts([T[3], T[2], T[1]], ox, oy, k)}" fill="none" stroke="{hi}" stroke-opacity=".85" stroke-width="{max(.6, k * .32):.2f}" stroke-linejoin="round"/>')
        body.append(f'<line x1="{ox + T[2][0] * k:.2f}" y1="{oy + T[2][1] * k:.2f}" x2="{ox + iso(*c, 0)[0] * k:.2f}" y2="{oy + iso(*c, 0)[1] * k:.2f}" stroke="#000" stroke-opacity=".12" stroke-width="{max(.5, k * .22):.2f}"/>')
    return defs, body


def bounds():
    xs, ys = [], []
    for x, y, h, _ in TILES:
        for px, py in ((x, y), (x + S, y), (x + S, y + S), (x, y + S)):
            for z in (0, h):
                X, Y = iso(px, py, z); xs.append(X); ys.append(Y)
    return min(xs), max(xs), min(ys), max(ys)


def svg_mark(size=512, pad=.06, shadow=True, gid="c"):
    x0, x1, y0, y1 = bounds()
    w, h = x1 - x0, y1 - y0
    k = size * (1 - 2 * pad) / max(w, h)
    ox = size / 2 - (x0 + w / 2) * k
    oy = size / 2 - (y0 + h / 2) * k + (size * .02 if shadow else 0)
    defs, body = mark(ox, oy, k, gid)
    sh = ""
    if shadow:
        cx, cy = ox + iso(S + G / 2, S + G / 2, 0)[0] * k, oy + iso(S * 2 + G, S * 2 + G, 0)[1] * k
        defs.append(f'<radialGradient id="{gid}sh"><stop offset="0" stop-color="#000" stop-opacity=".38"/><stop offset="1" stop-color="#000" stop-opacity="0"/></radialGradient>')
        sh = f'<ellipse cx="{cx:.1f}" cy="{cy - size * .03:.1f}" rx="{w * k * .52:.1f}" ry="{h * k * .16:.1f}" fill="url(#{gid}sh)"/>'
    return defs, sh + "".join(body)


def write_svg(path, size, bg=None, pad=.06, shadow=True, radius=0, glow=False, title="Cuadrano Estudio"):
    defs, body = svg_mark(size, pad, shadow)
    back = ""
    if bg:
        back = f'<rect width="{size}" height="{size}" rx="{radius}" fill="{bg}"/>'
        if glow:
            defs.append('<radialGradient id="glow" cx=".62" cy=".38" r=".75"><stop offset="0" stop-color="#f0b46b" stop-opacity=".22"/><stop offset=".55" stop-color="#7cc6c0" stop-opacity=".06"/><stop offset="1" stop-color="#0b0c0e" stop-opacity="0"/></radialGradient>')
            back += f'<rect width="{size}" height="{size}" rx="{radius}" fill="url(#glow)"/>'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" width="{size}" height="{size}" role="img" aria-label="{title}">'
           f'<title>{title}</title><defs>{"".join(defs)}</defs>{back}{body}</svg>\n')
    Path(path).write_text(svg)
    return path


def raster(svg, png, px):
    subprocess.run(["rsvg-convert", "-w", str(px), "-h", str(px), "-o", str(png), str(svg)], check=True)


def main():
    b = OUT
    logo = write_svg(b / "logo.svg", 512, pad=.04, shadow=False)                       # transparent mark
    write_svg(b / "logo-shadow.svg", 512, pad=.08, shadow=True)                        # with soft ground shadow
    pfp = write_svg(b / "logo-pfp.svg", 1024, bg="#0b0c0e", pad=.2, shadow=True, glow=True)  # profile picture
    fav = write_svg(b / "favicon.svg", 64, pad=.02, shadow=False)
    app = write_svg(b / "apple-touch-icon.svg", 180, bg="#0b0c0e", pad=.16, shadow=False)
    mask = write_svg(b / "icon-maskable.svg", 512, bg="#0b0c0e", pad=.24, shadow=False)
    raster(pfp, b / "logo-1024.png", 1024)
    raster(b / "logo-shadow.svg", b / "logo-1024-transparent.png", 1024)
    raster(app, b / "apple-touch-icon.png", 180)
    raster(mask, b / "icon-maskable-512.png", 512)
    for n in (192, 512):
        raster(app, b / f"icon-{n}.png", n)
    for n in (16, 32, 48):
        raster(fav, b / f"favicon-{n}.png", n)
    subprocess.run(["magick", str(b / "favicon-16.png"), str(b / "favicon-32.png"), str(b / "favicon-48.png"), str(b / "favicon.ico")], check=True)
    shutil.copy(b / "favicon.ico", ROOT / "src/static/favicon.ico")
    print("brand assets:", ", ".join(sorted(p.name for p in b.iterdir())))


if __name__ == "__main__":
    main()
