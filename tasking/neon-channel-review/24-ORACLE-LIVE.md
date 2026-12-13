# 24 · ORACLE LIVE PROOF (LOGGING MODE, REAL PRE-POST SIGNALS & NICHE GATE)

> **Scope:** Fixes all Round 2 Item 5 adjudication failures: removes Reddit anonymous polling by default (`$0` Wikimedia/ESPN/Google Trends/Catalyst replace it), eliminates circular backtesting, proves a two-observation (`>= 5` real minutes apart) live run with zero fabricated velocity, enforces a **Niche / Marquee Prior Gate** blocking routine college basketball across both ESPN and `CATALYST-CALENDAR.md`, adds live `--log-jsonl` + `stats.json` breakout-history priors (`mode: "LOGGING_ONLY_NO_AUTO_QUEUE"`), and ships `engine-v2/early_signal_probe.py` (`T-6h` live SSE prototype).

---

## 1. Real-Signal Architecture & Reddit OAuth vs Wikimedia / ESPN `$0` Decision

- **Decision:** **Drop Reddit (`include_reddit: bool = False` default; flag `--include-reddit` only if OAuth credentials are provisioned later).** Rely on 4 zero-cost (`$0`) unauthenticated live feeds + local breakout history:
  1. **Wikimedia Pageviews Top + Wikimedia EventStreams SSE** (`wikimedia.org` REST v1 + `stream.wikimedia.org/v2/stream/recentchange`, HTTP 200).
  2. **ESPN Live Scoreboards** (`nfl`, `nba`, `cfb`, `mcb` — scores, live quarter/clock, margin, AP `curatedRank.current`).
  3. **Google Trends US Daily RSS** (`trends.google.com/trending/rss?geo=US`).
  4. **`CATALYST-CALENDAR.md`** (`58` parsed rows `[measured]`, live/after/T-6h proximity).
  5. **Local `stats.json` Breakout-History Prior (`load_breakout_priors()`):** Dynamically extracts `>= 5.0x` breakout entities (`punch: 14.5`, `ed o'neill: 10.0`, `rogan/ufc: 7.6`, `mick jagger/de niro/snl: 5.9` `[measured]`).
- **Why Reddit lost (`$0` ROI comparison):** Anonymous `reddit.com/r/*/rising.json` intermittently 403/429s from datacenter IPs (requiring OAuth app credentials + 60–100 QPM quota policing), whereas Wikimedia/ESPN/Google Trends returned `OK` in `0.29s–1.28s` `[measured]` with `0` auth tokens, `0` rate-limit bans, and zero bot-disclosure risk.

---

## 2. Niche / Marquee Prior Gate & Real-Run Bug Fixes

Live testing (`t0 -> t1`) during Round 3 caught three concrete bugs in the legacy oracle and fixed all of them immediately:
1. **Routine college sports leak via `CATALYST-CALENDAR.md`:** `LSU vs Houston` in `CATALYST-CALENDAR.md` had initially bypassed an `espn_mcb`-only filter. Fixed by checking both `source in {"espn_mcb", "espn_cfb"}` and college-sport title/lane patterns (`MARQUEE_COLLEGE_RE` requires BOTH teams Top-10 or marquee keywords: Army-Navy, March Madness, Final Four, National Championship, CFP, etc.).
2. **`"tigers"` substring collision:** `aidiaries` entity `"tigers"` (intended for Detroit Tigers) matched `"LSU Tigers at Houston Cougars"` `[1, 14]`, preventing `NICHE_ROUTINE_COLLEGE_SPORTS`. Changed to `"detroit tigers"`; all `3` live routine MCB games tested immediately vetoed at `0.0 | VETO (NICHE_ROUTINE_COLLEGE_SPORTS)`:
   - `LSU Tigers at Houston Cougars (Final)` (`ranks: [1, 14]`) -> `0.0 VETO` `[measured]`
   - `USC Trojans at Texas Tech Red Raiders (Final)` (`ranks: [8, 22]`) -> `0.0 VETO` `[measured]`
   - `Western Carolina Catamounts at Virginia Cavaliers` (`ranks: [11, 99]`) -> `0.0 VETO` `[measured]`
3. **Zero-demo-fit calendar bleed:** Fixed `demo_pts < 6.0` verdict rule so zero demographic fit (`0.0` on Golden Hour 55–75 / Group Chat 25–44 during NFL SNF) returns `PASS` rather than `WATCH_30M`.

---

## 3. Live 2-Observation Velocity Proof (`t0` -> `t1`, Real 5.6-Min Wall Clock)

Velocity (`velocity_per_hr`) stays `None` (`COLD_1_OBS`) on a first poll and is **only** computed once two live polls are separated by `>= 5.0` real minutes (`dt_hr >= 0.0833`) against persistent `/tmp/r3_work/r3_oracle_vel_state.json`. Every scored row is appended to `engine-v2/proof/r3_oracle_live.jsonl` with full `raw_inputs` (`mode: "LOGGING_ONLY_NO_AUTO_QUEUE"`).

| Run | Timestamp ET `[measured]` | Raw Candidates `[measured]` | All `$0` Live Feeds Health `[measured]` | Top AiDiaries Candidate `[measured]` | Velocity Status / Measured `vel_hr` `[measured]` |
|---|---|---:|---|---|---|
| **`t0` (`r3_oracle_live_t0.json`)** | `2026-12-13T17:46:06-05:00` | `79` | `catalyst=OK(58)`, `gt=OK(10)`, `espn=OK(20)`, `wiki=OK(18)`, `reddit=DISABLED` | `NFL SNF: Packers at Bills` (`54.0 PRODUCE_NEXT_SLOT`) | `COLD_1_OBS` (`null`, `vel_pts=0.0`) |
| **`t1` (`r3_oracle_live_t1.json`)** | `2026-12-13T17:52:00-05:00` | `79` | Same (`0.29s–1.08s` latency, `0` errors) | `NFL SNF: Packers at Bills` (`54.0 PRODUCE_NEXT_SLOT`), `Raptors at Thunder (2:39 - 4th)` (`52.0 WATCH_30M`), `Anthony Joshua` (`45.0 WATCH_30M`), `SNL Chalamet` (`44.0 WATCH_30M`) | `MEASURED_2PLUS_OBS`, `dt_hr=0.098` (`~5.9 min`), `vel_hr=0.0` |

- **Honest limitation exposed by real run:** Over a 5.9-minute window, static `CATALYST-CALENDAR.md` weights, daily completed Wikimedia pageviews, and ESPN score-tier buckets did not cross integer step changes, so measured `velocity_per_hr` printed cleanly as **`0.0`** (`vel_pts = 0.0`) rather than inventing synthetic movement. Google Trends RSS updates hourly and ESPN live states move meaningfully over `>= 15–30 min` game transitions (`3rd -> 4th qtr / Final`), which matches Moth's planned `30-min` poll cadence.

---

## 4. Worked Dec 13 Candidate Validation (`engine-v2/proof/r3_oracle_worked_dec13.json`)

Scored Dec 13's real active slate using live `stats.json` priors (`ep73` `14.5x`, `ep74` `5.9x`, `ep72` `7.6x`, `ed o'neill` `10.0x`), Dec 13 Army-Navy (`27-24`), Dec 12/13 Travolta (`gh01`), and a routine MCB control:

| Dec 13 Candidate `[measured]` | AiDiaries `[measured]` | Group Chat `[measured]` | Golden Hour `[measured]` | Why the Priors & Gates Behaved Correctly |
|---|---|---|---|---|
| **Punch 16-Mo Zoo Line** (`14.5x` TT breakout) | `70.0` (`POST_EARLY_OVERRIDE`) | `79.0` (`POST_EARLY_OVERRIDE`) | `61.0` (`PASS` — demo_pts `4.0 < 6.0`) | Breakout prior (`punch: 14.5x`) + Group Chat `viral` lane boosted GC `#1` while correctly filtering GC-native from GH `55-75`. |
| **Army Beat Navy 27-24** (`ep75`, `ep` marquee) | `82.0` (`POST_EARLY_OVERRIDE`) | `67.0` (`PASS`) | `67.0` (`PASS`) | `is_marquee_college=True` bypassed MCB/CFB niche block; sports lane only scored AiD (`82.0`), zero off-demo bleed into GC/GH. |
| **Mick Jagger Played De Niro's Wife on SNL** (`ep74`, `5.9x` TT) | `75.0` (`POST_EARLY_OVERRIDE`) | `75.0` (`POST_EARLY_OVERRIDE`) | `72.0` (`POST_EARLY_OVERRIDE`) | Rare 3-channel cross-demo famous face + TV lane + `5.9x` prior (`mick`, `jagger`, `niro`, `snl`). |
| **Joe Rogan UFC Cage Dance** (`ep72`, `7.6x` FB) | `75.0` (`POST_EARLY_OVERRIDE`) | `57.0` (`PASS`) | `57.0` (`PASS`) | `rogan` (`7.6x`) + `mma` lane locked strictly to AiDiaries. |
| **Cal Poly at Portland (MCB Final, margin 2)** | `0.0` (`VETO: NICHE_ROUTINE_COLLEGE_SPORTS`) | `0.0` (`VETO`) | `0.0` (`VETO`) | Routine non-Top-10 MCB game killed cleanly across all 3 channels. |
| **John Travolta SNF 1977 (`49th` wk, `gh01`)** | `42.0` (`PASS`) | `42.0` (`WATCH_30M`) | `58.0` (`PRODUCE_NEXT_SLOT`) | Anniversary match + `travolta`/`saturday night fever` surfaced `PRODUCE_NEXT_SLOT` selectively on Golden Hour. |

---

## 5. `T-6h` Pre-Velocity Prototype (`engine-v2/early_signal_probe.py`)

What predicts a breakout ~6 hours *before* daily search velocity registers on Google Trends? Simultaneous **live edit acceleration across multiple independent Wikipedia editors** + **late tight-margin game triggers** + **`T-6h` scheduled cultural drops**. We built and ran `$0` `early_signal_probe.py` (`engine-v2/proof/r3_early_signal_live.json`):
- **Wikimedia EventStreams SSE (`stream.wikimedia.org/v2/stream/recentchange`, `25.07s` live capture):** Parsed **`762` raw SSE events**, **`33` non-bot `enwiki` NS=0 human edits** across **`33` unique articles** (`0` errors; note ESPN endpoint initially 403'd with a `mailto:` UA until split into `ESPN_USER_AGENT`, after which all 3 feeds returned `OK`).
- **ESPN Live Pre-Finish Watch:** Caught **`7` live tight/OT alerts** including `Raptors at Thunder (102-101, 4:14 - 4th, margin=1)`, `Ravens 32-33 Buccaneers`, `Patriots 9-10 Vikings`, `Commanders 22-19 OT Texans`.
- **Catalyst `T-6h` Prep:** Flagged **`2` pre-drop alerts**: `NFL SNF Packers at Bills` (`2.54h` ahead) and `Geminid meteor shower peak night` (`3.21h` ahead).
- **Honest gap:** A 25-second CLI snapshot sees ~1 edit per article (`2.4–4.8 edits/min`); isolating real viral surges (`>= 4` **distinct editors** within `5` minutes on a non-bot enwiki page) requires running `stream_wikipedia_live_velocity()` as a rolling `300s` background buffer alongside Moth's cron, not a one-shot 25s CLI call.

---

## 6. 14-Day Logging Protocol, Moth 30-Min Hook & Auto-Queue Graduation Bar

- **Days 1–14 Rule (`LOGGING_ONLY`):** Every 30 minutes before an AiDiaries (`7a/12p/5p/8:15p ET`) or Group Chat (`7:30a/12:15p/3:30p/7:30p ET`) slot, Moth appends `trend_oracle_v2.py --state ... --log-jsonl ...` to `r3_oracle_live.jsonl` and displays the top-3 raw-input table during her `30-min` pre-post viral recheck (`PIPELINE.md` lock). **Oracle never overrides human judgment during Days 1–14.**
- **After each episode hits 24h**, stats logger joins published episodes against logged `r3_oracle_live.jsonl` candidates to measure out-of-sample precision & breakout recall (`>= 5x` platform median).
- **Exact Promotion Bar to Turn On Auto-Queue (after `>= 14` days & `>= 40` logged episodes `[target]`):**
  1. Top-2 oracle picks on `>= 2` platforms achieve **Precision@2 `>= 60%`** (human/Cherie editor approves without swap), AND
  2. Oracle-selected topics beat human baseline median views (`>= 1.5x` 24h median across `>= 15` treated vs `>= 15` control slots `[target]`), AND
  3. **Routine/Niche False-Positive Rate = `0%`** (`0` unapproved niche college or non-35+ streamer picks surfaced in Top 1).
- **Exact Kill Bar:** If Precision@2 `< 40%` at Day 14 OR `> 2` off-demo/niche false positives fire in Top 1 during Days 1–14, freeze scoring weights and reduce `trend_oracle_v2.py` to raw RSS/ESPN alert feed only (`CATALYST-CALENDAR.md` + Moth editorial pitch).

---

## [Cherie decision]
- `[Cherie decision]` Keep `trend_oracle_v2.py` in `LOGGING_ONLY` mode feeding Moth's existing `30-min` pre-post viral check for 14 days (`Dec 14–Dec 28`), with anonymous Reddit permanently disabled (`include_reddit=False`)? (**Adopt** / Reject — zero API cost, zero circularity, enforces Niche Gate immediately)
- `[Cherie decision]` Adopt the quantitative Day-14 auto-queue graduation bar (`>= 40` episodes, `Precision@2 >= 60%`, `>= 1.5x` median lift, `0` niche college false positives) before granting Oracle auto-queue authority? (**Adopt** / Reject)
- `[Cherie decision]` Run `early_signal_probe.py` SSE watcher as a lightweight 5-min rolling daemon on Moth's host (filtering `>= 4` distinct enwiki human editors / 5 min) once 14-day logging proves baseline utility? (**Adopt after Day 14** / Defer)
