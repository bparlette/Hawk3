# SEAM-CHECK — 06a_doubling_balls (trial, 2026-12-23)

- Verdict: PASS (seam_check.py R2 gate, checked-in harness)
- RMSE pre/seam/post: 11.002 / 8.917 / 8.703 (velocity ratio 1.025x, gate RMSE>0.25)
- Luma pop: 0.0 (36.20 -> 36.19), 15f flicker 0.154
- Stall frames: 0 (limit <=2)
- Counts: F0001=2, F0060=6, F0120=19, F0180=64, F0240=175, beat F0275-F0297 held 224, F0306=256
- Audio: synth_audio.py render_collision_audio, 96 kalimba_pop events, 48kHz, 288000 samples, peak -1.5 dBFS
- Master: 1080x1920, 360 frames, 60fps, 6.0s (ffprobe in build log / report)
- Honest gaps: rendered 360x640 and lanczos-upscaled (VM load 25-50 from parallel lanes; native 1080 render + crf16 preset slow timed out); custom elastic physics, not pymunk; harness_2d.py not used (needs cairo+cv2, pip install stalled >7min) — glow/grain reimplemented in PIL/numpy, no shared harness edited; arena is tall ellipse, not circle, to fill 9:16 height; opening lower arena is empty by design (2 orbs) — judge if too empty.
- Colab: not used. This is CPU 2D; local sim+render was 87s once optimized. Colab would add upload/account/browser handoff and only help native-res render/encode.
