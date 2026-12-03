#!/usr/bin/env bash
# Run 6 encoder for the 1440p30 walkthrough films (frames from tools/film6_render.sh):
#   master  media-src/masters/<scene>-1440p30-master.mp4   H.264 CRF 14, preset slow (archive / re-edit)
#   web     src/static/assets/walk/<scene>.mp4             H.264 1440p CRF 19, preset slow, capped 12 Mbps, faststart
#           src/static/assets/walk/<scene>.webm            VP9 1440p constrained quality (CRF 30, <=10 Mbps), 2-pass
#           src/static/assets/walk/<scene>-m.mp4/.webm     1080p for phones
#           src/static/assets/walk/<scene>-film.webp       poster = first frame (1920 + 800 wide)
# Shots joined with 0.5 s crossfades, soft fade at the loop seam.   tools/encode_film6.sh villa|masia
set -eu
cd "$(dirname "$0")/.."
sc=$1; D=media-src/cine6/$sc; A=src/static/assets/walk; M=media-src/masters; FPS=30; XF=0.5
mkdir -p $M
case $sc in villa) SH="f1 f2 f3 f4";; masia) SH="f1 f2 f3";; *) echo "usage: $0 villa|masia"; exit 1;; esac
args=(); fc=""; cur=""; acc=0; i=0
for k in $SH; do
  n=$(ls $D/$k/*.jpg | wc -l); args+=(-framerate $FPS -start_number 0 -i "$D/$k/%04d.jpg")
  d=$(python3 -c "print($n/$FPS)")
  fc+="[$i:v]settb=AVTB,format=yuv420p[s$i];"
  if [ $i -eq 0 ]; then cur="[s0]"; acc=$d
  else off=$(python3 -c "print(round($acc-$XF,3))"); fc+="${cur}[s$i]xfade=transition=fade:duration=$XF:offset=$off[x$i];"; cur="[x$i]"; acc=$(python3 -c "print($acc-$XF+$d)"); fi
  i=$((i+1))
done
fc+="${cur}fade=in:st=0:d=0.4,fade=out:st=$(python3 -c "print(round($acc-0.5,3))"):d=0.5[v]"
X="-hide_banner -loglevel error -y"
ffmpeg $X "${args[@]}" -filter_complex "$fc" -map "[v]" -an -r $FPS -c:v libx264 -preset slow -crf 14 -profile:v high -pix_fmt yuv420p -movflags +faststart $M/$sc-1440p30-master.mp4
ffmpeg $X -i $M/$sc-1440p30-master.mp4 -an -c:v libx264 -preset slow -crf 19 -maxrate 12M -bufsize 24M -profile:v high -pix_fmt yuv420p -g 60 -movflags +faststart $A/$sc.mp4
ffmpeg $X -i $M/$sc-1440p30-master.mp4 -an -c:v libvpx-vp9 -crf 30 -b:v 10M -pass 1 -row-mt 1 -deadline good -cpu-used 4 -g 120 -f null /dev/null
ffmpeg $X -i $M/$sc-1440p30-master.mp4 -an -c:v libvpx-vp9 -crf 30 -b:v 10M -pass 2 -row-mt 1 -deadline good -cpu-used 2 -g 120 -pix_fmt yuv420p $A/$sc.webm
ffmpeg $X -i $M/$sc-1440p30-master.mp4 -an -vf "scale=1920:1080:flags=lanczos" -c:v libx264 -preset slow -crf 21 -maxrate 6M -bufsize 12M -profile:v high -pix_fmt yuv420p -g 60 -movflags +faststart $A/$sc-m.mp4
ffmpeg $X -i $A/$sc-m.mp4 -an -c:v libvpx-vp9 -crf 33 -b:v 5M -row-mt 1 -deadline good -cpu-used 2 -g 120 -pix_fmt yuv420p $A/$sc-m.webm
rm -f ffmpeg2pass-0.log
first=$(ls $D/f1/*.jpg | head -1)
magick "$first" -resize 1920x1080 -quality 82 -define webp:method=6 $A/$sc-film.webp
magick "$first" -resize 800x450 -quality 80 -define webp:method=6 $A/$sc-film-800.webp
for f in $M/$sc-1440p30-master.mp4 $A/$sc.mp4 $A/$sc.webm $A/$sc-m.mp4 $A/$sc-m.webm; do
  printf '%-48s %6.1f MB  %5.2f Mbps  %s\n' $f $(python3 -c "print($(stat -c%s $f)/1e6)") \
    $(ffprobe -v error -show_entries format=bit_rate -of csv=p=0 $f | python3 -c "import sys;print(int(sys.stdin.read())/1e6)") \
    "$(ffprobe -v error -select_streams v -show_entries stream=width,height,r_frame_rate -of csv=p=0 $f)"
done
echo "duration $acc s"
