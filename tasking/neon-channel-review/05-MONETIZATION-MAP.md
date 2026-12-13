# Item 5 — Portfolio Monetization Map & YPP Math (Feb 1, 2027 Rules)

> **Verified YPP Rules (`NEON-BRIEF.md`):** From **Feb 1, 2027**, full ad YPP requires **`1,000` subscribers + `8,000` long-form public watch hours / 365 days** OR **`20M` qualified Shorts views / 90 days**. Crucially, **Shorts ad revenue pays `$0` in any month where trailing 90-day qualified Shorts views are `< 10M`** (`~111.1k/day` = `~24.7k/Short` at `4.5/day` sustained `[VERIFIED]`).
> **Method & Evidence:** YPP thresholds, `$0.07–0.33` Shorts RPM, `$6.17` senior RPM benchmark, and `$15–40` sponsor ranges come from `NEON-BRIEF.md` / `02` / `03` (`[VERIFIED]`); timeline projections and RPM multipliers are explicit `[ESTIMATE]`. Execution tags: **`[Moth]`**, **`[Brad]`**, **`[both]`**.

---

## 1. Exact Path to YPP (`8,000` Watch Hours vs `20M` Shorts)

**Why Long-Form (`2× / week`) Is Mandatory on ALL 3 Channels:**
At `113` subs (`AiDiaries`) or `0` subs (`Group Chat` / `Golden Hour`), hitting `20M Shorts / 90 days` (`222,222 views/day`) requires lottery breakout variance. Meanwhile, **`8,000` watch hours** is purely deterministic math multiplied by **`Related Video` funneling from every Short**:

| Metric (Annualized Target = `8,000 hrs`) | `1× / wk` Long-Form (`52/yr`) | **`2× / wk` Long-Form (`104/yr`) — LOCKED PLAN** |
| :--- | :---: | :---: |
| **Hours needed per upload to qualify in `12 months`** | `153.8 hrs / video` | **`76.9 hrs / video`** |
| **Views needed per upload @ `5.5 min` AVD (AiDiaries/GC)** | `1,678 views / video` | **`839 views / video`** |
| **Views needed per upload @ `8.5 min` AVD (Golden Hour CTV)** | `1,086 views / video` | **`543 views / video`** |
| **Hours needed per upload to qualify in `6 months`** | `307.7 hrs / video` (`3,356` views) | **`153.8 hrs / video` (`1,678` views)** |

* **Actionable Schedule `[Moth]`:** Run **Sunday Morning Flagship Recap** (`12–20 min`) + **Thursday Evening Deep-Dive / Top-5 Countdown** (`8–12 min` natural — zero padding!), and link **every single Short** via Studio's `Related Video` pill straight to the active Weekly Recap (`REVIEW.md` Flag #2).

---

## 2. Channel × Pillar Monetization & RPM Matrix

| Channel & Pillar | Est. Shorts RPM (`<10M = $0`) | Est. Long-Form RPM (`[EST.]`) | Direct Sponsor CPM (`[EST.]`) | Day-1 Affiliate RPM (`Pre-YPP!`) | Monetization Priority |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **AiDiaries — Auto / Tools / Finance Faces** (`#066`, `#067`, `#070`, `#073`, `#082`) | `$0.15 – $0.30` | **`$8.50 – $14.00`** | **`$22 – $35`** (AutoZone, Ridge, RockAuto, Factor) | `$4 – $10 eq.` (Amazon Tool/Garage kits) | **#1 Cash Engine on AiD** |
| **AiDiaries — Sports / WWE / 80s–90s Movies** | `$0.10 – $0.22` | `$5.00 – $8.00` | `$15 – $22` (Fanatics, Manscaped, streamers) | `$1 – $3 eq.` | Discovery + Watch-Hour Feeder |
| **Group Chat — Beauty / Hair / Skincare** (`#023`–`#046`) | `$0.18 – $0.35` | **`$9.00 – $15.00`** | **`$25 – $40`** (Sephora/Ulta DTC, haircare) | **`$12 – $25 eq.` (ShopMy / LTK / YT Shopping)** | **#1 Portfolio Ceiling (`Velocity × CPM`)** |
| **Group Chat — Home / Life Hacks** (`#067`–`#084`) | `$0.15 – $0.28` | `$8.00 – $13.00` | `$20 – $30` (DTC kitchen/home/food) | **`$10 – $20 eq.` (Amazon Associates)** | Day-1 Pre-YPP Cash! |
| **Group Chat — Celebrity / Dating Verdicts** | `$0.12 – $0.25` | `$5.50 – $9.00` | `$15 – $25` | Low (`$1–2`) | Viral Share & Sub Engine (`DM multiplier`) |
| **Golden Hour — Anniversaries / Travel / Memories** | `$0.15 – $0.33` | **`$4.50 – $8.00`** (`$6.17` `[VERIFIED]` plan) | `$15 – $28` (Cruises, mattresses, streaming) | **`$6 – $15 eq.` (Storyworth, Ancestry, BritBox)** | **CTV Long-Form Stability (`>1/3` 50+ TV)** |

---

## 3. Money-vs-Views Topic Weighting Formula (`[Moth]`)

Inside `trend_oracle.py` and weekly slate planning, stop chasing empty views alone — weight every episode slot dynamically by lifecycle stage (`[ESTIMATE]`):

$$\text{SlatePriority} = w_v \cdot \text{VelocityScore} + w_m \cdot \text{SponsorAffiliateScore} - \text{RightsRiskPenalty}$$

* **Stage 1 — Pre-YPP Growth Sprint (Months `1–3`, `<1,000` subs):** **`w_v = 0.65` / `w_m = 0.35`** — maximize `Viewed-vs-Swiped` & subscriber conversion to cross `1,000` subs + `8,000` watch hours fast, **while** planting Day-1 YouTube Shopping / Amazon / Storyworth links on 30–40% of high-intent videos.
* **Stage 2 — Post-YPP Monetized Scale (Months `4–12`):** **`w_v = 0.35` / `w_m = 0.65`** — systematically tilt toward Auto/DIY (`AiDiaries`), Beauty/Home (`Group Chat`), and Ancestry/Travel/Classic-TV (`Golden Hour`), because a **`40k` High-CPM long-form view earns `~3×` a `40k` generic celebrity view**.

---

## 4. 12-Month Monthly Revenue Scenarios (`[ESTIMATE]` — All 3 Channels + Affiliates + Early Sponsors)

*(Conservative assumes `0` Shorts pay `<10M/90d` and slow YPP qualification at Month 6–8; Base assumes YPP unlocked Months 3–5 + 1–2 mid-tier affiliates/sponsors; Breakout assumes 1 channel clears `10M/90d` Shorts floor + steady CTV recaps + 2 monthly sponsor integrations.)*

| Timeline / Portfolio Total | Conservative (`$/mo`) | Base Case (`$/mo`) | Breakout (`$/mo`) | Main Driver |
| :--- | :---: | :---: | :---: | :--- |
| **Month 1 (Launch + Calibration)** | `$40 – $120` | `$180 – $450` | `$600 – $1,400` | Day-1 Group Chat Beauty/Home affiliates + Storyworth (`Golden Hour`). **AdSense = `$0` pre-YPP.** |
| **Month 3 (Early YPP + FB Reels)** | `$250 – $600` | `$1,200 – $2,600` | `$4,500 – $9,000` | AiDiaries & Golden Hour cross `8,000` watch hrs via `2×/wk` CTV; first DTC/auto sponsor pitch @ `25k` avg. |
| **Month 6 (All 3 In YPP)** | `$900 – $1,800` | `$3,800 – $7,200` | `$12,000 – $24,000` | Full `2×/wk` long-form RPM + Group Chat LTK/Sponsor bundle (`$1.5k–$3.5k` pkg) + TT Creator Rewards (`65s+` rights-clean). |
| **Month 12 (Scaled Compounding)** | `$2,200 – $4,000` | **`$8,500 – $15,000`** | **`$28,000 – $50,000+`** | Evergreen CTV back-catalog library (`100+` long-forms) + retained multi-channel sponsor packages + Shorts `>10M/90d`. |

### Day 1 -> Day 90 Execution Checklist (`[Moth]` / `[Brad]` / `[both]`)
1. **Day 1 `[Moth]`:** Wire **Amazon Associates**, **ShopMy / LTK**, and **Storyworth / Ancestry** affiliate tags cleanly into episode description templates + pinned comments for every Beauty/Home (`Group Chat`), Auto/Tool (`AiDiaries`), and Nostalgia (`Golden Hour`) upload.
2. **Day 14 `[Moth]`:** Lock **`2×/week` long-form** cadence (`Sunday + Thursday`) across live channels and check `Related Video` linkage on `100%` of Shorts (`Studio -> Related Video`).
3. **Day 30 `[Brad]`:** Pull combined `30d` cross-platform views (`YT + FB + IG + TT`) into `metrics/media-kit.json`; once any channel clears **`25k` rolling avg**, `[Moth]` generates a 1-page anonymous channel media sheet (no personal data!).
4. **Day 60 `[both]`:** Trigger **first outbound sponsor pitches (`$800–$2,500` bundle)** to vetted category buyers (Ridge Wallet / RockAuto for `AiD`; skincare/hair tools for `GC`; Storyworth / Frndly TV / Saatva for `GH`).
