# Item 6 — Empirical Data Flywheel (`AiDiaries` Stats Proof -> 1,000-Episode Loop)

> **Audit Scope & Intellectual Honesty:** Every empirical statistic below was computed directly from `10` timestamped owner-insights pulls in `Hawk3/aidiaries-stats/` (`2026-12-12-1338-ET.md` through `2026-12-13-1136-ET.md`), strictly isolating **English `@AiDiariesDaily` (`109,233` tracked non-YT views `[measured]` across `17` non-zero episodes; Spanish mirror `ES` / `Diario` / `TinyVsReal` excluded)** so Spanish `0`-view rows (`ep56 ES`, `ep68 ES`) never contaminate EN inference. Sample sizes (`n`) and statistical limitations are stated explicitly—**no fake `p`-values, no Round-1 `"5x–20x pronoun tax"` inflation**.
> **Execution Tags:** **`[Moth]`**, **`[Brad]`**, **`[both]`**, **`[Cherie decision]`**.

---

## 1. Empirical Reality First (`22`-Hour Multi-Snapshot Findings `[measured]`)

| Surface (`EN @AiDiariesDaily`, Dec 13 `11:36 ET`) | Tracked Rows (`Non-Dup` / `Dup`) | Tracked Views | Likes / Reacts | Comments / Replies | Shares | Critical Anomaly / Reality Check |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **TikTok (`WoopSocial`)** | `12` (`9` with metrics, `3` pending) | **`59,183`** | `374` | `8` | `28` | `ep53` (`50,615`) = `85.5%` of all TT views. |
| **Facebook Reels (`EN Page`)** | `21` (`15` positive, `6` unmapped/0) | **`48,556`** | `228` | **`115`** | `—` | `ep56` (`41,663`, `115` comments) = `85.8%` of FB EN views! |
| **Instagram Reels** | `13` non-dup + `1` dup | **`1,338`** | `13` | `0` | `0` | **`6/13` (`46.2%`) non-dup + `1/1` dup = `0` views!** (`Binary/burst kill`). |
| **Threads (`EN`)** | `13` non-dup + `2` dup | **`113`** | `0` | **`0`** | `0` | **`0` replies across ALL `13` posts** (`headline auto-dump failure`). |
| **Snapchat Spotlight (`FROZEN`)** | `4` | **`43`** | `0` | `0` | `0` | `ep64 rejected`; BulkPublish API slowed refreshes. |
| **Combined Tracked EN Baseline** | `17` episodes `>=1` view | **`109,233`** | `615` | `123` | `28` | **Top 2 (`ep53 + ep56`) = `86.8%` of views (`94,834`); Top 4 = `93.6%`!** |

---

## 2. Top 5 Proven Predictive Signals (Ranked Honestly with `n` & Limitations)

### Signal #1 — Cross-Platform Rank Transfer (`FB vs IG Spearman r = +0.5502 [n=11]`, `FB vs TT r = +0.4868 [n=12]`) `[measured]`
* **Data:** True winners (`ep53`, `ep63`) climb simultaneously across TikTok (`50,615`, `4,564`), Facebook (`2,234`, `1,014`), and non-suppressed Instagram (`317`, `353`), while middling topics (`ep59 = 219 FB / 233 TT / 127 IG`) sit low everywhere.
* **Limitation:** Platform timing gaps (`ep56` & `ep52` never cross-posted to TT/IG in WoopSocial window) shrink paired `n`.
* **Operational Rule (`[both]`):** Any topic clearing `>= 1,000` on ONE surface inside `24h` (`"FB -> TT" or "TT -> FB"`) auto-triggers missing cross-posts + a **`+7d` staggered sibling-channel recut**.

### Signal #2 — Instagram Distribution Gate (`6/13` `0`-View Failure) + Post-Pass `Likes/1k` (`Spearman r = +0.5559 [n=7 non-zero]`) `[measured]`
* **Data:** On `ep53`, Dec 10 upload scored **`317`** views (`+91` over Dec 12–13), whereas Dec 11 duplicate hit **`0`**. Meanwhile `6` unique non-dup uploads (`ep60, ep62, ep64, ep65, ep71, ep72`) also died at `0`. Once a Reel clears IG's Stage-0 block (`n = 7`), `Likes/1k` tracks views cleanly (`r = +0.5559`).
* **Limitation:** Tiny surviving non-zero `n = 7`; `0` comments across all IG Reels.
* **Operational Rule (`[both]`):** `ig_zero_view_flag` at `24h` is the #1 actionable plumbing alarm (triggers unique CRF/grain remux + `1%` IG audio Trial Reel test, NOT creative rewrites).

### Signal #3 — Facebook `Comments/1k` Over Reactions (`Spearman r = +0.433 [n=15]` vs `Likes/1k r = -0.0769`) `[measured]`
* **Data:** On FB EN, **likes/reactions per `1,000` views did NOT separate winners from losers (`r = -0.0769`)** — making FB `Reactions/1k` a trap! `Comments/1k` separated debate hits (`ep56 = 2.76 C/1k`, `ep66 = 2.08`, `ep62 = 1.48`, `ep64 = 1.38`), and `ep56` gained `+14` comments even while adding `+99` views over the Dec 12–13 22h window (`101 -> 115`).
* **Limitation:** Driven heavily by `ep56` (`n = 15`); famous-face nostalgia hits (`ep53 = 2,234`) can scale via shares/saves with `0` FB comments (`different mechanism than rule-argument hits`).
* **Operational Rule (`[Brad]`):** Score FB performance strictly on `Comments/1k` + `24h -> 72h` delta velocity rather than reaction ratios.

### Signal #4 — Early `22h` Tail Velocity (`ep53 +723 FB / +91 IG`, `ep56 +99 FB`, `ep66 +53 FB / +129 IG` vs `0–1` Stall) `[measured]`
* **Data:** Comparing `Dec 12 13:38 ET` vs `Dec 13 11:36 ET`: winning topics continued compounding days after upload (`ep53 +47.8%` on FB in `22h`), whereas low-pull episodes (`ep62 +1 FB`, `ep67 +1 IG`) flatlined cleanly near zero growth.
* **Limitation:** Only `22h` of intra-day multi-surface tracking so far (YouTube Studio hourly curves not yet piped into JSON snapshots).
* **Operational Rule (`[both]`):** Promote **`>= +15%` or `>= +50` views in `24h -> 72h` window** episodes immediately to **Sunday Co-Hosted Recap Cold Open** slots and Monday Threads discussion prompts.

### Signal #5 — Right-Tail Ceiling Opener: Proper-Noun / Numeric First (`100%` Top-5 Breakouts, Replacing Exaggerated Pronoun Claim) `[measured]`
* **Data Honest Re-Audit:** In tracked snapshot titles (`n = 11` titled name/number-first vs `n = 2` `"He..."` pronoun `ep61 = 575, ep62 = 675`), **medians were NOT meaningfully different (`680` vs `625`, tiny `n = 2`)** — proving Round 1 overstated a `"5x–20x pronoun tax"` from incomplete YT history. **WHAT IS EMPIRICALLY TRUE:** **`5/5 (100%)` of every tracked breakout `>= 1,440` views (`ep53 Ed O'Neill`, `ep56 9th Ejection`, `ep63 Lady Gaga`, `ep64 Punch`, `ep66 304 Pounds`) named the recognizable person, creature, or stark number inside Words 1–4.**
* **Limitation:** Needs `50+` YouTube Studio `Viewed-vs-Swiped` rows (`Stage 1 CTR`) before claiming exact multiplier uplift.
* **Operational Rule (`[Moth]`):** Enforce `gates.check_title_name_first()` as a **ceiling protection rule (`don't cap your 50K hits with vague pronouns`)**, while collecting YT `Viewed-vs-Swiped` per opener class cleanly over Weeks 1–4.

---

## 3. Vanity Metrics to STOP Tracking Immediately (`No More Dashboard Noise`)

1. **STOP tracking `FB Likes/Reactions per 1,000 Views`** (`Spearman r = -0.0769` `[measured]` — zero predictive power; noisy noise on small `n`).
2. **STOP tracking `TikTok Likes/1k` (`r = +0.0833`) OR raw `TikTok Comments/1k` alone (`r = -0.1393`)** — TikTok `ep53` (`50,615` views) had `1` comment (`0.02/1k`); focus TT strictly on **`2s` / `6s` hold**, **completion %**, and **`Shares/1k`** (`r = +0.2785` `[measured]`).
3. **STOP tracking `Threads raw view count` on headline auto-dumps** (`113` total views, `0` replies across `13` posts `[measured]`) — switch metric to **`Threads Replies / Post`** once native conversation threads launch.
4. **STOP tracking `Snapchat` (`43` lifetime views) & `X` (`FROZEN`)** (`zero ROI` `[measured]`).
5. **STOP counting `IG/FB Duplicate Retry Rows`** in channel totals (`ep53-dup = 0` `[measured]` — log only canonical unique assets).

---

## 4. Per-Episode Telemetry Schema (`metrics/episodes/<channel>/<ep_id>.json`)

```json
{
  "schema_version": "2.0",
  "episode_id": "aid-ep073",
  "channel": "aidiaries",
  "format_id": "format_01_receipt_ledger",
  "pillar": "sports_rule_dispute",
  "oracle_score_at_greenlight": 61.5,
  "title": "Ed O'Neill Got 75 Million Views. He Doesn't Know What TikTok Is.",
  "opener_class": "proper_noun_first",
  "voice_id": "melody_105",
  "measured_wpm": 164.5,
  "max_caption_cps": 19.2,
  "duration_sec": 44.8,
  "source_facts_label": "proven",
  "source_url_http_200": "https://...",
  "yt_metrics": {
    "published_utc": "2026-12-14T17:00:00Z",
    "h24": {"views": 0, "viewed_vs_swiped_pct": null, "apv_pct": null, "subs_gained": 0, "related_video_clicks": 0},
    "h72": {"views": 0, "viewed_vs_swiped_pct": null, "apv_pct": null, "subs_gained": 0, "watch_hours": 0.0, "claims": 0}
  },
  "social_metrics": {
    "fb": {"views_24h": 0, "views_72h": 0, "comments_72h": 0, "shares_72h": 0, "write_state": "verified_ok"},
    "tt": {"views_24h": 0, "views_72h": 0, "shares_72h": 0, "completion_pct": null, "cut_type": "short_sub60"},
    "ig": {"views_24h": 0, "views_72h": 0, "zero_view_flag": false, "audio_1pct_used": true},
    "threads": {"mode": "question_prompt", "replies_72h": 0, "views_72h": 0}
  },
  "decisions_triggered": []
}
```

---

## 5. Six Closed Feedback Loops + `24h` / `72h` Operating Spec

| Loop | Upstream Input (`24h / 72h`) | Automated System Adjustment (`[Moth]` / `[Brad]`) |
| :--- | :--- | :--- |
| **1. Title & Hook Loop** | `yt.h24.viewed_vs_swiped_pct < 55%` when `apv_pct >= 80%` | Story worked, Frame 1 failed -> `[Moth]` swaps Frame-1 keyframe crop + 3-word upper pill (`>14d` re-angle / sibling test). |
| **2. Trend Oracle Re-Weighting** | Monthly `oracle_score` vs actual `log(72h_max_surface_views)` `[7-day outcome audit]` | Recalibrates `trend_oracle_v2.py` source weights (`catalyst` vs `wikimedia` vs `espn` vs `trends`) & updates per-channel threshold percentiles. |
| **3. Engine-v2 Pacing & Safety** | `ep` shows `claims > 0` OR `h24.retention_drop_sec3 > 30%` | Tightens `CHANNEL_PROFILES` (`<= 0.7%/s` stills on GH, forces `raw_window` check on pre-RAW drop, pauses offending source pillar if claim rate `>15%`). |
| **4. Format Winner Promotion** | Any invented format (`#01..#15`) beats channel median `>= 2×` across `5` pilots | Auto-increases weekly slot allocation from `1×/wk -> 2–3×/wk` inside `CATALYST-CALENDAR.md`; bottom format in `15` swapped out after `10` tests. |
| **5. Plumbing Self-Repair** | `ig.h24.views == 0` (`ig_zero_view_flag`) OR `fb.write_state != "verified_ok"` | Halts naive retry immediately; queries Page reels prefix before any FB retry; rotates CRF/grain/1% audio + caps IG at `1–2/day` Trial Reels. |
| **6. Long-Form & Funnel Escalation** | `h24` any surface `>= 2,500` views OR `FB Comments/1k >= 3.0` | Pins episode automatically to **Sunday Recap Cold Open / Act 1**, drafts **Wednesday Spotlight deep dive**, and queues `+7d` cross-channel recut (`no identical file`). |

### Exact `24h` & `72h` Operational Cadence (`0` Accept Prompts Ongoing)
* **Daily `T+24h` (`[both]` JSON ingest cron):** Moth pulls YouTube Studio API (`views`, `viewed_vs_swiped`, `apv`, `subs`, `claims`); Brad pulls Meta/TikTok insights via WoopSocial/Meta Graph (`excludes frozen X/Snap`). Pipeline immediately fires `IG 0-view alert` or `FB unknown-state check` BEFORE any retry runs.
* **Twice-Weekly `T+72h` (`Thu & Sun 8:00 AM ET` — `[Moth]`):** Scores all `72h` completed episodes, picks Top-3 moments for **Sunday Co-Hosted Recap (`cold open = #1 72h performer`)**, and updates Friday/Sunday slot mixes.

---

## 6. What `1,000` Episodes Automates vs Must NEVER Be Handed Over Unchecked

* **Cleanly Automated by `Episode 1,000`:** Trend detection (`1.84s`), duration/WPM pacing (`<=58.5s`), caption CPS/line wrapping, `smart_frame_v2` face/action tracking (`0` head clips), `overlay_guard` CJK/logo/face checks, ASR self-check, per-surface hash remuxing, `Related Video` & Podcast playlist wiring, `24h/72h` telemetry logging, and Top-3 Recap candidate assembly.
* **Keep Human / Strict Gate Permanently (`Even at Episode 1,000`):**
  1. **Primary Fact & Source Verification** (no blind unverified celebrity rumors or AI hallucinated dates).
  2. **Brand Safety, Right-of-Publicity & Advertiser Tone** (blocking affiliate claims that imply celebrity endorsement, blocking medical/political escalation).
  3. **Story Selection & Original Verdict Taste (`Why This Moment Matters Today`)** — automated curation flags spikes; editorial taste keeps `AiDiaries`, `Group Chat`, and `Golden Hour` distinctly human instead of generic slop.
  4. **Final Sponsor & Partner Approvals (`[Cherie decision]`)**.

---

## 7. `[Cherie decision]` Adopt / Reject Sign-Offs

1. **`[Cherie decision]` Retire vanity metrics (`FB Reactions/1k`, `TT Likes/1k`, `Snap`, `Threads headline dumps`) from reporting dashboards and adopt `IG 0-view flag`, `FB Comments/1k`, `TT Shares/1k`, `24h->72h delta`, and `YT Viewed-vs-Swiped / Watch Hours` as core metrics:** **Adopt / Reject**
2. **`[Cherie decision]` Keep Name/Number-First enforced strictly as a Right-Tail Ceiling Gate while collecting `50+` real YouTube `Viewed-vs-Swiped` rows before calculating any exact opener multiplier:** **Adopt / Reject**
3. **`[Cherie decision]` Authorize automated `T+24h` `ig_zero_view` remux + Trial Reel routing (`max 2/day` IG) to test curing the `6/13` IG zero-view problem:** **Adopt / Reject**
