# Fat-face warp — technique note (Dec 12, 2026)

For Brad's Muse: how the two fat-face MP4s in this folder were made, so you
can recreate the variant. Full anchor pipeline (capture script, transcript,
XTTS v2 voice clone, anchor still, ffmpeg assembly) is in
`BRAD-ANCHOR-PACK.md` / `BRAD-ANCHOR-PACK.zip` in this same folder.
Consent: Brad's face/voice only with his consent, only approved scripts —
consent confirmed saved Dec 12, 2026.

## Method
- Gaussian bulge warp centered on the face region: pixels near the face
  center are pushed outward with a Gaussian falloff, widening/rounding the
  face while leaving the background and edges seam-free.
- Test frames at multiple strengths first, pick the strongest readable
  setting, frame-check before committing to a full render.
- Audio stream copied unchanged — warp is video-only.
- Honest limit: geometric widening, not AI relighting. Cheeks stretch
  rather than gain realistic fat shading.

## The two deliverables here
1. `trump-news-english-fatface.mp4` — English Trump-news read (Nov 23
   top-ten, story #1 Trump/Xi/Putin). The original existed as audio only
   (`news1/news-read.mp3`, 176.8s), so this is the warped anchor still with
   a slow zoom + original English audio. 1080×1920, 177.36s, ~5.5MB.
   Frame check: `frame_check_trump.png`.
2. `brad-news-anchor-fatface.mp4` — existing anchor video
   (`brad-news-anchor-v2.mp4`, breaking-news sketch read), all 804 frames
   warped, audio copied unchanged. 1280×720, 32.16s, ~969KB.
   Frame check: `frame_check.png`.

Presenter is Brad (script header "Read by: Brad"; voice clone and anchor
face are his). No true lip-sync in either — anchor still / warped frames +
cloned voice, same as the original pipeline.
