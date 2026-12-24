# SEAM-CHECK — `04_penrose_stair_25d`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `4.667` / **`5.414`** / `4.356` (gate `RMSE(360,1) > 0.25`, velocity ratio `1.163x`)
- **Brightness & Flicker Gate:** `L(360)=100.69` -> `L(1)=100.73` (`pop=0.04`, 15f max 2nd-diff flicker `0.063`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 0.701`)
- **Audio (`volumedetect`):** `max_volume = -1.6 dB` (gate `<= -1.0 dB`), `mean_volume = -22.2 dB`
- **Thumbnail:** `thumbnail.png` at `F0281` (zero burned text)

## Deliverables
- `master.mp4` (`1.37 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`0.35 MB`)
- `loop-5x.mp4` (`6.85 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
