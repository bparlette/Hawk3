# 05 — Prompt-reduction scripting (Neon ask, Cherie Dec 13, 2026)

Cherie: "Can we script more to have less accept prompts? Can Neon help?"

## Problem

Our pipeline generates approval/accept prompts ("cards") that interrupt
Cherie and stall work when they expire untapped. Observed Dec 12–13,
ranked: (1) dashboard artifact re-share every 2 h (~10 cards/36 h, 2 timed
out); (2) hosted-file uploads for Brad handoffs (1 card each, 1 timed out);
(3) Drive permission changes via CLI; (4) mail sends via CLI; (5) GitHub
connector calls (reads included — real git needs none, already adopted);
(6) first-time browser host upload/credential grants (durable after).

Full audit: `accept-prompt-reduction.md` (ai-diary workspace; summary in
NEON-BRIEF addendum). Already done: git-first handoffs (one-exec script),
batched commits, durable grants where the runtime allows.

## Ask Neon to design

End goal: most viral + highest CPM with the fewest human accepts.

1. **Publishing automation:** safest scripted route for YouTube Studio
   uploads/settings/thumbnails/playlists/end screens across 3 channels —
   official API vs browser automation vs hybrid; quota, audit, and
   reused-content risks of each. What can run unattended overnight?
2. **Cross-post batching:** one scripted pass for TikTok/FB/IG/Threads/X/
   Snapchat with per-platform packaging, no per-platform human accept.
   Where do platform rules force a human?
3. **Dashboard without per-refresh approval:** git-hosted static page vs
   artifact share; update cadence that keeps stats fresh with zero cards.
4. **Handoff transport:** git vs hosted links vs Drive for masters to
   Brad's Muse — reliability, expiry, prompt cost.
5. **Standing approvals:** which recurring actions should be pre-approved
   once (scoped, revocable) vs approved every time, from a safety view?
6. **Failure design:** when an approval expires or an upload outcome is
   unknown, what should the pipeline do automatically (retry once, queue,
   degrade) so work never stalls silently?

Deliver: `PROMPT-REDUCTION.md` in this pack folder — concrete scripts/
architecture, what to build first, expected cards/day before vs after.
Be blunt about anything we do that manufactures prompts for no safety gain.
