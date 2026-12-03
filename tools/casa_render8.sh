#!/usr/bin/env bash
# Run 8: casa film at 2560x1440, 128 spp, 24 fps, the three shots encode_films.sh uses. New frames folder
# media-src/casa/video/frames1440. GPU, niced, per-shot flock on the shared GPU lock, pauses while a game runs
# (exact process names, checked before each shot and before every frame). Resumable (skips existing frames).
set -u
HB=~/Documents/ai-jobs/realestate-3d-20261126/flagship/blender/house.blend
cd "$(dirname "$0")/.."
for fr in 492-659 288-491 804-959; do
  while pgrep -x -i 'cs2|gamescope|dota2|ShadowOfMordor.*|reaper' >/dev/null; do echo "[$(date +%T)] game running - paused"; sleep 120; done
  CASA_FRAMES=frames1440 flock ~/Documents/ai-jobs/claude-team/gpu.lock nice -n 5 blender -b "$HB" --python tools/blender/casa_video.py -- video --frames $fr --w 2560 --h 1440 --samples 128 2>&1 | grep -E "RENDERED|Error|error|paused|JOB DONE"
done
echo CASA8_ALL_DONE
