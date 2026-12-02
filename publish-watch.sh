#!/bin/bash
cd ~/Documents/ai-jobs/cuadrano-estudio
for i in $(seq 1 480); do
  grep -q "Status: finished" STATUS.md 2>/dev/null && ! pgrep -f "CUADRANO ESTUDIO website" >/dev/null && break
  sleep 30
done
grep -q "Status: finished" STATUS.md || exit 1
timeout 7200 nice -n 5 claude -p "$(cat CLAUDE_PUBLISH.md)" --permission-mode acceptEdits --allowedTools "Bash,Read,Write,Edit,Glob,Grep,WebFetch" > claude-publish.log 2>&1
