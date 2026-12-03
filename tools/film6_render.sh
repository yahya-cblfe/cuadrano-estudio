#!/usr/bin/env bash
# Run 6: 2560x1440 @ 30 fps Cycles film frames (OIDN, motion blur, keyframed eased camera) for villa + masia.
# One Blender per shot under the shared GPU lock (released between shots); waits while a game runs; resumable.
#   tools/film6_render.sh villa masia
set -u
cd "$(dirname "$0")/.."
L=~/Documents/ai-jobs/claude-team/gpu.lock
GAMES='cs2|gamescope|dota2|ShadowOfMordor.*|reaper'
declare -A SHOTS=([villa]="f1 f2 f3 f4" [masia]="f1 f2 f3")
for sc in "$@"; do
  for k in ${SHOTS[$sc]}; do
    while pgrep -x -i "$GAMES" >/dev/null; do echo "game running - waiting"; sleep 120; done
    flock $L nice -n 5 blender -b --factory-startup -P tools/blender/cinema.py -- $sc --film --only $k \
      --w 2560 --h 1440 --samples ${SPP:-$([ $sc = masia ] && echo 64 || echo 128)} --ext jpg 2>&1 | grep -E "RENDERED|Error|Traceback|paused|CINE" | awk 'NR%30==1 || /Error|Traceback|paused|CINE/'
    echo "SHOT_DONE $sc $k $(date +%T)"
  done
  echo "SCENE_DONE $sc $(date +%T)"
done
echo FILM6_DONE
