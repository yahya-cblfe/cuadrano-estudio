#!/usr/bin/env python3
"""Cuadrano Estudio logo: vector recreation of LOGO-gravatar.jpg (Yahya's chosen logo, 2026-12-03).
A 2x2 grid of soft 3D "keycap" tiles, three cream and the bottom-right one copper, on a charcoal rounded square.
Geometry and colours are sampled from the 1024 px JPG so the SVG lines up with it.

Outputs (src/static/assets/brand/ + src/static/favicon.ico):
  logo.svg            tiles only, transparent (header / footer on the dark site)
  icon.svg            full app icon (charcoal rounded square), also favicon.svg
  icon-maskable.svg   full-bleed charcoal square for maskable manifest icons
  favicon-16/32/48.png, favicon.ico, icon-192/512.png, icon-maskable-512.png, logo-1024-transparent.png (= tiles)
  apple-touch-icon.png (180) and logo-1024.png are resized straight from LOGO-gravatar.jpg
Usage: python3 tools/logo.py   (needs rsvg-convert + ImageMagick)"""
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "src/static/assets/brand"
OUT.mkdir(parents=True, exist_ok=True)

# Tile grid in the 1024 frame (from LOGO-gravatar.jpg): faces start at x 238 / 514, y 206 / 474, ~266 px wide.
X0, Y0, W, GAP = 238, 206, 266, 10
DEPTH = 30           # visible extrusion below each face
RX = 46
PAL = {  # face top, face bottom, side top, side bottom, rim highlight
    "cream":  ("#fdfaf4", "#e4dbcc", "#cfc5b3", "#7e7465", "#ffffff"),
    "copper": ("#d9773c", "#b4562a", "#93411a", "#4a1c07", "#efa36c"),
}
TILES = [(0, 0, "cream"), (1, 0, "cream"), (0, 1, "cream"), (1, 1, "copper")]


def defs(prefix: str) -> str:
    out = []
    for name, (f1, f2, s1, s2, hi) in PAL.items():
        out.append(
            f'<linearGradient id="{prefix}f-{name}" x1="0" y1="0" x2=".35" y2="1">'
            f'<stop offset="0" stop-color="{f1}"/><stop offset="1" stop-color="{f2}"/></linearGradient>'
            f'<linearGradient id="{prefix}s-{name}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{s1}"/><stop offset="1" stop-color="{s2}"/></linearGradient>'
            f'<linearGradient id="{prefix}h-{name}" x1="0" y1="0" x2="0" y2="1">'
            f'<stop offset="0" stop-color="{hi}" stop-opacity=".9"/><stop offset=".5" stop-color="{hi}" stop-opacity="0"/></linearGradient>'
        )
    out.append(f'<filter id="{prefix}blur" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="22"/></filter>'
               f'<radialGradient id="{prefix}pillow" cx=".42" cy=".38" r=".72"><stop offset=".62" stop-color="#000" stop-opacity="0"/>'
               f'<stop offset="1" stop-color="#000" stop-opacity=".18"/></radialGradient>')
    return "".join(out)


def tiles(prefix: str, shadow: bool = True) -> str:
    g = []
    if shadow:  # soft contact shadow, offset down-right like the original's light from the top-left
        g.append(f'<rect x="{X0 + 18}" y="{Y0 + 46}" width="{2 * W + GAP + 6}" height="{2 * W + GAP + 6}" rx="70" fill="#000" opacity=".55" filter="url(#{prefix}blur)"/>')
    for cx, cy, name in TILES:
        x, y = X0 + cx * (W + GAP), Y0 + cy * (W + GAP)
        # body (extruded sides), slightly wider on the right like the original
        g.append(f'<rect x="{x}" y="{y + 4}" width="{W + 10}" height="{W + DEPTH - 4}" rx="{RX + 4}" fill="url(#{prefix}s-{name})"/>')
        # top face
        g.append(f'<rect x="{x}" y="{y}" width="{W}" height="{W - 4}" rx="{RX}" fill="url(#{prefix}f-{name})"/>')
        g.append(f'<rect x="{x}" y="{y}" width="{W}" height="{W - 4}" rx="{RX}" fill="url(#{prefix}pillow)"/>')
        # rim highlight on the top edge
        g.append(f'<rect x="{x + 3}" y="{y + 2}" width="{W - 6}" height="{W - 10}" rx="{RX - 3}" fill="none" '
                 f'stroke="url(#{prefix}h-{name})" stroke-width="5"/>')
    return "".join(g)


BG = ('<radialGradient id="bg" cx=".5" cy=".3" r=".8"><stop offset="0" stop-color="#2a2a2a"/>'
      '<stop offset="1" stop-color="#1b1b1b"/></radialGradient>')


def svg(view: str, body: str, extra_defs: str = "", prefix: str = "c", w=None) -> str:
    size = f' width="{w}" height="{w}"' if w else ""
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{view}"{size} role="img" aria-label="Cuadrano">'
            f'<defs>{extra_defs}{defs(prefix)}</defs>{body}</svg>\n')


# tiles only: crop to the grid plus room for the shadow
mark_view = f"{X0 - 24} {Y0 - 24} {2 * W + GAP + 58} {2 * W + GAP + 58}"
(OUT / "logo.svg").write_text(svg(mark_view, tiles("c")))
icon_body = '<rect width="1024" height="1024" rx="210" fill="url(#bg)"/>' + tiles("c")
(OUT / "icon.svg").write_text(svg("0 0 1024 1024", icon_body, BG))
(OUT / "favicon.svg").write_text(svg("0 0 1024 1024", icon_body, BG))
mask_body = '<rect width="1024" height="1024" fill="url(#bg)"/>' + f'<g transform="translate(512 512) scale(.86) translate(-512 -512)">{tiles("c")}</g>'
(OUT / "icon-maskable.svg").write_text(svg("0 0 1024 1024", mask_body, BG))


def png(src: str, dest: str, size: int):
    subprocess.run(["rsvg-convert", "-w", str(size), "-h", str(size), "-o", str(OUT / dest), str(OUT / src)], check=True)


for s in (16, 32, 48):
    png("icon.svg", f"favicon-{s}.png", s)
png("icon.svg", "icon-192.png", 192)
png("icon.svg", "icon-512.png", 512)
png("icon-maskable.svg", "icon-maskable-512.png", 512)
# large opaque rasters come straight from the original (iOS masks the corners itself)
SRCJPG = ROOT / "LOGO-gravatar.jpg"
subprocess.run(["magick", str(SRCJPG), "-strip", str(OUT / "logo-1024.png")], check=True)
subprocess.run(["magick", str(SRCJPG), "-resize", "180x180", "-strip", str(OUT / "apple-touch-icon.png")], check=True)
png("logo.svg", "logo-1024-transparent.png", 1024)
ico = OUT / "favicon.ico"
subprocess.run(["magick", *(str(OUT / f"favicon-{s}.png") for s in (16, 32, 48)), str(ico)], check=True)
(ROOT / "src/static/favicon.ico").write_bytes(ico.read_bytes())
print("logo written to", OUT.relative_to(ROOT))
