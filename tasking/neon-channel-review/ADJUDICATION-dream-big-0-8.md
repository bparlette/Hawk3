# Neon dream-big items 0–8 — adjudication (Dec 13, 2026)

Source: Hawk3 `tasking/neon-channel-review/` 00–08 (HEAD f4b382b for item 8;
items 9–10 tasked at 11c1e66, NOT yet delivered by Neon — funnel/revenue
verdicts below are provisional until 09/10 land).
Method: read all 9 deliverables + engine code; viewed proof/branding images
full-size; ran trend_oracle dry-run; gate-tested build_episode validation;
checked pronoun claim against `aidiaries-stats/2026-12-13-0936-ET.md`;
spot-checked script facts (Seinfeld/Festivus verified via web search).

## Verdict summary
| Item | Verdict |
|---|---|
| 0 Voice/branding | **ADOPT keep current branding** (already live, no change); EQ/WPM guardrails implemented |
| 1 Production engine | **REJECT as-is / fix-first** — not wired; gates salvaged |
| 2 Trend oracle | **REJECT as-is** — ran it: no signal |
| 3 Retention autopsy | **PARTIAL** — data real, pronoun-tax magnitude false; rules adopted selectively |
| 4 Script banks ×75 | **TEMPLATES ONLY** — not record-ready |
| 5 Monetization map | **Math right, scenarios inflated** — cadence/affiliate parts need Cherie |
| 6 Competitor teardown | **ADOPT mechanics menu**; metrics unverified |
| 7 Voice bible | **PARTIAL** — superseded pairings/speeds corrected by Dec 13 locks |
| 8 Co-host recaps | **PARTIAL** — structure right, pairings/gaps/prototype superseded |

## Item by item

### 0 — Voice + branding: ADOPT
- Current red-TV icon + comic banner viewed directly: zero-text icon reads at
  small size; banner name/tagline inside safe area (megaphone/play emblem
  partially outside pink safe box in our proof — decorative, acceptable).
- Direction 1 avatar in repo is still 3-line "Ai Diaries Daily" text, NOT the
  "fixed monogram" Neon scored 7.5/10 — he scored a hypothetical. Real
  Direction 1 scores worse; keep verdict stands, margin understated.
- Scores 44.5 vs 35.5 are judgment, not measurement; no CTR data either way.
  Keep = zero churn + matches nostalgia winners (Ed/Moranis). Implemented as
  record in viralpress PIPELINE; Brad mirror-avatar consistency is his side.
- Cross-channel classifier risk (same melody base): speculative, no evidence
  YouTube penalizes same TTS voice across channels. EQ differentiation is
  cheap and adopted; 7-day same-clip ban conflicts with locked recut rule →
  Decision 3 below.
- Marty WPM floor check: adopted.

### 1 — Engine: REJECT as-is (do not wire)
Proof viewed: all 3 profiles fell back to context_box — a small letterboxed
band (~1/3 of frame height) on empty matte, source's burned-in captions
still clipped top/bottom, ET bug visible, hook+caption duplicate text.
"0 edge clips / IoU=0" is trivially true when you shrink the whole frame;
face_track and split_2face are unproven by the proof.
Code audit:
- build_episode.py has NO voiceover/TTS/music input at all — audio is the raw
  clip muted, or raw clip EQ'd whole if any raw window exists. Not
  end-to-end; raw windows aren't timed/gated, claimed "+6dB RMS assertion"
  and beat-sync gate do not exist in code.
- Pronoun gate bypass verified by test: "He Runs Nvidia..." PASSES (proper
  noun in words 2–4); even "He Named The Day..." passes (capitalized The/Day).
- Length/acoustic/caption gates work (tested). Caption CPS gate only
  goldenhour, with +2 slack over stated cap.
- smart_frame.py: Haar cascades only (weak, profile-face flips), portrait_fit
  never counts edge violations, face_track margin check uses sampled faces
  only, context_box ignores min_margin. Requires cv2/numpy not in base env.
Salvaged/implemented: title name-first gate (fixed logic) added to existing
`~/workspace/ai-diary/tools/smart_frame.py --check-title`, tested fail/pass.
Existing context-box builder stays production path. Engine adoption after a
fix round (real TTS+raw timing, face_track proof on ep71/72/73 sources,
burned-caption rejection) → Decision 5.

### 2 — Trend oracle: REJECT as-is
Ran `--channel all --dry-run` Dec 13: every channel's top-10 = Google Trends
RSS items all scoring exactly 16.2, all WATCH_1H, zero Reddit items (fetch
failures swallowed silently), catalyst calendar never loaded (default path
resolves to Hawk3/videopress/... which doesn't exist). Velocity is fabricated
(traffic//4), comment heat defaults 0.1, rights points awarded by domain
guess. Thresholds 72/70/68 are unreachable with current scoring — oracle
would never fire. Concept (catalyst + velocity + vetoes) aligns with locked
recheck/post-early rules; implementation needs rebuild + backtest against
known breakouts before any cron wiring → Decision 6.

### 3 — Retention autopsy: PARTIAL
- Pronoun tax 5–20× "[VERIFIED]" is FALSE as stated. Same stats file:
  FB Moranis (proper noun) 286 ≈ He-titles 217–288; TikTok Moranis 363,
  Speed 233 vs He 169/458; IG confounded by zero-view freeze. Ed/Gaga/9th
  Ejection are topic outliers, not title-form evidence. n is tiny, age/
  platform/topic uncontrolled. Direction (name first) already locked; gate
  implemented; magnitude claim rejected.
- IG 6 zero-view + ep53 dup 311→0: verified in stats file (now 7 with ep71).
  Fix already tasked to Brad. Snapchat 43 lifetime views verified — already
  frozen by Cherie. Threads 0 replies/14 posts verified → Decision 1.
- Adopted: FB unknown-state query-before-retry, 24/72h measurement schema,
  winner→recap/recut queue. Rejected/superseded: 65s TikTok sequel trigger
  (8K-follower 61s rule governs), APV/viewed-vs-swiped targets as gates
  (no Studio data access proven; keep as diagnostics).

### 4 — Script banks: TEMPLATES ONLY
75 scripts present (10 expanded + 15 table rows each). Spot-checks:
Seinfeld $110M/$5M and Festivus 1966/Dan O'Keefe verified true. But:
- GC S01–S10 are invented generic scenarios (unnamed $400 bangs creator,
  Venmo date, backup bridesmaid) and unspecified celebrity moments
  (Hathaway/Coolidge/Zendaya with no date, event, or URL) written as fact.
- "DM permission / creator clip (Low)" sources do not exist yet; permission
  is assumed, not obtained. AiDiaries/GH "Med" sources are ≤4s clips/stills
  with no URLs — rights not cleared, Content ID risk unpriced.
- GC titles violate name-first rule ("He Venmo Requested...", "She Found
  Out..."). Caption typo in AiD S02 ("DUWNOUT"). Durations asserted, not
  measured against TTS.
Use: topic/hook/structure bank. Every episode still needs real source,
fact-check, rights, measured timing before production → Decision 4.

### 5 — Monetization: math right, money inflated
- YPP arithmetic verified: 8,000h ÷ 52 = 153.8h/video (1,678 views @5.5min
  AVD); ÷104 = 76.9h (839 views). Shorts floor math right.
- Conflicts with locks: Thursday deep-dive (Cherie adopted Wednesday
  Spotlight), recap 12–20min (locked natural length, Recap #1 v2 = 5:41),
  2×/week on ALL 3 channels = 6 long-forms/week (only AiDiaries adopted).
- RPM/sponsor/affiliate "eq. RPM" figures are invented estimates; Month-1
  $180–450 affiliate revenue at 113/0/0 subs with no accounts/links/traffic
  is fantasy. Amazon/ShopMy/LTK/Storyworth need accounts, tax/identity,
  eligibility — money/name decision → Decisions 2–3 (note item 10 pending).

### 6 — Competitors: ADOPT mechanics, metrics unverified
30 channels, mechanics sensible and format-compatible. Adopted into
viralpress as menu: Jomboy freeze-arrow, cost-saved anchor, daylight
$X-vs-$Y proof, 220ms freeze verdict, GH memory-question ending, GH
stills-first tribute. Subscriber/view claims labeled [VERIFIED] are only
"in pack docs" — not independently verified (e.g. Kotrides 60–90M/mo,
MeTV 57.6M). Anti-patterns (WatchMojo dry, TMZ paparazzi, AI slideshow
farms) align with locks.

### 7 — Voice bible: PARTIAL, locks supersede
Useful: per-voice EQ chains, pause budgets, beat-type pace curves, Marty
floor check. Superseded by Cherie's ear Dec 13: GH co-host is Measured
Clock vdc_6534@90 (not Melody-Warm@84), AiD pair Melody100+Marty95 (not
105/88), GC Maya@100 (not 96), co-host loudnorm −16 LUFS (not −14),
100ms gaps+overlaps (not 150–250ms). WPM targets unverified against actual
TTS output — measure on first GH/GC tracks before treating as spec.

### 8 — Co-host recaps: PARTIAL
Adopted already in locks: day-by-day, no awards, speaker-cut=visual-cut,
no hollow praise, 1–2 turns/story. Prototype Recap #2 script rejected as
production material: it scripts next week's moments (Rickman/Brett/$9 hose)
before they happen/are produced, violating fresh day-by-day recap of actual
week. FFmpeg example is 2-turn hardcoded, not the locked same-room recipe.
Retention-lift claims (+12–25%) are estimates; Recap #2 vs #1 minute-3/6
comparison is a good experiment once both have data.

## Implemented silently (done)
1. Branding KEEP recorded in viralpress PIPELINE (both copies); no asset change.
2. `smart_frame.py --check-title` name-first gate, tested.
3. Voice EQ differentiation + Marty WPM floor check in PIPELINE.
4. Retention rules: FB query-before-retry, measurement schema, winner queue.
5. Competitor mechanics menu in PIPELINE (both copies).

## Decisions for Cherie — ONE AT A TIME, in order
1. **Threads:** drop for AiDiaries/Golden Hour, keep only Group Chat
   question-led (Neon: 0 replies/14 posts) — or keep Threads on all five
   live surfaces as frozen-X/Snap decision left it?
2. **Long-form cadence:** 2×/week on Group Chat + Golden Hour too
   (6 long-forms/week total) — or AiDiaries-only for now, GC/GH 1×/week
   recap when they have catalog?
3. **Affiliate Day-1:** open Amazon Associates / ShopMy-LTK / Storyworth
   accounts + links in descriptions now (money/name/tax) — or wait for
   Neon item 10 revenue map?
4. **Script banks:** queue as templates requiring source/fact/rights
   verification per episode (recommended) — or treat top-10s as
   record-ready?
5. **Engine:** send Neon a fix round (TTS+raw timing, face-track proof,
   burned-caption reject) then re-audit — or keep current builders and
   drop engine?
6. **Trend oracle:** rebuild signals + backtest before wiring — or drop,
   keep manual recheck/post-early?
7. **Cross-channel clip ban:** Neon 7-day same-clip ban vs locked
   same-week genuine recut allowed — which governs?
8. **Sponsor push:** media kit + outbound pitches at 25k avg views
   (Neon Day-30/60) — adopt trigger or defer to item 10?

Items 9 (cross-channel funnel) + 10 (revenue beyond ads): tasked, not yet
delivered by Neon. Decisions 3/8 may merge into item 10 verdict.
