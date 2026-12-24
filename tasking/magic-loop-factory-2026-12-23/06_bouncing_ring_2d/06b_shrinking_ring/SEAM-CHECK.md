# 06b_shrinking_ring - seam check

Built locally with Python PIL/numpy + ffmpeg only. No YouTube, no git.
Zero burned English text in the video and in every check image.

## Honest render note

Frames are rendered at 540x960. `master.mp4` (1080x1920) is a lanczos
upscale of that 540x960 render, not a native 1080x1920 render.
`preview540.mp4` is the native 540x960 render.

## Specs (ffprobe, counted frames)

| file | video | frames | fps | duration | audio | size |
|---|---|---|---|---|---|---|
| master.mp4 | h264 1080x1920 yuv420p | 360 | 60/1 | 6.000 s | aac 48000 Hz 2ch | 3350958 B |
| preview540.mp4 | h264 540x960 yuv420p | 360 | 60/1 | 6.000 s | aac 48000 Hz 2ch | 1000341 B |

360 frames at 60 fps = 6.0 s. Virtual F0361 == F0001; frame 1 is not
duplicated in the file.

## Seam evidence

- Orb step F359 -> F360: 9.83 px (540-wide render coords)
- Orb step F360 -> F1 (seam): 9.83 px
- Orb step F1 -> F2: 9.83 px

The seam step is one ordinary physics step, same size as its
neighbours; motion is continuous across the loop point.

- RMSE(F360, F1) on master frames: 5.608 (0-255 scale)
- RMSE(F359, F360) for comparison: 5.226
- RMSE(F1, F2) for comparison: 7.038

RMSE(F360, F1) is the same order as a normal one-frame step and is
not zero, confirming F1 is not duplicated and the seam is not a jump.
See `seam-strip.jpg` (F351-F360 over F001-F010) and `r1_check.jpg`
(F0001 / F0272 suspense beat / F0360). `thumbnail.png` is F310, the
final charge bounce. `contact-sheet.jpg` is every 10th frame, F001-F351.

## Loop construction

Simulation starts at F326, the post-shockwave octagon reveal (orb
mid-bounce; first bounce F332), runs through the F360 -> F1 seam, and
ends at F325. Raw physics miss at loop closure was
15.47 px position / 11.83 px/s
velocity; a Hermite correction concentrated in the charge/shockwave
window (story-time last 14%, zero at the reveal and at the seam)
closes it exactly, so the seam itself is uncorrected physics.
Largest one-frame orb step anywhere in the loop:
13.02 px. Largest orb penetration past the wall
contact limit: 1.87 px (render coords).
Hand-written circle-vs-polygon bounce (polar boundary, elastic
reflection, 4 substeps/frame); side-count morphs move the walls
continuously over 12 frames. Trail, sparks, micro-shake and star
twinkle are all periodic in 360 frames.

## Beat map

- F326-F360 + F001-F064: octagon (8), cyan. Morph to 7 during F054-F065.
- F065-F118: heptagon (7). F119-F168: hexagon (6).
- F169-F214: pentagon (5). F215-F259: square (4).
- F260-F284: tight triangle (3) suspense - inradius squeezes
  104 -> 84 px, orb slows to ~470 px/s, bounce at F261 then a held
  traverse, vignette deepens, polygon trembles.
- F285-F314: charge - orb accelerates to ~780 px/s, bounces
  F288/F297/F310, converging particles, glow builds.
- F315-F325: full-screen shockwave wipe (expanding ring + flash)
  while the polygon morphs/expands 3 -> 8 sides, revealing the
  octagon with the orb mid-bounce at F326.

Progress is countable (polygon sides, 6 pips, progress arc) but the
completed state is never shown: at most 5 of 6 pips light, the 6th
only pulses during the triangle, and the arc stops at 92% before the
wipe resets it. Nested echoes (1.08x/1.16x) and a dashed next-stage
ghost polygon are drawn inside/around the main ring throughout.

Bounce frames (collision-triggered notes): [332, 7, 37, 58, 65, 79, 103, 135, 153, 180, 202, 224, 244, 261, 288, 297, 310]

## Audio

Shepard-tone kalimba chimes on bounces only, plus the F315 shockwave
sweep. Each bounce rises 2 semitones; octave layers are weighted by a
Gaussian in log-frequency centred near 880 Hz, so pitch rises
endlessly while staying in phone-audible midrange. Note tails wrap
around the loop point; there is no fade-out sting.

- WAV peak before encode: -1.80 dBFS
- master.mp4 audio peak (ffmpeg astats): -1.80 dBFS
- preview540.mp4 audio peak (ffmpeg astats): -1.82 dBFS
- Requirement peak <= -1.0 dBFS: PASS

## Gaps / notes

- Master is an upscale (see honest render note above); fine glow
  detail is 540x960-native.
- The wipe reveals the octagon reset state with the orb mid-bounce
  (F326, bounce F332). A literal F326 == F0001 is impossible in a
  360-frame loop whose virtual F0361 == F0001, so the reveal state is
  the story start and the loop point sits mid-octagon-phase; both the
  seam step and RMSE above verify continuity there.
- Suspense window has a single bounce (F261) by design: the held,
  slow traverse is the tension, then charge bounces accelerate.
