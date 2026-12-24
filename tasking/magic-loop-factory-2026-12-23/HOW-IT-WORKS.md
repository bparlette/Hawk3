# Magic Loop Factory — How It Works

13 pure-object loops, 6.000s / 360 frames / true 60fps / 1080×1920.
Virtual F0361 == F0001: Frame 1 is never duplicated and velocity never eases
to zero at F0360 — the seam is motion, not a freeze. Zero burned text
(one deliberate exception: 10b's percentage labels are the gag). Audio is
circular Shepard-tone ASMR via `synth_audio.py` (48 kHz, peak ≤ −1.0 dBFS,
no fade-out, no sting, no voice pipeline).

## Layout

| id | dir | kind | beat |
|---|---|---|---|
| 01 | `01_domino_droste_3d` | Blender, 2-pass EXR Droste domino | 165 |
| 02 | `02_softbody_tetris_3d` | Blender softbody jelly | 182 |
| 03 | `03_rotation_flip_3d` | Blender quartz/brass flip | 206 |
| 04 | `04_penrose_stair_25d` | Blender ORTHO Penrose stair | 281 |
| 05a | `05_pendulum_chladni_phys/05a_pendulum_wave` | Blender pendulum wave | 323 |
| 05b | `05_pendulum_chladni_phys/05b_chladni_sand` | 2D Chladni sand | 252 |
| 06a/06b | `06_bouncing_ring_2d/…` | 2D pymunk/Cairo | — |
| 07 | `07…` | 2D ribbon slice | — |
| 08 | `08_fill_one_hole_25d` | Blender ORTHO walnut/brass 3×3 tray, 4→3→2→1 holes, center snap F0205, ortho Droste zoom F0210–F0361 | 189 |
| 09 | `09…` | 2D portal drop | — |
| 10a | `10_domino_variants/10a_holiday_domino` | wrapper → 01 `--theme holiday` | 165 |
| 10b | `10_domino_variants/10b_meme_domino` | wrapper → 01 `--face-dir meme_faces` (7 faces 94%→99.9%, #8 = Droste lock) | 165 |

Current per-loop state (masters, seam verdicts, artifacts) lives in
`MANIFEST.md` — regenerate it any time with
`bash render_overnight_all.sh --manifest-only`. Do not hand-edit it.

## Shared harnesses

- `harness_blender.py` — Cycles (Metal on M4, CPU fallback), AgX Punchy,
  adaptive sampling max **160 spp**, OIDN Accurate/High with animated seed,
  motion blur shutter 0.35, procedural luxury materials, Droste EXR shader,
  portrait/ortho cameras. Every Blender `build.py` uses it; `--round r3`
  defaults are the master spec.
- `harness_2d.py` — Cairo dual-surface renderer with bloom/grain/trails.
- `synth_audio.py` — circular Shepard ASMR; presets per loop plus
  `render_collision_audio()` for custom event lists (08 uses it via
  `08_fill_one_hole_25d/make_audio.py`).
- `seam_check.py` — the 4-round gate (below).

## Gates (every build, no exemptions)

- **R1** lookdev stills F0001 / F_beat / F0360 → `r1_check.jpg`
  (`seam_check.py --mode r1`). Judged by eye at full size.
- **R2** 20-frame contact sheet + 20-frame seam strip + `r2_metrics.json`
  (`--mode r2`): 0.25 < RMSE(360,1) < 26, luma pop < 6.5, max stall ≤ 2f.
- **R3** master frames 1080×1920 @160spp OIDN (Blender) or full-res 2D.
- **R4** packaging (`--mode r4`): `master.mp4` (crf16 slow, yuv420p,
  faststart), `preview540.mp4`, `loop-5x.mp4`, `thumbnail.png` at the beat
  frame, ffprobe 360f/6.000s/60.0fps, audio peak ≤ −1.0 dBFS, full-cycle
  stall scan, `SEAM-CHECK.md` PASS/FAIL.

A loop is **done** only when `master.mp4` exists and `SEAM-CHECK.md` says
PASS. R1/R2 stills — especially low-sample CPU proofs — are lookdev, never
masters, and are labeled as such wherever they are reported.

## Environment

```bash
bash setup_venv.sh          # .venv: numpy, Pillow, pymunk, scipy, opencv,
                            # cairo (real pycairo via brew cairo+pkg-config
                            # on macOS, cairocffi shim fallback)
.venv/bin/python seam_check.py --help
```

Blender 5.2+: `/opt/homebrew/bin/blender` on the M4 (Metal GPU),
`~/workspace/tools/blender-5.2.3-linux-x64/blender` on the Linux VM
(CPU only — Eevee crashes there, Cycles CPU stills only, hours/master at
spec; never render masters on the VM).

## Overnight masters (M4)

```bash
bash render_overnight_all.sh --dry-run   # print the queue, render nothing
bash render_overnight_all.sh             # the real overnight run
```

Renders the 8 Blender masters in viral-priority order
(01, 10a, 10b, 02, 08, 03, 04, 05a), seam-packages each (R4), verifies all
13 slots, regenerates `MANIFEST.md`, and commits + pushes after each master
plus a final MANIFEST commit. Skips loops already at master + SEAM PASS
(`FORCE=1` redoes them), refuses a dirty tree / non-main branch, keeps
`_frames_r3/` when a seam gate fails so the failure is inspectable.
`--no-push` renders without git; `--only <dir>` runs one queue entry.

Frame dumps `_frames_r1/r2/r3/` are gitignored — never commit them.
**No YouTube upload from this factory**; scheduling is a separate decision.
