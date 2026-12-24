# HANDOFF TO NEON — Magic Loop Factory (Prompt 1 -> Prompt 2)

**Architect:** Gemini Carbon (Cinema-Grade 3D & Mathematical Physics Pass)  
**Working Directory:** `tasking/magic-loop-factory-2026-12-23/` (repo `bparlette/Hawk3`, branch `main`)  
**Python Venv:** `.venv/bin/python` (CPython 3.12 via `uv`, includes `numpy`, `pillow`, `scipy`, `pymunk`, `opencv-python-headless`, and `cairocffi` auto-shimmed as `cairo` via `.venv/lib/python3.12/site-packages/sitecustomize.py` so `import cairo` works out of the box with zero C compiler).

---

## 1. Shared Cinema-Grade Harnesses (Ready for Prompt 2 Builds `06`–`12`)

### A. `harness_blender.py` (Blender 5.2+ Cycles `METAL` GPU-only + `MetalRT`)
- `reset_scene(total_frames=360, fps=60)` -> `scene`
- `configure_cycles(scene, width=1080, height=1920, samples=160, exr_32=False, motion_blur=True, shutter=0.35, caustics=False)`
  - Enforces `AgX` + `AgX - Punchy`, Adaptive Sampling (`threshold=0.02`, `max=160`, `clamp_indirect=10.0`, `blur_glossy=1.0`), `OpenImageDenoise` (`RGB_ALBEDO_NORMAL`, `ACCURATE`, `HIGH`, `use_animated_seed=True`), Bounces (`Max=12, Diffuse=4, Glossy=6, Transmission=12`), Motion Blur (`shutter=0.35, CENTER`).
- `enable_shadow_caustics(scene, lights=(), casters=(), receivers=())`
- `camera_lock_distance(target_h, lens_mm=65.0, sensor_h_mm=36.0)` -> exact `d_lock` for 9:16 Droste lock.
- `setup_portrait_camera(scene, location, target, lens_mm=65.0, dof_fstop=2.8, dof_dist=None, ortho_scale=None)`
- `setup_cinema_studio(scene, center, floor_kind="obsidian"|"walnut"|"slate"|"none", floor_z=0.0, ...)`
- Tactile procedural luxury shaders (all include micro-roughness + micro-bump, zero flat plastic):
  - `make_obsidian_marble_mat()`, `make_satin_walnut_mat()`, `make_dark_slate_mat()`
  - `make_pearl_ivory_mat()`, `make_holiday_lacquer_mat("crimson"|"emerald")`
  - `make_brushed_brass_mat(gold=False|True)`, `make_mirror_chrome_mat()`
  - `make_refractive_jelly_mat(name, color_rgba, ior=1.44, sss=0.18)`
  - `make_frosted_quartz_mat()`, `make_architectural_stone_mat()`
  - `make_droste_exr_mat(exr_path)` -> `(mat, mix_node)` (32-bit float Linear Rec.709 OpenEXR with `PBR -> Emission(1.0)` crossfade over `F0330-F0360`)
  - `make_image_face_mat(img_path)`

### B. `harness_2d.py` (2D / Mathematical / `pymunk` Cinema Renderer)
- `CairoFrameCanvas(width=1080, height=1920, grain_pct=0.018)`
  - Dual-surface `cairo` renderer (`canvas.ctx` base + `canvas.glow_ctx` additive bloom layer).
  - `canvas.clear(bg_rgb=(0.03, 0.035, 0.045))`
  - `canvas.save_png(out_path, frame_seed=f, bloom_sigma=(10.0, 32.0), bloom_gain=0.95, extra_rgb=None, extra_glow=None, trail=trail_buf, trail_blend=0.35)`
- `TrailBuffer(width=1080, height=1920, decay=0.65)` (warm over `F0349..F0360` before recording `F0001..F0360` so motion-blur trails are seamless across `F0360 -> F0001`!).
- `micro_shake(frame, total_frames=360, amp_px=3.2, seed=7)` -> exact integer-harmonic `(dx, dy)` periodic at `F0361 == F0001`.

### C. `synth_audio.py` (48 kHz Circular Shepard-Tone ASMR Audio Engine)
- Exact `6.000s = 288,000` samples @ `48,000 Hz`, peak normalized to `-1.5 dBFS`, circular 3-tap room reverb folded onto `0.0s`, `-52 dBFS` warm room bed with 20ms equal-power seam crossfade.
- CLI: `.venv/bin/python synth_audio.py --preset <name> --out <dir>/audio.wav`
- Python API for Neon's `pymunk` / 2D builds (`06`–`10`):
  ```python
  from synth_audio import render_collision_audio
  # style choices: "ivory_click", "ivory_slam", "soft_tick", "jelly_squish",
  # "glass_clink", "air_whoosh", "marimba_hop", "pendulum_chime", "kalimba_pop", "ribbon_slice"
  render_collision_audio(
      events=[{"frame": 24, "step_frac": 0.15, "kind": "kalimba_pop", "amp": 0.85, "pan": -0.2}],
      out_wav="06_.../audio.wav",
      style="kalimba_pop",
  )
  ```

### D. `seam_check.py` (4-Round Gate & Master Packager)
- Round 1: `.venv/bin/python seam_check.py --mode r1 --frames <dir>/_frames_r1 --loop-dir <dir> --beat <F_beat>` -> `r1_check.jpg`
- Round 2: `.venv/bin/python seam_check.py --mode r2 --frames <dir>/_frames_r2 --loop-dir <dir> --beat <F_beat>` -> `contact-sheet.jpg`, `seam-strip.jpg`, `r2_metrics.json` (15-frame flicker + `0.25 < RMSE(360,1) < 26.0` + `luma_pop < 6.5` + `max_stall <= 2`)
- Round 4: `.venv/bin/python seam_check.py --mode r4 --frames <dir>/_frames_r3 --loop-dir <dir> --beat <F_beat> --audio <dir>/audio.wav` -> encodes `master.mp4` (`-crf 16 -preset slow yuv420p +faststart`), `preview540.mp4`, `loop-5x.mp4`, `thumbnail.png` (zero words), probes `ffprobe` (`360f / 6.0s = 60.0 fps`) & `volumedetect` (`<= -1.0 dBFS`), full 360-frame stall scan, writes `SEAM-CHECK.md`.

---

## 2. Carbon's 5 Builds (6 Flagship Videos) & Variant Hooks for Neon

1. `01_domino_droste_3d/build.py` (Beat `165`)
   - **Ready CLI hooks for Neon's Prompt-2 Domino Variants (`11` / `12`):**
     - `--theme holiday` -> alternates deep crimson & emerald luxury lacquer dominoes with 24k gold pips & center bar!
     - `--face-dir <folder>` -> maps custom images (`*.png`/`*.jpg`, sorted) onto front faces of dominoes `#1`–`#7` while `#8` keeps the 2-pass 32-bit float Linear EXR Droste portal!
     - `--out-dir <variant_folder>` -> renders directly into Neon's variant output directory without duplicating code!
     - Example:
       ```bash
       /opt/homebrew/bin/blender -b --factory-startup --python 01_domino_droste_3d/build.py -- \
         --round r3 --theme holiday --out-dir 11_domino_holiday_3d
       ```
2. `02_softbody_tetris_3d/build.py` (Beat `182`) — C4D4U refractive amber/emerald/ruby jelly tetrominoes with baked Blender Softbody Lattice + 24f lip-catch jiggle + 2-pass EXR crystal-jelly Droste clear portal.
3. `03_rotation_flip_3d/build.py` (Beat `206`) — 180-degree symmetric optical-quartz & knurled-brass cylinder with 6 palindrome amber/ivory refractive glass rings, 22f air-pocket cushion, and continuous physical 6-ring conservation across the 180-deg whip-roll.
4. `04_penrose_stair_25d/build.py` (Beat `281`) — Monument-Valley 12-step impossible Penrose tower under strict `ORTHO` (`54.7356° X, 45° Z`) with natural front-corner Z-buffer depth occlusion and 22f slow-mo summit hang-time.
5. `05_pendulum_chladni_phys/`
   - `05a_pendulum_wave/build.py` (Beat `323`) — 15 mirror-chrome & brushed-gold spheres (`N_i = 6 + i` exact harmonic cycles per `6.000s`) snapping into a single razor-straight illuminated line wave at `F0325`.
   - `05b_chladni_sand/build.py` (Beat `252`) — 56,000 micro-lit 24k-gold sand grains on a dark brushed-steel Chladni plate solved via Euclidean Newton-Raphson nodal projection across 4 harmonic modes onto a 3-cycle converged periodic attractor.

---

## 3. Zero-Token Batch Master Script (`render_all_r3_r4.sh`)
- `bash render_all_r3_r4.sh` runs Round 3 (`1080x1920 @ 160 spp`) + Round 4 (`seam_check.py --mode r4`) across any remaining Carbon 3D scenes that haven't finished rendering `master.mp4` yet, skipping any directory where `SEAM-CHECK.md` already reports `PASS`, and auto-committing/pushing after each master.
