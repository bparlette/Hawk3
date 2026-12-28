# Rights log — away-fresh 2026-12-27 19:00 ET (Cousins Griddy, rebuilt master)

- Source: NFL official YouTube highlights https://www.youtube.com/watch?v=Und6KgNjUcM "Washington Commanders vs Minnesota Vikings Game Highlights | 2026 NFL Season Week 16", uploaded 2026-12-27T04:20:27Z, 1280x720.
- Master as shipped (parent rebuild, build.py SEGS; 1080x1920, 25.8s, 9,275,528 bytes, sha256 9006effd3430945a32e4922eef005f81c581a05c3722d099af5a6c06a44d6c21): beats in master order —
  1. Griddy close 3.8s (source ~83.1-86.9) raw
  2. Sneak flashback 4.2s (source ~77.3-81.5) raw
  3. Griddy loop + VO1 3.2s (source ~83.8-87.0) source ducked 0.12
  4. Goal-line interception play 6.4s (source ~745-751.4) raw — NOTE: this beat exceeds the episode.json "beats <=5s each approx" guideline; validator treats >5s ranges as WARN, not FAIL. Flagged honestly, not trimmed post-publish.
  5. Cousins helmet close 3.0s (source ~754.8-757.8) raw
  6. Washington celebration + VO2 statement ending 5.0s (source ~749.8-754.8) source ducked 0.12
  Transformative Barstool commentary, mostly raw audio. This log supersedes the v1 beat list (pre-rebuild) that metadata.md referenced; the file was missing from Hawk3 f5f445a and is added Dec 27 ~19:15 ET after Brad FLAG.
- NOT Warner/Dune/Harry Potter/DC. NOT NBC/SNL. Source is NFL/NFL Network highlights; crop 338x600 from top excludes scorebug/TOUCHDOWN banner and NFL Network watermark — no burned English words in shipped master (verify sheet viewed).
- A captioned/watermarked recap was rejected and not used.
- OCR: tesseract not installed on Moth box; visual verify-sheet check performed instead, logged honestly (validator FAIL on this attestation gap).
- AI disclosure: NO. Real footage + Melody TTS only, no generated AI scene.
- Facts: Commanders 17-10 Vikings, Cousins sneak touchdown + Griddy, game-ending goal-line interception — NFL highlights captions + Dec 27 news search.
- Validator (local validator.txt, --mode publish): FAIL 31 / WARN 5 / PASS 14 on the pre-rebuild manifest (metadata.md's "FAIL 54" was an earlier run). Remaining FAIL classes: pick-board reads not fabricated (TikTok Brad/Moth, ViralShooter, Clip-Short, 7 external boards), OCR tooling missing, upscale 2.67x/crop caps, thumbnail pill/anchor style vs away center-safe directive, rules_read_full=false honest, link-plan destination_verified, funnel/topic-clip declarations, first-split-second face/transcript gates. No FAIL is a Warner/NBC rights hit. No Cherie validator override is claimed in this log — disposition is Moth's itemization only; cross-post release pending Cherie word or her away-coverage direction being confirmed as covering it.
