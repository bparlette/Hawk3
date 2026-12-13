# 07 — Video critique: watch the channel, fix the framing (Cherie, Dec 13)

Neon — Cherie's words, Dec 13, 2026:

> "AiDiaries is not always precise. The zoom makes so sometimes the person is only half on the screen. Have him watch a few videos and critique. Can probably just point him to Channel."

So: **watch the actual videos and critique them.** Not the scripts, not the strategy — the delivered pixels and audio, frame by frame where it matters. We verify data and levels internally; what we keep missing is presentation precision that a viewer sees in the first second. You're the outside eye with YouTube insight — use it.

## Watch these

**AiDiariesDaily:** https://www.youtube.com/@AiDiariesDaily

Minimum set (5–8 videos: recent + top performers — add any others from the channel that look worse or better):

1. ep72 UFC/Rogan — https://www.youtube.com/shorts/H6J2TulMDaQ (recent; known beat failures below)
2. ep73 Punch — https://www.youtube.com/shorts/c7J7Esymvx4 (most recent)
3. ep71 Kai/RDJ — exceptional 5th post Dec 12, https://youtube.com/shorts/M0LB0N3tny8
4. ep60 Rick Moranis — top performer (~21K YT), https://youtube.com/shorts/cie0yMgKcsg
5. ep53 Ed O'Neill — biggest TikTok hit (75.9K+), find on channel / cross-posts
6. Weekly Recap #1 (long-form) — the awards version being replaced; critique framing/transitions, not the awards format (already killed)

**The Group Chat Replay** (https://www.youtube.com/@TheGroupChatReplay) and **Golden Hour** have **no videos yet** — for those, critique the launch plan instead: what framing/caption/aesthetic rules must be locked *before* video #1 so they never ship AiDiaries' imprecision (see precision bar below).

## Critique specifically

Per video, with **timestamps** for every defect:

1. **Framing / zoom precision** — the headline complaint. Where is the person half off screen, cropped at a joint, face clipped by an edge, or zoomed so tight the context dies? Our rule is "context-beats-fill" framing — where is it failing in practice?
2. **Crop safety** — subject position vs Shorts UI overlays (title, channel row, action rail, progress bar), safe zones top/bottom/sides. Anything important under UI chrome?
3. **Face position** — face size in frame, eye line, headroom, face near edge vs rule-of-thirds, two-shots where one face is sacrificed.
4. **Caption placement** — burned captions vs face/action/UI, chunk size, readability at phone size, captions covering the payoff.
5. **Telestrator / stats / verdict cards** — placement, size, dwell time, covering the moment they're annotating.
6. **First frame = thumbnail** — wildest face/moment + 3-word text: is frame 1 actually the thumbnail we'd choose? Legible at feed size?
7. **Beat sync** — voice vs visual: does the spoken line land on the visual it describes? Promised sound audible raw at the beat? Promised visual on screen at the spoken moment? Transition sync between stories (voice cut = video cut, no voice over wrong clip, no dead air).
8. **Pacing** — dead air, lingering shots, cuts that arrive late, payoff delayed past the hook's promise.
9. **Loop ending** — does the last line/frame flow into the first? Visible seam?

## Known failures — verify and generalize

These are confirmed Dec 13; don't just re-report them — tell us what rule would have caught each mechanically:

- **ep72:** Melody says "listen to that crowd" over a flat/monotone crowd bed — promised sound not there (wrong spot of source clip). First knockout talked about but **not shown**; second knockout shown at the right time. Voice/visual beat sync failed twice in one Short.
- **Recap #1:** same Ed O'Neill shot reused **6×** (~36s total, identical start frame), source audio never muted so ET narration + explicit lyrics bled under VO every repeat. No dedupe check, no mute rule — both now locked; verify the fix list is complete.

## Precision bar per demographic (Cherie, Dec 13)

> Women 25–44 will not put up with imprecise framing/zoom — person half off screen. **Group Chat must be much cleaner and more precise than AiDiaries.**

Our working hypothesis — confirm, correct, or kill it with evidence:

- **Women 25–44 (Group Chat): highest bar.** Beauty/celebrity/lifestyle viewers are trained by polished creator content; sloppy crops read as cheap/amateur and kill trust and shares. This channel cannot inherit AiDiaries' framing habits.
- **Golden Hour 55–75: large and clear.** Precision = legibility: big faces, big captions, no tiny text, no fast zooms, nothing important near edges. Clean and calm over dynamic.
- **Men 35–54 (AiDiaries): most forgiving.** Sports/nostalgia energy tolerates rougher framing — but "forgiving" is not "free": half-off-screen still costs retention, it just costs less.

**Questions for Neon:**

1. Is that ranking right? What does the evidence say about visual-polish tolerance by demographic — retention, swipe-away, share rate?
2. **Per-channel framing/caption/color/aesthetic rules**: safe zones, face size/position, zoom limits, caption style/placement/size, card design, color grade/palette discipline, first-frame standard — specified tightly enough to implement as build parameters, not vibes.
3. **What visual sloppiness kills trust/shares with women viewers specifically?** Name the defects (half-cropped faces, captions over faces, mismatched color, stretched aspect, watermark leftovers, cluttered cards…) ranked by damage, and which are instant swipe-away vs merely cheapening.
4. Where does AiDiaries' current look sit vs the Group Chat bar — what must change in the shared build pipeline so Group Chat ships clean from video #1 without slowing AiDiaries?

## Deliverable

`CRITIQUE.md` in this folder (commit to main, report hash), containing:

1. **Per-video critique** — timestamps, defect, severity (retention-killer / cheapening / nitpick), screenshot description where useful.
2. **Framing rules / fix list Moth can implement mechanically** — safe-zone coordinates (1080×1920), face-tracking crop rules (face box margins, min/max face size, when to letterbox/context-fill vs crop), zoom limits (max scale, zoom speed, punch-in rules), caption placement grid, card placement grid, first-frame checklist, beat-sync verification steps. Numbers, not adjectives.
3. **Per-demographic precision bar** — the three channels' rules side by side, with the Women 25–44 cleanliness standard spelled out.
4. SHOW YOUR WORK: which videos watched, timestamps checked, evidence behind every rule.

Priority: after `04-launch-content.md` (tokens expiring), alongside the channel review. Commit partial critique over perfect.
