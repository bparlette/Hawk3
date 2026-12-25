# SEAM-CHECK — `12_concentric_ring_align_3d`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `11.045` / **`9.68`** / `9.994` (gate `RMSE(360,1) > 0.25`, velocity ratio `0.947x`)
- **Brightness & Flicker Gate:** `L(360)=26.65` -> `L(1)=26.79` (`pop=0.14`, 15f max 2nd-diff flicker `0.227`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 7.824`)
- **Audio (`volumedetect`):** `max_volume = -1.5 dB` (gate `<= -1.0 dB`), `mean_volume = -24.9 dB`
- **Thumbnail:** `thumbnail.png` at `F0308` (zero burned text)

## Deliverables
- `master.mp4` (`10.90 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`1.72 MB`)
- `loop-5x.mp4` (`54.47 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
