#!/usr/bin/env bash
# 1080p cut of the concept-house film: 4 shots, ~27 s. GPU, niced, under the shared GPU lock, resumable.
set -u
HB=~/Documents/ai-jobs/realestate-3d-20261126/flagship/blender/house.blend
cd "$(dirname "$0")/.."
for fr in 492-659 288-491 804-959 1056-1175; do
  flock ~/Documents/ai-jobs/claude-team/gpu.lock nice -n 5 blender -b "$HB" --python tools/blender/casa_video.py -- video --frames $fr --w 1920 --h 1080 --samples 48 2>&1 | grep -E "RENDERED|Error|error|paused|JOB DONE" 
done
echo CASA_ALL_DONE
