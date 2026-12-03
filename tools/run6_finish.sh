#!/usr/bin/env bash
# Run 6 unattended finish for one walkthrough film: wait for its frames, encode, before/after stills, page update,
# build, qa4, pull --rebase, commit (own files only), push to main.   tools/run6_finish.sh villa|masia
set -u
cd "$(dirname "$0")/.."
sc=$1; LOG=media-src/cine6-$sc.log; R=site-review/run6; mkdir -p $R
log() { echo "[$(date +%T)] $*"; }
until grep -q "SCENE_DONE $sc" $LOG 2>/dev/null; do sleep 30; done
log "frames done"; for k in f1 f2 f3 f4; do [ -d media-src/cine6/$sc/$k ] && log "$k $(ls media-src/cine6/$sc/$k | wc -l) frames"; done
nice -n 5 tools/encode_film6.sh $sc > /tmp/run6-enc-$sc.txt 2>&1 || { log "ENCODE FAILED"; cat /tmp/run6-enc-$sc.txt; exit 1; }
cat /tmp/run6-enc-$sc.txt
{ echo; echo "### $sc encode ($(date +%F\ %R), automatic)"; echo; echo "\`\`\`"; cat /tmp/run6-enc-$sc.txt; echo "\`\`\`"; } >> FIX6-STATUS.md
# before/after stills: old run-3 film vs new film, similar moments, both 1280x720
OLD=media-src/run6-old/$sc.mp4; NEW=src/static/assets/walk/$sc.mp4
ob=$(ffprobe -v error -show_entries format=bit_rate -of csv=p=0 $OLD | python3 -c "import sys;print(round(int(sys.stdin.read())/1e6,1))")
nb=$(ffprobe -v error -show_entries format=bit_rate -of csv=p=0 $NEW | python3 -c "import sys;print(round(int(sys.stdin.read())/1e6,1))")
i=0
for pair in "3:3" "10:6" "12.0:11"; do
  IFS=: read -r to tn <<<"$pair"; i=$((i+1))
  ffmpeg -hide_banner -loglevel error -y -ss $to -i $OLD -frames:v 1 -vf scale=1280:720 /tmp/r6o.png
  ffmpeg -hide_banner -loglevel error -y -ss $tn -i $NEW -frames:v 1 -vf scale=1280:720:flags=lanczos /tmp/r6n.png
  magick /tmp/r6o.png -gravity NorthWest -pointsize 26 -fill white -undercolor '#000a' -annotate +14+12 "BEFORE run 3: 1080p24, $ob Mbps" /tmp/r6o.png
  magick /tmp/r6n.png -gravity NorthWest -pointsize 26 -fill white -undercolor '#000a' -annotate +14+12 "AFTER run 6: 1440p30, $nb Mbps (scaled)" /tmp/r6n.png
  magick /tmp/r6o.png /tmp/r6n.png +append -quality 86 $R/$sc-before-after-$i.jpg
done
# 100 % crop of the new master frame (detail check)
f=$(ls media-src/cine6/$sc/f1/*.jpg | sed -n 60p); magick "$f" -gravity center -crop 1280x720+0+0 +repage -quality 90 $R/$sc-new-100pct-crop.jpg
python3 tools/run6_page.py $sc
# deploy: sync with main, build, QA, commit own files, push
git fetch -q
if ! git diff --quiet HEAD origin/main 2>/dev/null; then
  git stash -q; git pull -q --rebase; git stash pop -q || { git checkout --theirs -- site 2>/dev/null; git reset -q; }
fi
python3 tools/build.py | tail -1
PORT=88$((40 + RANDOM % 50)); (cd site && exec python3 -m http.server $PORT --bind 127.0.0.1 >/dev/null 2>&1) & SRV=$!; sleep 1
BASE=http://127.0.0.1:$PORT timeout 1200 node tools/qa4.mjs > /tmp/run6-qa4-$sc.txt 2>&1; QA=$?; kill $SRV
tail -5 /tmp/run6-qa4-$sc.txt
if [ $QA -ne 0 ]; then log "QA4 FAILED - not committing"; exit 1; fi
git add site src/pages/recorridos-3d.html src/static/assets/walk tools/blender/cinema.py tools/film6_render.sh tools/encode_film6.sh tools/run6_page.py tools/run6_finish.sh $R FIX6-STATUS.md 2>/dev/null
git commit -q -m "Run 6: $sc walkthrough film re-rendered at 1440p30 (Cycles, OIDN, motion blur, eased camera), H.264 CRF 19 + VP9 + 1080p phone cut, $ob -> $nb Mbps

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
for try in 1 2 3; do git push -q origin main && { log "PUSHED $(git log --oneline -1)"; break; }; git pull -q --rebase || { git rebase --abort; log "PUSH CONFLICT - left local commit"; exit 1; }; done
log "RUN6_FINISH_DONE $sc"
