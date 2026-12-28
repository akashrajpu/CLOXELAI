#!/bin/bash
# One-time setup of Claude's own cloud workspace (Linux, no GPU) + a new project folder.
#   bash <skill>/scripts/cloud_setup.sh <project_folder>
# Installs Blender 5.3 (Linux), the MPFB extension, the 2 MakeHuman CC0 asset packs and the Python packages,
# then runs new_project.py and check_setup.py --render. Safe to run again: finished steps are skipped.
set -e
SKILL="$(cd "$(dirname "$0")/.." && pwd)"; P="$(realpath -m "${1:-$HOME/zack_project}")"
T="$HOME/tools"; DL="$HOME/dl"; mkdir -p "$T" "$DL"
BV="${BLENDER_VERSION:-5.3.1}"; BM="${BV%.*}"
B="$T/blender/blender"
if [ ! -x "$B" ]; then
  echo "== Blender $BV"
  curl -sL -o "$DL/blender.tar.xz" "https://download.blender.org/release/Blender$BM/blender-$BV-linux-x64.tar.xz"
  mkdir -p "$T/blender" && tar -xf "$DL/blender.tar.xz" -C "$T/blender" --strip-components=1
fi
"$B" --version | head -1
echo "== Python packages"
pip install --break-system-packages -q faster-whisper soundfile pillow numpy 2>&1 | tail -1 || true
echo "== MPFB extension"
if ! "$B" -b --command extension list 2>/dev/null | grep -qi mpfb; then
  "$B" --online-mode --command extension sync >/dev/null 2>&1 || true
  "$B" --online-mode --command extension install --sync --enable mpfb 2>&1 | tail -2
fi
echo "== MakeHuman CC0 asset packs"
[ -s "$DL/mh_assets.zip" ] || curl -sL -o "$DL/mh_assets.zip" http://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
[ -s "$DL/faceunits01.zip" ] || curl -sL -o "$DL/faceunits01.zip" https://files.makehumancommunity.org/functional/faceunits01.zip
if [ ! -f "$T/.packs_loaded" ]; then
  for z in "$DL/mh_assets.zip" "$DL/faceunits01.zip"; do "$B" -b -P "$SKILL/scripts/mpfb_loadpack.py" -- "$z" 2>&1 | grep -E "LOADPACK" | tail -1; done
  touch "$T/.packs_loaded"
fi
echo "== Project folder $P"
python3 -I "$SKILL/scripts/new_project.py" "$P" | tail -2
cd "$P" && BLENDER="$B" python3 -I check_setup.py --render | tail -6
echo "BLENDER=$B"
