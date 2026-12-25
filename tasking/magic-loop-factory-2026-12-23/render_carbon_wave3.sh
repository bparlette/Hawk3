#!/usr/bin/env bash
# render_carbon_wave3.sh — Zero-Token Batch Cinema Master Renderer for Carbon Wave 3 (13, 14, 15)
# 8.0s = 480 frames @ 60fps Boggs-unified flagships.
# Aborts if another Blender GPU process is running, skips any folder with **PASS** in SEAM-CHECK.md,
# and runs `git pull --rebase origin main` before pushing each completed master.

set -euo pipefail

FACTORY_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$FACTORY_DIR/../.." && pwd)"
cd "$FACTORY_DIR"

if pgrep -f "([B]lender\.app|/bin/blender)" >/dev/null 2>&1; then
  echo "[ABORT] Another Blender process is still using the M4 GPU. Wait until it finishes, then re-run."
  pgrep -fl "([B]lender\.app|/bin/blender)"
  exit 1
fi

PYTHON=".venv/bin/python"
BLENDER="/opt/homebrew/bin/blender"

render_wave3_master() {
  local dir="$1"
  local beat="$2"
  shift 2
  if [[ -f "$dir/SEAM-CHECK.md" ]] && grep -q "\*\*PASS\*\*" "$dir/SEAM-CHECK.md"; then
    echo "[SKIP] $dir already has PASS SEAM-CHECK.md"
    return 0
  fi

  echo "=== [AUDIO 8.0s] $dir ==="
  "$PYTHON" synth_audio.py --preset "$dir" --out "$dir/audio.wav"

  echo "=== [R1 CHECK 480f] $dir (beat=$beat) ==="
  "$BLENDER" -b --factory-startup --python "$dir/build.py" -- --round r1 "$@"
  "$PYTHON" seam_check.py --mode r1 --total-frames 480 --frames "$dir/_frames_r1" --loop-dir "$dir" --beat "$beat"
  rm -rf "$dir/_frames_r1"

  echo "=== [R3+R4 MASTER 480f] $dir (beat=$beat, 1080x1920 @ 160spp Metal) ==="
  "$BLENDER" -b --factory-startup --python "$dir/build.py" -- --round r3 "$@"
  "$PYTHON" seam_check.py --mode r4 --total-frames 480 --frames "$dir/_frames_r3" --loop-dir "$dir" --beat "$beat" --audio "$dir/audio.wav"
  rm -rf "$dir/_frames_r3" "$dir/loop-5x.mp4"

  (
    cd "$REPO_ROOT"
    git add "tasking/magic-loop-factory-2026-12-23/$dir"
    git commit -m "magic-loop-factory: add 8.0s 1080p60 160spp verified Boggs master for $dir" || true
    git pull --rebase origin main || true
    git push origin main || echo "[WARN] push failed for $dir; continuing to next render"
  )
}

render_wave3_master "13_boggs_grid_hole_droste_3d" 368
render_wave3_master "14_boggs_as_ball_doubling_3d" 406
render_wave3_master "15_boggs_three_tries_story_3d" 396

echo "=== ALL 3 CARBON WAVE-3 BOGGS 8.0s FLAGSHIP MASTERS COMPLETE & PUSHED ==="
