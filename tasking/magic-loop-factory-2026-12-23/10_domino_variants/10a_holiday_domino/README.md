# 10a — Holiday Domino

Variant of `01_domino_droste_3d`: alternating crimson / emerald lacquer
dominoes with 24k gold pips and center bar. Same choreography, same
F0165 hesitation beat, same Domino #8 2-pass EXR Droste lock.

`build.py` here is a thin wrapper — it runs `01_domino_droste_3d/build.py`
in-process with `--theme holiday --out-dir <this dir>` injected. No scene
code is duplicated, so any fix to 01 lands here automatically.

```bash
# R1 lookdev stills (540x960)
blender -b --factory-startup --python 10_domino_variants/10a_holiday_domino/build.py -- --round r1
.venv/bin/python seam_check.py --mode r1 \
  --frames 10_domino_variants/10a_holiday_domino/_frames_r1 \
  --loop-dir 10_domino_variants/10a_holiday_domino --beat 165

# Master (M4 overnight, 1080x1920 160spp OIDN) — normally via render_overnight_all.sh
blender -b --factory-startup --python 10_domino_variants/10a_holiday_domino/build.py -- --round r3
```

- Beat frame: **165**. Audio: `audio.wav` (synth preset `01_domino_droste_3d`, seed 121).
- Status: R1 proof stills rendered on Linux CPU at low samples (see
  `r1_check.jpg`); master is an M4 overnight job, not done until
  `master.mp4` + `SEAM-CHECK.md` PASS exist. No YouTube upload from here.
