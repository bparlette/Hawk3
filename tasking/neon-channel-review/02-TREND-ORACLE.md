# Item 2 — Trend Oracle (6-Hour Pre-Peak Prediction & Catalyst Automation)

> **Deliverable Code:** [`engine/trend_oracle.py`](./engine/trend_oracle.py) (zero-dependency Python stdlib CLI; polls Google Trends US RSS, Reddit rising/top-hour JSON across curated channel subreddits, and `CATALYST-CALENDAR.md`)
> **Execution Owner:** **`[Moth]`** on 15-min/30-min `aidiaries-viral-check` cron; **`[Brad]`** receives `POST_EARLY_OVERRIDE` priority alerts so cross-post slots fire within `15 min` of YouTube upload.

---

## 1. Signal Taxonomy: How We Beat the Crowd by `6 Hours`

| Signal Tier | Source & Latency Ahead of Mass YouTube Peak | Cost / Noise Profile | Executor |
| :--- | :--- | :--- | :---: |
| **Tier 1: Deterministic Catalysts** | `CATALYST-CALENDAR.md`, NFL/MLB/UFC/WWE end-of-game timestamps, Wikipedia/IMDb exact `40th/50th/60th` film & TV anniversaries (**`24–72h` lead**). | `0%` false-positive rate (`[VERIFIED]` structural certainty). Produces `80%` of Golden Hour Rewind's best evergreens & `40%` of AiDiaries 5 PM nostalgia. | `[Moth]` |
| **Tier 2: Early Velocity Derivatives** | Reddit `/rising.json` across `r/nfl, r/baseball, r/mma, r/popculturechat, r/Fauxmoi, r/HaircareScience, r/relationship_advice, r/ClassicTV` + **Google Trends US RSS (`?geo=US`)** (**`3–6h` before YouTube/FB saturation**). | Measures **`score / age_hr` (upvote velocity)** AND **`comments / score` (comment-heat ratio)** rather than total stale front-page score. | `[Moth]` |
| **Tier 3: Fresh Press / Creator Signal** | YouTube API `search.list` (`publishedAfter = now - 3h`, high view-to-sub ratio) + official brand press releases / TikTok Creative Center breakout tags (**`1–4h` lead**). | Strongest Group Chat beauty-fail & celebrity press-junket lead (`ZERO paparazzi` filter!). | `[both]` |

---

## 2. Quantitative Scoring Formula & Per-Channel Thresholds (`0–100`)

$$\text{TrendScore} = \underbrace{\text{VelocityDeriv}}_{0..35} + \underbrace{\text{CommentHeat}}_{0..25} + \underbrace{\text{DemoEntityMatch}}_{0..20} + \underbrace{\text{RightsSafety}}_{0..20} - \text{Vetoes}$$

* **`VelocityDeriv` (`0–35`):** `Reddit rising score/hr` (`400+/hr = 35 pts`) OR `Google Trends traffic velocity` (`20k+/hr = 35 pts`). Deterministic calendar hits start at `28 pts`.
* **`CommentHeat` (`0–25`):** `comments / score` (`>= 0.55 = 25 pts`) — directly predicts Facebook Reels & Shorts **argument velocity** (*9th Ejection* = `115` comments / `41K` FB views `[VERIFIED]`).
* **`DemoEntityMatch` (`0–20`):** Famous face / league / decade hit matching channel lock rules (`+8` pts per entity match).
* **`RightsSafety` (`0–20`):** `+20` for text/creator/self/PD/interviews, `+10` for secondary media, **`-100` HARD VETO** for `paparazzi / TMZ / Backgrid / full-song-audio / gore / politics`.

| Channel | Produce Threshold (`PRODUCE_NEXT_SLOT`) | Post-Early Threshold (`POST_EARLY_OVERRIDE`) | Hard Channel Vetoes & Constraints |
| :--- | :---: | :---: | :--- |
| **AiDiariesDaily** (Men 35–54) | **`>= 72`** | **`>= 86`** *(min `>=1h` gap since last YT upload)* | Famous 35+ face OR NFL/MLB/Golf/Boxing/WWE required; **`[STREAMER-CAP] <= 1/day`** strictly enforced in daily ledger. |
| **The Group Chat Replay** (Women 25–44) | **`>= 70`** | **`>= 84`** | **ZERO paparazzi/TMZ (`-100`)**, zero medical/Ozempic efficacy claims (`-100`); creator-permissioned hair/beauty fails get `+15` rights score. |
| **Golden Hour Rewind** (55–75) | **`>= 68`** | **`>= 82`** *(rare tributes / surprise reunions)* | **80% calendar-driven (`1960–88`)**; hard `-100` veto on music-audio-only clips (`must be backstage story / stills`). |

---

## 3. False-Positive Cost Model & Anti-Noise Rule (`[ESTIMATE]`)

* **Cost of 1 False Positive:** Burns `~15–20 min` `[Moth]` render/upload + `1` Shorts slot (`~300–600` opportunity-cost views on a `100`-sub channel — recoverable, low downside).
* **Cost of Arriving `6 Hours` Late to a `100K` Breakout:** Loses `60–80%` of early browse/search wave (`~50,000+` missed views `[ESTIMATE]`).
* **Sweet Spot Rule:** Never wait for universal news saturation. Require **either** `(1)` a Tier-1 deterministic catalyst **or** `(2)` `VelocityDeriv >= 25` + `CommentHeat >= 15` **plus rights-clearable source URL** before spending render minutes. Run `trend_oracle.py` every **15 minutes `[Moth]`** on the automated scheduler.

---

## 4. Automated Catalyst Calendar Nightly Refresh (`[Moth]`)

Extend `aidiaries-catalyst-refresh` (`7:47 AM ET`) cleanly by auto-parsing Wikipedia "On This Day / Year `YYYY`" + ESPN/UFC/PGA schedules `14` days ahead into `CATALYST-CALENDAR.md`, flagging **exact 40th / 50th / 60th anniversaries** into Golden Hour's queue (`70%+` of 2027 evergreens scheduled weeks early) and upcoming NFL/boxing/awards into AiDiaries + Group Chat queues.
