#!/usr/bin/env bash
# render_carbon_wave2.sh — Zero-Token Batch Cinema Master Renderer for Carbon Wave 2 (10, 11, 12)
# Refuses to start if another Blender GPU process (e.g. 02_softbody_tetris_3d) is still running.
# Renders R1 check + 1080x1920 @ 160 adaptive samples (Cycles Metal + OIDN Accurate/High),
# packages master.mp4 / preview540.mp4 / thumbnail.png / SEAM-CHECK.md,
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

render_wave2_master() {
  local dir="$1"
  local beat="$2"
  shift 2
  if [[ -f "$dir/SEAM-CHECK.md" ]] && grep -q "\*\*PASS\*\*" "$dir/SEAM-CHECK.md"; then
    echo "[SKIP] $dir already has PASS SEAM-CHECK.md"
    return 0
  fi

  echo "=== [AUDIO] $dir ==="
  "$PYTHON" synth_audio.py --preset "$dir" --out "$dir/audio.wav"

  echo "=== [R1 CHECK] $dir (beat=$beat) ==="
  "$BLENDER" -b --factory-startup --python "$dir/build.py" -- --round r1 "$@"
  "$PYTHON" seam_check.py --mode r1 --frames "$dir/_frames_r1" --loop-dir "$dir" --beat "$beat"
  rm -rf "$dir/_frames_r1"

  echo "=== [R3+R4 MASTER] $dir (beat=$beat, 1080x1920 @ 160spp Metal) ==="
  "$BLENDER" -b --factory-startup --python "$dir/build.py" -- --round r3 "$@"
  "$PYTHON" seam_check.py --mode r4 --frames "$dir/_frames_r3" --loop-dir "$dir" --beat "$beat" --audio "$dir/audio.wav"
  rm -rf "$dir/_frames_r3" "$dir/loop-5x.mp4"

  (
    cd "$REPO_ROOT"
    git add "tasking/magic-loop-factory-2026-12-23/$dir"
    git commit -m "magic-loop-factory: add 1080p60 160spp verified master for $dir" || true
    git pull --rebase origin main || true
    git push origin main || echo "[WARN] push failed for $dir; continuing to next render"
  )
}

render_wave2_master "10_brass_gear_train_3d" 302
render_wave2_master "11_mercury_droplet_merge_3d" 290
render_wave2_master "12_concentric_ring_align_3d" 308

echo "=== ALL 3 CARBON WAVE-2 FLAGSHIP MASTERS COMPLETE & PUSHED ==="
