#!/usr/bin/env bash
# render_overnight_all.sh — Magic Loop Factory overnight master batch (M4 / Metal).
#
# Renders the 8 remaining Blender masters in viral-priority order
#   01, 10a, 10b, 02, 08, 03, 04, 05a
# at master spec (1080x1920, 360f, 160 adaptive samples + OIDN — the defaults
# baked into each build.py / harness_blender.py; do not lower them here),
# packages each with seam_check.py --mode r4 (master.mp4, preview540.mp4,
# loop-5x.mp4, thumbnail.png, SEAM-CHECK.md), then seam-verifies all 13 loops,
# regenerates MANIFEST.md, and commits + pushes after EACH master (crash-safe)
# plus a final MANIFEST commit. Masters are an M4 job: on a CPU-only box this
# takes hours per master — use --dry-run there.
#
# Usage:
#   bash render_overnight_all.sh [--dry-run] [--manifest-only] [--no-push]
#                                [--only <dir>] 
# Env: BLENDER=/path/to/blender  PY=.venv/bin/python  ALLOW_DIRTY=1
#      SAMPLES=N  (proof only — anything but 160 is NOT a master, script warns)
#      FORCE=1    (re-render even where SEAM-CHECK.md already says PASS)
# Exit: 0 = all 8 queued masters PASS; 1 = at least one queued master failed.
# Non-queued slots (05b/06a/06b/07/09, 2D builds) are reported, never rendered.
set -uo pipefail
cd "$(dirname "$0")"
FACTORY_DIR="$(pwd)"

DRY_RUN=0; MANIFEST_ONLY=0; NO_PUSH=0; ONLY=""
while [ $# -gt 0 ]; do
  case "$1" in
    --dry-run) DRY_RUN=1 ;;
    --manifest-only) MANIFEST_ONLY=1 ;;
    --no-push) NO_PUSH=1 ;;
    --only) ONLY="${2:-}"; shift ;;
    *) echo "unknown arg: $1" >&2; exit 2 ;;
  esac
  shift
done

# --- tools ---
PY="${PY:-}"
if [ -z "$PY" ]; then
  if [ -x .venv/bin/python ]; then PY=.venv/bin/python; else PY=python3; fi
fi
BLENDER="${BLENDER:-}"
if [ -z "$BLENDER" ]; then
  for cand in /opt/homebrew/bin/blender \
              /Applications/Blender.app/Contents/MacOS/Blender \
              "$HOME/workspace/tools/blender-5.2.3-linux-x64/blender" \
              "$(command -v blender || true)"; do
    if [ -n "$cand" ] && [ -x "$cand" ]; then BLENDER="$cand"; break; fi
  done
fi
echo "python: $PY   blender: ${BLENDER:-NOT FOUND}"
if [ -n "${SAMPLES:-}" ] && [ "$SAMPLES" != "160" ]; then
  echo "WARNING: SAMPLES=$SAMPLES — proof render, NOT master spec (160spp+OIDN)." >&2
fi

# --- the 13 slots: dir-or-glob | beat | audio (preset name, make_audio, or -) ---
SLOTS=(
  "01_domino_droste_3d|165|01_domino_droste_3d"
  "02_softbody_tetris_3d|182|02_softbody_tetris_3d"
  "03_rotation_flip_3d|206|03_rotation_flip_3d"
  "04_penrose_stair_25d|281|04_penrose_stair_25d"
  "05_pendulum_chladni_phys/05a_pendulum_wave|323|05a_pendulum_wave"
  "05_pendulum_chladni_phys/05b_chladni_sand|252|05b_chladni_sand"
  "06_bouncing_ring_2d/06a_doubling_balls|-|-"
  "06_bouncing_ring_2d/06b*|-|-"
  "07*|-|-"
  "08_fill_one_hole_25d|189|make_audio"
  "09*|-|-"
  "10_domino_variants/10a_holiday_domino|165|01_domino_droste_3d:121"
  "10_domino_variants/10b_meme_domino|165|01_domino_droste_3d:131"
)
# --- overnight render queue, viral priority (8 Blender masters) ---
QUEUE=(
  "01_domino_droste_3d"
  "10_domino_variants/10a_holiday_domino"
  "10_domino_variants/10b_meme_domino"
  "02_softbody_tetris_3d"
  "08_fill_one_hole_25d"
  "03_rotation_flip_3d"
  "04_penrose_stair_25d"
  "05_pendulum_chladni_phys/05a_pendulum_wave"
)

slot_field() { # dir field-index -> value from SLOTS
  local want="$1" idx="$2" entry
  for entry in "${SLOTS[@]}"; do
    if [ "${entry%%|*}" = "$want" ]; then
      echo "$entry" | cut -d'|' -f"$idx"; return 0
    fi
  done
  echo "-"
}

resolve_slot() { # glob-or-dir -> existing dir or empty
  local pat="$1" d
  for d in $pat; do [ -d "$d" ] && { echo "$d"; return 0; }; done
  echo ""
}

regen_manifest() {
  "$PY" - <<'PYEOF'
import glob, json, os, re, subprocess, datetime
slots = [
    ("01", "01_domino_droste_3d", 165), ("02", "02_softbody_tetris_3d", 182),
    ("03", "03_rotation_flip_3d", 206), ("04", "04_penrose_stair_25d", 281),
    ("05a", "05_pendulum_chladni_phys/05a_pendulum_wave", 323),
    ("05b", "05_pendulum_chladni_phys/05b_chladni_sand", 252),
    ("06a", "06_bouncing_ring_2d/06a_doubling_balls", None),
    ("06b", "06_bouncing_ring_2d/06b*", None), ("07", "07*", None),
    ("08", "08_fill_one_hole_25d", 189), ("09", "09*", None),
    ("10a", "10_domino_variants/10a_holiday_domino", 165),
    ("10b", "10_domino_variants/10b_meme_domino", 165),
]
def probe(mp4):
    try:
        out = subprocess.run(["ffprobe", "-v", "quiet", "-select_streams", "v:0",
            "-count_frames", "-show_entries",
            "stream=width,height,r_frame_rate,nb_read_frames:format=duration,size",
            "-of", "json", mp4], capture_output=True, text=True, timeout=120)
        j = json.loads(out.stdout); st = j["streams"][0]; fmt = j.get("format", {})
        return (f"{st['width']}x{st['height']} {st.get('nb_read_frames','?')}f "
                f"{float(fmt.get('duration',0)):.3f}s {int(fmt.get('size',0))//1024}KiB")
    except Exception as e:
        return f"probe failed: {e}"
rows, masters = [], 0
for sid, pat, beat in slots:
    dirs = [d for d in sorted(glob.glob(pat)) if os.path.isdir(d)]
    d = dirs[0] if dirs else None
    if d is None:
        rows.append(f"| {sid} | `{pat}` | — | MISSING DIR | — | — |"); continue
    master = os.path.join(d, "master.mp4")
    seam = os.path.join(d, "SEAM-CHECK.md")
    verdict = "—"
    if os.path.exists(seam):
        txt = open(seam, encoding="utf-8", errors="ignore").read()
        verdict = "PASS" if "**PASS**" in txt else ("FAIL" if "FAIL" in txt else "see SEAM-CHECK.md")
    arts = ",".join(n for n, f in [("r1", "r1_check.jpg"), ("contact", "contact-sheet.jpg"),
                    ("seam-strip", "seam-strip.jpg"), ("audio", "audio.wav"),
                    ("thumb", "thumbnail.png")] if os.path.exists(os.path.join(d, f))) or "—"
    if os.path.exists(master):
        masters += 1
        rows.append(f"| {sid} | `{d}` | {beat or '—'} | MASTER {probe(master)} | {verdict} | {arts} |")
    else:
        rows.append(f"| {sid} | `{d}` | {beat or '—'} | no master yet | {verdict} | {arts} |")
now = datetime.datetime.now().astimezone().strftime("%Y-%m-%d %H:%M %Z")
with open("MANIFEST.md", "w", encoding="utf-8") as f:
    f.write("# Magic Loop Factory — MANIFEST\n\n")
    f.write(f"Regenerated {now} by render_overnight_all.sh "
            f"(`--manifest-only` refreshes this file without rendering).\n")
    f.write(f"Masters present: **{masters}/13**. Master spec: 1080x1920, 360 frames, "
            "6.000s, true 60fps, 160 adaptive samples + OIDN (Blender) — a master "
            "only counts with SEAM-CHECK.md PASS. No YouTube upload from this factory.\n\n")
    f.write("| id | dir | beat | master | seam | artifacts |\n|---|---|---|---|---|---|\n")
    f.write("\n".join(rows) + "\n")
print(f"MANIFEST.md regenerated: {masters}/13 masters")
PYEOF
}

if [ "$MANIFEST_ONLY" = 1 ]; then regen_manifest; exit 0; fi

# --- git guards (skipped for dry-run / no-push so the script is testable anywhere) ---
REPO_ROOT=""; FACTORY_REL="."
if [ "$DRY_RUN" = 0 ] && [ "$NO_PUSH" = 0 ]; then
  REPO_ROOT="$(git rev-parse --show-toplevel 2>/dev/null || true)"
  [ -n "$REPO_ROOT" ] || { echo "ERROR: not in a git repo (use --no-push to render without committing)" >&2; exit 1; }
  FACTORY_REL="$(git rev-parse --show-prefix)"; FACTORY_REL="${FACTORY_REL%/}"
  [ -z "$FACTORY_REL" ] && FACTORY_REL="."
  BRANCH="$(git branch --show-current)"
  if [ "$BRANCH" != "main" ] && [ "${ALLOW_BRANCH:-0}" != 1 ]; then
    echo "ERROR: on branch '$BRANCH', expected main (ALLOW_BRANCH=1 to override)" >&2; exit 1
  fi
  if [ -n "$(git -C "$REPO_ROOT" status --porcelain)" ] && [ "${ALLOW_DIRTY:-0}" != 1 ]; then
    echo "ERROR: working tree dirty — commit/stash first, or ALLOW_DIRTY=1." >&2
    git -C "$REPO_ROOT" status --short | head -20 >&2; exit 1
  fi
  git -C "$REPO_ROOT" pull --rebase || { echo "ERROR: git pull --rebase failed" >&2; exit 1; }
fi

commit_push() { # path-relative-to-factory message
  [ "$DRY_RUN" = 1 ] || [ "$NO_PUSH" = 1 ] && return 0
  local rel="$1" msg="$2"
  ( cd "$REPO_ROOT" \
    && git add -- "$FACTORY_REL/$rel" \
    && if git diff --cached --quiet; then echo "nothing to commit for $rel";
       else git commit -m "$msg" && git push origin main; fi )
}

ensure_audio() { # dir audio-spec
  local dir="$1" spec="$2"
  [ -f "$dir/audio.wav" ] && return 0
  echo "generating missing $dir/audio.wav ($spec)"
  case "$spec" in
    make_audio) "$PY" "$dir/make_audio.py" ;;
    *:*) "$PY" synth_audio.py --preset "${spec%%:*}" --out "$dir/audio.wav" --seed "${spec##*:}" ;;
    -) echo "WARNING: no audio recipe for $dir" >&2; return 1 ;;
    *) "$PY" synth_audio.py --preset "$spec" --out "$dir/audio.wav" ;;
  esac
}

FAILURES=()
for dir in "${QUEUE[@]}"; do
  [ -n "$ONLY" ] && [ "$ONLY" != "$dir" ] && continue
  beat="$(slot_field "$dir" 2)"; audio_spec="$(slot_field "$dir" 3)"
  if [ ! -f "$dir/build.py" ]; then
    echo "FAIL $dir: no build.py"; FAILURES+=("$dir (no build.py)"); continue
  fi
  if [ "${FORCE:-0}" != 1 ] && [ -f "$dir/master.mp4" ] \
     && grep -q '\*\*PASS\*\*' "$dir/SEAM-CHECK.md" 2>/dev/null; then
    echo "SKIP $dir (master + SEAM PASS already)"; continue
  fi
  echo "=== [MASTER] $dir beat=$beat 1080x1920 160spp OIDN ==="
  if [ "$DRY_RUN" = 1 ]; then
    echo "DRY-RUN would: $BLENDER -b --factory-startup --python $dir/build.py -- --round r3"
    echo "DRY-RUN would: $PY seam_check.py --mode r4 --frames $dir/_frames_r3 --loop-dir $dir --beat $beat --audio $dir/audio.wav"
    continue
  fi
  [ -n "$BLENDER" ] || { echo "FAIL $dir: blender not found (set BLENDER=)"; FAILURES+=("$dir (no blender)"); continue; }
  ensure_audio "$dir" "$audio_spec" || { FAILURES+=("$dir (audio)"); continue; }
  SAMPLE_ARGS=(); [ -n "${SAMPLES:-}" ] && SAMPLE_ARGS=(--samples "$SAMPLES")
  if ! "$BLENDER" -b --factory-startup --python "$dir/build.py" -- --round r3 "${SAMPLE_ARGS[@]}"; then
    echo "FAIL $dir: blender render"; FAILURES+=("$dir (render)"); continue
  fi
  if ! "$PY" seam_check.py --mode r4 --frames "$dir/_frames_r3" \
        --loop-dir "$dir" --beat "$beat" --audio "$dir/audio.wav"; then
    echo "FAIL $dir: seam_check r4 (frames kept in $dir/_frames_r3 for inspection)"
    FAILURES+=("$dir (seam r4)"); continue
  fi
  rm -rf "$dir/_frames_r3"
  commit_push "$dir" "magic-loop-factory: overnight master $dir (1080p60 160spp OIDN, seam PASS)" \
    || { echo "WARNING: commit/push failed for $dir (master is on disk)"; FAILURES+=("$dir (push)"); }
done

# --- seam-verify all 13 slots (probe + recorded verdict; r4 packaging above is
#     the only step that needs frames, existing masters are verified in place) ---
echo "=== SEAM VERIFY ALL 13 ==="
PRESENT=0
for entry in "${SLOTS[@]}"; do
  pat="${entry%%|*}"; dir="$(resolve_slot "$pat")"
  if [ -z "$dir" ]; then echo "MISSING  $pat (no dir yet)"; continue; fi
  if [ -f "$dir/master.mp4" ]; then
    PRESENT=$((PRESENT + 1))
    verdict="no SEAM-CHECK.md"
    grep -q '\*\*PASS\*\*' "$dir/SEAM-CHECK.md" 2>/dev/null && verdict="SEAM PASS"
    probe="$(ffprobe -v quiet -select_streams v:0 -count_frames \
      -show_entries stream=width,height,nb_read_frames -of csv=p=0 "$dir/master.mp4" 2>/dev/null)"
    echo "MASTER   $dir [$probe] $verdict"
  else
    echo "NO-MASTER $dir"
  fi
done
echo "masters present: $PRESENT/13"

if [ "$DRY_RUN" = 0 ]; then
  regen_manifest
  commit_push "MANIFEST.md" "magic-loop-factory: MANIFEST regen ($PRESENT/13 masters)" || true
fi

if [ "${#FAILURES[@]}" -gt 0 ]; then
  echo "OVERNIGHT FAILURES: ${FAILURES[*]}" >&2; exit 1
fi
echo "=== OVERNIGHT DONE: queue complete, $PRESENT/13 masters present ==="
