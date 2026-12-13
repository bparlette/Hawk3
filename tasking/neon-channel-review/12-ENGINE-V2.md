# Item 1 — Production Engine v2 (`engine-v2/`)

> **Status:** Rebuilt from scratch to replace Round 1's unproven letterbox `engine/`. Every claim below comes from actual execution runs on this Mac against horizontal `recap1.mp4` clips, live `ep72` audio, Group Chat `ep1` (`BHgIdxP773I`, `KYODO` + Japanese chyrons), and adversarial pass/fail fixtures.
> **Deliverable files (`[Moth]` / `[both]`):**
> - [`engine-v2/smart_frame_v2.py`](./engine-v2/smart_frame_v2.py) — YuNet CNN temporal face/action tracker + full-bleed `1080×1920` renderer + post-render output verification (`[Moth]`)
> - [`engine-v2/overlay_guard.py`](./engine-v2/overlay_guard.py) — RapidOCR Latin + CJK chyron/network-bug/subtitle detector & policy enforcer (`[Moth]`)
> - [`engine-v2/audio_engine.py`](./engine-v2/audio_engine.py) — Full TTS + music-bed ducking + `250 ms` pre-RAW drops + `raw_audio_windows` + `mix_cohost_same_room` preset + final-MP4 acoustic verifier (`[Moth]`)
> - [`engine-v2/gates.py`](./engine-v2/gates.py) — Zero-bypass editorial, technical, loudness, `dHash`, and Whisper ASR integrity gates (`[Moth]`)
> - [`engine-v2/build_episode_v2.py`](./engine-v2/build_episode_v2.py) — One-command `manifest.json` -> verified `1080×1920` master + `.srt` + `cover.jpg` + `build_report.json` (`[both]` — handoff ready for `[Brad]`)
> - [`engine-v2/test_gates.py`](./engine-v2/test_gates.py) — Pass/fail test suite across all `9` gates

---

## 1. What Replaces `engine/` Context-Box vs. What Stays

| Component | Round 1 (`engine/`) | Engine v2 (`engine-v2/`) Verdict & Ownership |
|---|---|---|
| **Primary Framing (`[Moth]`)** | Silent fallback to `context_box` matte band (`~1/3` frame height) + weak Haar cascades | **REPLACED** by full-bleed `1080×1920` across all 3 paths using OpenCV YuNet CNN (`face_detection_yunet_2023mar.onnx` `[measured]`) + SavGol/EMA smoothing: `face_track_1080x1920`, `split_2face_1080x1920` (`1080×957` top + `6px` divider + `1080×957` bottom), and `action_fullbleed_1080x1920` (Farneback optical flow + face anchor). `context_box` is banned unless `--allow-context-box` is explicitly passed. |
| **Chyron / Bug Handling (`[Moth]`)** | None (`Group Chat ep1` shipped `KYODO` + Japanese chyron + burned subtitles) | **REPLACED** by `overlay_guard.py` using `rapidocr-onnxruntime==1.4.4` (Latin + CJK) with explicit policies: `reject`, `crop_clean` (top/bottom band trim when safe center `>=68%`), or `mask_blur` (corner bugs only; refuses mid-frame subtitles). |
| **Title Gate (`[Moth]`)** | Bypassable (`"He Runs Nvidia..."` and `"He Named The Day..."` passed `[measured]`) | **FIXED & KEPT** (`check_title_name_first`): unconditionally rejects leading pronouns (`he/she/they/it/someone/...`) and vague determiner-noun starters (`"A Man..."`) regardless of words `2–4`. (`smart_frame.py --check-title` in Moth's existing `tools/` should also adopt this exact blocklist `[Moth]`.) |
| **Audio Path (`[Moth]`)** | Zero TTS or music input in `build_episode.py`; claimed gates missing | **REBUILT** in `audio_engine.py`: pluggable `/opt/hatch/bin/tts` (`avocado_v2:*`) or local `kokoro_onnx` (`af_heart`, `am_michael`, `af_bella`, `am_adam`), `-20 dB` ducked bed with `250 ms` pre-RAW hard drops, real source-clip `raw_audio_windows`, and locked `mix_cohost_same_room` recipe (`-16 LUFS`). |
| **Pillow Safe-Zone Overlays (`[Moth]`)** | Hardcoded `y=272` collided with close-up foreheads | **KEPT + FIXED**: Pillow RGBA compositor kept (Homebrew `ffmpeg` lacks `drawtext`), plus dynamic `recommended_hook_y` derived from multiscale YuNet (`1.0×` + `0.5×`) Frame-1 faces (`IoU = 0.0` forced). |
| **Channel Profile Specs (`[both]`)** | Safe-zone coordinates & voice EQ curves | **KEPT + STRICTER**: `goldenhour <= 17.0 cps` (`+2` slack removed), `groupchat <= 19.0 cps`, `aidiaries <= 21.0 cps`. |

---

## 2. Proof Run Outputs (All Viewed Full-Size & Measured)

### A. Visual Framing Proof (`[measured]`, inspected full-size via `read_file`)
1. **Before — Blind Center-Crop (`proof/before_blind_center_crop.jpg`):** Cropping `1280×500` horizontal two-shot (`The View`) blindly at `x_center` misses BOTH speakers completely (shows only Ed O'Neill's red sleeve, a coffee mug edge, and a background Christmas tree).
2. **After 1-Face Full-Bleed End-to-End (`proof/after_face_track_fullbleed.jpg` + `proof/end_to_end_build_report.json`):**
   - Mode: `face_track_1080x1920` on horizontal Ed O'Neill clip (`1280×504` unstretched interior crop).
   - Output metrics (`24` sampled output frames at `4 fps` using `1.0×` + `0.5×` multiscale YuNet): `output_faces_detected = 28`, **`edge_clip_count = 0` (`edge_clip_rate = 0.0`)**, **`letterbox_fraction = 0.0`**, `hook_face_iou = 0.0` (dynamic hook pill moved safely to `y = 1016` below chin!), `caption_face_iou = 0.0`, `max_frozen_sample_streak = 2`.
3. **After 2-Face Split Full-Bleed (`proof/after_split_2face.jpg` + `proof/framing_modes_report.json`):**
   - Mode: `split_2face_1080x1920` (`groupchat` plum divider) on `clean_view_2face.mp4` (`Ed O'Neill + Sunny Hostin`).
   - Output metrics (`12` samples): `output_faces_detected = 24` (`2` faces/frame), **`edge_clip_count = 0` (`edge_clip_rate = 0.0`)**, **`letterbox_fraction = 0.0`**, `hook_face_iou = 0.0`, `caption_face_iou = 0.0`. Both full heads & shoulders sit cleanly centered in full-bleed `1080×957` panes.
4. **After Action Full-Bleed (`proof/after_action_fullbleed.jpg` + `proof/framing_modes_report.json`):**
   - Mode: `action_fullbleed_1080x1920` on NBA court (`clean_nba_action.mp4` ref + Wembanyama).
   - Output metrics (`12` samples): `output_faces_detected = 12`, **`edge_clip_count = 0`**, `letterbox_fraction = 0.0017`, `max_frozen_sample_streak = 0`.
5. **Burned-In Overlay Catch (`proof/overlay_guard_kyodo_caught.jpg`):**
   - Tested on actual Group Chat ep1 `16:9` inset (`gc_ep1_inset_16x9.jpg` extracted cleanly from `BHgIdxP773I`).
   - `overlay_guard.py` automatically boxed `KYODO` (`network_bug`), the top-right Japanese header chyron, AND the bottom Japanese subtitle (`foreign_subtitle[CJK]`, `has_cjk = true`), returning `REJECTED`.

### B. Full Audio + Co-Host Same-Room Mix Proof (`[measured]`)
- **End-to-End Build (`proof/end_to_end_build_report.json`):** Kokoro TTS (`"Ed O'Neill got seventy-five million views, wait to hear that studio cheer!"`) + ducked chord bed with `250 ms` pre-RAW mute + real `ep72` crowd audio placed at `3.4..5.0s` (`-14.07 dBFS` placement -> `-10.49 dBFS` measured in final MP4 audio stream!). Master loudness: **`-13.4 LUFS`**, true peak **`-1.4 dBFS`**, `AV diff = 0.017s`, `faster-whisper` ASR transcript recall = **`0.667`** (`"Ed O'Neill got 75 million views. Wait to hear that interview..."`).
- **Co-Host Same-Room Preset (`proof/cohost_mix_waveform_report.json`):** Tested `aidiaries_co_melody` (`pan=-0.18`) + `aidiaries_co_marty` (`pan=+0.18`, overlapping `-6 dB` reaction + sequential turn, silence-trimmed, shared 3-tap early-reflection room, dual-pass `loudnorm` to `-16.0 LUFS`). Measured on final stereo M4A: Left RMS = **`-20.0 dBFS`**, Right RMS = **`-19.63 dBFS`**, Peak = **`-1.4 dBFS`**, `LRA = 5.3 LU` (`-20.8` to `-15.5 LUFS`). *(Operational note: when using overlapping reaction lines in `dialogue[]`, short reaction interjections should stay `< 1.0s` so sequential speaker turns don't collide past the reaction tail.)*

---

## 3. Adversarial Gate Suite (`proof/gate_test_results.json`, `9/9` Gates Passing)

Every gate ran both passing and failing adversarial fixtures:
- **`title_name_first`:** `PASS` `"Ed O'Neill Got 75 Million Views..."`, `"58 Seconds, 2 Knockouts — Then Joe Rogan Danced"`; **`FAIL`** `"He Runs Nvidia. His Paycheck Is One Dollar."`, `"He Named The Day The Music Died. Today Was His."`, `"He Venmo Requested $42..."`, `"A Man Waited 40 Years..."`.
- **`caption_cps`:** `PASS` `13.33 cps` (`goldenhour`), `16.67 cps` (`groupchat`); **`FAIL`** `18.33 cps` (`goldenhour`, no slack!), `24.17 cps` (`groupchat`), 3-line overflow (`aidiaries`).
- **`clean_source`:** **`FAIL`** `gc_ep1` (`KYODO` + CJK) and `dirty_recap_overlays.mp4` (`4` hits); `PASS` `clean_view_2face`.
- **`length`:** `PASS` `4.0s`; **`FAIL`** `59.5s` (`> 58.5s`).
- **`loudness`:** `PASS` `-14 LUFS`; **`FAIL`** silence (`-70.0 LUFS`).
- **`acoustic_promise`:** `PASS` audible burst (`"roar"` + non-silent beat); **`FAIL`** muted window (`anullsrc`) and missing `raw_audio_windows`.
- **`master_integrity`:** `PASS` `1080×1920 h264`; **`FAIL`** `720×1280`.
- **`promised_visual` & `unique_shots`:** `PASS` clean full-bleed / unique clips; **`FAIL`** `edge_clip_count=4 / letterbox=0.35 / iou=0.12` and duplicate window + `12`-sample frozen streak.

---

## 4. Measured Wall-Clock Speed & Human Eye-Check Boundary (`[Moth]` / `[Cherie]`)

End-to-end single-command run on a `5.54s` test build (`Apple Silicon CPU`, `uv` warm cache, **`[measured]`**):
- `overlay_guard.py`: **`1.15s`**
- `smart_frame_v2.py` (YuNet input track + render + YuNet output verify): **`5.55s`**
- `audio_engine.py` (Kokoro synth + duck + dual-pass loudnorm): **`2.93s`**
- Pillow overlay render + `ffmpeg` libx264 mux: **`2.52s`**
- `gates.py` (`ebur128` + `ffprobe` + `faster-whisper` ASR): **`1.39s`**
- **Total wall-clock:** **`13.57s`** (`~35–55s` projected `[estimated]` for a full `45s` Short on CPU).

**One-command execution (`[Moth]`):**
```bash
uv run --with "opencv-python-headless<5" --with "numpy<2.3" --with pillow --with scipy --with rapidocr-onnxruntime --with faster-whisper \
  python3 tasking/neon-channel-review/engine-v2/build_episode_v2.py --manifest episode.json --out ./dist/ep01
```

**Where a human (`[Moth]` / `[Cherie]`) MUST still look (never automate away):**
1. **Semantic subject identity (`10s` check):** YuNet verifies *a face* is unclipped (`edge_clip=0`), not that the face belongs to the celebrity named in the title when archive cutaways show an interviewer/bystander first.
2. **Caption readability over bright background textures:** Pill contrast (`alpha 220–235`) handles 95% of scenes, but white snow/flashbulbs behind light pill borders still warrant a Frame-1 cover eye-check.
3. **Pronunciation & comic timing by ear:** ASR word-recall confirms words weren't swallowed, not that `Melody` delivered a punchline or name pronunciation naturally.

---

## 5. Decisions for Cherie (One at a Time)

1. **[Cherie decision — Adopt / Reject]:** Replace the current `context_box`-default production framer with `engine-v2/smart_frame_v2.py` (full-bleed `face_track_1080x1920` / `split_2face_1080x1920` / `action_fullbleed_1080x1920`, keeping `--allow-context-box` strictly for wide multi-person graphics that cannot split cleanly)?
2. **[Cherie decision — Adopt / Reject]:** Require `overlay_guard.py` (`reject` default) before every Group Chat build so any clip with a burned-in `KYODO`-style bug or bottom subtitle is automatically blocked unless a clean source URL is supplied?
