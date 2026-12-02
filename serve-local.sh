#!/usr/bin/env bash
# Serve the built site on loopback only (never 0.0.0.0). Usage: ./serve-local.sh [port]
set -euo pipefail
cd "$(dirname "$0")/site"
PORT="${1:-8830}"
echo "Cuadrano Estudio → http://127.0.0.1:${PORT}/  (catalán: /ca/)  · Ctrl+C para parar"
exec python3 -m http.server "$PORT" --bind 127.0.0.1
