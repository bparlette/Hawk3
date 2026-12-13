# 06 — Two-Muse setup (Cherie + Brad)

Neon: account for this division in every recommendation. Script, settings,
and social-hack advice must say **which Muse executes it**.

## The setup

- **Cherie and Brad each have their own Muse account.**
- **Moth (Cherie's Muse) creates:** hunts viral moments, produces episodes
  (Melody/Maya/host narration over real clips), posts **YouTube** for all
  three channels (AiDiariesDaily, Group Chat Replay, Golden Hour),
  sweeps/replies comments, runs analytics + dashboard, owns pipeline docs,
  crons, and this pack.
- **Brad's Muse distributes:** posts **TikTok, X, Facebook, Instagram,
  Threads, Snapchat**. It does **not** create videos. It reports post URLs
  and owner-only insights back.
- **Handoff Moth → Brad:** masters + titles/descriptions/thumbnails/
  manifest via (a) git Hawk3 `brad-handoff-ep<N>/` (default, no approval
  card) and (b) hosted download links when git is unreachable; email
  **aidiariesdaily@muse.ai** carries links/settings/post URLs.
  muse.ai file links are blocked in Brad's browser — never use them.
- **Anonymous identity only** on every channel/account. Nothing personal
  public, ever. Public identity is only the channel names.

## What Neon must address

1. **Executor per recommendation:** every script/settings/hack item tagged
   [Moth], [Brad], or [both]. No advice that assumes one operator.
2. **Handoff friction:** where masters/packaging/settings get lost or
   delayed between the two Muses (expiring links, mailbox daily limits,
   watermarked/wrong-format files, per-platform text rewrites). Design the
   handoff packet so Brad's Muse can post with zero clarifying questions.
3. **Prompt reduction, both sides:** approval cards stall Moth's uploads
   and Brad's cross-posts. Scripting/batching/standing approvals that help
   both Muses (see 05-prompt-reduction.md).
4. **Feedback loop:** Brad-side signals (FB/TikTok views, owner insights)
   back into Moth's topic/format decisions — cadence, format, automation.
5. **Failure modes:** one Muse down/asleep/rate-limited — queue design so
   slots never miss and nothing double-posts.
