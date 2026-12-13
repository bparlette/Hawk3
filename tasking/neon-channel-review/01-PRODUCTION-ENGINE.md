# Item 1 — One-Command Production Engine & Working Proof

> **Deliverables in Repo:**
> - [`engine/smart_frame.py`](./engine/smart_frame.py) — Safe-zone face-tracked + Context-Box + 2-Face Split framer (`1080×1920`, `[Moth]`)
> - [`engine/build_episode.py`](./engine/build_episode.py) — End-to-end gated orchestrator (`manifest -> smart_frame -> Pillow safe-zone overlays -> FFmpeg mastering -> ffprobe -> Brad handoff.json`, `[Moth]` + `[Brad]` handoff)
> - [`engine/proof/before_blind_center_crop.jpg`](./engine/proof/before_blind_center_crop.jpg), [`engine/proof/after_3profiles_proof.jpg`](./engine/proof/after_3profiles_proof.jpg), [`engine/proof/framing_report.json`](./engine/proof/framing_report.json)

---

## 1. Architecture: Trend In -> Gated Master + Handoff Out

1. **Pre-Build Hard Gates (`validate_manifest()` — `[Moth]`):**
   - **Length Gate:** Hard-blocks `> 58.5s` on YouTube exports (prevents `>60s` Content ID global blocks like `ep53`).
   - **No Vague `"He/She"` Opener Gate:** Rejects titles beginning with `He / She / They / This` unless a famous capitalized proper noun sits inside Words 1–4 (kills the `5×–20×` pronoun tax verified in Item 3).
   - **Dedupe & Mute Gate:** Asserts unique `(url, start, end)` clip windows per episode and forces `volume=0` on all source tracks outside explicitly tagged `[RAW_AUDIO]` segments.
   - **Acoustic Promise Gate:** Regex `listen to|hear that|crowd|roar|scream|clap|cheer|boo` aborts build unless matched `[RAW_AUDIO]` exists (`ep72` fix).
   - **2-Line Caption Ceiling:** Hard-fails if any caption wraps to `3+` lines at the locked profile font size (`max_chars: 26/24/20`; actually caught and blocked a 3-line overflow during our own test run!).
2. **Smart Framing (`smart_frame.py` — `[Moth]`):**
   - Replaces `tools/yt-clip/clip_vertical.sh` blind `crop=ih*9/16:ih` (which discarded `68.4%` of horizontal width).
   - Samples `2 fps` via OpenCV YuNet/Haar frontal + profile cascades with EMA-smoothed panning (`<= 60–70 px/s`).
   - **Single subject fitting safe margins (`>= 86 / 120 / 108px`) & upscale limit (`<= 1.55 / 1.15 / 1.25x`)** -> dynamic smooth `face_track` crop.
   - **Two-shot / wide text / `<960p` Group Chat source** -> automatically switches to **`context_box`** (`1080px` wide intact frame inside `y = 400..1080` over a clean matte channel canvas, eliminating the orphaned black-bar-over-bottom-blur stack!) or **`split_2face`** (`--two-shot split`).
3. **Pillow Safe-Zone Overlays (`[Moth]`):**
   - **Frame-1 Hook Pill (`0.0–1.8s`):** Locked inside `y = 255..365` with runtime **`IoU(hook_box, detected_face_box) == 0.0`** assertion.
   - **Captions (`y = 1140..1310`, `x = 60..900`):** Sits strictly ABOVE YouTube Shorts bottom chrome (`y = 1360`) and CLEAR of Right Action Rail (`x = 910..1080`), never jumping sizes.
   - **Golden Hour Profile:** Enforces `62px` yellow `#FFD84D` on `85%` charcoal box (`max 20 chars/line`, `<=17 chars/sec`) + `-3 dB` high-shelf `>= 6.5 kHz`.
4. **Zero-Ambiguity Output & Brad Handoff (`[both]`):** Outputs verified `<ep>_<profile>.mp4`, `cover.jpg` (`t = 0.04s`), `framing_report.json`, and `handoff.json` (`idempotency_key`, platforms, clean metadata) ready for `upload_yt.py` (`[Moth]`) and `Meta/TikTok` cross-posting (`[Brad]`).

---

## 2. Verified Live Run Proof (`Recap #1` Landscape Source Segment)

Executed both pipelines directly via `uv run` on a `1280×720` landscape segment (`t = 98..104s` of `/tmp/neon_inspect/videos/recap1.mp4`, containing Ed O'Neill + daughter two-shot and couch scene) across all 3 channel profiles (`[VERIFIED]`):

* **BEFORE (`before_blind_center_crop.jpg`):** Blind center-crop bisects daughter Claire's right eye/cheek on frame edge (`t = 0.1s, 1.5s, 4.8s`), clips Ed's arms on couch (`t = 3.2s`), leaves orphaned bottom blur strip below black box, and overlays text over subject.
* **AFTER (`after_3profiles_proof.jpg` & `framing_report.json`):**
  - `aidiaries`: `mode = "context_box"`, **`edge_clip_violations = 0`**, `hook_box = [226, 272, 628, 83]`, `IoU(hook, face) = 0.0`.
  - `groupchat`: `mode = "context_box"`, **`edge_clip_violations = 0`**, warm `#24141D` matte canvas + `#FAF4EC` pill (`IoU(hook, face) = 0.0`), `threads` added automatically to `brad_crosspost.platforms`.
  - `goldenhour`: `mode = "context_box"`, **`edge_clip_violations = 0`**, walnut `#1F1714` matte + `62px` gold-on-charcoal high-contrast captions (`IoU(hook, face) = 0.0`).

### Production Command (`[Moth]`)
```bash
uv run --with "opencv-python-headless<5" --with pillow --with "numpy<2.3" \
  python3 tasking/neon-channel-review/engine/build_episode.py \
  --profile groupchat --manifest ep001.json --raw-clip raw.mp4 --out dist/ep001
```
