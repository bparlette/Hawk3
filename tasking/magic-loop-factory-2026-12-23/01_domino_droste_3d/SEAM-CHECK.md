# SEAM-CHECK — `01_domino_droste_3d`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `2.229` / **`5.962`** / `0.948` (gate `RMSE(360,1) > 0.25`, velocity ratio `3.971x`)
- **Brightness & Flicker Gate:** `L(360)=77.23` -> `L(1)=75.38` (`pop=1.85`, 15f max 2nd-diff flicker `1.844`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 0.943`)
- **Audio (`volumedetect`):** `max_volume = -1.5 dB` (gate `<= -1.0 dB`), `mean_volume = -30.0 dB`
- **Thumbnail:** `thumbnail.png` at `F0165` (zero burned text)

## Deliverables
- `master.mp4` (`4.40 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`1.14 MB`)
- `loop-5x.mp4` (`21.98 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
