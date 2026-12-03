#!/usr/bin/env bash
# Encode the Cycles frame sequences into web films: H.264 .mp4 (faststart) + VP9 .webm, 1080p, 24 fps, muted,
# run 6: CRF 18 / VP9 CRF 31, capped 9 Mbps (was CRF 23 capped 2 Mbps, visibly blocky in dark/foliage areas),
# shots joined with 0.6 s crossfades. Also the home hero loop (1080p + 720p) and its posters.
#   tools/encode_films.sh casa|villa|masia|hero
set -eu
cd "$(dirname "$0")/.."
A=src/static/assets
XF=0.6; FPS=24
# film <out-base> <shot1-spec> ... ; spec = "<glob-dir>:<start>:<count>"
film() {
  local out=$1; shift
  local args=() fc="" prev="" n=0 off=0 durs=()
  for spec in "$@"; do
    IFS=: read -r dir start cnt <<<"$spec"
    args+=(-framerate $FPS -start_number "$start" -i "$dir/%04d.jpg")
    durs+=("$(python3 -c "print($cnt/$FPS)")")
  done
  local k=${#durs[@]} acc=${durs[0]} cur="[0:v]"
  fc="[0:v]settb=AVTB,format=yuv420p[s0];"; cur="[s0]"
  for ((i = 1; i < k; i++)); do
    fc+="[$i:v]settb=AVTB,format=yuv420p[s$i];"
    off=$(python3 -c "print(round($acc-$XF*$i,3))")
    fc+="${cur}[s$i]xfade=transition=fade:duration=$XF:offset=$off[x$i];"; cur="[x$i]"
    acc=$(python3 -c "print($acc+${durs[$i]})")
  done
  # gentle fade in/out so the loop seam is soft
  local tot; tot=$(python3 -c "print($acc-$XF*($k-1))")
  fc+="${cur}scale=1920:1080:flags=lanczos,fade=in:st=0:d=0.4,fade=out:st=$(python3 -c "print(round($tot-0.5,3))"):d=0.5[v]"
  ffmpeg -hide_banner -loglevel error -y "${args[@]}" -filter_complex "$fc" -map "[v]" -an \
    -c:v libx264 -preset slow -crf ${CRF:-18} -maxrate ${MAXR:-9M} -bufsize 18M -profile:v high -pix_fmt yuv420p -movflags +faststart "$out.mp4"
  ffmpeg -hide_banner -loglevel error -y -i "$out.mp4" -an -c:v libvpx-vp9 -crf ${VCRF:-31} -b:v ${MAXR:-9M} \
    -row-mt 1 -deadline good -cpu-used 2 -pix_fmt yuv420p "$out.webm"
  ls -la "$out.mp4" "$out.webm"; echo "duration $tot s"
}
C=media-src/casa/video/frames
case ${1:-} in
  casa) film $A/casa/casa "$C:492:168" "$C:288:204" "$C:804:156" ;;
  villa) D=media-src/cine/villa; film $A/walk/villa "$D/v1:0:168" "$D/v3:0:168" ;;   # interior shot v2 left out (too plain)
  masia) D=media-src/cine/masia; film $A/walk/masia "$D/v2:0:168" "$D/v3:0:168" ;;   # cypress avenue v1 left out
  hero)
    mkdir -p $A/media
    ffmpeg -hide_banner -loglevel error -y -framerate $FPS -start_number 804 -i "$C/%04d.jpg" -frames:v 156 -an \
      -vf "scale=1920:1080:flags=lanczos,format=yuv420p" -c:v libx264 -preset slow -crf 24 -maxrate 2.4M -bufsize 5M -movflags +faststart $A/media/hero.mp4
    ffmpeg -hide_banner -loglevel error -y -i $A/media/hero.mp4 -an -c:v libvpx-vp9 -b:v 0 -crf 38 -row-mt 1 -deadline good -cpu-used 2 $A/media/hero.webm
    ffmpeg -hide_banner -loglevel error -y -i $A/media/hero.mp4 -an -vf "scale=1280:720:flags=lanczos" -c:v libx264 -preset slow -crf 25 -maxrate 1.2M -bufsize 2.4M -movflags +faststart $A/media/hero-m.mp4
    ffmpeg -hide_banner -loglevel error -y -i $A/media/hero-m.mp4 -an -c:v libvpx-vp9 -b:v 0 -crf 39 -row-mt 1 -deadline good -cpu-used 2 $A/media/hero-m.webm
    magick $C/0804.jpg -resize 1920x1080 -quality 80 -define webp:method=6 $A/hero-poster.webp
    # portrait poster for phones: centre crop 9:16-ish of the first frame
    magick $C/0804.jpg -gravity center -crop 760x1080+60+0 +repage -resize 760x -quality 78 -define webp:method=6 $A/hero-poster-m.webp
    ls -la $A/media/hero* $A/hero-poster* ;;
  *) echo "usage: $0 casa|villa|masia|hero"; exit 1 ;;
esac
