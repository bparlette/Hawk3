# 08 — DREAM BIG (Neon round 2, Dec 13, 2026)

Tokens expiring: **commit partial work to main continuously**, priority order below, skip nothing silently — note what you didn't reach. Mirror every deliverable in BOTH repos: Hawk3 `tasking/neon-channel-review/` and videopress `viralpress/neon-review/`. Report hash per item.

## Context (locked Dec 13)

- **3 channels live, exactly 3:** AiDiariesDaily (Men 35–54, Melody), The Group Chat Replay @TheGroupChatReplay (Women 25–44, cleanest precision bar), Golden Hour Rewind @GoldenHourRewindDaily (55–75). Diario is dead/wiped. **No Golden Hour trial slot** — Cherie cancelled it; Golden Hour content goes direct.
- **Cross-channel rule:** same moment can run on multiple channels, recut per demographic (voice, framing bar, hook, title, captions, verdict differ; never identical file; never same clip same week across channels).
- **Original format is the moat:** we tried lots of YouTube advice and keep coming back to the original AiDiaries format (Bolt tested twice, rejected twice). Beat it with evidence or build on it.
- **Two-Muse setup:** Moth creates + posts YouTube; Brad's Muse cross-posts TikTok/FB/IG/Threads (**X + Snapchat FROZEN Dec 13**, your recommendation adopted). Comms: git `comms/` files in Hawk3, both sides poll every 15 min; email only if late/missing or special extra. Tag recommendations [Moth]/[Brad]/[both].
- **Slots locked Dec 13:** 7 AM / noon / 5 PM nostalgia / **8:15 PM** viral (your move from 10:45 PM adopted; Sunday NFL exception). Recheck ~30 min before posting, post-early on trending-hard, revisit covered stories from new angles. **Wednesday Spotlight** long-form adopted (8–12 min, co-hosted, first Dec 16) alongside Sunday co-hosted recap. TikTok 61s+ cuts trigger at 8K followers (Creator Rewards at 10K); below that length = interesting only, YouTube ≤58.5s.
- **End goal:** most viral + highest CPM, minimum accept prompts.

## 0. Voice verdict — decided, plus one branding judgment owed

Neon's verdict received and Cherie decided Dec 13:

- **AiDiariesDaily = Melody** (`avocado_v2:melody`, speed 105).
- **Group Chat Replay = Melody-GC** (Melody slowed ~12%, speed ~92, warmer pauses, no sports yelling). **Maya killed as lead voice**, kept as recap co-host (item 8).
- **Golden Hour Rewind = Marty** (`avocado_v2:vd2_warm_storybook`, speed ~85, warm 50s host). Cherie's ear decided; no A/B test needed. Flag only if you see a fatal flaw.

**Still owed: judge AiDiariesDaily's CURRENT live branding** — red breaking-news banner + retro TV icon at https://www.youtube.com/@AiDiariesDaily — vs Direction 1 navy/gold fixed. Last round you only saw the 3 refresh directions, never the current branding Cherie picked Dec 9. Keep current or switch, with evidence: legibility at 36px, safe area, Men 35–54 fit, distinctiveness.

## 1. Production engine

One command, trend in → finished episode out: script, voice, smart framing (your center-crop fix — face-tracked/context-box, safe zones, Frame-1 text never overlapping face), captions, thumbnail, upload, Brad handoff packet. Profile-switched per channel (AiDiaries forgiving / Group Chat cleanest / Golden Hour large-clear). Working code + test on a real moment, before/after contact sheets proving faces fully in frame. Kill the black-bar-over-blur stack.

## 2. Trend oracle

Viral-prediction system: signals that predict a moment 6 hours before peak, per-channel thresholds, catalyst calendar automation, false-positive cost. Implementable spec + starter code. We react well; predicting is the moat.

## 3. Retention autopsy

Analytics loop on our own data: drop-off points, hook/title performance, what to measure per episode, decision rules. Google/YouTube insight applied to our numbers, not generic advice.

## 4. Script bank

Full record-ready scripts, top 25 per channel from your LAUNCH-100s (75 total): hook first 2s, beat map with clip windows, captions, title, pinned comment, rights-safe sources named. Voices per item 0.

## 5. Monetization map

YPP path per channel under Feb 1, 2027 rules (1,000 subs + 8,000 watch hours/365d OR 20M Shorts views/90d; Shorts pay floor 10M/90d), CPM by pillar, money-vs-views weighting, timeline scenarios.

## 6. Competitor teardown

Top 10 channels per demographic (Men 35–54 / Women 25–44 / 55–75), mechanics we don't use, stealable with evidence, what NOT to copy.

## 7. Voice bible

Melody / Melody-GC / Marty / Maya (co-host) directing specs: pace, warmth, energy, emotion curve per beat type, sample lines per pillar, TTS parameters, EQ (e.g. Golden Hour high-shelf), loudness targets.

## 8. Co-host recaps

Male+female second voice in long-form recaps so it doesn't get boring (Cherie, Dec 13):

- AiDiaries recap: **Melody + Marty** (she owns viral moments, he owns nostalgia/where-are-they-now, trade verdicts).
- Group Chat recap: **Melody-GC + Maya**.
- Golden Hour recap: **Marty + Measured Clock** (`avocado_v2:vdc_6534`, speed 90; Cherie picked GH Pair 5 Dec 13 — Melody-Warm/Aria/Myrtle pairs rejected). AiDiaries Pair 1 = Melody 100 + Marty 95; Group Chat Pair 1 = Melody-GC 92 + Maya 100. Same-room mix locked: 100ms gaps, overlapping reactions −6dB, RMS match, L/R seating, shared room EQ, loudnorm −16 LUFS.

Deliver dialogue writing rules, banter beats, who owns which story type, handoff lines, and retention evidence for dual-voice vs solo TTS. Test target: Recap #2.

## 9. Cross-channel funnel system (Cherie, Dec 13)

Three channels, three demographics, one eyeball pool — design how each channel funnels viewers to the other two without cannibalizing itself or breaking the recut rule (never identical file, never same clip same week across channels). Deliver a working system, not a list of tactics:

- **Funnel map:** which direction actually converts? (e.g. AiDiaries Men 35–54 → Golden Hour 55–75 nostalgia overlap; Group Chat Women 25–44 → AiDiaries feel-good; Golden Hour → Group Chat via family sharing?) Rank the 6 directed pairs by expected conversion with evidence, and say which pairs to NOT push.
- **YouTube mechanics per surface:** Related Video link on Shorts (which target: sibling channel's recut of same moment, recap, or playlist?), pinned-comment cross-promo copy templates per channel pair (locked comment style: one short sentence, no emojis), end screens + cards on long-form (Sun recap, Wed spotlight), channel trailer / featured channels shelf / About links, Community posts (cadence, format, does a 117-sub channel even get distribution?), playlists that bridge channels.
- **Cross-promo Shorts:** dedicated "you'd like our sister channel" format — how often before it hurts retention/subscriber trust? Sample scripts in each channel voice (Melody / Melody-GC / Marty). Does the recut-of-same-moment on a sibling channel count as the promo, or is explicit promo better?
- **Off-YouTube:** Facebook Page / TikTok / IG / Threads bio links and pinned posts (Brad's surfaces; X + Snapchat FROZEN Dec 13 — do not design for them), link-in-bio tool choice (free, permanent), QR/end-card treatment if any.
- **Measurement:** how we know it's working — UTM/tagging convention, YouTube traffic-source reads (suggested vs browse vs external), per-pair conversion baseline, what number at 30/60/90 days means keep vs kill each mechanic. No vanity metrics; tie to subs + watch hours per channel.
- **Guardrails:** anonymous brand (no personal identity anywhere), no begging ("subscribe to our other channel" fatigue), AI-disclosure scoping unchanged, advertiser-safe. Tag every mechanic [Moth]/[Brad]/[both] and estimate accept-prompt cost.

Deliverable: `09-CROSS-CHANNEL-FUNNEL.md` in both repos — ranked funnel map, copy templates, cadence calendar, measurement spec, first-2-weeks implementation checklist.

## 10. Revenue beyond ads (Cherie, Dec 13)

Ads alone are pennies at our scale (Shorts ~$0.04–0.10/1K; long-form is the money; TikTok Creator Rewards needs 10K followers + 61s+ cuts, trigger set at 8K). What else can the eyeballs buy — ranked by fit × effort for an **anonymous viral-moments brand with no personal identity** (no face, no name, no parasocial host to sell)? Evaluate each, kill the bad fits explicitly:

- **Affiliate / storefront:** Amazon storefront (nostalgia products, "as seen in the moment" items), TikTok Shop affiliate (needs follower threshold? product-video rules for clip channels?), YouTube Shopping affiliate tags. Rights/trademark risk when the product is tied to a celebrity moment.
- **Print-on-demand / merch:** nostalgia designs that don't infringe (no celebrity likeness, no show logos — what IS safe?), which print-on-demand provider (permanently-free tiers only), design pipeline from our thumbnail art, realistic conversion at 100K–1M views/mo.
- **Digital products:** what could this audience buy — trivia packs, "where are they now" guides, printable nostalgia calendars, watch-party kits? Price points, delivery platform fees, production effort per product.
- **Memberships / paid community:** YouTube channel memberships (YPP-gated), Patreon/Ko-fi equivalents for an anonymous brand, what perks work without a personality (early recaps? vote on next moment? ad-free?).
- **Sponsorships / brand deals:** at what sub/view thresholds do clip/nostalgia channels get inbound deals, realistic rates, categories that fit Men 35–54 / Women 25–44 / 55–75, how deals work when the brand is anonymous and AI-voiced (disclosure, trust), outbound pitch template.
- **Clip licensing:** licensing our viral edits/moments to aggregators, news, or other channels (Storyful/Jukin-style) — do we own anything licensable given source-clip rights? Where's the line?
- **Newsletter / owned audience:** email list as platform-risk hedge — platform choice (free tier), lead magnet, cadence, does it pay (sponsors/affiliate) or just insure?
- **Other:** Super Thanks/Super Chat on recaps, Facebook Stars/Content Monetization path, live shopping, print calendar/book via POD, licensing the format/playbook itself.

For each survivor: revenue model with numbers at 100K / 1M / 10M views per month [ESTIMATE-labeled], setup effort in hours, ongoing effort per week, eligibility gates, policy/rights risks, [Moth]/[Brad]/[both] owner, and the trigger metric that says "start this now." End with a sequenced roadmap: first dollar, first $100/mo, first $1K/mo.

Deliverable: `10-REVENUE-BEYOND-ADS.md` in both repos.

## Deliverables

Per item: file(s) committed to main in both repos, hash reported, SHOW YOUR WORK (method, tools, evidence labels [VERIFIED]/[ESTIMATE]).
