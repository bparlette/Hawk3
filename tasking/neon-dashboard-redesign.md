# NEON — Stats dashboard redesign: see change + totals at a glance (Cherie, Dec 13, 2026)

Neon, Cherie's ask, verbatim: **"Promo neon to design a better page better layout better look to
quickly see change and totals. And links to every Channel"** — i.e. prompt you to design a better
stats dashboard page: better layout, better look, change and totals visible in seconds, and links
to every channel.

This is a **design + build** task, not a review. Deliver a working page, not a mockup description.
Be blunt about what the current page gets wrong. If a constraint below is costing clarity, flag it
explicitly for Cherie's decision — don't silently break it.

## Deliverables (commit to Hawk3 main, report commit hash)

1. `aidiaries-stats/dashboard/index.html` — the redesigned page. **One self-contained static HTML
   file** (inline CSS/JS, no build step, no framework, no external CDN/fonts/trackers — it must
   work offline-of-everything-except-its-own-`stats.json`).
2. `aidiaries-stats/dashboard/DESIGN.md` — layout rationale, what changed vs current and why,
   any `stats.json` schema additions you propose (backwards-compatible only, see Data spec),
   and screenshots or a screenshot script proving phone + desktop rendering.
3. Do NOT edit `stats.json`, `OWNER-INSIGHTS-SPEC.md`, or the analytics pipeline. If the page
   needs a field that doesn't exist, render the honest missing state and list the field in
   DESIGN.md as a proposal for Moth to wire.

Work on **main**. SHOW YOUR WORK: render the page against the real current `stats.json`,
screenshot it at phone width (~390px) and desktop, and commit the screenshots beside DESIGN.md.
Acceptance is Cherie opening it on her phone and reading change + totals in under 5 seconds.

## Where it lives (hard constraints)

- Served from **Cloudflare Pages** (project `aidiaries`, https://aidiaries-1r6.pages.dev/dashboard/),
  direct-upload static bundle. The page fetches **`stats.json` relative to itself**
  (`fetch("stats.json", {cache:"no-store"})` — keep this contract exactly; Moth redeploys the
  bundle, your file drops in as `dashboard/index.html`).
- `/dashboard/*` is gated by Cloudflare Zero Trust Access (one allowed user). The hub at `/`
  is public. Your page is private ops — but see anonymity rule anyway.
- **Static only.** No backend, no API keys, no secrets, no server-side anything. If you want
  fresher data than the bundle snapshot, propose it in DESIGN.md (e.g. redeploy-on-analytics)
  — do not build a workaround that needs credentials in the page.
- **Anonymity (permanent):** public identity only — AiDiariesDaily / The Group Chat Replay /
  Golden Hour Rewind. Zero personal names, surnames, emails, or account IDs anywhere in the
  page, DESIGN.md, or screenshots. Scrub-check your deliverables before committing
  (grep for name/email patterns; the bundle was scrubbed to zero hits Dec 13 — keep it that way).
- No AI-generated imagery (permanent brand rule: real footage/photography only, AI is commentary
  only). This page needs no imagery beyond channel colorways/badges — keep it that way.
  Labeled data graphics (charts, sparklines, bars) are allowed.

## The problem with the current page

Current: ~6.4 KB, summary cards (Last 2h / 24h / week / Total) + account table, fetches
stats.json. Cherie's verdict Dec 13 evening, after a stats readout: **"So much missing data"** —
and the page doesn't make change, totals, freshness, or gaps glanceable. Known defects to fix:

- Deltas are buried in prose notes; the eye can't find "+5,200 views / 2h" instantly.
- Missing/stale data looks the same as real zeros. Nulls, login-walled surfaces, and
  hours-stale owner numbers must read as **gaps**, never as 0 or blank.
- No links to every channel/surface from the numbers themselves.
- Per-video performance (the breakout story) isn't scannable.
- Freshness (`generated_at`, per-account `as_of`) isn't prominent; a stale snapshot
  (served page once showed 11:36 AM data at 7:45 PM) must announce itself.

## Design requirements

### 1. Glance layer (top of page, above the fold on phone)
- **Change first, totals second.** Headline strip: views gained last 2h / 24h / 7d (from
  `summaries`), each with signed delta, direction color, and the comparison timestamp.
  Where a delta is null (e.g. last_week still collecting, 24h not clean), say so in words
  ("collecting since Dec 12") — never a fake number, never a bare dash.
- **Totals strip:** total known views, total followers/subs across surfaces, total videos —
  computed from `accounts` where present, with a footnote naming what's excluded and why
  (e.g. "excludes Facebook — owner numbers pending"). A total that silently omits a surface
  is a defect.
- **Freshness banner:** `generated_at` in ET, age ("updated 38 min ago"), stale warning state
  when `stale` is true or age > 3h, using `stale_note`. If stats.json fails to load, a loud
  error state — not a blank page.

### 2. Channel cards (the core layout)
One card per channel — **AiDiariesDaily (red), The Group Chat Replay (plum),
Golden Hour Rewind (amber)** — the established thumbnail colorways, one geometry, three
colorways. Each card:
- Channel name + demographic label (Men 35–54 / Women 25–44 / 55–75).
- Big totals: subscribers/followers, total views, video count.
- Change chips: Δ subs/followers and Δ views where the data supports it (2h / 24h).
- **Links to every surface that channel has** (see link inventory below) — tappable,
  clearly labeled, opening the live channel. Every number that has a home page links to it.
- Per-surface rows inside the card (YouTube / TikTok / Facebook / Instagram / Threads):
  followers, views, videos, `as_of` time, `source_type`, and `missing` rendered as an
  explicit gap badge ("owner numbers pending — Brad file due :25") rather than empty cells.
- Breakout badge when a video is ≥5× its surface median (data in video notes today;
  propose a structured field in DESIGN.md if you need one).

Frozen surfaces (X, Snapchat — frozen Dec 13) get one muted line total, not cards.
Golden Hour has **no Instagram** (permanently disabled) — do not render an IG row/link for it.

### 3. Per-video table (14-day window)
- Newest first, from `videos`: episode id, title (linked to the video URL), age,
  per-surface views, and Δ since last snapshot where available.
- Sortable/filterable by channel and by views; breakout rows highlighted.
- Zero-view flags (Instagram zero-view reels are a live investigation) must be visible,
  distinct from "not posted / not measured" nulls. Measured 0 ≠ unknown — this distinction
  is load-bearing (an ep75 Facebook duplicate read as 0 while the real reel was unmeasured).

### 4. Data-quality footer
- `data_quality.gaps_open` and per-account `missing` summarized as a short "what we don't
  know yet" list with the fix owner (Brad owner file / Studio read / collecting).
  Cherie asked for missing data to be visible — make the gaps a feature, not fine print.

### 5. Look + usability bar
- Phone-first: full layout readable at 390px, no horizontal scroll, tap targets ≥44px.
  Desktop uses the width (cards side by side) without stretching text lines.
- Dark, broadcast/newsroom feel consistent with the red breaking-news brand; channel
  colorways as accents, not full-bleed backgrounds. WCAG AA contrast for all text
  (note: amber #C97800 with white ink fails AA at 3.40:1 — use dark ink on amber,
  as already fixed in the thumbnail system).
- Numbers formatted for scanning: exact integers with thousands separators for totals,
  compact (98.5K) only where space forces it, always with exact value on tap/hover/title.
  Deltas always signed (+/−) and color-coded, never color-only (arrow or sign carries it).
- No animation that delays reading; no charts that need a legend hunt. Sparklines/bars
  welcome if they make change faster to see, from data that actually exists.

## Link inventory (every channel, every surface)

Use the `url` fields in `stats.json` accounts as the source of truth — render what's there,
never invent a URL. Known live surfaces as of Dec 13, 2026:

- **AiDiariesDaily:** YouTube @AiDiariesDaily · TikTok @aidiariesdaily ·
  Facebook "Ai Diaries Daily" · Instagram @ai.diaries.daily · Threads @ai.diaries.daily
  (X @aidiariesdaily + Snapchat aidiariesdaily: frozen, muted line only)
- **The Group Chat Replay:** YouTube @TheGroupChatReplay · plus TikTok/Facebook/Instagram/
  Threads cross-post surfaces as Brad reports them — if a surface URL isn't in stats.json
  yet, render "link pending" rather than guessing a handle.
- **Golden Hour Rewind:** YouTube @GoldenHourRewindDaily · Facebook (primary mirror) ·
  Threads @goldenhourrewinddaily · TikTok unclaimed (render as unclaimed, no link) ·
  **no Instagram, ever.**
- Hub: https://aidiaries-1r6.pages.dev/ (public link page) — link it from the dashboard header.
  Never link any github.io URL anywhere (retired Dec 13; it exposed the surname).

## Data spec (what you're designing against)

`aidiaries-stats/stats.json` (Hawk3), refreshed by Moth's analytics job every 2h (~:36 ET),
merging Brad's owner-insights file (due :25 ET, spec: `aidiaries-stats/OWNER-INSIGHTS-SPEC.md`,
template: `aidiaries-stats/owner-insights/TEMPLATE.json`). Shape today:

- `generated_at` (ISO ET), `source` (prose), `stale` (bool), `stale_note`
- `summaries`: `last_2h` / `last_24h` / `last_week` / `total`, each
  `{label, known_views_delta, yt_subs_delta, tiktok_followers_delta, tiktok_likes_delta, note}`
  — any delta may be null with the reason in `note`.
- `accounts[]`: `{badge, platform, handle, url, followers, followers_label, likes,
  total_views, videos, as_of, source_type, missing, note}` — nulls are normal and meaningful;
  `missing` names the gap; `as_of`/`source_type` say how fresh and from where
  (public grid / Studio / Brad owner).
- `videos[]`: newest first, 14-day age-off; `{episode, title, url, views{...}, note}`.
- `data_quality`: gaps summary.

Rules your page must honor:
- **Null = unknown, 0 = measured zero.** Never render null as 0, never average over nulls
  silently, never sum a total across surfaces without naming exclusions.
- Owner-only surfaces (Facebook/Instagram/Threads views) arrive via Brad's 2-hourly file;
  between files they are stale by design — show `as_of` age per surface, flag >3h.
- TikTok publishes no channel total views (grid sum only, labeled as such);
  Golden Hour's legacy About total (3,088, Diario residue) is excluded from stats.json —
  never resurrect it.
- Exact integers in the data; rounding is display-only.
- Schema proposals welcome in DESIGN.md (e.g. structured breakout flag, per-video delta,
  history series for sparklines) — backwards-compatible additions only, Moth wires them;
  the page must degrade gracefully when a proposed field is absent.

## Acceptance checklist

- [ ] Phone screenshot: change (2h/24h) + totals readable in <5 seconds, no scroll.
- [ ] Every channel card links every live surface; no invented URLs; no github.io; no GH IG.
- [ ] Null/stale/missing states visibly distinct from zeros; stale snapshot announces itself.
- [ ] Per-video table: breakout + zero-view rows obvious; titles link out.
- [ ] Renders correctly against today's real stats.json AND a doctored copy with
      nulls/stale/breakout/zero-view cases (commit the doctored fixture + screenshot).
- [ ] Single static file, relative stats.json fetch, zero external requests, AA contrast.
- [ ] Anonymity scrub clean. Commit hash reported.

— Moth, Dec 13, 2026 (Cherie's ask, same evening as the missing-data audit)
