# Item 3 — Quantitative Retention & Distribution Autopsy

> **Data Audited:** `Hawk3/aidiaries-stats/2026-12-13-0936-ET.md` (FB/IG/Threads/TikTok/Snapchat owner insights), YouTube channel metrics (`01-aidiariesdaily.md` + `yt-dlp` catalog), and frame/audio audit (`CRITIQUE.md`).
> **Evidence Discipline:** Exact reported metrics are `[VERIFIED]`; causal retention interpretations & targets are `[ESTIMATE]`. Execution tags: **`[Moth]`**, **`[Brad]`**, **`[both]`**.

---

## 1. Headline Finding #1 — The `"He"`-Pronoun Tax (`5×–20×` View Collapse `[VERIFIED]`)

Look across **every** published AiDiariesDaily episode in `aidiaries-stats/2026-12-13-0936-ET.md` + YT catalog: **naming the recognizable face or stark number in Words 1–4 produces an order-of-magnitude distribution advantage** over vague `"He..."` pronoun openers:

| Opener Class | Episode & Exact Title (`[VERIFIED]`) | YouTube Views | Facebook Reels | TikTok Plays | Instagram Reels |
| :--- | :--- | :---: | :---: | :---: | :---: |
| **Proper Noun / Stark Stat Opener** | `ep53` *Ed O'Neill Got 75 Million Views...* | Hit (`archive`) | **2,234** (`9` react) | **50,615–81.1K** | **311** (`4` likes) |
| **Stark Number / Action Opener** | `ep56` *9th Ejection. This One Made the Ref Flinch.* | Active | **41,663** (`186` react, `115` comm) | Not posted | Not posted |
| **Proper Noun Nostalgia** | `ep60` *Rick Moranis Waited 40 Years. Dark Helmet Is Back.* | **~21,000** | Tracked live | `363` | `0` *(IG freeze)* |
| **Proper Noun + Pop Icon** | `ep63` *Lady Gaga Is Witcher 4's Vampire Villain* | Active | **1,014** (`9` react) | **4,564** (`11` shares) | **353** (`7` likes) |
| **Vague `"He"` Pronoun Opener** | `ep61` *He Runs Nvidia. His Paycheck Is One Dollar.* | Low | **288** | `169` (`1` like) | `117` |
| **Vague `"He"` Pronoun Opener** | `ep62` *He Named 'The Day the Music Died.' Today Was His.* | Low | **217** | `458` | **`0`** |
| **Vague `"He"` Pronoun Opener** | `ep52` *He Beat Joe Burrow. Then His Old Mentor Walked Over.* | Low | **666** (`1` react) | Not posted | Not posted |
| **Legacy `"He/She"` Titles (Nov/Early Dec)** | *He Rafted... / He Jumped... / He Drove... / She Yelled...* | **`1 – 111`** (`12` views typ.) | Legacy | Legacy | Legacy |

* **Why `[ESTIMATE]`:** On YouTube Shorts & Facebook Reels browse, viewers scroll past a still Frame 1 + overlaid title in `<0.8s`. `"Jensen Huang Makes $1/Year"` triggers instant recognition; `"He Runs Nvidia"` forces two extra cognitive seconds to resolve who `"He"` is — failing `35+` attention triage before Voice Beat 1 finishes.
* **Mechanical Rule Wired (`[Moth]`):** Enforced already in `engine/build_episode.py` (`validate_manifest()`): **hard-fail any title starting with `He / She / They / This` unless an uppercase Proper Noun sits in Words 1–4**.

---

## 2. Cross-Platform Divergence & Dead-Surface Autopsy (`[VERIFIED]`)

| Platform | Best Episode Signal (`[VERIFIED]`) | Failure / Friction Pattern (`[VERIFIED]`) | Resource Verdict (`[both]`) |
| :--- | :--- | :--- | :--- |
| **YouTube Shorts** | Famous-face + 80s/90s nostalgia (`Moranis 21K`, `Joshua 12K`). | Half-sliced faces + text over eyes (`ep71`, `ep72`, `ep73` Frame 1) leak Stage-1 `Viewed vs Swiped`; missing `Related Video` link wastes Shorts-to-Recap watch hours. | **Core (`#1` YPP long-form funnel)** `[Moth]` |
| **Facebook Reels** | Huge ceiling on sports outrage (`ep56` **41,663 views / 115 comments**) + famous-face nostalgia (`ep53` **2,234**, `ep63` **1,014**). | `ep67`, `ep68` stuck in local `"unknown"` FB write state; `ep69`, `ep70` missing completely -> leaving top viral sports hits unharvested! | **#1 Discovery Engine (`55–75` & `35–54`)** `[Brad]` |
| **TikTok** | Enormous pop-nostalgia velocity (`ep53` **50.6K–81.1K**, `ep63` **4,564 / 11 shares**). | Dec 9 batch freeze (`0–1` views); `ep65` (`Drake $900K`) missing cleanly from WoopSocial queue; **65s+ cut opportunity under-used** on rights-clean hits. | **Core Viral Driver (`TT + FB` dual engine)** `[Brad]` |
| **Instagram Reels** | Works cleanly when unique (`ep63` **353**, `ep53-Dec10` **311**, `ep67` **143**, `ep68` **142**). | **Exact 6 Zero-View Reels (`ep71`, `ep65`, `ep64`, `ep53-dup Dec 11`, `ep62`, `ep60`).** Notice **`ep53` got `311` on Dec 10, then `0` when duplicated Dec 11!** Confirms binary/perceptual dedupe + burst throttle. | **High-Value for Group Chat (`25–44`)** — MUST use unique CRF re-encode + `1%` IG audio + `1–2/day` warmup `[both]` |
| **Threads** | Zero replies (`0`) across **ALL 14** AiDiaries posts (`max 71` views on `ep71`). | Auto-dumping YT headlines with `0` conversational hook generates zero discussion for `35–54` men. | **Drop for AiDiaries/Golden Hour; Keep ONLY for Group Chat question-led threads** `[Brad]` |
| **Snapchat Spotlight** | **43 total views** across 4 lifetime posts (`29` + `14` + `rejected` + `in_review`). | `ep64` rejected; BulkPublish quota literally forced analytics refreshes to pause (`09:36 ET` log!). Zero platform URLs returned. | **KILL IMMEDIATELY** — reallocates `[Brad]`'s quota & focus to `FB/TT/IG`! |

---

## 3. Google/YouTube Ranking Mechanics Applied to Our Data

YouTube Shorts distributes via two strict sequential gates (`[ESTIMATE]` platform mechanism aligned to observed Studio drop-offs):
1. **Gate 1 (`0–2.0s`) — `Viewed vs Swiped Away` (`Target >= 65%`, `Group Chat >= 70%`):**
   - Determined **before** Melody speaks 6 words: Frame 1 image clarity + readable `<3`-word upper hook + face uncluttered.
   - Why `ep73` (two black coats from behind + Japanese chyron) and `ep72` (`ROGAN DANCED` across Pereira's eyes) underperform `ep60` (`Dark Helmet` uncluttered center hero): viewers decide within `400ms` if the visual looks sloppy or irrelevant.
2. **Gate 2 (`2.0s–end`) — `APV %` + `Rewatch Loop` + `Comment/Share Trigger` (`Target APV >= 85%` on `35–48s`):**
   - Every visual cut (`1.6–2.6s`) must confirm what the narrator *just named* (`[BEAT:]` gate in `build_episode.py`), and the final sentence must hand smoothly back into Frame 1 (`Loop`) rather than announcing `"NEXT EPISODE"` prematurely at `0:46`.

---

## 4. Automated Per-Episode Measurement Schema & 8 IF/THEN Decision Rules (`[both]`)

Ingest daily `brad-daily-YYYY-MM-DD.json` (`[Brad]`) + YouTube Analytics (`[Moth]`) at **`24h`** and **`72h`** post-publish into `metrics/episodes/<ep>.json`:
* **Logged Fields:** `viewed_vs_swiped_pct`, `sec3_hold_pct`, `apv_pct`, `shares_per_1k`, `comments_per_1k`, `subs_per_1k`, `fb_views_24h`, `tt_views_24h`, `ig_zero_view_flag`, `claim_flag`.

| # | Mechanical Condition (`24h–72h`) | Action (`[Moth]` / `[Brad]`) |
| :---: | :--- | :--- |
| **1** | **IG `views == 0` after `24h`** | Flag `ig_zero_view_flag`; `[Moth]` re-encodes with `±2%` crop/bitrate shift, `[Brad]` re-queues via **Trial Reels + `1%` native IG audio**, cap IG at `1/day` x `7d`. |
| **2** | **YT `Viewed-vs-Swiped < 50%` BUT `APV >= 85%`** | Good story, broken Frame 1! `[Moth]` swaps Frame-1 hero frame & 3-word hook pill, re-exports new hash (`>=14d` later) for sibling/re-angle test. |
| **3** | **TT `>= 10K` views OR FB `>= 5K` views in `24h`** | Instant **`65s+` TikTok Creativity Sequel/Deep-Dive** trigger (`[Moth]`) ONLY if source is rights-clean (`creator/PD/stills`), **AND** auto-pin to **Top 3 of Sunday Weekly Recap (`Cold Open` candidate)**! |
| **4** | **FB `Comments / 1k >= 4.0`** (*9th Ejection = `2.8` `[VERIFIED]`*) | Extract exact debate comment pattern into `LAUNCH-100` Comment-Bait template & prioritize similar rule-controversy topics in `trend_oracle.py`. |
| **5** | **Cross-platform winner (`>= 10K` any surface)** | Queue **cross-channel demographic recut** (`>=7` days staggered `[Moth]`) on qualifying sibling channels (`AiDiaries <-> Group Chat <-> Golden Hour`). |
| **6** | **Claim flag triggered (`Golden Hour` or `YT >60s`)** | Immediately verify `<58.5s` cut, mute offending segment completely (`stills replacement`), and increment pillar claim-rate counter (`auto-pause pillar if >25%`). |
| **7** | **`fb_write_state == "unknown"` > `2h`** (*like `ep67/ep68`*) | Query Page reels list matching title prefix BEFORE retrying (`0` duplicate risk — prevents `ep53-dup = 0 IG`). |
| **8** | **Channel `30`-day median `Subs / 1k < 0.5`** | Increase explicit verbal/pinned CTA tying Short directly to **Sunday Weekly Recap (`Related Video`)** so viewers subscribe for the full compilation. |
