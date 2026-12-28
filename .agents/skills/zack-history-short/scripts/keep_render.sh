#!/bin/bash
# Start the cloud render, or restart it if the workspace restarted (restarts kill background jobs).
# Run it at the start of EVERY poll:   bash keep_render.sh [blend] [out_dir]
cd "$(dirname "$0")"
BL="${1:-renders/shots.blend}"; OUT="${2:-renders/full}"; B="${BLENDER:-$HOME/tools/blender/blender}"
mkdir -p "$OUT"
if ! pgrep -f render_cloud.py >/dev/null; then
  rm -f "$OUT"/*.lock
  last=$(ls "$OUT"/*.png 2>/dev/null | tail -1)
  if [ -n "$last" ]; then python3 -I -c "import sys;from PIL import Image;Image.open(sys.argv[1]).load()" "$last" 2>/dev/null || rm -f "$last"; fi
  nohup "$B" -b "$BL" -P render_cloud.py -- "$OUT" >> renders/render_cloud.log 2>&1 &
  echo "RESTARTED"
fi
echo "frames: $(ls "$OUT"/*.png 2>/dev/null | wc -l)  $(grep -E 'FRAME|ALL_DONE' renders/render_cloud.log 2>/dev/null | tail -1)"
