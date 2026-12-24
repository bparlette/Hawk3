# Magic Loop Factory — How It Works (for Moth)

13 pure-object, zero-text, 6.000s / 360-frame / true-60fps / 1080x1920 loops.
Virtual F0361 == F0001; Frame 1 is never duplicated; velocity never eases to
zero at F0360. Audio is circular Shepard-tone ASMR via `synth_audio.py`
(48 kHz, peak <= -1.0 dBFS, no fade-out/sting). No voice pipeline is used here.

## Layout
- `01`–`05b` Carbon Blender flagships (160 adaptive samples + OIDN on M4 Metal;
  CPU VM renders are lookdev only — hours/master at spec).
- `06_bouncing_ring_2d/06a_doubling_balls` DONE locally (seam PASS, upscaled
  render noted in its SEAM-CHECK.md). `06b`, `07`, `09` CPU 2D builds.
- `08_fill_one_hole_25d`, `10_domino_variants/10a|10b` Blender, R1/R2 first,
  masters via `render_overnight_all.sh` on the M4.
- `10b` faces: 7 generated graphic faces in `10b_meme_domino/meme_faces/`
  (94%→99.9% + crooked tile), copyright-safe, no external images.

## Gates (every build)
R1 r1_check.jpg (F0001/F_beat/F0360) → R2 contact-sheet + seam-strip →
R3 master.mp4 (crf16 slow) → R4 seam_check.py (RMSE(360,1)>0.25, zero stalls
>2f, fps==60.0, audio peak<=-1.0) + preview540/thumbnail/SEAM-CHECK.md.

## Env
`bash setup_venv.sh` (pycairo via cairocffi shim, pymunk, numpy, Pillow).
Frame dumps `_frames_r1/r2/r3/` are gitignored — never commit them.
Do NOT upload to YouTube from this factory; scheduling is a separate decision.
