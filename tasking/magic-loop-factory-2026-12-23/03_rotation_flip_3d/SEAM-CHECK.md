# SEAM-CHECK — `03_rotation_flip_3d`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `33.323` / **`13.509`** / `12.502` (gate `RMSE(360,1) > 0.25`, velocity ratio `0.967x`)
- **Brightness & Flicker Gate:** `L(360)=80.2` -> `L(1)=80.16` (`pop=0.04`, 15f max 2nd-diff flicker `21.654`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 2.757`)
- **Audio (`volumedetect`):** `max_volume = -1.6 dB` (gate `<= -1.0 dB`), `mean_volume = -26.9 dB`
- **Thumbnail:** `thumbnail.png` at `F0206` (zero burned text)

## Deliverables
- `master.mp4` (`8.49 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`1.44 MB`)
- `loop-5x.mp4` (`42.45 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
