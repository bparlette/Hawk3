# Network Ops Dashboard — Redesign Spec & Proof (`DESIGN.md`)

> **Deliverable:** Self-contained static ops dashboard ([index.html](index.html)) — single HTML file (`~31 KB`, inline CSS/JS, zero frameworks, zero external CDNs/fonts/trackers, exact `fetch("stats.json", {cache:"no-store"})` contract).  
> **Non-modification guarantee:** `aidiaries-stats/stats.json`, `OWNER-INSIGHTS-SPEC.md`, and the analytics pipeline were **not** edited.

---

## 1. Blunt Critique: What the Previous Dashboard Got Wrong

1. **Deltas were buried in prose notes.** The old page forced the reader to scan multi-sentence strings inside summary cards to answer *"did anything move in the last 2 hours?"*
2. **Nulls, login walls, and stale owner pulls looked identical to zero.** On mobile, empty cells and bare dashes blurred together with measured `0` views — masking both Instagram's live zero-view investigation and Facebook's duplicate-post `0` vs unmeasured-main-reel bug.
3. **Silent omissions inside totals.** Summing YT + public counts without naming excluded surfaces (`TikTok` has no channel total; `Facebook`/`Instagram`/`Threads` wait on 2-hourly owner files; Golden Hour's legacy `3,088` About count must stay excluded) created distrust.
4. **No direct jump links from metrics to live channels.** Checking a spike meant hunting handles in another tab.
5. **Staleness was invisible.** A snapshot hours out of date rendered with the same visual weight as a 5-minute-old read.

---

## 2. Layout Rationale (Under-5-Second Phone Read)

Every element is ordered by operational urgency at `390×844` phone width (`scrollWidth === 390`, zero horizontal scroll, all interactive targets `≥ 44px`):

1. **Broadcast Top Bar + Loud Freshness Banner:** Sticky dark header shows live ET timestamp, relative age (`updated 25m ago`), `Link Hub ↗` (`https://aidiaries-1r6.pages.dev/`), and `↻ Refresh`. Whenever `stale === true` or snapshot age exceeds `3h`, an amber warning banner announces itself immediately (`details` toggle holds the full `stale_note`). If `stats.json` fails (`HTTP 500`/network error), a loud red alert replaces the view instead of rendering a blank page.
2. **Change First (`Last 2h` / `Last 24h` / `Last 7d`):** Sits immediately above the fold (`bottom = 486px` on `390×844` phone). Signed numbers always pair color with arrows (`▲ +` / `▼ −`). Null deltas render explicit text (`? Views delta not clean`, `? Collecting since Dec 12`) — never `0`, never a bare dash.
3. **Totals Second (`bottom = 685px < 844px` — fits above the fold on phone):** Displays Known Views (`134,990` on Dec 13 `21:38 ET` real data), Followers/Subs (`162`, `6/7 surfaces counted`), and Tracked Videos + Breakout/Zero-View counters, paired directly with an explicit **`Excludes:`** line naming every omitted surface and confirming Golden Hour's legacy `3,088` count is excluded.
4. **Three Channel Cards (One Geometry, Three Thumbnail Colorways):**
   - **AiDiariesDaily** (`#E10600` strip / `#FFD400` accent, Men 35–54): 5 live surfaces (`YouTube`, `TikTok`, `Facebook`, `Instagram`, `Threads`), every live `url` in `stats.json` directly tappable, per-surface `as_of` age (amber warning when `> 3h`), `source_type`, and explicit `Gap:` badges.
   - **The Group Chat Replay** (`#5E2750` strip / `#FFB3C7` accent, Women 25–44): live YouTube surface + explicit `link pending` rows for cross-post surfaces whose URLs are not yet in `stats.json` (zero invented handles).
   - **Golden Hour Rewind** (`#C97800` strip / `#FFE8B0` accent + **dark ink `#1B1204` on `#C97800` pill** for `5.44:1` WCAG AA contrast vs failing `3.40:1` white): live YouTube, `link pending` for Facebook (primary mirror) and Threads, TikTok explicitly marked **`UNCLAIMED · no link`**, and **no Instagram row ever**.
   - **Frozen Surfaces:** X and Snapchat collapse into one muted footer strip below the 3 cards.
5. **Per-Video 14-Day Performance Table:** Filterable (`All`, `AiDiaries`, `Group Chat`, `Golden Hour`, `★ Breakouts`, `0 · Measured Zero`) and sortable (`Newest`, `Known Total`, `YouTube`, `TikTok`, `Facebook`, `Instagram`). Titles link directly to `video.url` when present. Visual three-way cell separation:
   - **Positive integer:** exact count (compact `98.5K` only `≥ 10K` with exact integer on hover/title) + proportional inline bar.
   - **Measured zero (`=== 0`):** rose-outlined **`0 ZERO`** pill (surfaces Instagram's zero-view reels immediately).
   - **Unknown / absent (`null` / omitted):** dashed **`?`** cell (never confused with `0`). Golden Hour Instagram cells render muted **`N/A`**.
6. **Data-Quality Footer ("What We Don't Know Yet"):** Elevates `data_quality.gaps_open` plus per-account `missing` entries into a first-class checklist with explicit fix-owner tags (`Owner file (:25 ET)`, `YouTube Studio`, `Pages deploy`, `Collecting history`, `Platform limit`).

---

## 3. Verification Proofs (Real `stats.json` + Doctored Fixture)

Reproducible headless Chrome test harness: [capture_screenshots.py](capture_screenshots.py) (`uv run --with playwright python3 aidiaries-stats/dashboard/capture_screenshots.py`).

| Test Case | Viewport | Console Errors | External Requests | Overflow (`scrollW / innerW`) | Change + Totals Above Fold (`≤ 844px`) | Min Tap Target | GH Has IG? | `github.io` Links? | Breakout / Zero / Unknown Cells | Screenshot |
|---|---|---:|---:|---:|:---:|---:|:---:|:---:|---|---|
| **Real `stats.json` (Phone Fold)** | `390×844` | `0` | `0` | `390 / 390` (`OK`) | `685px` (`PASS`) | `44px` | `false` | `false` | `4` brk / `6` zero / `51` unk | [screenshot-real-phone-top.png](screenshot-real-phone-top.png) |
| **Real `stats.json` (Phone Full)** | `390×844` | `0` | `0` | `390 / 390` (`OK`) | `685px` (`PASS`) | `44px` | `false` | `false` | `4` brk / `6` zero / `51` unk | [screenshot-real-phone-full.png](screenshot-real-phone-full.png) |
| **Real `stats.json` (Desktop)** | `1440×900` | `0` | `0` | `1440 / 1440` (`OK`) | `440px` (`PASS`) | `44px` | `false` | `false` | `4` brk / `6` zero / `51` unk | [screenshot-real-desktop.png](screenshot-real-desktop.png) |
| **Doctored Fixture (Phone)** | `390×844` | `0` | `0` | `390 / 390` (`OK`) | `685px` (`PASS`) | `44px` | `false` | `false` | `3` brk / `3` zero / `7` unk | [screenshot-doctored-phone.png](screenshot-doctored-phone.png) |
| **Doctored Fixture (Desktop)** | `1440×900` | `0` | `0` | `1440 / 1440` (`OK`) | `440px` (`PASS`) | `44px` | `false` | `false` | `3` brk / `3` zero / `7` unk | [screenshot-doctored-desktop.png](screenshot-doctored-desktop.png) |
| **HTTP 500 Error State** | `390×844` | — | `0` | — | Loud red error rendered (`PASS`) | — | — | — | `FAILED TO LOAD STATS SNAPSHOT` | verified in script |

- **Doctored fixture file:** [stats-doctored.json](stats-doctored.json) — tests `> 6h` stale snapshot, negative 2h sub delta (`−2`), null 24h/7d view deltas, measured `0` followers on Threads, measured `0` reel views on IG/FB alongside `null` unknown surfaces, structured `video.breakout` + prose `BREAKOUT` parsing, missing video URL, and Golden Hour `N/A` IG cells.

---

## 4. Proposed Backwards-Compatible `stats.json` Schema Additions

`index.html` already degrades gracefully when any field below is absent (and already reads `video.breakout` and `video.views_delta` if supplied):

1. **`videos[].channel`** (`"aid" | "gc" | "gh"`): Removes prefix heuristics (`ep`/`gc`/`gh`) on legacy `episode: "—"` rows.
2. **`videos[].published_at`** (ISO ET): Enables clean relative age (`4h ago`, `3d ago`) per row without parsing prose notes.
3. **`videos[].breakout`** (`{"surface": "TikTok", "multiple": 14.5, "queued": true}`): Replaces regex extraction on `note` so breakout badges are deterministic.
4. **`videos[].views_delta`** (integer or per-surface `{YouTube: 105, TikTok: 362}`): Powers per-video 2h change chips cleanly.
5. **`accounts[].channel`** (`"aid" | "gc" | "gh"`): Lets Group Chat & Golden Hour cross-post accounts (`GC-FB`, `GC-TH`, `GH-FB`, `GH-TH`) land in `accounts[]` with live `url`, `followers`, `as_of`, and `missing` automatically without hardcoding pending placeholders.
6. **`history[]`** (`[{ts, known_views, yt_subs, tt_followers}]`, last 48 snapshots): Enables true zero-dependency inline SVG sparklines in the Glance Layer once 7+ days of history exist.
7. **Deployment Freshness Fix (Ops Proposal):** Wire a post-analytics Cloudflare Pages direct upload (`wrangler pages deploy` from the analytics job after `stats.json` refreshes) so `/dashboard/stats.json` stays within ~2 minutes of `generated_at` instead of lagging behind git commits.

---

## [Cherie decision]
- `[Cherie decision]` Approve replacing the live Cloudflare Pages `/dashboard/index.html` with this redesigned single-file dashboard after ops audit? (**Adopt** / Reject)
- `[Cherie decision]` Wire automatic Cloudflare Pages bundle redeploy at the end of each 2-hourly analytics run so the served dashboard never lags `stats.json`? (**Adopt** / Defer)
- `[Cherie decision]` Approve wiring the backwards-compatible `stats.json` fields (`videos[].breakout`, `videos[].published_at`, `videos[].views_delta`, `accounts[].channel`) so cross-post URLs and per-video deltas populate automatically? (**Adopt** / Keep current schema)
