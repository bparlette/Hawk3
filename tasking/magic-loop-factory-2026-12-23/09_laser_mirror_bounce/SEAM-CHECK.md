# SEAM-CHECK — `09_laser_mirror_bounce`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `20.915` / **`25.244`** / `21.924` (gate `RMSE(360,1) > 0.25`, velocity ratio `1.168x`)
- **Brightness & Flicker Gate:** `L(360)=17.84` -> `L(1)=17.93` (`pop=0.09`, 15f max 2nd-diff flicker `1.458`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 7.858`)
- **Audio (`volumedetect`):** `max_volume = -1.5 dB` (gate `<= -1.0 dB`), `mean_volume = -24.4 dB`
- **Thumbnail:** `thumbnail.png` at `F0270` (zero burned text)

## Deliverables
- `master.mp4` (`79.85 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`1.94 MB`)
- `loop-5x.mp4` (`399.24 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
