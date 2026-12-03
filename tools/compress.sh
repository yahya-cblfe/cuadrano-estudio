#!/usr/bin/env bash
# Compress the Blender exports (media-src/glb/*.raw.glb, git-ignored) into the web GLBs used by recorridos-3d.html:
# normal maps ≤ 512 px, other textures ≤ 1024 px, all WebP; meshopt geometry compression (decoder vendored in
# src/static/assets/vendor/meshopt_decoder.module.js). Usage: bash tools/compress.sh [masia habitacion villa]
set -euo pipefail
cd "$(dirname "$0")/.."
GT="npx -y @gltf-transform/cli@4"
OUT=src/static/assets/walk
mkdir -p "$OUT"
for s in "${@:-masia habitacion villa}"; do
  for n in $s; do
    in=media-src/glb/$n.raw.glb; tmp=$(mktemp -d)
    $GT resize "$in" "$tmp/a.glb" --pattern "*nor*" --width 512 --height 512 >/dev/null
    $GT resize "$tmp/a.glb" "$tmp/b.glb" --pattern "*rough*" --width 512 --height 512 >/dev/null
    $GT optimize "$tmp/b.glb" "$OUT/$n.glb" --compress meshopt --texture-compress webp --texture-size 1024 \
      --simplify false --palette false --instance true --join true --flatten true >/dev/null
    cp media-src/glb/$n.json "$OUT/$n.json"
    rm -rf "$tmp"
    printf '%-12s %6.2f MB -> %5.2f MB\n' "$n" "$(stat -c%s "$in" | awk '{print $1/1e6}')" "$(stat -c%s "$OUT/$n.glb" | awk '{print $1/1e6}')"
  done
done
