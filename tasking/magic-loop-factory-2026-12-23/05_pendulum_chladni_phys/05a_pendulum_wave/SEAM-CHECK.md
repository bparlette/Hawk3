# SEAM-CHECK — `05a_pendulum_wave`

- **Verdict:** **FAIL**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`)
- **Pre-Seam / Seam / Post-Seam RMSE:** `41.852` / **`39.2`** / `42.186` (gate `RMSE(360,1) > 0.25`, velocity ratio `0.927x`)
- **Brightness & Flicker Gate:** `L(360)=17.18` -> `L(1)=17.07` (`pop=0.11`, 15f max 2nd-diff flicker `3.56`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 30.829`)
- **Audio (`volumedetect`):** `max_volume = -1.6 dB` (gate `<= -1.0 dB`), `mean_volume = -17.1 dB`
- **Thumbnail:** `thumbnail.png` at `F0323` (zero burned text)

## Deliverables
- `master.mp4` (`13.28 MB`, H.264 `-crf 16` `yuv420p` `+faststart`)
- `preview540.mp4` (`3.71 MB`)
- `loop-5x.mp4` (`66.41 MB`, 30.0s 5x seamless loop)
- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`
