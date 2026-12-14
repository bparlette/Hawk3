# Sequential Sprint Gate Evaluator (`tools/analytics/sprint_gates.py`)

Stdlib-only (`$0`, offline, zero dependencies, deterministic) Python implementation of the **Sequential Sprint** gate state machine for `@AiDiariesDaily`, `@TheGroupChatReplay`, and `@GoldenHourRewindDaily`.

**Policy:** Outputs are **recommendation-only** (`recommendation_only: true`, `auto_actions_enabled: false`). This module never auto-promotes, auto-kills, or auto-allocates slots.

---

## 1. Pipeline Integration

Intended analytics dataflow:

```text
snapshot_poller.py -> scorecard_merge.py -> tail_math.py -> sprint_gates.py
                                               ^
tools/yt_tail_analytics.py (optional OAuth) ---+
```

- **VM Deployment & Cron Wiring:** Upstream pipeline orchestration syncs `tools/analytics/` from `Hawk3` into `~/workspace/ai-diary/tools/analytics/` and wires `sprint_gates.py` into `run_all.sh` and the 2-hour analytics cron job.
- **Graceful Degradation:** When `scorecard_5p`, `tail_math`, or OAuth `yt_tail` inputs are absent or partial, `sprint_gates.py` never fabricates VvS, APV, tail, search, or share metrics. Missing inputs remain `null` and emit explicit `COLLECTING` states plus `data_quality_flags`.

---

## 2. Commands

Run against real repository snapshots (`aidiaries-stats/`):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 tools/analytics/sprint_gates.py \
  --stats-json aidiaries-stats/stats.json \
  --owner-insights-dir aidiaries-stats/owner-insights \
  --out-json tools/analytics/evidence-2026-12-14/sprint_decisions.json \
  --out-md tools/analytics/evidence-2026-12-14/sprint_report.md
```

Run with full pipeline outputs (`scorecard_5p`, `tail_math`, optional `yt_tail`):

```bash
PYTHONDONTWRITEBYTECODE=1 python3 tools/analytics/sprint_gates.py \
  --stats-json aidiaries-stats/stats.json \
  --owner-insights-dir aidiaries-stats/owner-insights \
  --scorecard-json analytics-code/scorecard_5p.json \
  --tail-math-json analytics-code/tail_math.json \
  --yt-tail-json analytics-code/yt_tail.json \
  --out-json analytics-code/sprint_decisions.json \
  --out-md analytics-code/sprint_report.md
```

Run synthetic fixture & state-machine unit tests:

```bash
PYTHONDONTWRITEBYTECODE=1 python3 tools/analytics/test_sprint_gates.py
# Or via standard unittest discovery:
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tools/analytics -p "test_*.py" -v
```

---

## 3. Approved Rules Implemented (Verbatim)

1. **Slot Map & Lab Placement:**
   - `6 AM ET` & `7 PM ET`: `core_viral_exploit` (breakout follow-ups & sibling versions override first).
   - `3 PM ET`: `compounding_nostalgia_anchor` (**protected** — Lab never cannibalizes 3 PM; pilot episodes tagged `3 PM` emit `protected_slot_3pm_cannibalization`).
   - `11 AM ET`: **fixed** Lab Sprint slot (`AiDiariesDaily` daily, 7/wk).
   - **Standard-First-20 Lock:** `@TheGroupChatReplay` and `@GoldenHourRewindDaily` run 100% standard replica formula for their first 20 episodes each -> hard state `LAB_LOCKED_STANDARD_FIRST_20` with `episodes_remaining` until `ep >= 20`, after which Lab opens at `11 AM ET` sequential.
2. **Real `format_id` Allowlist Only:**
   - `core` (all 3 channels)
   - `frame_receipt_ledger` (`AiDiariesDaily`)
   - `two_eras_same_play` (`AiDiariesDaily`, `GoldenHourRewindDaily`)
   - `sticker_price_time_machine` (`AiDiariesDaily`)
   - `still_photo_time_capsule` (`GoldenHourRewindDaily` **only**, parked until GH ep 20)
   - Unknown/invented `format_id`s emit `unknown_format_id` warnings and evaluate as `UNAPPROVED_FORMAT_WARNING`.
   - Wrong-channel placements emit `format_channel_mismatch`.
3. **One Active Pilot Per Channel:** `> 1` ungraduated active pilot on a channel emits `active_pilot_overflow` and marks non-leader pilots `frozen_by_overflow: true`.
4. **Episode-Count Gates (No calendar verdicts; no 2-video raw-view kills):**
   - `n < 5`: `COLLECTING`.
   - **Gate 1 (`ep 5`, retention-only, ignores raw views):**
     - `KILL`: `median_vvs < 58%` AND `median_apv < 70%` (`30–42s`) or `< 62%` (`45–58s`).
     - `ADVANCE_TO_GATE2`: `median_vvs >= 65%` AND `median_apv >= channel_median_apv` (or `>= 75%` at `30–42s` / `>= 68%` at `45–58s`).
     - `REVISE_ONCE`: mid-band retention or lagging APV.
   - **Gate 2 (`ep 10–12`, graduation):**
     - `PROMOTE`: Gate 1 retention holds AND `consistency_passed == true` AND `>= 1` of: D0–3 engaged views `>= 1.25x` matched control, D4–14 tail ratio `>= 20%`, `YT_SEARCH >= 15%`, or `shares/1k >= 4.0` with baseline+ `subs/1k`.
     - `PAUSE_FOR_TAIL`: strong retention + nostalgia/search DNA (`still_photo_time_capsule`, `two_eras_same_play`, `sticker_price_time_machine`, or `nostalgia_search_dna: true`) + flat burst (`0.70x–1.24x`) -> pause at 10, recheck when `>= 5` episodes reach `30d+`.
     - `KILL`: otherwise (including viral-ceiling lottery traps blocked by Consistency).
   - **Gate 3 (`>= 20` mature `30d+` episodes):**
     - `CORE_PIVOT`: D0–30 engaged views `>= 1.30x` legacy core (`1.30x–1.50x` policy range; implemented at `1.30x`) AND `D15–30 tail >= core` AND retention/consistency pass.
5. **Matched Controls & Dual Scores:**
   - Compares pilot episodes against same-channel `core` episodes matched on `(slot, topic_category, trend_tier)` (`control_quality: "matched"`), falling back honestly to same-channel `core` median (`control_quality: "channel_median_fallback"`).
   - Tracks `consistency` (median relative ratio, `%` beating control, IQR, MAD, winsorized mean capped at `3x` median) separately from `viral_ceiling` (`>= 5x` breakout count/rate, max multiple). Promotion requires Consistency.
6. **Paired Sibling Tests (`pair_id`) & Queues:**
   - Groups shared `pair_id` moments across sibling channels (reporting retention deltas first, views second) and tracks format rotation coverage.
   - Median-only Breakout (`>= 5.0x` channel/platform median) and Flop (`< 0.5x` median) queues; fresh/age-unconfirmed uploads (`< 12h` or watch-flagged) are excluded from Flop queues. Flags `>= 3` identical flop causes in 7 days.
7. **Thompson Sampling Lock (Eligibility Check Only — Sampler Not Implemented):**
   - `thompson_eligible: true` ONLY when `as_of >= 2027-01-20` AND all surviving open-channel arms (`>= 2`) have `>= 20` episodes.
   - Policy spec when unlocked: `APV + VvS` composite reward, `15%` allocation floor, `50%` allocation cap, human-only format add/remove.

---

## 4. Input / Output Schemas & Backwards-Compatible Proposals

### Proposed Upstream Backwards-Compatible Episode Fields
Current `aidiaries-stats/stats.json`, `owner-insights/*.json`, and `scorecard_5p.csv` do not yet carry sprint metadata. Adding these optional nullable fields in upstream exporters/collectors unlocks full Gate 1–3, matched-control, and sibling precision without breaking existing consumers:

| Field | Type / Values | Consumer |
|---|---|---|
| `format_id` | `core \| frame_receipt_ledger \| two_eras_same_play \| sticker_price_time_machine \| still_photo_time_capsule` | Allowlist, active pilot lock, gate routing |
| `pair_id` | string (shared moment ID across sibling channels) | Paired sibling deltas & rotation tracking |
| `slot` | `"6 AM" \| "11 AM" \| "3 PM" \| "7 PM"` | Matched controls + 3 PM protection check |
| `topic_category` | string (e.g. `sports_controversy`, `nostalgia_history`) | Matched control grouping |
| `trend_tier` | `breaking \| trending \| evergreen` | Matched control grouping |
| `published_at` | ISO-8601 timestamp | Exact `<12h` / `<=72h` / `30d+` windows |
| `duration_s` | float (seconds) | `30–42s` vs `45–58s` APV threshold bucket |
| `vvs_manual` | float (`0–100` or `0–1`) | Manual Studio Viewed-vs-Swiped (`vvs_source`) |
| `flop_cause` | `hook \| moment \| timing-peaked \| demo-mismatch \| packaging \| distribution-block \| unknown` | 7-day cause clustering alerts |

### Output JSON (`sprint_decisions.json`) Top-Level Keys
- `as_of`, `schema_version`, `synthetic`, `recommendation_only`, `auto_actions_enabled`
- `channels` (`AiDiariesDaily`, `GoldenHourRewindDaily`, `TheGroupChatReplay`)
- `format_decisions`, `paired_siblings`, `thompson_sampling`, `queues`, `warnings`, `data_quality_flags`, `excluded_non_shorts`, `inputs_used`

---

## 5. Honest Limits on Dec 14 Data (`evidence-2026-12-14/`)

- **OAuth / Tail Unavailable:** `yt_tail_analytics.py` OAuth is not supplied and `tail_math.json` is absent, so `VvS`, `APV`, `D0-3 engaged`, `D4-14 tail`, `YT_SEARCH`, and `shares/1k` are `null` (`COLLECTING`).
- **Owner-Insights History Window:** Snapshots span ~9.67 hours (`2026-12-13 21:37 ET` to `2026-12-14 07:17 ET`), so multi-day baselines remain `collecting`.
- **Untagged Episodes:** Current `stats.json` / `owner-insights` rows have no `format_id` or `pair_id` fields yet (`AiDiariesDaily` Lab open, `COLLECTING_NO_FORMAT_TAGS`; paired sibling status = `gap_no_pair_id_tags`).
- **Upstream Data Quirks Preserved:**
  - `ep56` collision (`stats.json` `"Ed O'Neill"` vs `owner-insights` `"ep56 EN 9th Ejection"`) is flagged and NOT merged.
  - `Ed O'Neill` TikTok owner-insights (`50,615`) vs public grid (`111,200`) with stale `metrics_collected_at` is flagged as floor-only, preserving the public grid count.
  - Brand-new Dec 14 uploads without confirmed age/URLs (`gc03`, `gh03`, `gh05`) are held in `fresh_watch_excluded_from_flops` instead of polluting the Flop queue.

## Denominator guard + tagging (Dec 14, 2026, Cherie yes)
Breakout/flop queues require >=5 age-confirmed (>=12h, `published_at` known, not age-unconfirmed) episodes per channel/platform; median from those only. Unmet buckets: median `null`, listed in `queues.denominator_guard_suppressed`. Fixes infant-channel median=1 firing 495x/970x. Test 15 covers suppress + fire. `episode_tags.json` is the upstream format_id/pair_id registry (seeded Punch/Jagger/Ed sibling pairs); scorecard_merge merges it and passes through stats/owner tag fields. Synced to local `ai-diary/tools/analytics/` + `run_all.sh` final step.
