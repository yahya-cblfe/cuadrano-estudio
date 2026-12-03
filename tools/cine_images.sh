#!/usr/bin/env bash
# Web images from the Cycles stills: <scene>-hero.webp (1920) + <scene>-2/3.webp (800) for villa and masia.
set -eu
cd "$(dirname "$0")/.."
W=src/static/assets/walk
for sc in ${@:-villa masia}; do
  S=media-src/cine/$sc
  [ -f $S/s1.png ] || { echo "skip $sc"; continue; }
  H=s1 T=s3; [ $sc = masia ] && { H=s3; T=s1; }   # masia: the dusk patio is the hero, the avenue a still
  magick $S/$H.png -resize 1920x -quality 82 -define webp:method=6 $W/$sc-hero.webp
  magick $S/s2.png -resize 800x -quality 80 -define webp:method=6 $W/$sc-2.webp
  magick $S/$T.png -resize 800x -quality 80 -define webp:method=6 $W/$sc-3.webp
  ls -la $W/$sc-*.webp
done
