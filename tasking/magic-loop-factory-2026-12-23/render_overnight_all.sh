#!/usr/bin/env bash
# Overnight batch: render remaining 160-sample Blender masters (viral priority),
# seam-check all 13, regenerate MANIFEST.md, commit+push. Run on M4 (Metal).
set -uo pipefail
cd "$(dirname "$0")"
BLENDER="${BLENDER:-/opt/homebrew/bin/blender}"
PY="${PY:-.venv/bin/python}"
git pull --rebase || true
for d in 01_domino_droste_3d 10_domino_variants/10a_holiday_domino \
         10_domino_variants/10b_meme_domino 02_softbody_tetris_3d \
         08_fill_one_hole_25d 03_rotation_flip_3d 04_penrose_stair_25d \
         05_pendulum_chladni_phys/05a_pendulum_wave \
         05_pendulum_chladni_phys/05b_chladni_sand; do
  [ -f "$d/master.mp4" ] && { echo "skip $d (master exists)"; continue; }
  [ -f "$d/build.py" ] || { echo "skip $d (no build.py yet)"; continue; }
  echo "== render $d =="
  "$BLENDER" -b --python "$d/build.py" -- --samples 160 --oidn || echo "FAIL $d"
done
for m in $(find . -maxdepth 3 -name master.mp4 | sort); do
  "$PY" seam_check.py --mode r4 --master "$m" || true
done
"$PY" - <<'PY'
import subprocess, glob, os, json
rows=[]
for m in sorted(glob.glob("**/master.mp4", recursive=True)):
    p=subprocess.run(["ffprobe","-v","quiet","-show_entries","stream=width,height,r_frame_rate,nb_frames:format=duration,size","-of","json",m],capture_output=True,text=True)
    rows.append((m,p.stdout.replace("\n"," ")[:200],os.path.getsize(m)))
with open("MANIFEST.md","w") as f:
    f.write("# Magic Loop Factory — MANIFEST\n\n| master | probe | bytes |\n|---|---|---|\n")
    for m,s,b in rows: f.write(f"| {m} | `{s}` | {b} |\n")
print(f"MANIFEST: {len(rows)} masters")
PY
git add -A . && git commit -m "magic-loop-factory: overnight masters + MANIFEST" && git push origin main
