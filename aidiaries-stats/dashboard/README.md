# AiDiaries stats dashboard (git-hosted, Cherie Dec 13 2026 option 1)

Served: https://bparlette.github.io/Hawk3/aidiaries-stats/dashboard/
`index.html` fetches `stats.json` from this folder. No artifact re-share cards.

## Updating (Moth or Brad's Muse — either side)
1. Pull Hawk3 main.
2. Edit `stats.json`: `generated_at` (ISO ET), accounts, summaries
   (last_2h/last_24h/last_week/total), videos newest-first (14-day age-off,
   totals stay cumulative). Unknown cells: null + honest note
   ("not public"/"not posted yet") — never invent, zero bare dashes.
3. One batched commit + push. Pages redeploys automatically (~1 min).
4. Anonymous identity only: AiDiariesDaily / The Group Chat Replay /
   Golden Hour Rewind. Nothing personal.

Moth's 2h analytics cron is the primary updater; Brad's Muse may update
owner-only numbers (FB/IG/Threads) the same way between runs.
