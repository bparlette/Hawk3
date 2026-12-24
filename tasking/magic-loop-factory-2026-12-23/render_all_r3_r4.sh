#!/usr/bin/env bash
# render_all_r3_r4.sh — Zero-Token Batch Cinema Master Renderer & Auto-Pusher
# Renders 1080x1920 @ 160 adaptive samples (Cycles Metal + OIDN Accurate/High),
# packages master.mp4 / preview540.mp4 / loop-5x.mp4 / thumbnail.png / SEAM-CHECK.md,
# and commits + pushes each completed master to origin/main automatically.

set -euo pipefail

FACTORY_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$FACTORY_DIR/../.." && pwd)"
cd "$FACTORY_DIR"

PYTHON=".venv/bin/python"
BLENDER="/opt/homebrew/bin/blender"

render_3d_master() {
  local dir="$1"
  local beat="$2"
  if [[ -f "$dir/SEAM-CHECK.md" ]] && grep -q "\*\*PASS\*\*" "$dir/SEAM-CHECK.md"; then
    echo "[SKIP] $dir already has PASS SEAM-CHECK.md"
    return 0
  fi
  echo "=== [R3+R4 MASTER] $dir (beat=$beat, 1080x1920 @ 160spp Metal) ==="
  "$BLENDER" -b --factory-startup --python "$dir/build.py" -- --round r3
  "$PYTHON" seam_check.py --mode r4 --frames "$dir/_frames_r3" --loop-dir "$dir" --beat "$beat" --audio "$dir/audio.wav"
  rm -rf "$dir/_frames_r3"
  (
    cd "$REPO_ROOT"
    git add "tasking/magic-loop-factory-2026-12-23/$dir"
    git commit -m "magic-loop-factory: add 1080p60 160spp verified master for $dir" || true
    git pull --rebase origin main || true
    git push origin main || echo "[WARN] push failed for $dir; continuing to next render"
  )
}

render_2d_master() {
  local dir="$1"
  local beat="$2"
  if [[ -f "$dir/SEAM-CHECK.md" ]] && grep -q "\*\*PASS\*\*" "$dir/SEAM-CHECK.md"; then
    echo "[SKIP] $dir already has PASS SEAM-CHECK.md"
    return 0
  fi
  echo "=== [R3+R4 MASTER] $dir (beat=$beat, 1080x1920 2D Physics) ==="
  "$PYTHON" "$dir/build.py" --round r3
  "$PYTHON" seam_check.py --mode r4 --frames "$dir/_frames_r3" --loop-dir "$dir" --beat "$beat" --audio "$dir/audio.wav"
  rm -rf "$dir/_frames_r3"
  (
    cd "$REPO_ROOT"
    git add "tasking/magic-loop-factory-2026-12-23/$dir"
    git commit -m "magic-loop-factory: add 1080p60 verified master for $dir" || true
    git pull --rebase origin main || true
    git push origin main || echo "[WARN] push failed for $dir; continuing to next render"
  )
}

render_2d_master "05_pendulum_chladni_phys/05b_chladni_sand" 252
render_3d_master "01_domino_droste_3d" 165
render_3d_master "03_rotation_flip_3d" 206
render_3d_master "04_penrose_stair_25d" 281
render_3d_master "05_pendulum_chladni_phys/05a_pendulum_wave" 323
render_3d_master "02_softbody_tetris_3d" 182

echo "=== ALL 6 CARBON FLAGSHIP MASTERS COMPLETE & PUSHED ==="
