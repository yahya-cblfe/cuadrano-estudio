#!/usr/bin/env bash
# Cycles stills (384 spp) + fly-through frames (3 shots x N frames) for the villa and masia concepts. GPU, niced,
# under the shared GPU lock (one Blender at a time), resumable (existing frames are skipped).
set -u
cd "$(dirname "$0")/.."
L=~/Documents/ai-jobs/claude-team/gpu.lock
N=${N:-168}
for sc in villa masia; do
  flock $L nice -n 5 blender -b --factory-startup -P tools/blender/cinema.py -- $sc --stills --samples 384 2>&1 | grep -E "RENDERED|Error|paused|CINE"
done
for sc in villa masia; do
  flock $L nice -n 5 blender -b --factory-startup -P tools/blender/cinema.py -- $sc --video --n $N --samples ${SPP:-40} 2>&1 | grep -E "RENDERED|Error|paused|CINE"
done
echo CINE_ALL_DONE
