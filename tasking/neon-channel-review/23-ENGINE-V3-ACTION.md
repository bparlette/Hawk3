# 23 · ENGINE V3: ACTION-SUBJECT TRACKING, MULTI-SCALE OVERLAY GUARD & LOCKED-VOICE AUDIO GATES

> **Scope:** Fixes all Round 2 Item 4 failures cited in `ADJUDICATION-round2-1-10.md`: (1) referee-vs-player framing on Wembanyama & non-NBA action sports, (2) multi-scale CJK & network bug `overlay_guard`, (3) removal of Kokoro fallback + real `ebur128` loudness + Whisper `base.en` ASR verification on **locked production voices**, and (4) `12/12` passing automated gates + Moth A/B pilot protocol.  
> **Number tagging:** Every number below is explicitly labeled `[measured]` (directly measured in code/tool output in this run), `[estimated]`, `[modeled]`, or `[target]`.

---

## 1. Action-Subject Identification & Framing (`engine-v2/smart_frame_v2.py`)

Round 2's static center-weighted person/face crop clipped Wembanyama on the NBA baseline clip because `smart_frame_v2.py` locked onto the striped referee (`x~430–560`) or static background spectators, and lacked explicit bidirectional anchor tracking.

### What Was Upgraded in `engine-v2/smart_frame_v2.py`
1. **4-Layer Action Subject Selection (`select_action_subject()`):**
   - **Layer 1 (`--anchor-time` bidirectional NCC):** Given `--subject-anchor x,y` at `--anchor-time T` (instead of assuming `t=0`), tracks forward from `T` to `end` and backward from `T` to `0` using Normalized Cross-Correlation (`TM_CCOEFF_NORMED`) so an athlete entering frame mid-clip stays locked across the whole cut.
   - **Layer 2 (RapidOCR Jersey Lock):** Reads legible jersey text/numbers (`subject_text` prioritized over `subject_number` to prevent two players wearing `#1` — e.g. Victor Wembanyama white `#1` vs Scotty Pippen Jr. blue `#1` — from colliding), bridges gaps with NCC, and back-propagates to frame 0.
   - **Layer 3 (`is_likely_referee()` Monochrome Stripe Filter):** Measures vertical gray-stripe periodicity + low HSV saturation in the upper torso ROI (`0.08x` weight penalty) so striped referees are automatically deprioritized without hardcoded masks.
   - **Layer 4 (HOG + YuNet + Farneback Optical Flow + Chroma Salience):** Defensive `cv2.HOGDescriptor` init (safely optional on OpenCV 5.x wheels; benchmark runs pin `opencv-python<5`) combined with motion energy and foreground chroma contrast.
2. **Pre-Trim `overlay_guard` Integration & Post-Render Audit (`verify_rendered_output()`):**
   - Applies safe `crop_clean` vertical `[y0, y1]` bounds *before* horizontal tracking so bottom chyrons/scorebugs and top network bugs never bleed into the `1080x1920` output.
   - Measures `median_subject_height_px`, `edge_clip_count`, `letterbox_fraction`, and re-scans the final rendered frame (`output_overlay_hits`).

### Measured 7-Clip Action Benchmark (`engine-v2/proof/r3_action_proof_report.json`)

Every clip below was trimmed from real horizontal `1280x720` broadcast footage, processed into `1080x1920` full-bleed `action_track`, and visually inspected via proof contact sheets.

| Case (`engine-v2/proof/r3_action_proof_report.json`) | Source Clean Crop `[y0, y1]` `[measured]` | Selection Method `[measured]` | Jersey OCR Hits / Refs Demoted `[measured]` | Median Subject Height `[measured]` | Edge Clip / Letterbox `[measured]` | Output Overlay Leaks `[measured]` | Proof Image & Visual Verdict |
|---|---:|---|---:|---:|---|---:|---|
| `nba_wembanyama_anchored_bidir` (`clean_nba_action.mp4`) | `[0, 482]` (`482px`) | `explicit_anchor_ncc_bidir` (`t=1.2s`, `cx 428.8 -> 156.5`) | `0` / `0` | `538 px` | `2` / `0.0013` | `0` (`[]`) | `r3_action_nba_wembanyama_text.jpg`, `r3_action_wembanyama_before_after.jpg` — Full `#1 WEMBANYAMA` jersey unclipped across court. **Honest limit:** an NBA ref stands directly behind Wembanyama along the same vertical axis in the `482px`-tall crop, so the ref's upper torso still enters background behind him. |
| `nba_auto_noref` (`clean_nba_action.mp4`) | `[0, 430]` (`430px`) | `ocr_and_ref_filtered_salience` | `0` / `3` | `852 px` | `2` / `0.0026` | `0` (`[]`) | `r3_action_nba_auto_noref.jpg` — Zero-anchor auto mode deprioritized 3 ref detections, centered active paint drive. |
| `wwe_mandy_autofilt` (`wwe_action.mp4`) | `[70, 540]` (`470px`) | `ocr_and_ref_filtered_salience` | `0` / `4` | `512 px` | `10` / `0.0` | `0` (`[]`) | `r3_action_wwe_mandy_autofilt.jpg` — Striped WWE referee scored `is_ref=True` (`score=0.877`, `mean_sat=48.1`, `stripe_ratio=3.76`, `crossings=15`) vs wrestler `is_ref=False` (`score=0.0`, `mean_sat=95.2`); ref excluded from primary subject lock. |
| `boxing_fury_autofilt` (`accurate_boxing.mp4`) | `[68, 558]` (`490px`) | `ocr_and_ref_filtered_salience` | `0` / `0` | `2142 px` | `5` / `0.003` | `0` (`[]`) | `r3_action_boxing_fury_autofilt.jpg` — **HONEST AUTO FAILURE:** Boxing referee wears a **solid light-blue shirt** (no monochrome vertical stripes), evading `is_likely_referee()` (`refs_deprioritized=0`) and producing wide center drift (`cx 188.8..1145.9`). |
| `boxing_pair_anchor` (`accurate_boxing.mp4`) | `[68, 558]` (`490px`) | `explicit_anchor_ncc` (`(0.58, 0.45)`) | `0` / `0` | `814 px` | `5` / `0.0006` | `0` (`[]`) | `r3_action_boxing_pair_anchor.jpg` — With a single 1-click anchor on the Fury/Joshua clinch, `cx` tracks cleanly (`742.4 -> 815.5`) and eliminates referee takeover. |
| `nfl_mahomes_num15` (`nfl_true_action.mp4`) | `[104, 629]` (`525px`) | `ocr_and_ref_filtered_salience` (`subject_number="15"`) | `13` / `0` | `406 px` | `1` / `0.0` | `3` (`['3pr','S.CO','eS.co']`) | `r3_action_nfl_mahomes_num15.jpg` — Locked `#15` dead center (`cx=647.0` on all 6 samples). **Honest leak:** `output_overlay_hits=3` triggered on **painted endzone field stencil** (`CHIEFS.COM` curved across turf), not a broadcast bug. |
| `cfb_oklahoma_auto` (`nfl_play.mp4`) | `[95, 615]` (`520px`) | `ocr_and_ref_filtered_salience` | `0` / `0` | `616 px` | `0` / `0.0` | `0` (`[]`) | `r3_action_cfb_oklahoma_auto.jpg` — Clean zero-anchor tracking on Texas Tech vs Oklahoma ballcarrier (`edge_clip_count=0`, `output_overlay_hits=0`). |
| `mlb_baez_anchor` (`mlb_swing.mp4`) | `[90, 610]` (`520px`) | `explicit_anchor_ncc` | `0` / `0` | `791 px` | `1` / `0.0` | `0` (`[]`) | `r3_action_mlb_baez_anchor.jpg` — Anchored batter swing cleanly framed (`cx 870.4 -> 860.5`) after pre-cropping lower scorebar & upper stadium ribbon. |
| `ufc_pereira_anchor` (`ufc_action.mp4`) | `[85, 625]` (`540px`) | `explicit_anchor_ncc` | `0` / `0` | `432 px` | `4` / `0.0` | `0` (`[]`) | `r3_action_ufc_pereira_anchor.jpg` — Locked fighters (`cx 637.5..643.5`), cropped out octagon bottom clock/chyron (`y>625`) & courtesy top bug (`y<85`). |

### Honest Gaps Left in Action Tracking
- **Non-striped referees (Boxing light-blue / MMA black):** `is_likely_referee()` targets classic monochrome vertical-striped shirts (WWE/NBA/NFL). Solid-color refs require a `--subject-anchor x,y --anchor-time T` click in manifest JSON (demonstrated on `boxing_pair_anchor`).
- **Curved jersey names & jersey number collisions:** Curved/wrinkled letters on wide shots (Wembanyama) still yield `ocr_jersey_hits=0` in fast motion, and `--subject-number` matches *either* team's `#1` if both wear `#1`. Rule in engine: always provide `--subject-anchor` + `--anchor-time` when two stars share a number.

---

## 2. Multi-Scale Overlay & CJK Guard (`engine-v2/overlay_guard.py`)

Round 2's `overlay_guard.py` missed small CJK captions on `gc_ep1` and leaked edge scorebugs. Upgraded to a **3-pass multi-scale RapidOCR pipeline** (`text_score=0.32`, `box_thresh=0.35`, `unclip_ratio=2.0`):
1. `full` frame pass,
2. `top_2.5x` upscaled scan on top `20%` of frame,
3. `bot_2.5x` upscaled scan on bottom `22%` of frame.
- Preserves wide single-kanji CJK subtitle boxes (`bw >= 0.12 * w`) so two-row Japanese broadcast news text cannot slip through.
- Filters out in-arena ribbon boards and player jerseys when classifying broadcast overlays vs field signage; adds a dark lower-third bar detector; fixes `save_annotated_proof()` to `np.vstack` a crisp status banner *above* the frame so overlays are never obscured.

### Measured 10-Case Overlay Guard Benchmark (`engine-v2/proof/r3_overlay_benchmark.json`)

| Clip Case `[measured]` | Policy | Verdict / Action Taken `[measured]` | Hits `[measured]` | CJK? | Bug? | Clean `[y0, y1]` (`frac`) `[measured]` | Exact Texts Flagged `[measured]` |
|---|---|---|---:|:---:|:---:|---|---|
| `gc_ep1` (Japanese Kyodo clip) | `reject` | `rejected` (`passed=False`) | `4` | `True` | `True` | `[107, 572]` (`0.646`) | `'の死献花台'`, `'KYODO'`, `'の市市過期間'`, `'信'` *(both CJK rows caught)* |
| `nba_wembanyama` | `crop_clean` | `crop_clean` (`passed=True`) | `4` | `False` | `True` | `[41, 523]` (`0.876`) | `'9TH EJECTION · REF FLINCHED'`, `'SNBACUP'`, `'Emirates'`, `'SEMIFINALS'` |
| `nfl_mahomes` | `crop_clean` | `crop_clean` (`passed=True`) | `3` | `False` | `True` | `[103, 720]` (`0.857`) | `'CBSSPORTS'`, `'CHI'`, `'10:43'` |
| `cfb_bignoon` | `crop_clean` | `crop_clean` (`passed=True`) | `9` | `False` | `True` | `[95, 615]` (`0.722`) | `'FOX BIG NOON'`, `'SATURDAY'`, `'3rd&17'`, `'1st'`, `'6:50'`, `'60KLAHOMA'`, `'2-1'`, `'3-0'`, `'TEXAS TECH'` *(verified visually in `r3_overlay_cfb_bignoon.jpg`)* |
| `mlb_swing` | `crop_clean` | `rejected_uncroppable` (`passed=False`) | `23` | `False` | `True` | `[66, 625]` (`0.776`) | `'SUBSCRIBED'`, backstop LED walls (`'POINTSBET'`, `'Little'`, `'Caesars'`, `'MMcLaren'`, `'HEALTH CARE'`), bottom pitcher/batter bug |
| `wwe_ref` | `reject` | `rejected` (`passed=False`) | `1` | `False` | `True` | `[64, 720]` (`0.911`) | `'hpm_434d'` *(**honest miss:** missed stylized graffiti watermark `HPM` & corner title `4. Mandy Rose`)* |
| `ufc_pereira` | `crop_clean` | `rejected_uncroppable` (`passed=False`) | `12` | `False` | `True` | `[74, 635]` (`0.779`) | `'COURTESY OF PARAMOUNT'`, octagon canvas `'LIVETRADEON Polymarket'`, `'VENUN'`, `'PEREIRA'`, `'INTERIMUFCHEAVYWEIGHTCHAMPIONSHIP'` |
| `boxing_fury` | `crop_clean` | `crop_clean` (`passed=True`) | `2` | `False` | `True` | `[68, 630]` (`0.781`) | `'$900,000 · 2 WINS IN 11 BETS'`, `'FURY ~JOSHUA'` |
| `clean_view_ctrl` (clean talk control) | `reject` | `clean_pass` (`passed=True`) | `0` | `False` | `False` | `[0, 460]` (`1.000`) | `[]` *(zero false positives)* |
| `clean_ed5s_ctrl` (clean sitcom control) | `reject` | `clean_pass` (`passed=True`) | `0` | `False` | `False` | `[0, 504]` (`1.000`) | `[]` *(zero false positives)* |

### Honest Gaps Left in `overlay_guard`
- **Aggressive strictness on baseball backstops & UFC octagon canvas (`mlb_swing`, `ufc_pereira`):** Strict `crop_clean` rejected both clips because arena backstop ads (`POINTSBET`, `Little Caesars`) and octagon canvas text (`Polymarket`, `VENUM`) sit in mid-frame `y` bands. If editors want baseball/UFC permitted under `crop_clean`, sponsor-arena zones need an explicit `arena_allowlist` mode rather than global text rejection; today `build_episode_v2.py` stays strict-by-default unless explicit `--clean-y` is passed as in our UFC/MLB action tests.
- **Stylized graffiti/cursive logos (`wwe_ref`):** Standard DBNet/CRNN OCR missed stylized font `HPM` even though it caught `@hpm_434d`.

---

## 3. Locked-Voice Audio Engine & Whisper ASR Gate (`audio_engine.py`, `gates.py`)

Round 2 tested Kokoro TTS and used `tiny.en` Whisper with hyphen mismatches (`fifty-seven-yard` vs `57-yard`), making audio validation circular on synthetic voices.

### Fixes Shipped
1. **Kokoro Deleted Permanently (`audio_engine.py`):** `synthesize_tts_line()` accepts `/opt/hatch/bin/tts` (locked Avocado/Hatch voice IDs: `Melody` `avocado_v2:melody` @105, `Melody-GC` @92, `Marty` `avocado_v2:vd2_warm_storybook` @85) or an explicit pre-rendered locked-voice WAV. Otherwise it **raises `RuntimeError`** (`kokoro_fallback_blocked: true`).
2. **FFmpeg `alimiter` Gain Bug Fixed (`audio_engine.py`):** Default `alimiter=limit=0.84` runs with `level=enabled` (auto-gain), pushing `-14.0 LUFS` tracks up to `-12.6 LUFS` (`TP=+0.1`). Adding `:level=disabled` plus a post-encode `ebur128` trim loop locks integrated loudness to within `<= 0.1 LU` of target (gate tightened from `1.0 LU` to `0.6 LU` in `gates.py`, verified at `0.4 LU`).
3. **Whisper `base.en` + Number Normalization (`gates.py`):** `check_master_integrity()` defaults to `faster-whisper` `base.en` (`cpu`, `int8`, `min_asr_recall=0.90`). `compute_asr_recall()` canonicalizes spelled numbers (`forty-nine` <-> `49`, `twenty-seven` <-> `27`, `57-yard` <-> `57 yard`) without relaxing proper nouns (`Kotter`, `Manero`, `Bousum`).

### Measured Real Locked-Voice Benchmark (`engine-v2/proof/r3_locked_voice_audio_report.json`)

Tested against real YouTube audio from live production episodes (`gh01` Marty solo, `ep75` Melody solo, `recap_v2` Melody+Marty co-host):

| Track (`engine-v2/proof/r3_locked_voice_audio_report.json`) | Voice Spec | Target LUFS | Raw Input LUFS / TP `[measured]` | Post-Loudnorm LUFS / TP `[measured]` | `0.4 LU` Gate `[measured]` | `base.en` ASR Recall `[measured]` | Missed Tokens `[measured]` |
|---|---|---:|---|---|---:|---:|---|
| `gh01_marty_solo` | `Marty` (`avocado_v2:vd2_warm_storybook`, `~85`) | `-14.0` | `-14.2 LUFS` / `-1.4 dBFS` | `-14.0 LUFS` / `-1.4 dBFS` | `PASS` | `0.939` (`62/66`) | `#237000000` (`$237M` compound), `#40000000`, `kotter` ("cotter"), `manero` ("Monero") |
| `ep75_melody_solo` | `Melody` (`avocado_v2:melody`, `105`) | `-14.0` | `-15.0 LUFS` / `-0.2 dBFS` | `-14.0 LUFS` / `-1.4 dBFS` | `PASS` | `0.920` (`80/87`) | `#726`, `bousum`, `casey`, `listen`, `roar`, `sang`, `second` *(crowd cheer overlap under nat-sound beat)* |
| `recap_v2_cohost` | `Melody 100 + Marty 95` (`-16.0 LUFS` spec) | `-16.0` | `-16.2 LUFS` / `-2.8 dBFS` | `-16.0 LUFS` / `-2.7 dBFS` | `PASS` | `null` | *(multi-speaker recap verified for mix & LUFS; ASR skipped because prompt expects single-script alignment)* |
| Fallback probe | Missing Hatch CLI + no WAV | — | — | — | `BLOCKED` (`RuntimeError`) | — | `"Locked Hatch TTS (/opt/hatch/bin/tts) unavailable and no explicit locked-voice WAV supplied. Fallback voices (Kokoro/generic TTS) are banned per Dec 13 adjudication."` |

---

## 4. Automated Test Verification (`engine-v2/test_gates.py`)

Re-run clean via `uv` (`PYTHONDONTWRITEBYTECODE=1`, OpenCV 4.14 pinned) after all code & proof edits:

```bash
PYTHONDONTWRITEBYTECODE=1 uv run \
  --with "opencv-python-headless<5" --with "opencv-python<5" \
  --with "numpy<2.3" --with pillow --with scipy \
  --with rapidocr-onnxruntime --with faster-whisper \
  python3 engine-v2/test_gates.py
```

- **Measured result:** **`all_gate_suites_passed: true`**, **`gates_tested: 12`** (`exit 0`):
  1. `title_name_first`: `PASS` (6 cases: catches `He Runs Nvidia...`, `He Named The Day...`, `He Venmo Requested...`, `A Man Waited...`)
  2. `caption_cps`: `PASS` (5 cases: enforces `GH <=15 CPS`, `GC <=17 CPS`, `AiD <=2 lines`)
  3. `clean_source_overlay_guard`: `PASS` (4 cases: `gc_ep1` `4` CJK+KYODO hits, `nba_emirates` `crop_clean [41, 523]`, `dirty_recap_vid`, `clean_view_2face` `0` hits)
  4. `length`: `PASS` (`4.0s` pass, `59.5s > 58.5s` fail)
  5. `loudness`: `PASS` (`-14.0` & `-16.0 LUFS` within `0.4 LU`, silence `-70.0 LUFS` fail)
  6. `locked_voice_no_fallback`: `PASS` (`blocked: true`)
  7. `acoustic_promise`: `PASS` (`-13.29 dBFS` pass, `-120.0 dBFS` fail, missing window fail)
  8. `master_integrity`: `PASS` (`1080x1920` pass, `720x1280` fail)
  9. `asr_normalization`: `PASS` (`1.0` on number-normalized string vs `0.0` on wrong script)
  10. `action_referee_filter`: `PASS` (`DETECT_wwe_striped_ref` `score=0.877`, `IGNORE_red_wrestler` `score=0.0`)
  11. `promised_visual`: `PASS` (`clean_fullbleed` pass; `clip_letterbox_ov` fails all 4 checks including `output_overlay_hits=1`)
  12. `unique_shots`: `PASS` (duplicate windows & `12`-frame freeze rejected)

---

## 5. Mechanical Pilot A/B Protocol for Moth (3 Channels, Zero Guesswork)

Because engine improvements mean nothing if viewers do not hold longer, Moth runs a controlled **3-episode side-by-side pilot** (1 real episode per channel built by both the current production builder and `engine-v2/build_episode_v2.py`), holding topic, locked Hatch voice track, script, and publish window constant cleanly (or alternating upload slot `12:00 PM ET` vs `6:00 PM ET` on contiguous topic pairs over 6 days if duplicate uploads on the same channel aren't allowed).

### Exact Side-by-Side Execution Steps
1. **Select 1 matched topic pair per channel (`3` pairs = `6` Shorts total `[target]`):**
   - **AiDiariesDaily:** 1 horizontal sports action clip with scorebug (`>=1` referee on screen). Control = legacy builder; Treatment = `build_episode_v2.py --framing-mode action_track --overlay-policy crop_clean --subject-anchor ...`.
   - **Group Chat Replay:** 1 viral consumer/talk clip (`2–3` faces or screenshot proof). Treatment enforces `<=17 CPS` captions + `overlay_guard` `0` leaked CJK/TikTok bugs.
   - **Golden Hour Rewind:** 1 pre-1989 still/archival visual episode (`0%` music in locked `Marty` mix). Treatment enforces `<=15 CPS` `1.7x` pill captions + `-14.0 LUFS` `level=disabled` loudnorm.
2. **Pre-Publish Gate Checklist (must be `12/12` `PASS` before scheduling):**
   - `master_integrity`: `1080x1920`, `av_diff <= 0.05s`, `base.en` ASR recall `>= 0.90`.
   - `loudness`: `-14.0 ± 0.4 LUFS` (solo) / `-16.0 ± 0.4 LUFS` (co-host), `TP <= -1.0 dBFS`.
   - `output_overlay_hits == 0` on rendered proof frame (override logged only for verified field paint).
   - Manual 1-frame check (Cherie/Brad `<10s` per episode): confirm `r3_action_*` proof shows named athlete, not referee.

### Ship / Kill Thresholds (`72h` post-publish `[target]`)
| Metric | Pass / Ship Engine V3 Threshold `[target]` | Kill / Rollback Threshold `[target]` |
|---|---|---|
| **Production Build & QC Time** | Zero leaked CJK/scorebug framing complaints from Brad (`0` rejects out of `3`) | `>1` episode requires manual re-edit after `build_episode_v2.py` passes gates |
| **3-Second Swipe-Away / Stayed-to-Watch (YT)** | Treatment `>= +3 percentage points` higher Stayed-to-Watch than paired control `[target]` | Treatment `< -3 pp` worse across `>= 2/3` channels |
| **Average Percentage Viewed (APV)** | Treatment `>= 75%` APV or `>= paired control` | Treatment `< control - 5 pp` on `>= 2/3` channels |
| **Human Effort per Episode** | `<= 1` anchor click (`--subject-anchor`) per sports action clip; `<= 2 min` QC | Anchor picking takes `> 5 min` or fails to hold subject through cut |

---

## [Cherie decision]
- `[Cherie decision]` Adopt `overlay_guard.py` (3-pass multi-scale + `crop_clean`) AND `audio_engine.py` (`level=disabled` `-14.0/-16.0 LUFS` + hard Kokoro removal + Whisper `base.en >= 0.90`) immediately in Moth's builder? (**Adopt** / Reject — highest leverage: fixes `gc_ep1` CJK leak and acoustic drift with zero extra production time)
- `[Cherie decision]` Authorize Moth's 3-pair Pilot A/B test on live channels with strict `0` manual-edit & `>= +3 pp Stayed-to-Watch` ship gate? (**Adopt** / Reject)
- `[Cherie decision]` Keep `smart_frame_v2.py` strict-default on arena text (requiring explicit `--clean-y` override for MLB backstops & UFC octagon canvas ads) or add an `arena_allowlist` flag in V3.1? (**Strict default for now** / Add `arena_allowlist`)
- `[Cherie decision]` Require 1-click `--subject-anchor x,y --anchor-time T` from Brad/Moth on Boxing/MMA clips where referees wear solid-color shirts instead of monochrome stripes? (**Adopt** / Reject)
