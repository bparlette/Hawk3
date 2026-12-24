# 08 — Fill One Hole (2.5D ORTHO)

Strict top-down orthographic walnut tray with brass trim, 3×3 pearl-ivory /
emerald-lacquer tiles. Every tile is exactly 9:16, so the grid is 9:16 too.

- **F0001:** 4 sockets empty (top-left, top-right, bottom-left, center),
  5 tiles seated — the holes are countable.
- **Countdown:** tiles hover-slide in and drop home at F0040 (4→3),
  F0085 (3→2), F0130 (2→1). Center is last.
- **Beat F0165–F0189:** center tile hovers offset and rotated over the last
  hole, trembling; near-miss dip F0172–F0180 (almost seated, crooked),
  pulls back, aligns F0189–F0198.
- **Snap F0205:** center tile slams home — brass socket flash, neighbour
  bounce, brief camera shake ending before the zoom.
- **Zoom F0210–F0361:** pure ortho zoom (log-interpolated, velocity still
  rising at F0360) into the center tile, whose top face carries a 2-pass
  32-bit Linear EXR of F0001 crossfaded to pure emission F0320–F0360.
  At virtual F0361 the center tile fills the frame exactly as F0001.

```bash
# R1 stills (540x960) / R2 contact+seam / R3 master (M4, 1080x1920 160spp OIDN)
blender -b --factory-startup --python 08_fill_one_hole_25d/build.py -- --round r1
blender -b --factory-startup --python 08_fill_one_hole_25d/build.py -- --round r2
blender -b --factory-startup --python 08_fill_one_hole_25d/build.py -- --round r3
.venv/bin/python seam_check.py --mode r1 --frames 08_fill_one_hole_25d/_frames_r1 \
  --loop-dir 08_fill_one_hole_25d --beat 189
```

`--samples/--width/--height` overrides exist for low-res CPU proof stills
only; the master defaults (160 adaptive samples + OIDN via
`harness_blender.py`) are the spec. Beat frame: **189**.
Audio: `audio.wav` via `make_audio.py` (landings, tremble ticks, F0205 slam,
zoom ticks; circular Shepard ASMR, peak −1.5 dBFS).

Status: R1/R2 proof rendered on Linux CPU at low samples/resolution;
master is an M4 overnight job (`render_overnight_all.sh`), not done until
`master.mp4` + `SEAM-CHECK.md` PASS exist. No YouTube upload from here.
