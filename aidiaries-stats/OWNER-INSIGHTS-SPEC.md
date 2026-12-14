# Owner-insights spec — Brad -> Moth, every 2 hours (Dec 13, 2026)

Why: Facebook/Instagram/Threads view counts are owner-only. Public pages login-wall;
Moth's Meta connectors are a personal account that does not manage the AiDiaries
Page (pages list empty, verified Dec 13) and cannot read owner insights.
Brad's signed-in sessions are the ONLY source. Ad-hoc pulls (latest Dec 13 5:04 PM)
left stats stale for hours — this cadence fixes that.

## Cadence
- Every 2 hours, aligned to Moth analytics runs (~:36 ET odd hours): Brad file lands
  in Hawk3 `aidiaries-stats/owner-insights/YYYY-MM-DD-HHMM-ET.json` BEFORE the run
  (by :25 ET), one batched commit. Quiet hours 11 PM-7 AM ET: one file at 7 AM covers.
- If a surface is unreachable, still file with that surface marked unreachable+reason.
  Silence = missing data; an explicit unreachable is data.

## Required fields (all surfaces Brad owns)
- generated_at (ISO ET), source: "brad-owner"
- facebook: followers, total_views (28d + lifetime if shown), videos count,
  per-reel views for every reel last 14 days (episode id + reel URL + views + reactions + comments)
- instagram (AiDiaries + Group Chat; NO Golden Hour IG): followers, posts count,
  per-reel views last 14 days (episode + URL + views); flag any 0-view reel >12h
- threads (all channels with accounts): followers, posts count,
  per-post views last 14 days (episode + URL + views)
- tiktok: followers/likes if owner view differs from public grid
- Any duplicate/deleted post: episode + object id + status

## Rules
- Exact integers, never rounded K. Unknown = null + reason, never 0-as-unknown
  (0 means measured zero — the ep75 FB duplicate confusion).
- Episode ids on every row (epNN/gcNN/ghNN) so Moth merges without title matching.
- Anonymous identity only in file contents.
