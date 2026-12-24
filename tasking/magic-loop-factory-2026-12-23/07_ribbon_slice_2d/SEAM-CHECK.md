# 07_ribbon_slice_2d — seam & spec check

Built locally with Python PIL/numpy + ffmpeg only. No YouTube, no git.
Frames rendered at 540x960; `master.mp4` is a lanczos upscale of that
540x960 render to 1080x1920 (honest note: not a native 1080 render).
`preview540.mp4` is the native 540x960 encode. Zero burned English text
in the video frames (frame numbers appear only on the contact/seam sheets).

## Timeline
- F0001 opens mid-slice on layer #2 (slice coordinate s=1.45); 4 layers
  remain, then countable 4 -> 3 -> 2 -> 1 as layers #2/#3/#4 finish
  (F0041 / F0113 / F0185).
- F0185-F0204 wire lifts, hovers, descends; F0205-F0225 elastic dent
  pressed into layer #5 (almost-complete hold, rebound wobble).
- F0226-F0297 layer #5 sliced; F0298-F0312 its ivory ribbon expands to
  100% full-screen; F0312-F0320 full-screen wipe hold.
- F0321-F0356 ivory sheet slides up (upward reset reveal); underneath,
  the reset stack is already slicing (tail of layer #1, then layer #2),
  rising into place, so motion runs continuously into F0001.

## Seam
- Virtual F0361 == F0001 exactly (frame function is periodic mod 360):
  RMSE(F0361, F0001) = 0.0000 (0-255 scale).
- RMSE(F0360, F0001) = 7.0485 — this is one ordinary 1/60s
  motion step (wire/ribbon advance s by 1/72 of a layer), the same size
  as any adjacent-frame step in the slice, not a jump cut. See
  `seam-strip.jpg` (F0354-F0360 then F0001-F0007).

## Audio
- Soft Shepard-tone chime (octave-partial glissando) at each layer
  completion: F0041, F0113, F0185, F0297, F0329. Tails wrap across the
  loop seam; no fade-out sting.
- WAV peak before encode: -1.80 dBFS.
- Decoded master peak (ffmpeg volumedetect max_volume):
  -2.0 dBFS (requirement: <= -1.0 dBFS).
- Decoded preview peak: -2.0 dBFS.

## ffprobe
- master.mp4: h264 1080x1920 60/1 fps, 360 frames; aac 48000 Hz 2ch;
  duration 6.000000s; 1578551 bytes.
- preview540.mp4: h264 540x960 60/1 fps, 360 frames; aac 48000 Hz 2ch;
  duration 6.000000s; 781332 bytes.
- 360 frames at true 60fps = 6.0s in both files.

## Files
- build.py (this builder, deterministic), master.mp4, preview540.mp4,
  thumbnail.png (F0075), r1_check.jpg (F0001), contact-sheet.jpg,
  seam-strip.jpg, SEAM-CHECK.md.
