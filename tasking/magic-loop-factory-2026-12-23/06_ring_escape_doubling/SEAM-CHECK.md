# SEAM-CHECK — `06_ring_escape_doubling`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `7.515` / **`9.202`** / `7.535` (gate `RMSE(360,1) > 0.25`, velocity ratio `1.224x`)
- **Brightness & Flicker Gate:** `L(360)=14.31` -> `L(1)=14.31` (`pop=0.0`, 15f max 2nd-diff flicker `0.023`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 6.81`)
- **Audio (`volumedetect`):** `max_volume = -1.8 dB` (gate `<= -1.0 dB`), `mean_volume = -25.2 dB`
- **Thumbnail:** `thumbnail.png` at `F0288` (zero burned text)

## Deliverables
- `master.mp4` (`89.48 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`0.58 MB`)
- `loop-5x.mp4` (`447.42 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
