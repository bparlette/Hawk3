# Sequential Sprint Gate Report

- **As of:** `2026-12-14T07:32:00-05:00`
- **Policy:** Recommendation-only (`auto_actions_enabled: false`)
- **Schema:** `sprint_gates.v1`

## 1. Channel States

| Channel | Handle | Lab Status | Ep Count / Remaining | Active Pilot | Headline State |
|---|---|---|---|---|---|
| AiDiariesDaily | @AiDiariesDaily | `LAB_OPEN` | 119 / 0 | `none` | `COLLECTING_NO_FORMAT_TAGS` |
| GoldenHourRewindDaily | @GoldenHourRewindDaily | `LAB_LOCKED_STANDARD_FIRST_20` | 5 / 15 | `none` | `LAB_LOCKED_STANDARD_FIRST_20` |
| TheGroupChatReplay | @TheGroupChatReplay | `LAB_LOCKED_STANDARD_FIRST_20` | 3 / 17 | `none` | `LAB_LOCKED_STANDARD_FIRST_20` |

- **AiDiariesDaily**: Lab OPEN (11 AM ET fixed); 26 Shorts loaded without format_id tags yet.
- **GoldenHourRewindDaily**: 5/20 standard episodes published; 15 remaining before 11 AM ET Lab opens.
  - Parked eligible formats until ep20: `['still_photo_time_capsule', 'two_eras_same_play']`
- **TheGroupChatReplay**: 3/20 standard episodes published; 17 remaining before 11 AM ET Lab opens.

## 2. Format Gate Decisions, Consistency vs Viral Ceiling

_No format-tagged pilot episodes present yet; all open pilot slots remain `COLLECTING`._

## 3. Paired Sibling Format Tests (`pair_id`)

- **Status:** `gap_no_pair_id_tags` (`pairs_count: 0`)
- **Note:** No pair_id tags found in current inputs (labeled gap, not an error).

## 4. Thompson Sampling Gate

- **`thompson_eligible`:** `False`
- **Date Check (`>= 2027-01-20`):** `as_of=2026-12-14` -> `False`
- **Sample Check (`>= 20` eps/arm):** `min_arm=0`, `arms={'AiDiariesDaily::core': 0}` -> `False`
- **Reason:** LOCKED: as_of date 2026-12-14 < unlock_date 2027-01-20; only 1 surviving arm(s) on open channels (need >= 2)

## 5. Median-Only Breakout (>= 5x) & Flop (< 0.5x) Queues

- **Breakout candidates (`>= 5.0x` platform median):** 12
  - `GoldenHourRewindDaily` [YouTube] `gh02` (Dick Van Dyke at 101: Still Dancing, Still Smiling): 970 vs median 1.0 (970.0x, current_snapshot_within_3d_target_24h)
  - `GoldenHourRewindDaily` [YouTube] `gh01` (John Travolta, December 12, 1977: The Night Disco Took Over): 495 vs median 1.0 (495.0x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [TikTok] `ep56` (Ed O'Neill): 111,200 vs median 588.0 (189.116x, current_snapshot_within_3d_target_24h)
  - `TheGroupChatReplay` [YouTube] `gc01` (Group Chat ep1: 16-Month-Old Punch Got Flowers From Hundreds. Too Much?): 1,200 vs median 8.0 (150.0x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [Facebook] `ep56` (Ed O'Neill): 41,715 vs median 338.0 (123.417x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [Facebook] `unnumbered:9th Ejection` (9th Ejection): 41,680 vs median 338.0 (123.314x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [Threads] `ep71` (ep71 RDJ/Kai): 75 vs median 3.0 (25.0x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [Facebook] `ep72` (ep72 Rogan/UFC): 3,297 vs median 338.0 (9.754x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [TikTok] `unnumbered:Lady Gaga` (Lady Gaga): 4,794 vs median 588.0 (8.153x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [TikTok] `ep73` (Hundreds Lined Up For Punch. He Was 16 Months Old.): 4,176 vs median 588.0 (7.102x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [YouTube] `unnumbered:Rick Moranis` (Rick Moranis): 21,000 vs median 3,900.0 (5.385x, current_snapshot_within_3d_target_24h)
  - `AiDiariesDaily` [YouTube] `unnumbered:Joshua` (Joshua): 20,000 vs median 3,900.0 (5.128x, current_snapshot_within_3d_target_24h)
- **Flop candidates (`< 0.5x` platform median):** 24
  - `AiDiariesDaily` [Instagram] `ep64` (Punch Held His Toy. Today He Let Go.): 0 vs median 123.0 (0.0x) — cause: `unknown`
  - `AiDiariesDaily` [Instagram] `ep71` (ep71 RDJ/Kai): 0 vs median 123.0 (0.0x) — cause: `unknown`
  - `AiDiariesDaily` [Instagram] `ep72` (ep72 Rogan/UFC): 0 vs median 123.0 (0.0x) — cause: `unknown`
  - `AiDiariesDaily` [Instagram] `unnumbered:Don McLean` (Don McLean): 0 vs median 123.0 (0.0x) — cause: `unknown`
  - `AiDiariesDaily` [Instagram] `unnumbered:Drake` (Drake): 0 vs median 123.0 (0.0x) — cause: `unknown`
  - `AiDiariesDaily` [Instagram] `unnumbered:Rick Moranis` (Rick Moranis): 0 vs median 123.0 (0.0x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:9th Ejection` (9th Ejection): 1 vs median 588.0 (0.002x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Haliburton` (Haliburton): 2 vs median 588.0 (0.003x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Joe Burrow` (Joe Burrow): 2 vs median 588.0 (0.003x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:RDJ/Simu` (RDJ/Simu): 2 vs median 588.0 (0.003x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Top 5` (Top 5): 2 vs median 588.0 (0.003x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Cowboys` (Cowboys): 3 vs median 588.0 (0.005x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Mbappe` (Mbappe): 3 vs median 588.0 (0.005x) — cause: `unknown`
  - `AiDiariesDaily` [Facebook] `unnumbered:Top 5` (Top 5): 6 vs median 338.0 (0.018x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `ep76` (Josh Allen Broke Jim Kelly's Record. Then He Refused To Score.): 841 vs median 3,900.0 (0.216x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Nvidia` (Nvidia): 174 vs median 588.0 (0.296x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `unnumbered:Mbappe` (Mbappe): 1,200 vs median 3,900.0 (0.308x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `unnumbered:Nvidia` (Nvidia): 1,200 vs median 3,900.0 (0.308x) — cause: `unknown`
  - `AiDiariesDaily` [Threads] `unnumbered:Nvidia` (Nvidia): 1 vs median 3.0 (0.333x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `unnumbered:Speed robot` (Speed robot): 1,300 vs median 3,900.0 (0.333x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `unnumbered:Haliburton` (Haliburton): 1,600 vs median 3,900.0 (0.41x) — cause: `unknown`
  - `AiDiariesDaily` [TikTok] `unnumbered:Speed robot` (Speed robot): 242 vs median 588.0 (0.412x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `unnumbered:Cowboys` (Cowboys): 1,700 vs median 3,900.0 (0.436x) — cause: `unknown`
  - `AiDiariesDaily` [YouTube] `ep75` (1,099 Days: Army Finally Beat Navy 27-24): 1,900 vs median 3,900.0 (0.487x) — cause: `unknown`
- **Fresh/age-unconfirmed episodes excluded from Flop queue (`< 12h` / `watch`):** 3 (gh03/YouTube, gh05/YouTube, gc03/YouTube)

## 6. Warnings & Data Quality Flags

### Honest Data Gaps & Quality Flags
- `episode_id_collision` [warning]: {'code': 'episode_id_collision', 'severity': 'warning', 'episode_id': 'ep56', 'stats_title': "Ed O'Neill", 'owner_insights_label': 'ep56 EN 9th Ejection', 'action': 'not_merged_kept_separate'}
- `format_id_missing_upstream` [info]: Upstream stats.json / owner-insights do not yet carry format_id tags; pilot formats remain COLLECTING.
- `history_span_short` [info]: Owner-insights snapshot history is under 7 days; 24h/7d/14d baselines remain collecting.
- `pair_id_missing_upstream` [info]: No pair_id sibling tags present in current inputs; paired sibling analysis reports gap.
- `tail_math_absent` [info]: No tail_math JSON supplied; D0-3/D4-14/D15-30 tail fields remain null unless supplied per episode.
- `tiktok_owner_insights_undercount` [warning]: {'code': 'tiktok_owner_insights_undercount', 'severity': 'warning', 'episode_label': "ep53 (Ed O'Neill)", 'owner_insights_views': 50615, 'public_grid_views': 111200, 'owner_metrics_collected_at': '2026-12-12T15:51:53Z', 'action': 'treat_owner_insights_tiktok_as_floor_preserve_public_count'}
- `yt_tail_oauth_unavailable` [info]: No yt_tail OAuth output supplied (blocked/unauthenticated); engaged_rate/APV/YT_SEARCH/shares remain collecting.

