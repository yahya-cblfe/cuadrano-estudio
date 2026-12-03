#!/usr/bin/env bash
# Fly-through frames for villa + masia (3 shots x N frames, 40 spp): quick mid-frame test of every shot first,
# then the full sequences. GPU, niced, under the shared GPU lock, resumable.
set -u
cd "$(dirname "$0")/.."
L=~/Documents/ai-jobs/claude-team/gpu.lock
# masia avenue still again with the grounded cypresses + longer lawn
flock $L nice -n 5 blender -b --factory-startup -P tools/blender/cinema.py -- masia --stills --only s1 --samples 384 2>&1 | grep -E "RENDERED|Error|CINE"
for sc in villa masia; do
  flock $L nice -n 5 blender -b --factory-startup -P tools/blender/cinema.py -- $sc --video --test --n ${N:-168} --samples 40 2>&1 | grep -E "RENDERED|Error|CINE"
done
for sc in villa masia; do
  flock $L nice -n 5 blender -b --factory-startup -P tools/blender/cinema.py -- $sc --video --n ${N:-168} --samples ${SPP:-40} 2>&1 | grep -E "RENDERED|Error|CINE" | awk 'NR%24==1 || /Error|CINE/'
done
echo CINE_VIDEO_DONE
