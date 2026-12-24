# 09_portal_drop_2d — seam check

## What was built
- Deep obsidian-navy canvas, warm cream S-chute from y=48 to y=912 of 960 px
  (864 px = 90% of frame height), glowing vermilion-amber portals top and bottom.
- 5 identical squash-and-stretch orbs at 1/5 spline phase rolling down the chute.
  Each orb advances exactly one slot (ds = 1/5) over 360 frames; orb rotation,
  squash and portal shrink are pure functions of spline position, so the orb
  arriving at a slot matches the orb that left it (RMSE below).
- Spline tangent at s=0 equals tangent at s=1, so the orb exiting the bottom
  portal re-enters the top portal with identical velocity (identical-velocity swap).
- Spline arc length 984.8 px at render size; one slot = 197.0 px
  vs one rolling turn 2*pi*R = 188.5 px (R=30), so rolling
  rotation matches travel to within 4.5%.
- One portal pass per loop at frame 236 (f=235, t=3.917 s). Brushed-gold
  gate-lip elastic wobble beat F0240-F0262, zero amplitude at both ends of the beat.
- Zero burned English in the video frames (numbers on the QA sheets only).

## Honest resolution note
Rendered at 540x960 with Python PIL/numpy and upscaled with ffmpeg lanczos to the
1080x1920 master. The master is an upscale, not native 1080-wide detail.
`preview540.mp4` is the native render size.

## Seam measurements (render-size frames, 0-255 scale)
- RMSE frame 001 vs virtual frame 361 (f=360, rendered through the same code
  path, not copied): **0.0103**
- RMSE frame 360 -> frame 001 (the wrap step): 2.1188
- RMSE frame 001 -> frame 002 (a normal in-loop step, for scale): 2.1659
- The wrap step is the same size as a normal step, i.e. motion is continuous
  across the seam and the configuration repeats exactly.

## ffprobe
- `master.mp4`: h264 1080x1920, avg_frame_rate 60/1, nb_read_frames 360, duration 6.000 s; audio aac 48000 Hz, 2 ch; size 1440537 bytes
- `preview540.mp4`: h264 540x960, avg_frame_rate 60/1, nb_read_frames 360, duration 6.000 s; audio aac 48000 Hz, 2 ch; size 499662 bytes
- 360 frames at 60 fps = 6.0 s in both files.

## Audio
- Layered-octave Shepard kalimba stack (E3/E4/E5/E6, bell-weighted, kalimba
  partials) struck on the portal pass at t=3.917 s; decay tail wraps
  circularly past the loop point. No sting, no fade in or out.
- Synthesised peak: -1.30 dBFS.
- Decoded master (AAC) peak: -1.30 dBFS
  (requirement: <= -1.0 dBFS).

## Files
- `build.py` — full reproducible build (PIL/numpy + ffmpeg only)
- `master.mp4` — 1080x1920 upscale, 60 fps, 360 frames
- `preview540.mp4` — native 540x960, 60 fps, 360 frames
- `thumbnail.png` — frame 060 upscaled to 1080x1920
- `r1_check.jpg` — frame 001 at render size
- `contact-sheet.jpg` — every 30th frame
- `seam-strip.jpg` — frames 355-360 followed by 001-006
