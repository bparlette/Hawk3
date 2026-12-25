# SEAM-CHECK — `08_kinetic_marble_race`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `9.341` / **`8.188`** / `8.192` (gate `RMSE(360,1) > 0.25`, velocity ratio `0.989x`)
- **Brightness & Flicker Gate:** `L(360)=11.87` -> `L(1)=11.87` (`pop=0.0`, 15f max 2nd-diff flicker `0.014`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 7.932`)
- **Audio (`volumedetect`):** `max_volume = -1.6 dB` (gate `<= -1.0 dB`), `mean_volume = -24.7 dB`
- **Thumbnail:** `thumbnail.png` at `F0308` (zero burned text)

## Deliverables
- `master.mp4` (`75.56 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`0.64 MB`)
- `loop-5x.mp4` (`377.82 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
