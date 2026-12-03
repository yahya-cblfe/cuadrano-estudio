#!/usr/bin/env bash
# Encode raw showcase recordings -> src/static/assets/webs3d/<name>.{mp4,webm,webp}; each film <2 MB, 12 s max.
# Usage: tools/showcase/encode.sh /tmp/rec/raw [suffix]   e.g. suffix -en for the English cuts -> <name>-en.* (see record.mjs)
set -euo pipefail
RAW="${1:-/tmp/rec/raw}"; SFX="${2:-}"; OUT="$(dirname "$0")/../../src/static/assets/webs3d"; mkdir -p "$OUT"
for n in $(python3 -c "import json;print(' '.join(json.load(open('$RAW/times.json'))))"); do
  read -r ss dur < <(python3 -c "import json;t=json.load(open('$RAW/times.json'))['$n'];print(round(t['start']+0.1,2), round(min(12, t['end']-t['start']-0.2),2))")
  VF="scale=1280:800:flags=lanczos,fps=25,fade=t=in:st=0:d=0.3,fade=t=out:st=$(python3 -c "print($dur-0.35)"):d=0.35"
  ffmpeg -v error -y -ss "$ss" -t "$dur" -i "$RAW/$n.webm" -vf "$VF" -an -c:v libx264 -preset slow -crf 27 -maxrate 1.25M -bufsize 2.5M -pix_fmt yuv420p -movflags +faststart "$OUT/$n$SFX.mp4"
  ffmpeg -v error -y -ss "$ss" -t "$dur" -i "$RAW/$n.webm" -vf "$VF" -an -c:v libvpx-vp9 -b:v 1.1M -maxrate 1.3M -crf 36 -row-mt 1 -deadline good -cpu-used 2 "$OUT/$n$SFX.webm"
  ffmpeg -v error -y -ss "$(python3 -c "print($ss+1.5)")" -i "$RAW/$n.webm" -frames:v 1 -vf scale=1280:800:flags=lanczos -c:v libwebp -quality 80 "$OUT/$n$SFX.webp"
  ls -l "$OUT/$n$SFX".* | awk '{printf "%s %d KB\n", $9, $5/1024}'
done
