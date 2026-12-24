# 10b — Meme Domino

Variant of `01_domino_droste_3d`: dominoes #1–#7 wear generated graphic
panic faces — **94% → 95% → 96% → 97% → 98% → 99% → 99.9%** (eyes grow,
mouth opens, sweat drops, card tilts crooked) — while Domino **#8 keeps the
2-pass EXR Droste portal**. That #8 lock is the loop: never add an 8th face.

`build.py` here is a thin wrapper — it runs `01_domino_droste_3d/build.py`
in-process with `--face-dir meme_faces --out-dir <this dir>` injected, and
refuses to run unless exactly 7 face images are present. Faces live in
`meme_faces/face_01_94pct.png` … `face_07_99_9pct.png` (720×1080,
copyright-safe generated graphics; `make_faces.py` regenerates the design).
Note: the percentage labels are the one deliberate exception to the factory's
zero-text rule — numbers are the gag.

```bash
# R1 lookdev stills (540x960)
blender -b --factory-startup --python 10_domino_variants/10b_meme_domino/build.py -- --round r1
.venv/bin/python seam_check.py --mode r1 \
  --frames 10_domino_variants/10b_meme_domino/_frames_r1 \
  --loop-dir 10_domino_variants/10b_meme_domino --beat 165

# Master (M4 overnight, 1080x1920 160spp OIDN) — normally via render_overnight_all.sh
blender -b --factory-startup --python 10_domino_variants/10b_meme_domino/build.py -- --round r3
```

- Beat frame: **165**. Audio: `audio.wav` (synth preset `01_domino_droste_3d`, seed 131).
- Status: R1 proof stills rendered on Linux CPU at low samples (see
  `r1_check.jpg`); master is an M4 overnight job, not done until
  `master.mp4` + `SEAM-CHECK.md` PASS exist. No YouTube upload from here.
