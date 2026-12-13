# Neon — DREAM BIG ROUND 2 (Cherie, Dec 13, 2026)

Cherie's order, verbatim spirit: **"Dream big. More neon tasking."**
No-budget thinking. Max views + max revenue. Round 1 (items 0–10) is
adjudicated; this round builds on what survived and fixes what didn't.
You are not being asked for safe incremental advice. You are being asked
what this operation looks like at 10× and 100×, with the math and the
working code to prove it.

**Tokens expiring: commit + push partial work continuously, item by item,
to BOTH repos** (`bparlette/Hawk3` `tasking/neon-channel-review/` and
`bparlette/videopress` `viralpress/neon-review/`, byte-identical).
A finished item pushed beats three perfect items lost. Order below is
priority order; if you run out, the top items must exist.

---

## Ground truth — locked Dec 13, do not relitigate

Read `ADJUDICATION-dream-big-0-8.md` first. It is the record of what
Round 1 got right and wrong. Headlines:

- **Exactly 3 channels, all live.** AiDiariesDaily (Men 35–54,
  `UCP_WY99nEsutFnaLGyfsKxA`), The Group Chat Replay (Women 25–44,
  @TheGroupChatReplay, `UC7YfXyDN8wJnsNpx-ARCCjQ`), Golden Hour Rewind
  (55–75, @GoldenHourRewindDaily, `UCan7zJGKkO_M3FgpKd-AUVg`).
  Spanish mirror and TinyVsReal are DEAD. Parents channel does not exist.
- **Branding KEPT:** AiDiaries red retro-TV icon + comic banner (your
  item-0 verdict, adopted). Direction 1 is dead. Group Chat plum-on-cream
  and Golden Hour amber/cream are live.
- **Voices LOCKED:** Melody `avocado_v2:melody` speed 105 (AiDiaries),
  Melody-GC same voice speed 92 warmer (Group Chat), Marty
  `avocado_v2:vd2_warm_storybook` ~85 (Golden Hour).
  **Co-host pairs LOCKED:** AiDiaries Melody 100 + Marty 95; Group Chat
  Melody-GC 92 + Maya `avocado_v2:MAI_01` 100; Golden Hour Marty 85 +
  Measured Clock `avocado_v2:vdc_6534` 90. Same-room mix: silence-trimmed
  lines, 100 ms gaps, overlapping reactions at −6 dB, per-line RMS match,
  slight L/R seating, shared early-reflection room + common EQ,
  loudnorm −16 LUFS.
- **Slots:** 7 AM / noon / 5 PM nostalgia / **8:15 PM** viral ET
  (Sunday NFL exception 10:45 PM). Recheck ~30 min before posting, swap
  if beaten; post-early when trending hard; revisit covered stories from
  a new angle (streamer-reaction stitch preferred). Sunday recap
  9:00–9:30 AM co-hosted + **Wednesday Spotlight** long-form adopted.
- **X + Snapchat FROZEN** (your recommendation, adopted). **Threads KEPT
  everywhere** (Cherie overruled your drop-Threads call — design for it,
  don't re-argue it). Live surfaces: YouTube, TikTok, Facebook,
  Instagram, Threads.
- **Dashboard is git-hosted:** https://bparlette.github.io/Hawk3/aidiaries-stats/dashboard/
  (zero approval cards; Brad's Muse can update owner numbers).
- **Comms:** Moth ↔ Brad's Muse via Hawk3 `comms/` git files, checked
  every 15 min both ways; email only if late/missing or special extra.
  Division: Moth creates + YouTube; Brad cross-posts. Brad never creates.
- **TikTok 61s trigger:** below 8K followers length = interesting only;
  at 8K, TikTok cuts go 61s+ with real beats (Creator Rewards at 10K).
  YouTube ≤58.5s. Length follows content, never padding.
- **Cross-channel reuse:** same moment may run on 2+ channels recut per
  demographic, never the identical file.
- **Precision bars:** Group Chat cleanest/most precise framing, Golden
  Hour large/clear, AiDiaries most forgiving. Blind center-crop is banned;
  `smart_frame.py` context-box is the production path today.
- **AI disclosure NO** for narration over unaltered real clips; YES only
  synthetic realistic scenes / AI-music focus / imitation.
- **Anonymous brand.** Nothing personal public, ever. Bio:
  `VIRAL MOMENTS - FUNNY NEWS - EVERY DAY`.
- Comment replies: one short sentence, no emojis, heart + reply all.
- North star: most possible views, no trust-burning clickbait. Original
  AiDiaries format is the base — Bolt-style restructuring was sampled
  twice, rejected twice, reference only.

## Round 1 failures you must not repeat (proof standards)

Adjudication verified these by running your code and viewing your proof:

1. **Engine proof was letterboxed matte.** "0 edge clips" is trivial when
   the whole frame shrinks to a band; burned-in source captions still
   clipped; face-track/split unproven; no TTS/music input existed at all;
   claimed gates (RMS, beat-sync) were not in the code; pronoun gate was
   bypassable ("He Runs Nvidia…" passed).
2. **Trend oracle never fires.** Every item scored exactly 16.2, Reddit
   failures swallowed silently, catalyst path broken, velocity fabricated
   (`traffic//4`), thresholds 72/70/68 unreachable.
3. **Pronoun tax "5–20× VERIFIED" was false** against your own stats
   file. Name-first is locked anyway; magnitudes must be measured.
4. **Script banks were templates**, not record-ready: invented scenarios
   written as fact, no source URLs/rights, durations unmeasured.
5. **Monetization scenarios were inflated** (Month-1 $180–450 at
   113/0/0 subs). Math right, money fantasy.

**Round 2 proof bar, every item:** run it, show input → output, include
the failing cases your gates catch, backtest against known results where
a claim is predictive, view proof images full-size yourself before
claiming they pass, label every number measured / estimated / invented.
A visible anomaly is a stop-and-check, never a footnote. If a thing
cannot be proven, say so plainly and say what would prove it.

---

## Item 1 — Production engine v2, rebuilt properly
Deliverable: `12-ENGINE-V2.md` + working code in `engine-v2/`

Rebuild, don't patch. Requirements:
- **Real face-track framing:** subject tracked across time, full-bleed
  1080×1920, no letterbox band, no blind center-crop. Prove on real
  episode sources (ep71/72/73 class footage) with full-size before/after
  frames you have personally viewed. Edge-clip and IoU metrics computed
  on the actual output frame, not a shrunken one.
- **Burned-in caption/bug handling:** detect source captions, chyrons,
  network bugs; reject, crop out, or cover — never ship clipped source
  text. Group Chat ep1 shipped with a Japanese chyron + KYODO bug; the
  engine must catch that class automatically.
- **Full audio path:** TTS voiceover input (locked voices/speeds above),
  music bed ducking, raw-audio windows timed to beats (wild reactions
  play real sound), co-host same-room mix recipe as a preset. Acoustic-
  promise gate: if commentary references a sound, that sound is measured
  present in the final file.
- **Gates that actually test:** title name-first (no bypasses — include
  adversarial test cases), length ≤58.5s, caption CPS per channel,
  promised-visual present, unique-shot assertion (no repeat frames),
  loudnorm −16 LUFS, ffprobe + transcript verification. Every gate ships
  with a passing AND a failing fixture and the test output.
- **Speed:** time one episode end-to-end; state wall-clock and where a
  human still must look. Target: script + clips in, verified master out,
  one command.
- Tag every piece [Moth] / [Brad] / [both]. State what replaces the
  current context-box builder and what stays.

## Item 2 — Trend oracle v2 that fires
Deliverable: `13-TREND-ORACLE-V2.md` + working code in `engine-v2/`

- **Real signals only:** measured velocity (views/hour deltas from at
  least two observations), search trend slope, catalyst calendar that
  actually loads, platform trending surfaces. No fabricated velocity, no
  silent fetch failures — failures are loud in the output.
- **Calibrated thresholds:** backtest against our known breakouts and
  known duds (Ed O'Neill, Rick Moranis, 9th Ejection, Punch, ep72–74,
  Dec 9 frozen TikTok batch). Show the score each would have received
  *before* posting and whether the oracle would have fired, swapped, or
  passed. Thresholds are set from that distribution, not asserted.
- **Per-channel scoring** (35–54 men / 25–44 women / 55–75) with vetoes:
  famous-face-35+ gate, streamer/kid 1/day cap, advertiser-safe,
  rights risk. Revisit detection: covered story ≥1 tier or ≥2× velocity
  triggers new-angle revisit, streamer-reaction stitch preferred.
- **Output contract:** ranked candidates with numbers + timestamps that
  plug directly into the recheck/post-early rules; what cron cadence,
  what it costs per run, what happens when a source is down.
- Dream-big extension: what signal would let us post 30 minutes before
  everyone else, and what would it take to get it?

## Item 3 — 10× format inventions, per channel
Deliverable: `14-FORMAT-INVENTIONS.md`

New show formats, not new topics. At least 5 per channel (15 total),
each: name, one-line premise, why it compounds (series/playlist/funnel
mechanics), episode skeleton with beats and timings, voice/pair used,
production cost per episode, the metric that proves it in 14 days, kill
criteria. Constraints: anonymous, locked voices, real footage rules,
≤58.5s Shorts / long-form where stated, advertiser-safe.
At least one format per channel must be something no competitor in your
item-6 teardown is doing. At least one must turn viewers into
participants (verdicts, brackets, submissions) without a personality.
Rank all 15 by expected views × revenue ÷ effort; pick the first three
to pilot and say exactly what week 1 looks like.

## Item 4 — AI-native advantages
Deliverable: `15-AI-NATIVE.md`

What can an AI-run operation do that a human creator structurally cannot?
Evaluate honestly, adopt/reject each with reasoning:
- Personalized variants (per-demo hooks/cuts of the same moment —
  already recutting across channels; how far can this go before it reads
  as spam or reused content?)
- Multilingual done right (Spanish mirror died; what would a real
  multilingual play look like — dubbing quality bar, which languages,
  which channel, YPP reused-content optics, cost per episode?)
- Synthetic hosts (avatar/character presence vs voice-only; trust,
  disclosure, uncanny risk per demographic — especially 55–75)
- Infinite A/B (title/thumbnail/hook variants at machine scale; what
  YouTube/TikTok actually allow and measure)
- Speed (minutes from moment to posted; where is our current latency,
  what breaks first at 10× volume?)
- Memory (every comment, every stat, every catalyst — compounding
  editorial judgment no human team maintains)
For each survivor: implementation sketch, cost, risk, first test.

## Item 5 — Platform arbitrage 2027
Deliverable: `16-PLATFORM-ARBITRAGE-2027.md`

Where is attention underpriced in 2027 for this content?
- **CTV / living room:** Golden Hour 55–75 and recaps on TV screens —
  format, length, ad economics, what changes in production.
- **Live:** scheduled live (watch-party, verdict show, countdown) with
  AI hosts — feasible? Super Chat economics at our scale?
- **Podcasts from recaps:** audio-only versions of Sunday/Wednesday
  long-forms — platforms, effort, discovery reality.
- **Feb 1, 2027 YPP change** (1,000 subs + 8,000 hrs/365d OR 20M
  Shorts/90d; Shorts pay floor 10M/90d): exact plan per channel to be
  qualified before the gate moves, with dates.
- Facebook (proven 41K-view surface), TikTok 61s/Shop triggers,
  Instagram distribution fix, Threads (kept — make it earn its place).
- One arbitrage bet nobody in the teardown is making. Defend it.

## Item 6 — Data flywheel
Deliverable: `17-DATA-FLYWHEEL.md`

What do we measure so every episode makes the next one smarter?
- The minimum event schema per episode (hook type, face, topic, length,
  framing mode, title form, slot, velocity curve, retention cliff,
  comment sentiment) and where it lives (git, dashboard, both).
- Which 5 numbers actually predict the next breakout — proven against
  our history, not asserted. Which numbers we currently collect are
  vanity and should stop.
- Feedback loops: pick selection, hook bank, title forms, slot timing,
  cross-channel recut decisions, Brad's per-platform packaging.
- The 24/72h measurement schema from Round 1, operationalized: who
  writes what, when, in which file, zero approval cards.
- What the flywheel looks like at 1,000 episodes: what decision gets
  automated, what stays human (Cherie), what stays Moth/Brad judgment.

## Item 7 — Moat vs copycats
Deliverable: `18-MOAT.md`

Anyone can copy a viral-moments format tomorrow; AI voices are a
commodity. What is actually defensible here?
- Brand/voice recognition, speed, catalog depth, community rituals
  (verdicts, brackets), data flywheel, cross-channel funnel, production
  engine, catalyst calendar, relationships (licensing, sponsors).
- For each: how a copycat attacks it, how we deepen it, cost.
- The honest answer if the moat is "execution speed + taste" — then
  specify the operating tempo that makes that true.
- Trademark/handle/IP hygiene for an anonymous brand; what to register,
  what to ignore, clip-rights posture that keeps us monetizable.

## Item 8 — 1M-sub roadmap, with math
Deliverable: `19-1M-ROADMAP.md`

Scenarios, not vibes. For each channel and the portfolio:
- Base / breakout / stall scenarios to 100K and 1M subs: episodes/week,
  median + p90 views, sub conversion rate, months to target, the
  assumption each scenario is most sensitive to.
- Revenue at each stage (ads long-form vs Shorts vs TikTok vs Facebook
  vs beyond-ads from item 10), with rates labeled measured/estimated.
- The 3 inflection points that matter most (first 10K, YPP, first
  breakout series) and the exact play at each.
- Kill/pivot criteria per channel with dates and numbers — when does a
  channel get folded into another, and what evidence decides?
- What Cherie, Moth, and Brad each do differently at 10×. Where human
  attention is the bottleneck and what gets automated first.
- End with: the single highest-leverage move in the next 30 days, and
  the single highest-leverage move in the next 12 months. Defend both
  against the runner-up.


## Item 9 — Script banks FIXED, the real way (Cherie, Dec 13, 2026)

Cherie's ruling on Round 1 item 4: the 75 scripts are **templates only**,
AND you must fix/create them the real way expected. Rewrite **all 75**
(25 AiDiaries + 25 Group Chat + 25 Golden Hour) record-ready. A script
Moth cannot record and build from your file alone, without inventing a
source, a fact, or a clip, does not count as done.

Deliverables (commit + push each bank as it finishes, both repos,
byte-identical — do not hold all three for one push):
- `20-SCRIPT-BANKS-FIXED-aidiaries.md`
- `20-SCRIPT-BANKS-FIXED-group-chat.md`
- `20-SCRIPT-BANKS-FIXED-golden-hour.md`

What "the real way" means, per script — every field required:
- **Real sourced moment:** a moment that actually happened, with a
  working source URL (verified to resolve — no fabricated, guessed, or
  search-result-only URLs). No invented scenarios, no composite
  celebrity moments written as fact, no "DM permission" or other
  sources that do not exist yet. If an original Round 1 script cannot
  be sourced for real, replace the moment and say so in the audit table.
- **Every fact verified with a source link**, labeled **proven** or
  **likely** (never present likely as proven). Numbers in title/hook
  must match the cited source exactly.
- **Rights-cleared clip plan:** exact source clip(s) with URL +
  in/out timestamps, each source clip **≤5s**, transformative
  commentary over it, rights basis stated per clip (official/public
  source, licensed, public domain, or fair-use commentary rationale).
  No film score / no song playback (Golden Hour especially: describe
  the music, never play it). No burned-in chyron/bug sources where a
  clean source exists — flag it if none does.
- **Name-first title:** number + famous face/name + curiosity gap,
  searchable, no pronoun-first ("He/She") titles, no repeated hook
  vs recent episodes. Famous face recognizable to the channel's
  demographic within 2 seconds.
- **Record-ready script verbatim** in the locked voice direction
  (Melody 105 / Melody-GC 92 warmer / Marty ~85), fresh hook, real-audio
  beats flagged where commentary references a sound or a wild reaction
  must play raw, loop ending, pinned-comment line in locked style
  (one short sentence, no emojis).
- **Measured duration at locked voice speed:** word count + duration
  computed from a measured WPM for that voice/speed (show the WPM and
  how you measured it — render a sample if you can; a guessed WPM
  labeled measured fails the item). Hard ceiling **≤58.5s** including
  real-audio windows; length follows content, never padding.
- **Build notes:** framing mode per precision bar (Group Chat cleanest/
  most precise, Golden Hour large/clear, AiDiaries most forgiving),
  caption spec per channel, first-frame/thumbnail moment, Related
  Video target (same-channel), playlist, freshness window / expiry
  date if the moment is dated, and the fallback if a source clip
  disappears.
- **Group Chat hard rules:** zero paparazzi footage, zero invented
  scenarios, question/verdict framing for Women 25–44, clean sources
  only (no Japanese chyron/KYODO-style bugs — that was ep1's known
  defect; do not repeat it).
- **Golden Hour hard rules:** large yellow captions ≤17 cps, memory-
  question ending, where-are-they-now/anniversary angle verified,
  no song playback, Marty pace.
- **AiDiaries hard rules:** streamer/kid cap and women-35+ pick tagged
  where applicable, advertiser-safe, 250ms pre-RAW drops where a raw
  beat plays.

Each bank file opens with a 25-row audit table: original script →
kept / fixed / replaced, what was wrong, source URL, proven/likely.
End each file with [Cherie decision] items one at a time, adopt/reject.

---

## Item 10 — Revenue implementation, deep-dive (Cherie, Dec 13, 2026)

Cherie: "Task it more detail and implementation for revenue." Round 1
item 10 triage was directionally right (kill generic merch, clip
sublicensing — we do not own underlying rights — live shopping, early
memberships) but thresholds were outdated, money was invented, and
Day-1 affiliate routing contradicted item 9's own verified link rules.
This item is the implementation plan Moth/Brad/Cherie execute step by
step. A strategy essay without exact steps, owners, triggers, and
measured numbers fails the item.

Deliverable: `21-REVENUE-IMPLEMENTATION.md` (commit + push as sections
finish, both repos, byte-identical — do not hold the whole file).

### Corrected eligibility triggers — verify each against the platform's
### own current terms page, cite URL + date checked

Do not repeat Round 1's stale numbers. Starting points from Moth's
adjudication, each to re-verify and cite:
- **TikTok Shop US: 1,000 followers to apply** (pilot), graduate at
  5,000 + 30 days — NOT 5,000 to enter, and no need to wait for the
  8K-follower 61s Creator Rewards trigger. State exact seller vs
  affiliate-creator paths, which one fits an anonymous brand with no
  face on camera, product-category restrictions, and what "original
  tabletop demo" content would actually require per week.
- **YouTube Shopping: 500 subs + expanded YPP** (since Mar 2026) —
  NOT 10,000. State exact expanded-YPP requirements per channel and
  which of the 3 channels hits it first on current trajectory.
- **Amazon Associates: ~500 organic followers** generally wanted at
  social review; we are ~117 YT subs / ~23 TikTok followers today —
  rejection risk is real. State the exact review criteria, what
  happens on rejection (reapply window, account standing), the
  3-qualifying-sales-in-180-days rule, and whether to apply now or
  wait for ~500. This is a [Cherie decision] with the risk spelled out.
- Every other program you recommend (Impact/Storyworth/Ancestry/
  Frndly TV or similar, Facebook Content Monetization, Super Thanks,
  TikTok Creator Rewards): exact eligibility, exact application path,
  exact payout threshold/method, cited. No program without a terms URL.

### Exact account setup steps, in order

For each surviving revenue stream, a numbered checklist a person can
follow without researching anything else:
- Account name/handle to register (anonymous brand only — propose
  names, flag [Cherie decision] where a name is being chosen).
- Whose identity/tax info the account requires (see tax section —
  never assume; list exactly which fields: legal name, SSN/EIN,
  address, bank account, W-9/W-8) and at which step it is demanded.
- Verification steps (phone, ID, address, follower-count review),
  expected wait times labeled measured/estimated, rejection paths.
- Settings to choose at setup (payout method, tax interview answers
  that affect withholding, link format, disclosure defaults).
- Order of operations across streams: what must exist before what
  (e.g. link hub before affiliate applications that ask for a website;
  entity/EIN decision before accounts that lock the tax identity).
- Owner tag per step: [Moth] / [Brad] / [Cherie] — anything requiring
  her legal identity, bank, or signature is [Cherie], never delegated.

### Affiliate routing that actually clicks

Round 1 flaw, do not repeat: affiliate URLs in Shorts pins/descriptions
are **non-clickable** (verified item 9: Shorts URLs non-clickable since
Aug 31, 2023; @mentions in Shorts comments ARE clickable; long-form
URLs clickable with advanced features). Design only routes that work:
- **Long-form descriptions** (Sunday recap + Wednesday spotlight):
  exact placement template, above-the-fold lines, FTC disclosure
  wording verbatim, how many links before it looks spammy, UTM scheme.
- **Profile/bio links** per surface (YT channel links, TikTok bio,
  IG/FB/Threads): what each surface allows today, cited; one hub link
  vs direct links, with the click-loss math labeled estimated.
- **FB/IG hub:** Facebook posts/Reels descriptions and IG bio/story
  link mechanics that are actually clickable; Brad-owned surfaces,
  so specify exactly what Brad pastes where per episode.
- **Link hub decision:** Cloudflare Pages hub vs profile-links-only —
  exact build spec if hub (domain name options [Cherie decision],
  pages, UTM convention, analytics, cost measured), or the case
  against. No hub that exists only to hold dead links.
- Per-channel product-category fit: generic category links only,
  **no implied celebrity endorsement ever**, FTC disclosure on every
  placement. List 5 concrete starter categories per channel with
  example products and commission rates cited from program pages —
  rates labeled measured (published) vs estimated (payout reality).

### Product builds — trivia/calendar specs

Clean-IP products only (no celebrity likeness, no show/film IP, no
lyrics). For each of: retro trivia (digital), printable/desk calendar,
and any product you add:
- Exact spec: format, page/question count, dimensions, file type,
  print-on-demand vs digital delivery, platform (Etsy/Gumroad/Amazon
  KDP/other) with cited fees and payout terms.
- Production plan: who generates content, fact-verification method
  (every trivia answer sourced — proven/likely labels as item 9),
  design assets needed, hours estimated per product labeled estimated.
- IP hygiene checklist per product: trademark search steps, what
  "retro/nostalgia" claims are safe, disclaimer wording.
- Pricing with math shown: price, platform cut, POD cost, margin per
  unit — every input cited or labeled estimated. Break-even units.
- Launch trigger: build now vs Q4 vs kill, tied to audience size —
  [Cherie decision] with the numbers in front of her.

### Sponsorship: pitch + rate-card math

- Rate card derived from measured inputs only: our actual view counts
  (cite dashboard/stats record), published CPM ranges for comparable
  anonymous/AI-voiced channels cited by source, formula shown.
  Scenarios at current / 10× / 100× views, each labeled estimated.
- Exact trigger to start pitching (e.g. average views/video threshold)
  and why earlier pitching burns the contact — or the case for earlier.
- Outbound pitch template verbatim: subject lines, body, media-kit
  contents, what proof numbers we can honestly claim today vs later.
- Target list categories (not invented brand names as commitments):
  which advertiser categories fit Men 35–54 / Women 25–44 / 55–75
  nostalgia audiences, network vs direct, who owns outreach [Brad/Moth].
- Disclosure + brand-safety rules: AI-voice disclosure to sponsors,
  category exclusions, no implied celebrity endorsement in ad reads.

### Newsletter setup, with real costs

- Platform comparison (beehiiv vs alternatives): free-tier limits
  cited (beehiiv free ≤2,500 subs), the fact Boosts need a **paid
  plan ~$49/mo** (Round 1 omitted this), exact price at each tier.
- CAN-SPAM physical address requirement: CMRA/virtual mailbox options
  with measured prices ($15–20/mo range to verify), what address type
  is compliant, whose name it is in [Cherie decision].
- Brand name + domain [Cherie decision], signup routing that clicks
  (long-form description + profile links only — no Shorts dead links),
  welcome sequence spec, weekly issue format tied to recap content,
  production hours/week labeled estimated.
- Start trigger: now vs at first $100/mo vs at a sub threshold,
  with cost-per-month-until-revenue math shown.

### Tax / entity questions for Cherie

A decision list, not advice dressed as fact. Flag that final calls are
hers/with her CPA; your job is exact questions with consequences:
- Sole proprietor (SSN) vs LLC/EIN for affiliate/sponsor accounts:
  what each platform demands, privacy exposure of a home address/SSN
  on forms, anonymity implications for the brand.
- Which accounts lock tax identity at signup vs allow later change.
- 1099 thresholds per program, sales-tax handling on digital/POD
  products per platform (who collects/remits, cited).
- Record-keeping spec: what Moth logs per payout (date, program,
  gross, fees) so tax time is a spreadsheet, not an excavation.
- Each question in adopt/reject or A/B form, one at a time, with the
  cost of each option. No question whose answer doesn't change a step.

### Week-by-week first-dollar plan

- Week 1 through first dollar, then to $100/mo, then $1K/mo: each
  week lists exact tasks, owner [Moth]/[Brad]/[Cherie], dependency,
  and the trigger that unlocks the next step (follower/sub/view
  thresholds from the corrected eligibility section, not dates alone).
- Every revenue figure labeled measured / estimated / invented, with
  the formula and inputs visible. Round 1's "$100/mo months 1–2,
  $1K months 3–6" style claims without CTR/EPC inputs fail the item.
- Kill criteria per stream: if X hasn't produced Y by trigger Z,
  stop and reallocate the hours — stated in advance.
- Hours/week per owner at each stage, so Cherie sees the true cost
  in attention, not just dollars.

End the file with [Cherie decision] items one at a time, adopt/reject:
affiliate accounts now vs ~500 followers (whose name/tax), TikTok Shop
at 1K with tabletop demos vs keep 8K/no-tabletop, link hub vs profile
links, newsletter + CMRA now vs later, trivia/calendar now/Q4/kill,
sponsor pitch trigger, entity/EIN path.

---

## Rules for every deliverable

- Commit + push each item as it finishes, both repos, byte-identical.
  Partial and pushed beats complete and lost.
- Label numbers: measured / estimated / invented. No invented number
  wears a measured label. Ever.
- Every recommendation tagged [Moth] / [Brad] / [both] / [Cherie
  decision]. Decisions for Cherie listed one at a time at the end of
  each file, adopt/reject form.
- Respect every lock above. If a lock blocks the best product, flag it
  explicitly for Cherie's decision — never silently break or obey it.
- Show your work: method, commands, files, how to recreate. Code runs
  or it doesn't count.
- Anonymous brand in everything public-facing. No personal details.
