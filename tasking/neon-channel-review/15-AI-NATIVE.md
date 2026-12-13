# Item 4 — AI-Native Production Audit (`6` Levers: Brutal Adopt / Reject)

> **Core Thesis:** "AI-native" does **NOT** mean turning channels into generic synthetic slop (`HeyGen talking heads` or fabricated history photos — viewers spot and swipe away in `<0.6s`, and YouTube's synthetic/reused-content systems punish low-effort repetition). It means using deterministic automation + zero-marginal-cost synthesis to deliver **speed, precision, surface-native packaging, and lossless cross-platform uniqueness** that manual solo creators cannot match.
> **Evidence Labels:** Observed baseline metrics (`6/13` non-dup IG zero-views, `164.5 WPM` Melody, `1.84s` Trend Oracle run, `13.57s` Engine v2 build) are **`[measured]`**; cost models and retention/conversion lift expectations are **`[modeled]`**.
> **Execution Tags:** **`[Moth]`**, **`[Brad]`**, **`[both]`**, **`[Cherie decision]`**.

---

## 1. Lever-by-Lever Adjudication (`All 6 Audited`)

| # | AI-Native Lever | Verdict | Honest Reasoning (Audience Trust × YPP Policy × ROI) | Accept Prompts / Wk |
| :---: | :--- | :---: | :--- | :---: |
| **1** | **Per-Surface & A/B Hook Variants (`Loop / Ending / Frame-1 Cut`)** | **ADOPT NOW** | Producing `3` tailored variants from `1` JSON manifest (YouTube loop + `Related Video` verbal cue, TikTok/IG loop sans YouTube refs, Facebook ending question) costs **~2 seconds CPU** (`[modeled]`) and directly targets `Viewed-vs-Swiped` without multi-language dilution (`Spanish mirror DEAD`). Also enables clean 2-thumbnail/Frame-1 A/B splits via IG Trial Reels & YT Test & Compare. | **`0`** `[Moth]` |
| **2** | **Sub-2-Hour Trend-to-Publish Pipeline (`Oracle -> Engine v2`)** | **ADOPT NOW** | Manual editors take `6–24h` to script, voice, crop, caption, and export. `trend_oracle_v2` runs in `1.84s` `[measured]` and `build_episode_v2` renders + runs all quality gates in `13.57s` `[measured]`. Pairing `30-min` pre-slot oracle polling with deterministic clip sourcing captures **pre-peak search/suggested velocity**—ONLY because `gates.py` blocks rushed errors like `ep72`'s missing knockout/audio. | **`0–1`** *(high-velocity breaking alerts only)* `[both]` |
| **3** | **Unique Binary & Perceptual Remuxing (`Solving IG 0-View Suppression`)** | **ADOPT NOW** | Measured `aidiaries-stats` data shows **`6/13` non-dup Reels (`ep71`, `ep65`, `ep64`, `ep62`, `ep60`, `ep72`) + `1/1` dup (`ep53 Dec 11`) = `0` views on Instagram `[measured]`**. Cross-posting identical `.mp4` hashes across Meta/TT triggers perceptual fingerprint suppression. Generating surface-distinct CRF, subtle grain/vignette seed, `±1.5%` crop/pitch micro-variation, and native `1%` IG sound attachment costs `$0` compute and requires zero creative rework. | **`0`** `[both]` |
| **4** | **Synthetic Visual B-Roll / Illustrated Diagrams** | **CONDITIONAL ADOPT** *(Diagrams & Print Vector Only)* | **STRICT BAN on photorealistic AI history/celebrity fakes.** Generating fake "1974 archival photos" or celebrity faces violates audience trust on `Golden Hour 55–75`, risks YPP synthetic/misleading-context flags, and invites Right-of-Publicity disputes. **Allowed ONLY:** crisp stylized diagrams (`Format #02 $1 vs $100K blueprints`, `Format #12 vector receipts`) clearly badged `"ILLUSTRATION"` when real stills aren't available cleanly. | **`0`** `[Moth]` |
| **5** | **Comment-to-Episode Memory Harvest & Auto-Replies** | **SPLIT VERDICT** *(Adopt Batch Digest; **REJECT Live Auto-Reply Bots**)* | Mining verified top comments weekly (`"Viewer in Ohio remembered..."`) powers **Sunday Recaps** & **`Format #15`** cleanly at `$0` SaaS cost. **KILL live LLM auto-reply bots:** anonymous accounts spamming AI replies trigger platform spam throttling and break our locked `"one short sentence, zero emojis, human tone"` comment rule. | **`0`** `[both]` |
| **6** | **AI Talking Avatar / Digital Twin (`HeyGen / Synthesia`)** | **REJECT PERMANENTLY** | Fails all 3 demographics: uncanny-valley avatars drop `0–2s` hold on `Men 35–54` & `Women 25–44`, contradict Cherie's anonymous studio-desk decision, add `$30–$120/mo` recurring SaaS cost, and dilute genuine archival/event visuals (`the real subject face in Frame 1 is the hook`). | **`N/A`** *(Killed)* |

---

## 2. Implementation Specs for Surviving Levers (`#1, #2, #3, #4-Diagrams, #5-Harvest`)

### Survivor #1 — Manifest-Driven Surface & Hook Variant Generator (`[Moth]`)
* **Architecture Sketch:** Extend `engine-v2/build_episode_v2.py` to accept `--surface-bundle`:
  1. Render `core_story` once (`0.0s` -> `beat N-1`, silent trailing `0.25s`).
  2. Stitch **3 lightweight tail segments (`~3.5s` each)**:
     - `tail_yt`: spoken `"Related Video"` / Sunday Recap bridge + seamless Loop word handoff (`<= 58.5s` total).
     - `tail_fb`: explicit comment question (`DoYouRemember` / rule debate) tuned for FB React/Comment ranker (`>= 2.76` C/1k target `[measured]`).
     - `tail_ig_tt`: crisp neutral Loop handoff (zero `"check YT bio"` friction so TikTok/IG completion holds).
  3. Generate **Hook Variant `H1` vs `H2`** (two distinct `0.0–2.0s` Frame-1 crops/wording pills from the same audio base) for IG **Trial Reels** & YT Studio **Test & Compare** (for long-form thumbs).
* **Marginal Cost per Episode (`[modeled]`):** **`~$0.00`** compute (`ffmpeg` local concat + local TTS tail synthesis; API TTS `<= 15` tail words = `<$0.01`).
* **First Test & Kill Metric (`Dec 14–21`, `5` Episodes):** Ship `tail_fb` + `tail_ig_tt` + `tail_yt` on `5` consecutive episodes `[both]`. **Pass** if average `IG non-zero views` jumps from `7/13 (53.8%)` `[measured]` to `>= 90%` (`9/10`) and FB comments/1k rises `>= 25%` vs `ep63–72` baseline (`0.00–2.08` `[measured]`). **Kill extra variants** if per-surface tailoring drops `APV` or adds `> 5` min failure triage/episode.

### Survivor #2 — Sub-2-Hour `Oracle -> Engine v2` Fast-Track (`[both]`)
* **Architecture Sketch:**
  1. Cron polls `trend_oracle_v2.py` `30` min before locked slots (`6:30a`, `11:30a`, `4:30p`, `7:45p`, `10:15p` Sun NFL) -> emits JSON alert whenever any single-source score crosses `calibrated threshold` (`AiD >= 54.0`, `GC >= 52.0`, `GH >= 48.0` `[measured backtest]`).
  2. Fact-verified script generator fills `engine-v2` JSON manifest + HTTP-verified clip timestamps + `gates.check_title_name_first`.
  3. `build_episode_v2.py` runs **all blocking mechanical gates automatically** (`no black bars`, `face_clip_rate == 0`, `overlay_iou == 0`, `C/K/J OCR == 0`, `beat_visual_alignment >= 0.90`, `ASR WER <= 25%`, `-14 LUFS`, `<= 58.5s`) before queuing `[Moth]` YT upload + `[Brad]` handoff packet.
* **Marginal Cost per Episode (`[modeled]`):** **`$0.02 – $0.08`** LLM drafting/fact-check tokens + `$0` local compute (`~15–20s` wall time measured on Mac Studio/Apple Silicon).
* **First Test & Kill Metric (`Week 1`):** Track `publish_timestamp - oracle_trigger_timestamp` across `10` trending slots. **Pass** if median end-to-end latency **`<= 90 minutes`** AND **zero** broken-gate episodes (`0` `ep72`-style missing clips). **Slow down to 3h window** if rush errors slip past manual review (`>1` factual correction/week).

### Survivor #3 — Deterministic Per-Surface Hash & Audio Uniqueness (`[both]`)
* **Architecture Sketch (Targeting IG `0`-View Problem):**
  * Replace raw file copying between surfaces with deterministic `encode_surface_variant(src, surface_id)`:
    - Unique `H.264` CRF step (`18` YT, `19` TT, `20` FB, `21` IG) + unique `gop`/`keyint` + subtle imperceptible `1–2%` luma noise (`noise=alls=1:allf=t`) and deterministic `1.015x` micro-zoom variation (`smart_frame_v2` safe margin checked so `0` face edges clip!).
    - Strips ALL source container metadata (`-map_metadata -1`) and sets unique per-platform creation timestamps.
    - On **Instagram ONLY**, Brad's Muse pairs with `1%` licensed IG Reels library audio + spaces uploads `>= 4 hours` apart (`max 2/day` initially until IG `0`-view streak ends!).
* **Marginal Cost:** **`$0.00`** (`local ffmpeg`).
* **First Test & Kill Metric (`Next 10 IG Uploads`):** Compare `10` new unique-hash IG uploads (`1%` native IG audio + `<=2/day`) directly against the `Dec 12–13` baseline (`6/13` non-dup = `0` views `[measured]`). **Pass** if **`<= 1/10` posts have `0` views after `24h`**. If still `>= 3/10` hit `0` views -> account trust/warm-up issue confirmed (`pause IG automated API posts & test manual native Trial Reel upload for 7d` `[Brad]`).

### Survivor #4 — Vector Blueprint & Diagram Generator (`Conditional Only` — `[Moth]`)
* **Architecture Sketch:** Pure Python/PIL/SVG or Playwright-HTML crisp vector card generator producing **`Format #02` Cost Cards, `Format #06` Ballot Meters, `Format #07` Ingredient Tables, `Format #12` Vintage Receipts** cleanly scaled to safe zones (`overlay_guard`-verified). Zero generative AI needed for tabular receipts; reserve LLM/image gen strictly for clean flat icons/illustrations tagged `"ILLUSTRATION"`.
* **Cost:** **`$0.00`** (HTML/Canvas + Playwright headless render built once).
* **First Test:** Render `Format #01` stopwatch ledger + `Format #06` Ballot bar at `1080×1920` and pass `overlay_guard` (`IoU == 0.0` with subject faces).

### Survivor #5 — Weekly Comment Harvest Pipeline (`[both]`)
* **Architecture Sketch:** Every Saturday `6:00 PM ET`, `[Moth]` pulls top-liked/longest non-PII viewer comments from YT/FB via API (`comments` CSV), clusters common reader reactions/rebuttals, and injects `2` anonymized viewer quotes directly into Sunday Recap & `Format #15` queues (`0` bot replies!).
* **Cost:** **`$0.00 – $0.02/wk`**.
* **First Test:** Harvest `ep56` FB's `115` `[measured]` comments + Week 1 Golden Hour comments into Sunday Recap `#2` (`Dec 20`). **Pass** if viewers comment acknowledging *"loved hearing real viewer stories"*.

---

## 3. `[Cherie decision]` Adopt / Reject Sign-Offs

1. **`[Cherie decision]` Permanent ban on AI talking avatars (`HeyGen/Synthesia`) AND photorealistic AI-generated "historical photos" (`allow clean labeled diagrams/vectors only`):** **Adopt / Reject**
2. **`[Cherie decision]` Enforce deterministic per-surface `ffmpeg` hash/CRF/grain separation + `<= 2/day` Trial Reel `1%` IG audio rule for `10` test uploads to solve the `6/13` IG zero-view failure:** **Adopt / Reject**
3. **`[Cherie decision]` Keep live automated AI comment-reply bots KILLED (keep human-reviewed 1-sentence replies + weekly batch quote harvest for Recaps only):** **Adopt / Reject**
