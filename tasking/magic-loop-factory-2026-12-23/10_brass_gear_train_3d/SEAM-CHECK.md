# SEAM-CHECK — `10_brass_gear_train_3d`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `20.759` / **`20.571`** / `20.441` (gate `RMSE(360,1) > 0.25`, velocity ratio `0.998x`)
- **Brightness & Flicker Gate:** `L(360)=11.69` -> `L(1)=11.65` (`pop=0.04`, 15f max 2nd-diff flicker `0.536`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 18.306`)
- **Audio (`volumedetect`):** `max_volume = -1.8 dB` (gate `<= -1.0 dB`), `mean_volume = -27.6 dB`
- **Thumbnail:** `thumbnail.png` at `F0302` (zero burned text)

## Deliverables
- `master.mp4` (`9.59 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`2.73 MB`)
- `loop-5x.mp4` (`47.95 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
