# SEAM-CHECK — `11_mercury_droplet_merge_3d`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `48.412` / **`50.393`** / `22.882` (gate `RMSE(360,1) > 0.25`, velocity ratio `1.253x`)
- **Brightness & Flicker Gate:** `L(360)=102.22` -> `L(1)=97.46` (`pop=4.77`, 15f max 2nd-diff flicker `5.77`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 11.077`)
- **Audio (`volumedetect`):** `max_volume = -1.7 dB` (gate `<= -1.0 dB`), `mean_volume = -22.3 dB`
- **Thumbnail:** `thumbnail.png` at `F0290` (zero burned text)

## Deliverables
- `master.mp4` (`10.75 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`2.54 MB`)
- `loop-5x.mp4` (`53.73 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
