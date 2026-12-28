# Rights log — away-fresh 2026-12-28 09:00 ET (Glenn flag emote)

Added Dec 28, 2026 after Brad Muse 08:27 ET ACK/FLAG (FB+TikTok held on rights-log gate). This log records what the handoff actually contains; gaps are flagged, not filled in.

- Source: NFL official YouTube highlights https://www.youtube.com/watch?v=YRPa8wMpGJ8 "New England Patriots vs. New York Jets Game Highlights | 2026 NFL Season Week 16" (title verified Dec 28, 2026). This is the URL already in episode.json pick_record.velocity_evidence (819,505 views read Dec 28 07:12 ET).
- Correction: episode.json footage_payoff previously pointed at https://www.youtube.com/watch?v=Und6KgNjUcM — that is the Cousins Griddy source (Commanders vs Vikings), copy-paste leftover, now corrected to the Patriots/Jets source above. Same for narration.story_people_want ("Kirko…"), storytelling beats (sneak/goal-line pick), the 17-10 current-news line, and the "VIKINGS endzone" allowlist entry — all fixed in episode.json in this commit.
- Master as handed off (Hawk3 fe575c3; Brad-verified 1080x1920, 28.6s, 9,219,753 bytes, sha256 prefix 62db63b8): segment durations in master order per episode.json segments[] —
  1. 0.0–3.6s (3.6s) raw, Aaron Glenn flag emote hook
  2. 3.6–8.8s (5.2s) raw, Garrett Wilson — EXCEEDS the "<=5s each approx" guideline
  3. 8.8–13.6s (4.8s) VO over raw (source ducked), Glenn
  4. 13.6–19.0s (5.4s) raw, Glenn — EXCEEDS the "<=5s each approx" guideline
  5. 19.0–24.0s (5.0s) raw, Glenn face close
  6. 24.0–28.63s (4.63s) VO over raw (source ducked), 34-0 statement ending
  Transformative Barstool commentary, mostly raw audio (episode.json: raw 21.0s / VO 8.0s).
- GAP, honestly flagged: source beat timestamps (where each master segment sits in the NFL highlights video) were NOT recorded in the handoff and are not reconstructed here — inventing them would be fabrication. If Brad's gate requires source timestamps, FB/TikTok stays held until the builder supplies them or Brad/Cherie explicitly override. The two >5s segments are likewise flagged, not trimmed post-schedule (Cousins precedent: >5s beat noted in log, release was Cherie's call).
- NOT Warner/Dune/Harry Potter/DC. NOT NBC/SNL. Source is NFL/NFL Network highlights; source-native scorebug/banner/NFL Network bug only, no added burned English words (episode.json on_screen_text; OCR tesseract not installed, visual verify-sheet check logged there).
- AI disclosure: NO. Real footage + Melody TTS only, no generated AI scene.
- Facts per publish title/description: Glenn's challenge-flag show, Garrett Wilson catch won back on the challenge, Jets shut out Patriots 34-0.
- YouTube scheduled 2026-12-28 09:00 ET https://youtube.com/shorts/IFyUIwR3gXk (@AiDiariesDaily). FB/TikTok cross-post held Brad-side pending this log + his gate call; on release: FB duplicate-check first, TikTok WoopSocial primary never BulkPublish, ASAP after 9 AM ET publish.
