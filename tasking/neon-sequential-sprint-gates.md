# NEON — Port Sequential Sprint gate state machine into tools/analytics (Cherie, Dec 14, 2026)

Cherie, Dec 14, 2026: **"Feel free to task won [Neon] with any of this"** — you are tasked.

## Context (read first, this is the whole brief)

Three replica YouTube Shorts channels, one formula, only demographic/voice/colorway differ:
AiDiariesDaily (Men 35-54), The Group Chat Replay (Women 25-44), Golden Hour Rewind (55-75).
Real viral-moment footage only, AI narration voice only (permanent brand rule). North star:
**compounding total views over time, not bursts.** Slots 6 AM / 11 AM / 3 PM / 7 PM ET all
channels, quality-gated (skip rather than ship filler).

Dec 14, 2026 Cherie adopted the **Sequential Sprint** experiment system (Gemini hybrid +
Sonnet amendments + ChatGPT measurement rules, adjudicated by Moth). Canonical text lives in
viralpress PIPELINE.md "SEQUENTIAL SPRINT EXPERIMENT SYSTEM" (Moth-side; the rules you need
are restated in full below — if anything here conflicts with a doc you find, THIS file wins
for this task, flag the conflict in your report).

Gemini also produced a `neon_scorecard_bandit.py` implementing a gate state machine. Moth
adjudicated: **do NOT drop that file in as-is.** Port its gate logic into OUR codified
analytics layer instead. Reasons: its slot rules reverse Cherie's approved decisions, it
invents format_ids that don't exist, it lacks matched controls / consistency-vs-ceiling /
paired tests / Thompson graduation, and it expects input schemas we don't produce (it would
output confident decisions on mismatched data). You do not need Gemini's file; the state
machine spec below is complete.

## What exists (do not rebuild, do not duplicate)

Moth-side mechanical analytics layer, built Dec 14, 2026 (`~/workspace/ai-diary/tools/analytics/`
on Moth's VM — you cannot read that path; deliver into Hawk3, Moth syncs it in):

- `snapshot_poller.py` — YouTube public counts (Data API v3 if key set, else Hawk3
  `aidiaries-stats/stats.json` reads) + ingests ALL Brad owner-insights JSONs
  (`aidiaries-stats/owner-insights/*.json`, FB/IG/Threads/TikTok) into idempotent SQLite
  `analytics-code/snapshots.db` (322 snapshots seeded Dec 14).
- `scorecard_merge.py` — stats.json YouTube + latest owner-insights merged by episode_id ->
  `analytics-code/scorecard_5p.{csv,json}`, 43 episodes. Null = unknown preserved, never 0.
  Current CSV columns: `episode_id,title,YouTube,Facebook,Instagram,Threads,TikTok,known_total_views,platforms_known,dup_rows`.
- `tail_math.py` — 24h/7d gains, catalog tail (>7d), tail share, platform medians,
  >=5x breakout / <0.5x flop candidates -> `analytics-code/tail_math.{json,md}`.
  No baseline = "collecting", never fabricated.
- `run_all.sh` — all three, ~2s. `common.py`, `README.md` alongside.
- Separate, NOT yours: `tools/yt_tail_analytics.py` owns OAuth engagedViews / search terms /
  traffic source (weekly, currently OAuth-blocked; baseline-only until Cherie/Brad sign in).
  Your code must consume its outputs if present and degrade honestly if absent.

Known data limits (label, never fabricate): owner-insights history starts Dec 13, 2026, so
24h/7d/tail baselines are still "collecting"; episode age is first-seen proxy until publish
dates land; known episode-ID collision: ep56 = Ed O'Neill in stats.json but "9th Ejection"
in owner-insights (flagged upstream, do not silently merge it away); Ed O'Neill TikTok
undercounted in scorecard (owner TikTok rows null/stale) — known totals are a floor.

## Deliverables (commit to Hawk3 main, report commit hash)

Work on **main**. One batched commit. SHOW YOUR WORK: run against the real current data
(`aidiaries-stats/stats.json` + `aidiaries-stats/owner-insights/` in this repo) and commit
the actual output files from that run as evidence.

1. `tools/analytics/sprint_gates.py` — the gate state machine (spec below). Stdlib only,
   $0, no external deps, no API keys, no network. Reads the scorecard/tail outputs +
   owner-insights/stats.json inputs that actually exist; every missing input degrades to a
   labeled "collecting/unavailable" state, never a fabricated number or a crash.
2. `tools/analytics/README.md` — how it fits the existing layer (poller -> merge ->
   tail_math -> sprint_gates), exact run command, input/output schemas, honest limits.
   Note in it that Moth syncs `tools/analytics/` from Hawk3 into
   `~/workspace/ai-diary/tools/analytics/` and wires it into `run_all.sh` + the 2h analytics
   cron — you deliver the module + evidence, Moth does the VM wiring.
3. `tools/analytics/evidence-2026-12-14/` — real run outputs on Dec 14 data:
   `sprint_decisions.json` + `sprint_report.md` (human-readable: per channel active pilot,
   gate distance, consistency vs ceiling, breakout/flop queues, every "collecting" label).
4. Do NOT edit `aidiaries-stats/stats.json`, `OWNER-INSIGHTS-SPEC.md`, dashboard, comms,
   or any handoff folder. Schema additions you need (e.g. format_id/pair_id fields in
   owner-insights) go in README as proposals for Moth/Brad — backwards-compatible only.

## Approved rules — implement exactly (Cherie, Dec 14, 2026)

### Slot map + Lab placement
- 6 AM + 7 PM = core viral-moment exploit (breakout follow-ups/siblings override first).
- 3 PM = compounding nostalgia/search anchor, protected — Lab NEVER cannibalizes it.
- **11 AM FIXED = Lab Sprint slot, AiDiaries daily (7/wk).** Fixed time kills time-of-day
  confound. (Gemini's 7 PM Lab placement is REJECTED — do not implement it.)
- **Group Chat + Golden Hour: 100% standard replica formula for their first 20 episodes
  each** (GC at gc03, GH at gh05 as of Dec 14) — no Lab, no pilots, until ep20; after ep20
  Lab enters at 11 AM sequential same as AiDiaries. (Gemini's <50K-views infant throttle
  4/wk is SUPERSEDED — do not implement it.) Your code must encode standard-first-20 as a
  hard state: GC/GH report `LAB_LOCKED_STANDARD_FIRST_20` with episodes remaining.
- Quality-over-slot: a Lab slot skips rather than ship filler; breakout follow-up overrides Lab.

### Pilot slate — exactly four, real format_ids only
Use these IDs and no others. Invented IDs (Gemini's `m_rule_banned_history`,
`w_true_crime_micro`, `g_then_vs_now_map`, etc.) are banned; unknown format_id in input =
warning in report, never silently accepted.
- `core` — standard replica formula (all channels; Brad logs format_id=core on standard).
- `frame_receipt_ledger` — Frame-by-Frame Receipt Ledger (AiDiaries): disputed play in
  <=5s windows, freeze at decisive millisecond, decisecond clock + rule/stat ticker.
- `two_eras_same_play` — Two Eras, Same Play (AiDiaries/Golden Hour crossover): archival vs
  2026 counterpart split-screen synced beat-for-beat, year badges.
- `sticker_price_time_machine` — Sticker-Price Time Machine (AiDiaries): then-vs-now prices
  vs exact inflation math, labeled data cards over real footage.
- `still_photo_time_capsule` — Still-Photo Time Capsule (Golden Hour ONLY, parked until GH
  Lab opens after ep20): genuine public-domain/archival photographs only, Marty memory
  narration, 0% music, large/clear captions.
- Exactly ONE active pilot per channel at a time, sequential. >1 ungraduated pilot with
  recent uploads on a channel = `active_pilot_overflow` warning, freeze all but the leader.

### Episode-count gates (calendar dates NEVER verdict a format)
Dec 28 / Jan 10 / Jan 20 / Mar 31 are operation reviews only. No verdict before n=5.
- **Gate 1, episode 5 — Pulse Check, retention ONLY, ignore raw views:**
  KILL if median viewed-vs-swiped (VvS) <58% AND median APV <70% (30-42s) or <62% (45-58s).
  REVISE_ONCE (fix pacing/hook from flop log, run 5 more, final check at Gate 2) if
  VvS >=65% but APV lags, or mid-band.
  ADVANCE if VvS >=65% AND APV >= channel median (or >=75% at 30-42s / >=68% at 45-58s).
  APV bars are length-adjusted + relative to channel median. Rigid 85% APV is KILLED.
  VvS source: manual Studio VvS if present, else engaged-rate proxy from yt_tail outputs,
  always tagged `vvs_source`; if neither exists state = `COLLECTING` with what's missing.
- **Gate 2, episodes 10-12 — Graduation:** PROMOTE to a core slot only if Gate 1 retention
  holds AND >=1 of: median D0-3 engaged views >=1.25x matched-control baseline; D4-14 tail
  ratio >=20%; YT_SEARCH >=15% of traffic; shares/1k >=4.0 with baseline+ subs/1k.
  PAUSE_FOR_TAIL at 10 + re-check Day-30 tail if retention strong + nostalgia/search DNA but
  flat burst (0.7-1.24x); auto-recheck when >=5 episodes reach 30d+.
  Else KILL. Pilot #3's old "<1,500 views twice" kill is KILLED (seed-pool noise) — never
  kill on 2-video raw views, anywhere in your code.
- **Gate 3, 20+ mature (30d+) episodes — Core Pivot:** shift 2+ slots only if D0-30 engaged
  views >=1.3x legacy core AND D15-30 tail >= core. (Use 1.3x; note 1.3-1.5x range in README.)
- States: `COLLECTING`, `ADVANCE_TO_GATE2`, `REVISE_ONCE`, `PROMOTE`, `PAUSE_FOR_TAIL`,
  `KILL`, `CORE_PIVOT`, plus `LAB_LOCKED_STANDARD_FIRST_20` (GC/GH) and protected
  `LEGACY_CORE` / nostalgia anchor. Every decision carries a human-readable reason with the
  actual numbers that fired it. **No auto-promote/kill in production**: output is a
  recommendation dashboard for Moth -> Cherie advice-first decision. Say so in README.

### Matched controls (ChatGPT rule, adopted)
Every gate verdict compares format vs matched control episodes: same channel, similar slot,
similar topic category, similar trend conditions. Channel-relative ratio = format median /
matched-control median. Never raw cross-channel views. If topic/slot metadata is missing in
current inputs, fall back to same-channel core median and label the control quality honestly
(`matched` vs `channel_median_fallback`) — propose the metadata fields in README.

### Two scores per format, always separate (ChatGPT rule, adopted)
1. **CONSISTENCY** = median relative performance vs matched controls + % episodes beating
   controls + spread. Promotion requires consistency.
2. **VIRAL CEILING** = breakout frequency/magnitude (>=5x median). Upside only — a format
   with many flops + 2 lottery breakouts is NOT a good format and must not promote on ceiling.
Episode is the experimental unit: platforms/views/impressions NEVER multiply sample size.
Rank by medians or log-views winsorized/capped at 3x median, never uncapped means.

### Paired sibling format tests (Sonnet rule, adopted)
When the same footage/moment goes to sibling channels, assign DIFFERENT pilot formats across
channels and rotate assignments. Inputs may carry `pair_id` + `format_id` per channel
(Brad logs them in owner-insights returns; Moth logs in handoff manifests). Your code:
group by pair_id when present, report paired deltas (retention first, views second) and
rotation coverage; absent pair_id = labeled gap, not an error.

### Thompson sampling graduation (Sonnet rule, adopted — encode as a locked gate, do not run it)
Bandit allocation is BANNED until BOTH: date >= Jan 20, 2027 AND >=20 episodes/arm.
Then: Thompson sampling on APV+VvS composite reward (never raw views), 15% floor / 50% cap
per surviving arm, humans only add/remove formats. Your code reports
`thompson_eligible: false` with both conditions' current values until both are met; do not
implement the sampler itself in this task — just the eligibility check + spec in README.

### Queues (medians only)
- Breakout queue: >=5x channel/platform median within 24h (use <=3d window on current data,
  label the window) -> follow-up + sibling versions within 24h.
- Flop queue: <0.5x median at ~24h -> one-line human cause (hook/moment/timing-peaked/
  demo-mismatch/packaging/distribution-block/unknown). Your code queues; humans diagnose.
  Same cause 3+ times in 7 days = flag (if cause data present in inputs).

## Acceptance — test on real scorecard data, show your work

1. Run `sprint_gates.py` against the real Dec 14 inputs in this repo
   (`aidiaries-stats/stats.json`, `aidiaries-stats/owner-insights/*.json`) plus a scorecard
   in the documented current schema. Commit inputs-used list + outputs in evidence folder.
   Expected honest result today: AiDiaries Lab open with no pilot episodes yet (or
   COLLECTING), GC/GH `LAB_LOCKED_STANDARD_FIRST_20`, most retention/tail fields
   "collecting" (OAuth + history limits above). A run that invents VvS/APV/tail numbers
   FAILS acceptance.
2. Synthetic-fixture test proving each state fires correctly: COLLECTING (n<5), Gate 1
   KILL / REVISE_ONCE / ADVANCE, Gate 2 PROMOTE / PAUSE_FOR_TAIL / KILL, Gate 3 CORE_PIVOT,
   overflow warning, unknown format_id warning, Thompson ineligible. Commit fixture +
   expected-vs-actual output. Fixtures must be clearly labeled synthetic, never mixed into
   real evidence.
3. Deterministic: same inputs -> byte-identical JSON (sorted keys, stable ordering).
4. Anonymity scrub: zero personal names/emails/account IDs in code, README, evidence
   (channel public names/handles only). Grep and report zero hits.
5. Report back with: commit hash, files changed, real-run headline states per channel,
   fixture pass/fail per state, every gap/label you had to emit, and any rule above you
   think is wrong — flagged for Cherie's decision, not silently changed.

## Hard constraints

- Free only, $0: stdlib Python, no paid APIs, no new accounts, no spend.
- Real footage / entertainment-not-chores brand rules are upstream of you; nothing in this
  task changes content rules. No AI-generated imagery anywhere in deliverables.
- Do not touch: stats.json, OWNER-INSIGHTS-SPEC.md, dashboard, comms/, handoff folders,
  games/. Your write surface is `tools/analytics/` only.
- If a constraint above blocks the best implementation, flag it explicitly in your report
  for Cherie — never silently obey or break a locked rule.
