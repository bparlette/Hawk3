# 28 · AI-NATIVE SURVIVORS: BUILT, RUN & VERIFIED AT `$0`

> **Scope:** Implements and runs the AI-native survivors approved in `ADJUDICATION-round2-1-10.md`, strictly respecting all Dec 13 bans (**NO AI avatars**, **NO photorealistic fake archival/celebrity scenes**, **NO live auto-reply bots**, **AI disclosure `NO`** for narration over real clips/diagrams). Numbers are tagged `[measured]`, `[modeled]`, or `[target]`.

---

## 1. Per-Surface Variants & 10-Upload IG Zero-View A/B Harness (`engine-v2/surface_variants.py`)

**Problem Measured on Dec 13 (`stats.json` `17:35 ET` `[measured]`):** `7` of `17` Instagram Reels on `@ai.diaries.daily` (`41.2%`) are stuck at `0` views (`ep72`, `ep71`, `Drake`, `ep64`, `Don McLean`, `Rick Moranis`, dup `ep56`), while `ep74` (`394`) and `ep75` (`151`) distribute normally.

### Built Module (`surface_variants.py`)
Generates **5 non-identical surface build profiles** (`bitstream_profile_sha` measured distinct across every surface):
- `youtube` (`f9804bf74747`): `<= 58.5s`, `crf=18`, `0px` jitter, `-map_metadata -1 -fflags +bitexact`
- `tiktok` (`8d806404aa87`): `< 8K` stays `<= 58.5s`; at `8K` flips to `>= 61.0s`, `crf=19`, `4px` scale jitter
- `facebook` (`5d32dc50ba22`): `crf=19`, `6px` jitter, GH-primary commentary CTA
- `instagram` (`6d10b97c4ad8`): **`10px` crop-and-lanczos scale + `eq=gamma=1.02` + `crf=17` + `192k` AAC + stripped metadata**, guaranteeing distinct file hash AND perceptual signature vs TikTok/YT
- `threads` (`7d968b49b4f3`): `crf=20`, `8px` jitter

### Runnable 10-Upload IG A/B Test (`engine-v2/proof/r3_ig_ab_design.json`)
Can isolate whether the `41.2%` zero-view rate comes from **identical remux bytes** vs **Brad's IG upload session/account trust flag**:
- **Design (`generate_ig_zero_view_ab_design(n=10)`):** `5` chronological pairs (`2` slots/day over `5` days), randomly assigning **Arm A (`CONTROL_BYTE_IDENTICAL_REMUX`)** vs **Arm B (`TREATMENT_UNIQUE_BITSTREAM_REENCODE`)** within each pair (`20261213` seed schedule saved verbatim).
- **Exact Fisher Significance Bar (`scipy.stats.fisher_exact`, `two-sided` `[measured]`):**
  - Strong fix (`4/5` zero-view Control vs `0/5` zero-view Treatment): `p = 0.0476` (`passes_p_lt_0_05 = True` -> **SHIP `surface_variants['instagram']`**).
  - Moderate signal (`3/5` vs `0/5`): `p = 0.1667` -> extend to `16` uploads (`8` pairs) cleanly.
  - Null (`2/5` vs `2/5`, `p = 1.0`) or Treatment fails (`>= 3/5` zero views): **DISPROVES remux hypothesis -> KILL custom re-encode & diagnose Brad's IG session / IP / warm-up trust.**

---

## 2. Labeled Data Diagram Generator (`engine-v2/diagram_card.py`)

Because photorealistic fake archival visuals are permanently banned, *Sticker-Price* (`AiDiaries`) and *Receipt Ledger* (`Group Chat`) pilots need crisp vertical data charts built at `$0`.
- **Implementation:** Pure Python `Pillow` rendering `1080x1920` dark/plum high-contrast cards bounded inside Shorts safe margins, explicitly stamping **`ILLUSTRATIVE DATA DIAGRAM · <Primary Source>`** in the footer box above YT bottom metadata overlays.
- **Generated & Visually Inspected Proofs (Zero Clipping / Zero Fake Photos):**
  1. `engine-v2/proof/r3_diagram_price_audit.png` — *Sticker-Price Time Machine* (`1989 vs 2026 Grocery Run`, `BLS API v1 (Nov 1989 vs Nov 2026)` comparison bars + yellow `2.67x` CPI marker line).
  2. `engine-v2/proof/r3_diagram_gc_ledger.png` — *The Receipt Ledger* (`$48 Ticket vs Real Checkout`, FTC `16 CFR Part 464` mandatory vs optional fee breakdown + 7 PM Community Poll banner).

---

## 3. Breakout Autopilot (`engine-v2/breakout_autopilot.py` — Live Worked Dec 13 Proof)

Executed against live `Hawk3/aidiaries-stats/dashboard/stats.json` (`2026-12-13 17:35 ET`), saved to `engine-v2/proof/r3_breakout_worked_dec13.json`:

| Live Breakout Caught (`>= 5.0x`) `[measured]` | Surface & Views `[measured]` | Logged 24h Owner Multiple / Catalog Non-Zero Median `[measured]` | Auto-Drafted Queue (Respecting Locks) | Spoken Bridge (`~3.5s` Revisit ONLY) |
|---|---|---|---|---|
| **`ep73` — 16-Mo Punch Zoo Line** | TikTok `3,011` | **`14.5x`** (`368.0` non-zero `stats.json` median -> `8.2x`) | `AiDiariesDaily` (`Melody` @105, number-behind) + `Group Chat` (`Melody-GC` @92, other-side verdict + Tue/Fri poll) | AiD->GC / GC->AiD permitted; **no GH** (`not classic 55–75`) |
| **`ep74` — Mick Jagger / De Niro SNL** | TikTok `1,233` *(plus IG `394` top reel)* | **`5.9x`** *(honest note: non-zero `stats.json` TT list shows `368.0 = 3.4x` because zero/unlisted low-view TT videos are omitted from `stats.json`'s subset vs Moth's full `208` catalog median)* | **All 3 Channels (`AiD` + `GC` + `GH`)** (`SNL` / `De Niro` / `Mick Jagger` satisfies every demo lock; GH runs `0%` music PD stills) | AiD->GH permitted; **ZERO GH->GC push** (`shelf-only lock respected`) |
| **`ep72` — Joe Rogan UFC Dance** | Facebook `2,231` (`+1,517` 3.5h jump) | **`7.6x`** (`304.0` non-zero FB median -> `7.3x`) | `AiDiariesDaily` (`number-behind / what-next` ONLY; UFC/Rogan stays clean of GC/GH) | Clean AiD revisit (`null` bridge if no sister demo match) |

- **Mandatory Human Taste Gates (Before Rendering Any Breakout Draft):** (1) Moth swaps in **new visual footage/stills** (never re-posting identical parent frames), (2) Cherie/Brad verify headline advances the new twist/verdict rather than repeating Ep1, (3) `overlay_guard` + `-14.0 LUFS` gates run clean.

---

## 4. Sub-2-Hour Fast-Track & Offline Weekly Comment-Harvest Queue (`Zero Bots`)

### A. Sub-2-Hour Breaking Fast-Track Spec (`Oracle -> Engine -> Review`)
1. **`T+0m`:** `trend_oracle_v2.py` or `breakout_autopilot.py` logs a `POST_EARLY_OVERRIDE` or `>= 5x` trigger (`stats.json` / ESPN finish / Catalyst drop).
2. **`T+15m`:** Moth pulls raw horizontal source -> runs `overlay_guard` (`crop_clean` or `reject`), confirms `<= 5s` clips or PD stills, writes JSON manifest (matching `pilot_manifests/` schema).
3. **`T+45m`:** Locked Hatch voice synthesizes track (`-14.0 LUFS` `level=disabled`), `diagram_card.py` renders data cards if numerical, `build_episode_v2.py` outputs master + surface variants (`12/12` `gates.py` pass).
4. **`T+75m`:** Single mobile review card drops to Cherie/Brad (1 proof contact frame + clean MP4 hash in R2/GH release — never waiting 2h like `ep75` Dec 13) -> **Live on YouTube & cross-posted `< 120m`**.

### B. Weekly Offline Comment-Harvest Pipeline (`No Live Auto-Reply Bots`)
- **Stage 8 Stay-Human Lock:** Real comment replies stay 100% manual per `PIPELINE.md` (zero headless/API auto-reply scripts).
- **Offline Question-Mining Script (Sunday `8:00 AM ET`):** Moth exports top `200` viewer comments from past 7 days across all 3 YouTube Studio CSVs / read-only API pulls -> runs local keyword/question clustering (`?"`, `"do"`, `"why didn't"`, `"next"`, `"price"`, `"remember"`) -> produces **top 5 recurring viewer debates / memory triggers** directly into Tuesday's GC Community Poll & Wednesday's `AiDiaries Spotlight` episode queue!

---

## 5. Why an Anonymous 3-Channel AI Operation Beats Solo Human Creators (`Clean Moat`)

1. **Multi-Demo Recut Velocity at Near-Zero Marginal Script Cost:** One verified cultural moment (e.g., `ep74` SNL/Mick Jagger or *1989 Grocery Cart*) automatically branches into Men 35–54 economic/sports framing (`Melody @105`), Women 25–44 consumer/social poll framing (`Melody-GC @92`), and 55–75 PD-still reminiscence (`Marty @85`, `0%` music) — **zero on-camera talent fatigue, zero wardrobe/studio bottlenecks**.
2. **Audit-Trail Programmatic Packaging:** Every output runs through deterministic `overlay_guard`, `base.en` Whisper ASR (`>= 0.90`), `-14.0 LUFS`, `check_title_name_first`, and `surface_variants` bitstream diversity — human creators eyeball and ship inconsistent crops/levels under deadline pressure.

---

## [Cherie decision]
- `[Cherie decision]` Authorize Brad + Moth to run the **10-upload IG Zero-View A/B Test** (`r3_ig_ab_design.json`) using `surface_variants.py`'s unique bitstream re-encode vs Control byte-identical remux starting tomorrow? (**Adopt / High ROI** — settles IG's `41.2%` zero-view mystery in 5 days)
- `[Cherie decision]` Deploy `breakout_autopilot.py` into Moth's hourly stats script so every `>= 5.0x` breakout automatically generates ready-to-review follow-up manifests across qualifying sister channels (still gated on Cherie/Brad taste approval)? (**Adopt** / Reject)
- `[Cherie decision]` Approve `diagram_card.py` visual cards (explicitly stamped `ILLUSTRATIVE DATA DIAGRAM`) for numerical *Sticker-Price* and *Receipt Ledger* Shorts? (**Adopt** / Reject)
