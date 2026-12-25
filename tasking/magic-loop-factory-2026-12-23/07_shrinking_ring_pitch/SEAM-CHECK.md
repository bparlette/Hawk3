# SEAM-CHECK — `07_shrinking_ring_pitch`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `16.974` / **`13.67`** / `10.083` (gate `RMSE(360,1) > 0.25`, velocity ratio `1.123x`)
- **Brightness & Flicker Gate:** `L(360)=12.07` -> `L(1)=12.03` (`pop=0.04`, 15f max 2nd-diff flicker `0.058`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 8.375`)
- **Audio (`volumedetect`):** `max_volume = -1.6 dB` (gate `<= -1.0 dB`), `mean_volume = -17.0 dB`
- **Thumbnail:** `thumbnail.png` at `F0318` (zero burned text)

## Deliverables
- `master.mp4` (`86.69 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`0.78 MB`)
- `loop-5x.mp4` (`433.45 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
