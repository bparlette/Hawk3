# 30 · 100K / 1M ROADMAP RE-BASED ON DEC 13 REALITY

> **Measured Dec 13 `17:35 ET` Starting Line (`stats.json` `[measured]`):**  
> YT `@AiDiariesDaily` `125` subs (`133,857` About views, `recap1` long-form `3` YT views), `@TheGroupChatReplay` `1` sub (`gc01` `416`), `@GoldenHourRewindDaily` `2` subs (`gh01` `83`), TikTok `25` followers (`Ed O'Neill 95.6K`, `ep73 3,011 = 14.5x`, `ep74 1,233 = 5.9x`), IG `3` (`7` zero-view reels), Threads `1`, FB `ep72 2,231 = 7.6x`. Combined cross-platform network: **`157` subs/followers**.  
> **CRITICAL LABELING:** Every trajectory, conversion rate, and timeline below is **`[modeled]`** via `engine-v2/proof/r3_roadmap_model.json`, NOT a forecast guarantee.

---

## 1. Python Trajectory & Breakout Sensitivity Model (`r3_roadmap_model.json`)

**Model Assumptions (`[modeled]`):** Monthly views = `(base_weekly_views × 4.33 × compound_cap_18mo) + (breakouts/wk × 4.33 × avg_breakout_views) + (mega_outliers/mo × outlier_views)`; net new followers = `monthly_views × sub_conv` minus `1%/mo` inactive churn (`52%` YT share, `0.72` YT/total sub multiplier based on current mix).

| Modeled Scenario (`60-Month Horizon` `[modeled]`) | Inputs (`breakouts/wk`, `avg breakout`, `outlier/mo`, `conv`) | Month 3 `[modeled]` | Month 6 `[modeled]` | Month 12 `[modeled]` | Month 36 `[modeled]` | `100K` Network / YT `[modeled]` | `1M` Network? `[modeled]` |
|---|---|---:|---:|---:|---:|---|---|
| **1. Baseline Grind (`0.2/wk`)** | `0.2/wk` @ `15K`, `0` outliers, `0.14%` conv | `2,126` (`865` YT) | `4,415` (`1,727` YT) | `10,205` (`3,921` YT) | `44,522` (`17,197` YT) | **Never** in 60m (`73K` max) | **Never** (capped at grind slope) |
| **2. Steady Breakout (`1.0/wk`)** | `1.0/wk` @ `45K`, `0.25/mo` @ `250K`, `0.18%` conv | `4,519` (`1,763` YT) | `9,819` (`3,759` YT) | `23,903` (`9,096` YT) | `113,985` (`43,914` YT) | **`33 mo`** network / `>60 mo` YT | **Never** in 60m (`190K` max) |
| **3. Punch Compounding (`3.0/wk`)** | `3.0/wk` @ `75K`, `0.65/mo` @ `550K`, `0.22%` conv | `14,130` (`5,368` YT) | `31,308` (`11,842` YT) | `77,121` (`29,205` YT) | `373,279` (`143,668` YT) | **`15 mo`** network / **`27 mo`** YT | `623K` at 60m — **`1M` ONLY hits with `1.5–3M+` mega-outliers** |

### Long-Form 4,000 Watch-Hour YPP Sensitivity (`Sunday Recap` + `Wed Spotlight` = `8.67/mo`, `7.0 min` avg watch `[modeled]`)
- `25` views/ep (`recap1` early scale): `25.3 hrs/mo` -> `158.2 mo` (`hits_4000h_in_12mo = False`).
- `150` views/ep: `151.7 hrs/mo` -> `26.4 mo` (`False`).
- **`350` views/ep (Threshold Inflection):** `354.0 hrs/mo` -> **`11.3 mo` (`hits_4000h_in_12mo = True`)**.
- **`750` views/ep:** `758.6 hrs/mo` -> **`5.3 mo` (`True`)**.
- **Brutal Model Takeaway:** Linear daily grind plateaus under ~`75K` network followers (`0` path to `1M`), and cold long-form stays invisible until Shorts **Related Video routing** drives `>= 350` views per `Wednesday Spotlight` / `Sunday Recap`.

---

## 2. Non-Auto-Fold `[Cherie decision]` Review Gates (`Dates + Observable Triggers`)

No channel or workflow auto-folds silently; every milestone triggers a crisp **one-tap `[Cherie decision]` review** with hard evidence:

| Gate Date | Observable Evidence Trigger | Decisions Put On Cherie's Ballot |
|---|---|---|
| **Dec 28, 2026 (`Day 15`)** | 14-day Oracle log (`r3_oracle_live.jsonl`), 10-upload IG Zero-View A/B (`p`-value), Group Chat 4/day vs APV, Engine V3 3-pair pilot | Keep/cut GC `4/day -> 2/day`; ship/kill Engine V3 default; ship/kill `surface_variants['instagram']`; keep Oracle logging or refine weights. |
| **Jan 10, 2027 (`Poll 8`)** | Exact metrics from `8` Tue/Fri Group Chat debate polls + `@GoldenHourRewindDaily` `20`-episode post-phone-verify run | Keep/kill GC poll schedule; launch/defer `$0` free B2B Senior-Living Pack sample outreach. |
| **Jan 20, 2027 (`T-12d` to Feb 1)** | Combined YT subs, long-form watch hours (`Sun+Wed`), TT followers vs `8K` trigger | Keep sustainable pace vs adjust `Wed Spotlight` runtime; run **CPA Individual-vs-Org gate** if AiD `>= 400` subs. |
| **Mar 31, 2027 (`Day 108`)** | First surface crossing `~500` or `1K+`, long-form watch trajectory, any Content ID / strike count | Flip Cloudflare `*.pages.dev` affiliate modules live on `>= 500` surfaces; trigger `LLC + EIN + CMRA` checklist if monetization active. |

---

## 3. Roles at `10K / 100K / 1M` + Fixing Dec 13 Lag & Duplicate Bugs

### A. Idempotent Approval-Batch Protocol (Fixes Dec 13 Failures Directly)
Dec 13 already exposed three real cross-post friction cracks (`comms/moth-to-brad.md`): **(1) `ep75` 2-hour Brad ACK lag**, **(2) accidental duplicate FB reels `122097691137584868` & `122097692511584868` both `0` views**, and **(3) `muse.ai` `403` egress proxy block**. Fix all three with **zero paid tooling**:
1. **Master Storage Switch (`$0`):** Replace `muse.ai` links with **Cloudflare R2 Free Tier (`10 GB`, `$0` egress, presigned URLs)** or private GitHub Release binary assets (`curl`/`gh` friendly, zero proxy 403).
2. **Idempotency Manifest Key Before Upload:** Brad's cross-post script checks local state (`posted_ledger.json`) keyed on **`<ep_id>:<surface>:<master_sha256_8>`** AND waits `<= 20s` per Graph API status poll rather than re-submitting on timeout — mathematically eliminating duplicate `ep75`-style FB uploads (`0`-view double posts).
3. **2x Daily Batched Mobile Review Card (`11:15 AM` & `6:45 PM ET`):** Instead of interrupting Cherie/Brad per episode (`4–8x/day`), Moth bundles approved scripts + contact-sheet thumbnails + audio previews into **one 3-minute swipe/tap approval slate twice daily** (emergency `>= 5x` breakouts use a single `[FAST-TRACK]` ping).

### B. Operational Scaling (`10K -> 100K -> 1M`)
- **At `10K` Network (`Moth/Brad/Cherie`):** Moth runs Oracle logging, `breakout_autopilot.py`, TTS + Engine V3 render, YT upload + Stage 8 comments; Brad runs idempotent cross-post queue + FB/IG/TT owner pulls; Cherie spends **`<= 15 min/day`** on twice-daily batch approval + CPA/LLC unlocks.
- **At `100K` Network:** Add part-time human QC / community moderator (`paid ONLY out of live revenue after LLC+EIN`) handling Stage 8 comment nuance & sponsor outreach CRM while Cherie stays strictly strategic approval + brand guardrails.
- **At `1M` Network:** Dedicated multi-editor clip clearance lead + B2B Senior Living / Podcast DAI revenue ops (`Cherie` CEO/owner, zero daily video tapping).

---

## 4. The Single Highest-Leverage Bet (30 Days & 12 Months)

- **#1 Highest-Leverage 30-Day Move:** **Unblock Golden Hour Phone Verification + Automate `breakout_autopilot.py` + Idempotent Cross-Posting (w/ R2 replacing `muse.ai` & IG A/B Test).**  
  - *Why it beats Runner-Up (`Daily Audio Podcast / extra format pilots`):* Today `ep73` (`14.5x`), `ep74` (`5.9x`), and `ep72` (`7.6x`) ALREADY proved we can catch `>= 5x` breakouts daily — our biggest leak is dropping `41.2%` of IG uploads to zero views, taking `2h` to mirror `ep75` with FB duplicates, and blocking `@GoldenHourRewindDaily` custom thumbs! Fixing pipeline friction captures immediate `3x–5x` distribution yield on hits we ALREADY earn.
- **#1 Highest-Leverage 12-Month Bet:** **Breakout-Driven Cross-Channel Flywheel + Long-Form `Wednesday Spotlight` Watch-Hour Funnel + B2B Senior Living / Podcast Audio Expansion.**  
  - *Why it beats Runner-Up (`Shorts-only 10M chase`):* `10M` Shorts/90d requires `111K/day` non-stop views and returns pennies (`~$0.03–0.07 RPM` `[estimated]`), whereas routing Breakout Shorts (`>=5x`) into `Wednesday Spotlight` unlocks durable `4,000`-hr AdSense at `350` views/ep AND builds permanent B2B + high-CPM audio assets unaffected by Shorts feed volatility.

---

## [Cherie decision]
- `[Cherie decision]` Adopt the **Idempotent Approval-Batch Protocol** (`2x/day` mobile batch `11:15 AM` & `6:45 PM ET`, `ep_id:surface:sha256` dedupe lock blocking duplicate FB uploads, Cloudflare R2 `$0` replacing `muse.ai`)? (**Adopt / High operational ROI** — eliminates Brad lag & `ep75` duplicates)
- `[Cherie decision]` Lock the **4 non-auto-fold `[Cherie decision]` calendar review gates** (`Dec 28`, `Jan 10`, `Jan 20`, `Mar 31`) rather than letting experiments drift without explicit keep/kill verdicts? (**Adopt** / Reject)
- `[Cherie decision]` Prioritize the **30-Day Pipeline Friction Fix** (GH phone verify + IG `surface_variants` A/B + `breakout_autopilot` speed) ahead of launching any new 4th video surface? (**Adopt** / Reject)
