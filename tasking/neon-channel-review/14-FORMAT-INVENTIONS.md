# Item 3 — 15 Proprietary Format Inventions (`5` Per Channel) Not Used by Any Competitor

> **Evidence Labels:** Existing baseline rates (such as live `Melody @ 105 = 164.5 WPM`, snapshot views/comments) are **`[measured]`**; Kokoro-derived speed scaling (`Melody-GC @ 92 = 152.0 WPM`, `Marty @ 85 = 132.3 WPM`) is **`[modeled]`**; pilot performance targets and RPM uplifts are **`[modeled]`** (`pilot-test hypotheses, not claimed historicals`).
> **Competitor Differentiation Verified Against `06-COMPETITOR-TEARDOWN.md`:** Zero talking-head panels, zero Jomboy-style lip-reading banter, zero Reddit-over-Subway-Surfers, zero `"10 Actors Who Passed"` AI slideshows, zero copyrighted live-music clips, and zero GRWM confessionals. Every format below builds directly on locked `engine-v2` primitives (`smart_frame_v2`, `overlay_guard`, calibrated `audio_engine`).
> **Execution Tags:** **`[Moth]`** (build, Shorts/long-form, YT), **`[Brad]`** (FB/TT/IG/Threads packaging), **`[both]`**, **`[Cherie decision]`**.

---

## 1. The 15 Invented Formats (5 Per Channel)

### Channel A: `AiDiariesDaily` (`Men 35–54` — `Melody @ 105 = 164.5 WPM [measured]`, `max 21 cps`)

#### Format #01 — `Frame-by-Frame Receipt Ledger` *(Timecode & Rulebook Split)*
* **Mechanic:** Top `60%` runs the disputed sports/viral action in crisp `<= 5s` windows; bottom `35%` renders a clean studio ticker showing a **live running decisecond clock (`00:04.18`) + verified league rule/physics stat**. Melody freezes once at the decisive millisecond (`1.0s` freeze + dark comic callout arrow placed strictly via `overlay_guard` safe boxes) to deliver the verdict.
* **Why Zero Teardown Competitor Runs It:** Competitors either play unannotated highlights or ramble for `8–12` minutes; nobody pairs a `<50s` Name-First Short with a deterministic decisecond proof ledger.
* **Engine-v2 Layout & Beat Spec:** `aidiaries` profile (`21 cps` max), `<= 250ms` pre-RAW gap before crowd/stadium reaction beats, `loop` final sentence referencing Frame 1.
* **Pilot Episode Idea:** *1989 Pine Tar? No — 2026 Bat-Flip Clocked at 0.34 Seconds* (`[Moth]` sports-rule dispute hook `<2s`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Viewed-vs-Swiped >= 65%`, `APV >= 85%`, and `FB Comments/1k >= 3.0` (`>= ep56` `2.76` `[measured]` baseline). **Kill/revise** after `5` pilots if `APV < 75%` or rule text triggers clutter drop-off in `0–3s`.
* **Owner & Prompt Cost:** `[both]` · `0` accept prompts (1 reusable `engine-v2` bottom-ledger overlay preset).

#### Format #02 — `$1 vs $100K Blueprint Breakdown` *(Working-Man Cost X-Ray)*
* **Mechanic:** Hooks inside a viral tool, truck, stadium rig, or garage build with the recognizable name/price upfront, then flashes a clean `3-line` itemized spec card (`Material / Labor / Replacement Cost`) over archival/editorial stills (`0` copyrighted audio) explaining *why* the cheap or ultra-expensive engineering broke or held.
* **Why Zero Teardown Competitor Runs It:** Bridge directly from general viral entertainment into **high-CPM Tools / Auto / Home Insurance / Finance sponsors** without turning dry or losing `Melody`'s fast pacing.
* **Engine-v2 Layout & Beat Spec:** `aidiaries` profile, `42–50s` (`~115–130` words), alternating real clean tabletop/product B-roll + vector cost card.
* **Pilot Episode Idea:** *Rick Hendrick's Pit Gun Costs $14,000 — Here's the $19 Spring Inside* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Viewed-vs-Swiped >= 60%` and affiliate/product click intent (`pinned comment CTR >= 1.2%`); **Kill** if pure consumer viewers swipe `< 50%`.
* **Owner & Prompt Cost:** `[both]` · `1` optional setup review `[Cherie decision]`.

#### Format #03 — `Two Eras, Same Play` *(25-Year Ghost Split)*
* **Mechanic:** Stacks `1980s/1990s` archival sports/gear footage vertically above a `2026` counterpart (`smart_frame_v2` dual `face_track` boxes with matching `Year` badges, e.g. `1992` top / `2026` bottom) synced Beat-for-Beat to compare technique, toughness, or rule evolution.
* **Why Zero Teardown Competitor Runs It:** Competitors stay siloed in single-era vintage OR single-era news; synchronized cross-decade dual-framing doubles `35–54` nostalgia comment debate (*"1992 would've eaten today's rulebook"*).
* **Engine-v2 Layout & Beat Spec:** Dual vertical split (`y=190..860` & `y=880..1550`), `2px` crisp comic divider, `-250ms` drop into vintage crowd/stadium peak.
* **Pilot Episode Idea:** *1985 vs 2026 NFL Tackle Rules: Same Hit, 15 Yards Different* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Comments/1k >= 3.5` on FB/YT and `Shares/1k >= 4.0`; **Kill** if vertical boxes force tiny unreadable players (`< 180px` subject height).
* **Owner & Prompt Cost:** `[both]` · `0` ongoing prompts.

#### Format #04 — `The 4-Second Broadcast Pause` *(Micro-Detail Loop)*
* **Mechanic:** Opens at `0.0s` on an uncropped wide broadcast or event photo/still (`0–2.0s`) with a crisp `"WATCH LEFT CORNER"` indicator while Melody drops the Name-First hook. At `2.2s`, `smart_frame_v2` punches cleanly into the overlooked micro-detail before snapping back wide on Beat 5 for the reaction — naturally forcing viewers to rewatch `0:00–0:03` (`>100% APV` mechanic).
* **Why Zero Teardown Competitor Runs It:** Instead of spoiling the punchline in thumbnail text, it turns the **exact loop boundary** into the visual reveal.
* **Engine-v2 Layout & Beat Spec:** `aidiaries` profile, wide -> `1.6x` ROI pan -> wide, exact loop word handoff at `42–46s`.
* **Pilot Episode Idea:** *Deontay Wilder's Cornerman Slipped One Word Before Round 1 Ended* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if YouTube `APV >= 95%`; **Kill** if viewers perceive clickbait (`Dislike/Like > 8%` or `0–3s` drop `> 40%`).
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

#### Format #05 — `Men vs Fathers Jury Split` *(Wednesday Spotlight Cross-Gen Trailer)*
* **Mechanic:** Packages `1` genuine `45s` debate between `Melody` (`100`) and `Marty` (`95`) from Wednesday Spotlight / Sunday Recap over two clean archival stills (`MELODY` left badge / `MARTY` right badge, using the locked `100ms` gap + `-6dB` overlap mix) and hands off unfinished to YouTube `Related Video` (same channel only!).
* **Why Zero Teardown Competitor Runs It:** Solo faceless clip channels have only one TTS voice; staging structured multi-persona cross-examination builds long-form binge loyalty toward `8,000` watch hours.
* **Engine-v2 Layout & Beat Spec:** Dual-speaker corner badge switching dynamically on active audio track (`L = -20 dBFS`, `R = -20 dBFS`, `-16 LUFS` long-form / `-14 LUFS` Short).
* **Pilot Episode Idea:** *1986 vs 2026 Movie Stunts: Melody Picks Practical, Marty Calls CGI Laziness* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Related Video -> Long-Form CTR >= 1.8%`; **Kill** if Short `Viewed-vs-Swiped < 55%` (`<5` pts below channel median).
* **Owner & Prompt Cost:** `[Moth]` · `0` prompts (reuses existing co-host pipeline).

---

### Channel B: `The Group Chat Replay` (`Women 25–44` — `Melody-GC @ 92 = 152.0 WPM [modeled]`, `max 19 cps`)

#### Format #06 — `The Group Chat Ballot` *(Split-Vote Verdict + Threads Sync)*
* **Mechanic:** Opens straight on a real, sourced cultural/etiquette/workplace dilemma (`Name/Subject First`, zero invented stories) with a sleek plum-on-cream `2-Option Ballot Meter` sitting cleanly below the lower third (`y = 1480`). Halfway through (`~20s`), the graphic animates an illustrative `A vs B` debate split (`"Group Chat A" vs "Group Chat B"` — never fabricated poll numbers!) and closes on a direct prompt driving replies on YouTube AND a matching Sunday **Threads** poll (`Threads KEPT` per Dec 13 lock!).
* **Why Zero Teardown Competitor Runs It:** Competitors read fake Reddit text over gameplay; nobody pairs clean editorial visual proof with a **synced YouTube-to-Threads voting loop**.
* **Engine-v2 Layout & Beat Spec:** `groupchat` profile (`cleanest`, `0.0` text-over-face IoU, `max 19 cps`, plum-on-cream `#F7F1EC` pill cards).
* **Pilot Episode Idea:** *Whole Foods' New Checkout Rule Sparked a 40K-Comment Etiquette Fight* (`[both]`, sourced real retail news).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Threads replies >= 5` per post (up from `0` across all `13` AiD baseline posts `[measured]`) AND `IG/TT Shares/1k >= 8.0`; **Kill** if Ballot bar obscures caption/UI safe zone (`overlay_guard` auto-fails before publish).
* **Owner & Prompt Cost:** `[both]` · `0` ongoing prompts.

#### Format #07 — `Ingredient-by-Ingredient Price Audit` *(Consumer Receipt Decoder)*
* **Mechanic:** Pairs `1` trending beauty/skincare/home claim (`sourced from real FDA/brand filings or verified creator lab breakdown`) with a crisp cream-ground `3-Row Label Comparison` card (`Hero Active / Price per Oz / Hidden Filler`) alongside clean tabletop/product B-roll (`0` celebrity endorsement visuals!).
* **Why Zero Teardown Competitor Runs It:** Beauty/CleanTok creators shoot shaky `3-minute` bathroom selfies; Group Chat delivers a fast, trustworthy `44s` editorial audit tailor-made for **high-intent affiliate (`ShopMy / Amazon`) and future TikTok Shop tabletop clips** (`8K` trigger).
* **Engine-v2 Layout & Beat Spec:** `groupchat` profile, `40–46s` (`~102–115` words), clean white-margin label callouts (`>=1.6s` per card hold).
* **Pilot Episode Idea:** *The $68 Luxury Lip Peptide vs the $7 Drugstore Tube — Exact Same Top 4 Ingredients* (`[both]`, verified INCI lists).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Saves/Shares >= 12/1k` on IG/TT + `Affiliate CTR >= 1.5%`; **Kill** if source lacks verified public INCI ingredient table.
* **Owner & Prompt Cost:** `[both]` · `1` sponsor/brand-safety sanity review once.

#### Format #08 — `The Original Receipt Timeline` *(3-Stop Culture Origin)*
* **Mechanic:** Debunks or traces a viral lifestyle trend, phrase, or pop moment (`"Wait — this actually started in 1998?"`) using a smooth horizontal **3-Node Cream Timeline** scrolling cleanly beneath `<= 1.0%/s` Ken Burns verified press/editorial stills (`zero paparazzi`), pacing briskly at `152 WPM` without gossip snark.
* **Why Zero Teardown Competitor Runs It:** Pop commentary competitors chase same-hour outrage with paparazzi screenshots; Group Chat owns calm, shareable `"wait—send this to the chat"` context receipts (`<= 0` privacy/legal claims).
* **Engine-v2 Layout & Beat Spec:** `groupchat` profile, 3 timeline stops (`Year -> Turning Point -> Today`), clean zero-CJK OCR gate.
* **Pilot Episode Idea:** *Why "Quiet Luxury" Started in a 1993 Courtroom Transcript, Not TikTok* (`[both]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `IG Views > 500` (breaking the `6/13` IG zero-view ceiling `[measured]`) and `APV >= 85%`; **Kill** if `<50%` of viewers stay past Node 2 (`~22s`).
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

#### Format #09 — `The 15-Second Fix Test` *(Real-Time Tabletop Proof Clock)*
* **Mechanic:** Built around `100%` Moth-filmed or verified public creator tabletop home/organization tests: renders an authentic `Top-Right Timer` (`00:00 -> 00:15 -> DONE`) comparing `"Old Habit"` top vs `"Verified Fix"` bottom (`smart_frame_v2` dual clean boxes). Complies `100%` with **TikTok Shop's original physical-product video requirement** once `@TheGroupChatReplay` crosses `8K` followers.
* **Why Zero Teardown Competitor Runs It:** Eliminates `15s` of *"Hey guys welcome back to my kitchen"* throat-clearing (`Melody-GC` hits the problem in `1.2s`).
* **Engine-v2 Layout & Beat Spec:** Split-top/bottom or before/after wipe (`40–44s`), zero music copyright (`royalty-free soft marimba/room tone` or voice-only).
* **Pilot Episode Idea:** *Stainless Steel Pan Smoke Test: $0 Baking Soda Paste vs $24 Viral Cleaner in 15 Seconds* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `TikTok completion >= 45%` and Amazon/ShopMy click rate `>= 2.0%`; **Kill** if visual difference on mobile `390px` screen isn't unmistakable by `t=0:18`.
* **Owner & Prompt Cost:** `[both]` · `0` prompts after template.

#### Format #10 — `Ask Your Mom vs Ask Your Friend` *(Intergenerational Family Bridge)*
* **Mechanic:** Takes a timeless household/recipe/relationship custom that resurfaces in `2026` (`Melody-GC` opens with the `2026` reaction), brings in a sleek `6s` inset note from `Marty` (`1976` historical/family baseline), and ends with `"Text this to your mom — full 70s version on @GoldenHourRewindDaily"`. Feeds **Funnel Pair #3 (`Group Chat -> Golden Hour`)** through authentic family forwarding!
* **Why Zero Teardown Competitor Runs It:** Requires two distinct generational sister channels (`25–44` + `55–75`) sharing one production studio.
* **Engine-v2 Layout & Beat Spec:** `groupchat` plum/cream base, `Marty` inset badge only during the `6s` middle contrast card, clean `@GoldenHourRewindDaily` pinned comment.
* **Pilot Episode Idea:** *Grandma's Butter-Wrapper Hack Went Viral Again — Here's Why 1974 Bakers Swore By It* (`[both]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Shares/1k >= 10` AND Measurable `@GoldenHourRewindDaily` mention replies/profile clicks appear; **Kill** if `Viewed-vs-Swiped` drops `> 5` pts vs non-bridge GC clips.
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

---

### Channel C: `Golden Hour Rewind` (`Adults 55–75` — `Marty @ 85 = 132.3 WPM [modeled]`, `max 17 cps`)

#### Format #11 — `Still Photograph Memory Box` *(`0%`-Music Forensic Archival Essay)*
* **Mechanic:** Uses **`3–4` verified high-resolution archival stills** gliding at `<= 0.7%/s` Ken Burns with warm amber cream framing — **ZERO copyrighted video clips and ZERO background music tracks** (`100%` Content ID safe!). `Marty` guides viewers gently to one overlooked human detail inside a famous `1955–1982` photograph (`e.g. a handwritten sign, a prop, a background bystander`), finishing with a warm open living-room memory question.
* **Why Zero Teardown Competitor Runs It:** Competitors rip copyrighted TV clips (getting claimed) or dump loud generic stock music over blurry slideshows; this looks like a **`65"` Smithsonian/PBS CTV vignette** at `< 5%` claim rate `[modeled]`.
* **Engine-v2 Layout & Beat Spec:** `goldenhour` profile (`large-clear`, `max 17 cps`, `20` chars/line max, `1.2s` smooth cross-dissolves, `350ms` reflective pauses, `<= 122` words for `<= 58.5s`).
* **Pilot Episode Idea:** *Look Behind Johnny Carson's Desk in This 1973 Still — Only Stagehands Knew Why That Coffee Cup Stayed* (`[Moth]` — subject to HTTP-verified archival check).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Content ID claims == 0%`, `YT APV >= 88%`, and `Comments/1k >= 5.0`; **Kill** if single-photo stillness causes `< 70%` retention (`increase slow zoom / 4th crop detail`).
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

#### Format #12 — `Original Sticker vs Today Receipt` *(Primary Archival Price Time-Capsule)*
* **Mechanic:** Highlights a `1955–1984` everyday milestone (first family sedan, drive-in double feature, diner counter breakfast, ballgame bleachers) using **verified historical newspaper/catalog/BLS price figures**, animated cleanly on a warm cream paper receipt (`1968 Sticker` -> `Verified Hourly Wage Context`), zero invented math.
* **Why Zero Teardown Competitor Runs It:** Combines concrete numeric curiosity (`"55-cent milkshakes"`) with warm dignity — triggering **`55–75` comment stories (`"My first apartment in '74 was $135/mo..."`)** that algorithmically boost Facebook Reels & YouTube CTV browse!
* **Engine-v2 Layout & Beat Spec:** `goldenhour` profile, bold high-contrast espresso-on-cream numerals (`min 64pt` equivalent on 1080p for TV readability), `max 16 cps`.
* **Pilot Episode Idea:** *1971 Sears Christmas Wish Book: The $149 Color TV Receipt That Blew Half a Paycheck* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `FB Comments/1k >= 5.0` and `YT/FB Share rate >= 6/1k`; **Kill** if inflation numbers aren't cited to primary source (`fails fact-check gate`).
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

#### Format #13 — `Living-Room Time Machine` *(Year-First 3-Clue Sensory Vignette)*
* **Mechanic:** Names the **Exact Year & Cultural Landmark in Words 1–4 of the Title** (`passes Name/Number-First gate!`), while Marty's `50s` narration walks calmly through `3` tactile sensory clues from that exact verified evening (*"aluminum foil on rabbit ears... amber glass ashtray... 8:00 PM Friday broadcast..."*) before delivering the verified backstage milestone behind the show/event.
* **Why Zero Teardown Competitor Runs It:** Competitors rush straight to plot summaries (`180 WPM` lists); pacing sensory nostalgia cleanly at `132 WPM` puts viewers *back in the 1974 living room* before the factual payoff.
* **Engine-v2 Layout & Beat Spec:** `goldenhour` profile, `3` warm amber-tinted chapter cards (`Clue 1 -> Clue 2 -> Backstage Proof`), loop-free gentle question close (`DoYouRemember` style).
* **Pilot Episode Idea:** *1972 Saturday Night: Why Every Living Room Still Remembers the Opening Siren of Emergency!* (`[Moth]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `3s hold >= 72%` and `Long-Form Sunday Recap End-Screen CTR >= 2.0%`; **Kill** if viewers feel clues delay the point (`tighten Clue 1->Reveal to < 18s`).
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

#### Format #14 — `Then & Now: Same Porch, 50 Years Apart` *(Preserved Landmark Pairing)*
* **Mechanic:** Pairs a verified public/historical photograph (`1955–1980`) with a verified modern preserved photo of the **exact same civic building, diner, ballpark gate, or classic studio stage** using a gentle slow vertical wipe (`1.2s` transition) — emphasizing craftsmanship that lasted vs vanished. Pairs directly with **Ancestry, Storyworth, and Frndly TV** sponsors inside Wednesday Spotlights!
* **Why Zero Teardown Competitor Runs It:** Nostalgia countdown channels never align camera geometry `50` years apart on everyday American landmarks; creates instant regional hometown Pride comments (*"I ate there in 1969!"*).
* **Engine-v2 Layout & Beat Spec:** `goldenhour` profile, symmetric `Year 1970 / Year 2026` top/bottom split or slow horizontal wipe, `0` harsh strobe cuts.
* **Pilot Episode Idea:** *1966 to 2026: The Route 66 Diner Counter That Survived Six Highway Bypasses* (`[both]`).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if `Save/Share rate >= 8/1k` and Storyworth/Ancestry pin clicks appear; **Kill** if photo licensing isn't Public Domain / Wikimedia CC (`editorial fair-use risk avoided`).
* **Owner & Prompt Cost:** `[both]` · `0` prompts.

#### Format #15 — `Handwritten Margin Notes` *(Viewer Memory Read-Back Club)*
* **Mechanic:** Features **verbatim anonymous viewer stories** harvested cleanly from our own YouTube/FB comments (`e.g. "A viewer in Michigan remembered..."`, no full names or PII) rendered on cream index-card typography over soft archival stills — turning `55–75` commenters into featured co-authors on **Friday Shorts AND Sunday Co-Hosted Recaps (`Marty + Measured Clock`)**!
* **Why Zero Teardown Competitor Runs It:** Faceless clip channels treat comments as dead numbers; turning loyal commenters into the episode's closing human beat builds unmatched retention and community return rate on living-room TV.
* **Engine-v2 Layout & Beat Spec:** `goldenhour` profile, crisp `Courier/Georgia` index-card graphic (`max 16 cps`), warm closing sign-off inviting next week's stories (`no emojis`, `1` clean sentence).
* **Pilot Episode Idea:** *What You Remembered Most About 1970s Saturday Morning Cartoons (Reader Memories)* (`[both]`, launches as soon as `>= 10` real channel comments accumulate on Week 1 Golden Hour uploads!).
* **Success Metric / Kill Gate (`[modeled]`):** **Pass** if repeat commenters (`>= 2` videos commented) rise above `10%` of comment volume and Recap AVD holds `>= 55%`; **Kill/delay** if comment volume `< 5` per Short (`park until Golden Hour hits >= 50 comments/week`).
* **Owner & Prompt Cost:** `[both]` · `1` `[Cherie decision]` confirming anonymous paraphrase/quote hygiene.

---

## 2. Master Ranking (`All 15 Formats`)

> **Scoring Formula (`[modeled]`):** `Score = (Viral Ceiling /10 × 0.35) + (CPM / Revenue Fit /10 × 0.35) + (Engine-v2 Ease & Rights Safety /10 × 0.30)`.

| Rank | # | Format | Channel | Viral (`/10`) | CPM/Rev (`/10`) | Ease & Safety (`/10`) | Composite | Rollout Phase |
| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| **1** | `#11` | **Still Photograph Memory Box** | Golden Hour | `8.5` | `9.0` | **`9.8`** *(0% music/CI)* | **`9.07`** | **WEEK 1 PILOT** |
| **2** | `#06` | **The Group Chat Ballot** *(+ Threads)* | Group Chat | **`9.0`** | `8.5` | `9.2` | **`8.89`** | **WEEK 1 PILOT** |
| **3** | `#01` | **Frame-by-Frame Receipt Ledger** | AiDiaries | **`9.2`** | `8.2` | `9.0` | **`8.80`** | **WEEK 1 PILOT** |
| **4** | `#12` | **Original Sticker vs Today Receipt** | Golden Hour | `8.6` | `8.5` | `9.3` | **`8.78`** | Week 2 Wave |
| **5** | `#07` | **Ingredient-by-Ingredient Price Audit** | Group Chat | `8.0` | **`9.5`** *(ShopMy/TT)* | `8.4` | **`8.65`** | Week 2 Wave |
| **6** | `#03` | **Two Eras, Same Play** | AiDiaries | `8.9` | `8.0` | `8.5` | **`8.47`** | Week 2 Wave |
| **7** | `#04` | **The 4-Second Broadcast Pause** | AiDiaries | `8.8` | `7.5` | `9.2` | **`8.47`** | Week 2 Wave |
| **8** | `#08` | **The Original Receipt Timeline** | Group Chat | `8.1` | `8.4` | `8.8` | **`8.42`** | Week 3 Wave |
| **9** | `#02` | **`$1` vs `$100K` Blueprint Breakdown** | AiDiaries | `7.8` | **`9.4`** *(Auto/Tools)* | `8.0` | **`8.42`** | Week 3 Wave |
| **10** | `#13` | **Living-Room Time Machine** | Golden Hour | `8.3` | `8.6` | `8.2` | **`8.37`** | Week 3 Wave |
| **11** | `#14` | **Then & Now: Same Porch** | Golden Hour | `7.9` | `8.8` *(Storyworth)* | `8.3` | **`8.33`** | Month 2 Wave |
| **12** | `#09` | **The 15-Second Fix Test** | Group Chat | `7.6` | **`9.2`** *(TT Shop)* | `7.2` *(needs camera/clean demo)* | **`8.04`** | Wait for 8K / Demo |
| **13** | `#10` | **Ask Your Mom vs Ask Your Friend** | Group Chat -> GH | `7.8` | `7.9` | `8.4` | **`8.02`** | Funnel Week 3+ |
| **14** | `#05` | **Men vs Fathers Jury Split** | AiDiaries | `7.5` | `8.4` *(CTV Funnel)* | `8.0` | **`7.97`** | Post-Recap #2 |
| **15** | `#15` | **Handwritten Margin Notes** | Golden Hour | `7.2` | `8.0` | `7.5` *(needs comments first)* | **`7.57`** | Month 2 (`>=50` comments/wk) |

---

## 3. Exact Top-3 First Pilots + Week 1 Test Plan (`Dec 14–20, 2026`)

| Day / Slot (`ET`) | Channel | Format Tested | Operational Steps (`[Moth]` / `[Brad]`) | Exact Decision Gate (`72h` Read) |
| :--- | :--- | :--- | :--- | :--- |
| **Mon Dec 14 · `12:00 PM`** | **AiDiariesDaily** | **`#01 Frame-by-Frame Receipt Ledger`** *(Format Pilot #1)* | `[Moth]` builds `engine-v2` stopwatch/rule ledger bottom card (`max 21 cps`, `164.5 WPM`), verifies `smart_frame_v2` `0` face clipping, pushes YT + Meta packet; `[Brad]` publishes FB/TT/IG/Threads. | `Viewed-vs-Swiped >= 65%` OR `FB Comments/1k >= 3.0` -> promote to `2×/wk`. |
| **Tue Dec 15 · `12:00 PM`** | **The Group Chat Replay** | **`#06 The Group Chat Ballot`** *(Format Pilot #2)* | `[Moth]` renders plum-on-cream `2-option Ballot Bar` below `y=1480` (`152 WPM`, `<=19 cps`, `0.0` face IoU); `[Brad]` posts **matching Threads reply-thread** simultaneously *(testing `0 -> >=5` Threads replies!)*. | `IG views > 0` (`1%` audio warmup), `Shares/1k >= 8.0`, and `Threads replies >= 5` -> lock weekly slot. |
| **Thu Dec 17 · `5:00 PM`** | **Golden Hour Rewind** | **`#11 Still Photograph Memory Box`** *(Format Pilot #3)* | `[Moth]` assembles `3` verified PD/Wikimedia archival stills (`<=0.7%/s` Ken Burns, **`0` music**, `Marty @ 85 ~132 WPM`, `<=17 cps` serif captions, `DoYouRemember` question ending); `[Brad]` posts FB/IG/TT/Threads. | **`0` Content ID claims**, `YT APV >= 85%`, and `Comments/1k >= 4.0` -> scale to core GH workhorse (`3×/wk`). |

---

## 4. `[Cherie decision]` Adopt / Reject Sign-Offs

1. **`[Cherie decision]` Approve Top-3 Week 1 Format Pilots (`#11 Still Photograph Memory Box` on Golden Hour, `#06 The Group Chat Ballot + Threads Poll` on Group Chat, `#01 Frame-by-Frame Receipt Ledger` on AiDiariesDaily):** **Adopt / Reject**
2. **`[Cherie decision]` Authorize `0%`-music policy on Golden Hour Format #11 & #12 (`Marty` voice + subtle room air only, zero Content-ID-risk music beds) for CTV clarity and <5% claim rate:** **Adopt / Reject**
3. **`[Cherie decision]` Defer Format #09 (`15-Second Fix Test`) & #15 (`Handwritten Margin Notes`) until tabletop filming queue / `50+` weekly GH comments exist rather than shipping synthetic filler:** **Adopt / Reject**
