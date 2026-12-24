# SEAM-CHECK — `05b_chladni_sand`

- **Verdict:** **PASS**
- **Resolution / Frames / FPS:** `1080x1920` · `360` frames / `6.0s` = **`60.0 fps`** (`r_frame_rate = 60.0`, ffprobe count_frames)
- **Pre-Seam / Seam / Post-Seam RMSE:** `2.27` / **`4.164`** / `2.275` (gate `RMSE(360,1) > 0.25`, velocity ratio `1.838x`; from decoded master downscaled 270x480)
- **Brightness Gate:** `L(360)=15.34` -> `L(1)=15.53` (`pop=0.19`)
- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = 0` (gate `<= 2`, `min_step_rmse = 1.589`)
- **Audio (`volumedetect`):** `max_volume = -1.7 dB` (gate `<= -1.0 dB`), `mean_volume = -21.7 dB`
- **Thumbnail:** `thumbnail.png` at `F0252` (zero burned text)
- **Encode note:** frames streamed rawvideo -> ffmpeg via `stream_05b_master.py` (identical build.py r3 frame sequence/trail warm-up and seam_check r4 encode settings: crf16 slow yuv420p faststart, aac 256k) because 360 grain PNG intermediates (~1.14GB) exceeded VM disk quota. `contact-sheet.jpg`/`seam-strip.jpg`/`r2_metrics.json` are the 540x960 R2 proof versions. `loop-5x.mp4` is a stream-copy 5x loop (504MB, grain master is 101MB at crf16).
