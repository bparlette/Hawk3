# CARBON — Three.js depth + real-physics rebuild of Neon styles (ONE FILE, Dec 25 2026, updated 11:08 AM ET)

STOP all prior Carbon tasking (generic engines, combinatoric inventory, Blender one-offs, harden-only). This file replaces it.
Repo: bparlette/Hawk3, branch main. Work folder: tasking/loop-recreate-unique-2026-12-25/carbon/
Neon file: tasking/loop-recreate-unique-2026-12-25/NEON.md (19 unique styles, exact links, sound).
Neon builds to rebuild: tasking/loop-recreate-unique-2026-12-25/neon/ (styles 01-16 + 08b, tip c19b545; Three.js 10/14/01 at 630a6bc).

## STANDING RULE — MINIMUMS, NEVER LIMITS; USE YOUR BEST JUDGEMENT (Cherie, Dec 25, 2026 8:06 PM ET)

Cherie, verbatim: "Never limit the frames and things always set minimum they should do and always recommend them make their best judgement for how to make the best product"

- Every number in this tasking for frames, stills, side-by-side phases, iterations, checks, objects, improvements, variants, or deliverables is a MINIMUM floor, never a cap, quota, or target to stop at. Doing exactly the minimum and stopping when more would make a better product is a FAIL.
- Frames specifically: the listed source frames (e.g. 8/40/72/93% + payoff) are the minimum. Extract LOTS of frames — every beat, contact, fall-in, pop-out, payoff, and seam moment you need to truly match the source frame by frame — and use as many as your best judgement says the remake needs. More frames is encouraged, never penalized.
- Same for everything else: more iterations, more side-by-side phases, more checks, more polish passes, at least one improvement (more if they make it better) — all encouraged whenever your best judgement says they improve the product.
- We recommend, and expect, that you use your best judgement for how to make the best possible product. If you see a better way than the letter of this tasking — better framing, timing, physics, materials, seam, sound, thumbnail — do it, and say in NOTES.md what you changed and why it is better. Do not ask permission to exceed a minimum; do not dumb work down to fit a number.
- This supersedes any earlier wording that reads as a cap on frames/effort/iterations/improvements (e.g. "exactly one improvement" now reads "at least one improvement"). Product specs are not effort limits and still hold: exactly 8.00s scheduled loops (Water 11s one-off excepted), no burned English, no borrowed IP, -14 to -16 LUFS, final note == first, frame-match before metrics, one style at a time / frozen batch renders until the gate passes, frequent pushes, every version checked in.


## Decision (Cherie, Dec 25 2026 11:06 AM ET): Carbon rebuilds, no characters
Cherie judged Neon's funnel/spike physics, bounce, and characters: "Physics and bouncy and character all suck on these funnel ones", 08b "No clue what's going on", 03 "no depth", 06 "1% of original". Neon recreates formats and creates beauty/volume, but its motion is scripted paths / bead rails, flat, no pooling, no clog, no release, characters tiny and unreadable.

Carbon's job now: REBUILD Neon's styles with Three.js depth and REAL physics. NO CHARACTERS. Just balls, dice, tiles, shapes, objects. That matches the winners, kills the baby-character problem, demo-neutral, mesmerizing physics is the star. No faces, no mascots, no Sprout Bot/Bolt/Cubie/Nib cast, no character swap proofs. A plain ball/die/tile with glossy material, squash, spin, and reaction-by-motion is the hero.

Neon = beauty/volume/format recreation. Carbon = depth, physics, proof. Moth = paired audit. Carbon does not invent new formats; it rebuilds the proven ones so they actually move right.

## Mission: rebuild each style, priority order
1. **08 Water funnel morph** — source https://www.youtube.com/shorts/1mqRiCnM62I — real water volume/pressure, hero shape morphs triangle→circle shrinking, glossy 3D funnels with thickness, rainbow spike pit stakes, bust-through-bottom camera-follow loop into the exact opening scene.
2. **08b Hundreds-balls bottleneck** — source https://www.youtube.com/shorts/1mqRiCnM62I — hundreds of balls (660-ball reference build exists), big and small holes, one-at-a-time throat vs ten-at-a-time floodgate, pooling/compression/clog/release from physics, speed changes from bottlenecks not timers, camera scrolls down following the majority flow, eventually exactly the same scene as the beginning. Zero balls escaping barriers, verified by simulation count.
3. **11 Closing spike arena escape** — source https://www.youtube.com/shorts/ChWH4ZfeCHM — arena walls actually close, spikes large and dangerous, ball escapes through the gap with real bounce, no passing through spikes/lines. No borrowed-IP hero (source IP-swap versions do not copy).
4. **03 Ball shatter hex grid** — source https://www.youtube.com/shorts/O2JxNc8BsnY — glossy 3D ball, hex tiles with thickness, shatter pieces fly toward camera, shadows, depth blur.
5. **07 Sand arena fill** — source https://www.youtube.com/shorts/hI4dMIFhDI4 — granular fill/bury, funnels, spikes, morph, no sand escaping walls, no obvious reset jump.
Then the rest in this order: 01 grid hole-zoom (remove studded-brick LEGO read), 02 table-hop floor fill (tables solid, larger, shadowed), 04 gold cube layers, 05 dice layers merge (dice 3-4x bigger), 09 infinite cube, 12 shape-morph circle, 13 maze spark, 15 color escape race (real simultaneous race), 16 hazard arena, 06 macro superzoom last (real macro object zoom or drop). 10 crowd anomaly and 14 dice slot already have postable Three.js versions; touch only if directed. Styles 17-19 only if Cherie directs.

## Build standard (every rebuild)
- **Three.js depth:** shared CDN or the one shared repo copy, NEVER inlined per file. Real 3D geometry with thickness, lighting, shadows, occlusion, parallax, depth of field. Full frame, no huge empty margins, hero/object large and readable at phone size 390x844. Instanced meshes for hundreds of balls/tiles.
- **Real physics, bouncy:** rigid-body simulation, gravity, restitution, friction, spin, squash on impact. NO scripted splines, NO keyframed paths, NO bead rails, NO invisible guides. Pooling, clogging, and release must emerge from collisions. Continuous/side-aware wall collision: zero objects escaping barriers, proven by a simulation escape count in metrics.
- **No characters:** balls, dice, tiles, shapes, objects only. No faces, eyes, cheeks, mascots. No borrowed IP. No baby/toddler anything. Demo is adults 18-44, peak 25-34; design-object cool, glossy dimensional, muted/neon palette.
- **Seam frame-exact:** first frame == last frame, loop is geography/physics, no fade, no pop-reset, no picture-zoom-only reset. Seam strip frames [last-2, last-1, 0, 1] must show no visible pop; report seam RMSE and velocity ratio (target 1.04-1.15, hard band 0.5-2.0, zero stalls, no dead tail). Metrics PASS with a visible pop is a FAIL — view the strip.
- **Sound:** discrete plink per physical event (bounce, release, shatter, fill), silence between, pitch rising in groups, final note == first note exactly, note count == event count, -14 to -16 LUFS, peak <= -1 dB. No continuous Shepard, no voice on silent loops, no famous tunes/copied audio. Recorder/export must actually contain the audio.
- **No burned English:** numbers/icons only, zero words on canvas/thumbnail.
- **Deliverables per style:** master.mp4 1080x1920 60fps <10MB, preview540.mp4, thumbnail.png (no words, literal peak moment, never blocks the action), contact-sheet.jpg, seam-strip.jpg, metrics.json (size, LUFS/peak, first/final note, note/event count, seam RMSE + velocity ratio, escape count, object count), NOTES.md with paired source link directly under the preview reference and an honest similarity percent. Deterministic seed. Parametric press Moth reruns alone by config (count, hole size, speed, duration 7/10/13s, palette) — bad config fails loudly.
- **Frequent pushes:** commit+push after EACH small task (one style, one physics system, one gate), pull --rebase before push, batch files per push, verify remote tip. Do not wait for the full slate. Report per push: style, paired source link, gate results, commit hash, blockers. DONE without pushed files is not done. Similarity claims are audited against the delivered video; do not inflate.

## Gates (FAIL blocks postable claim)
- Scripted path / bead rail / invisible guide instead of physics: FAIL.
- Any ball/object escaping a barrier in simulation: FAIL.
- Flat 2D look, no thickness/shadow/occlusion where depth is the point: FAIL.
- Character face/mascot, borrowed IP, baby/toddler: FAIL.
- Burned English anywhere: FAIL.
- Seam pop/fade/reset, ratio outside 0.5-2.0, stall/dead tail: FAIL.
- Sound final!=first, notes!=events, LUFS outside -14..-16, silent export, voice on silent: FAIL.
- Master >=10MB, not 1080x1920/60fps, thumbnail words/blocked action: FAIL.
- Press needs Carbon to rerun: FAIL.

## Kill list
New format design, generic engine slates, combinatorics, character cast work, Blender/GPU flagships (gear/mercury/rings) until a rebuild proves views, one-off renders with no press, DONE without files, inflated similarity/QA claims.

## Order
1. 08 water funnel rebuild. Push.
2. 08b hundreds-balls bottleneck rebuild (zero escapes proof). Push.
3. 11 spike arena, 03 hex shatter, 07 sand arena. Push each.
4. Remaining styles in the order above. Push each.
5. Variant inventory from passing rebuilds only: variants by numbers (count, hole, speed, palette), dedupe by motion/payoff, rank by source views/day. Push.

## PIVOT Dec 25, 2026 12:04 PM ET — Loop Soup puzzle loop physics only
Cherie: no more stories, only puzzle loop physics, better than GridLoops + BallVerse combined, prioritize best work. Carbon depth/real-physics rebuilds are top priority (08, 08b, 11, 03, 07), no characters just balls/dice/tiles/shapes/objects. Hold story scheduled work; best physics gets noon/6PM slots first.

## FRAME-MIMIC UPDATE Dec 25, 2026 4:26 PM ET — supersedes similarity claims above
Cherie: Carbon tasking will fail like Neon's if it does not mimic source frame by frame.
Moth audited all 4 Carbon builds side-by-side vs source frames (sheets: carbon/frame-audit/).
Claimed 85-86% is retracted. Honest: 08 Water ~50%, 11 Spike ~50%, 07 Sand ~45%,
08b Bottleneck ~15% vs its cited source (it is an original balls format, not a replica).
03 Shatter, 05 Merge, 06 Superzoom were never built. Full audit: carbon/frame-audit/AUDIT.md.
Source frames pack: loop-soup docs/2026-12-25/neon-source-frames-pack-2026-12-25.zip
plus carbon/frame-audit/src/ stills for spike/sand/shatter/merge/superzoom.

### Mandatory method, every build, before code
1. Extract source frames (download/storyboard/oar stills) at 8/40/72/93% + payoff. If you
   cannot get frames, STOP and say so. Never build from title/mechanic description.
2. FRAME-MATCH.md per build: describe each frame — composition, bg hex, arena shape/orientation,
   hero size % frame width + position, camera, counter position, payoff, loop point.
3. Build the SAME scene. BallVerse morph sources: dark void, NO walls/box, three V tiers of
   THIN neon gradient lines, hero huge (~20% width) plain glossy yellow polygon (no face),
   number counter top-center (no burned English), rainbow spike row bottom, FIXED camera.
   Thick pastel rails, walled boxes, tiny hero, camera scroll = FAIL on sight.
4. Prove it: source-vs-ours.jpg labeled phases at 390 wide, viewed by you, weighted element
   table (composition/camera/hero/payoff double), cap 25% if any of those mismatch.
   Not visible in a phone-size frame = does not exist. Never report from code/metrics.
5. Only then secondary gates: real physics/escapes, seam measured, audio density -14..-16 LUFS
   final=first, 1080x1920 60fps <10MB, frequent pushes, every version in loop-soup.

### Scrap vs enhance, per video
- 08 Water: ENHANCE tier/morph layout; SCRAP thick rails, walls, cyan slabs. Thin neon lines,
  translucent steel-blue liquid, ribbon cascades, hero 20% width, fixed camera.
- 08b Bottleneck: relabel ORIGINAL format (source is the water video). Enhance as own idea
  (balls smaller, frame filled, no empty tail) or drop replica claim. Do not cite 1mqRiCnM62I.
- 11 Spike: ENHANCE V-tier layout; SCRAP rails/box/bumpers/crystal crown. Thin lines closing,
  hero huge morphing, three faceted crystal spikes bottom only, fixed camera.
- 07 Sand: ENHANCE tiers; SCRAP macro pastel balls. Fine white grains (thousands, GPU/points),
  thin lines, hero buried/morphing, rainbow spike row.
- 03 Shatter (O2JxNc8BsnY): BUILD frame-first. Blue hex floor to horizon, huge glossy ball
  ~55% width smashing shell, shards toward camera. Blender or Three.js true 3D, pre-fracture.
  2.5D version = FAIL.
- 05 Merge (1aj7jCBLC-c): BUILD frame-first. Magenta/cyan dice field, black dots, center hole
  revealing layers, dice merge waves. Three.js instanced.
- 06 Superzoom (B39S7elsQ78): DROP. Photoreal person/arch zoom, not puzzle physics.
  Only if Cherie directs a Blender/AI-video pass.
- 15/16 etc: no new family until 03+05 frame-matched and 08/11/07 enhanced versions pass
  side-by-side. Order: 03, 05, 08, 11, 07, 08b-original.

## FRAME-BY-FRAME REMAKE ORDER Dec 25, 2026 7:55 PM ET — supersedes order/claims above

Cherie asked: prompt frame-by-frame remakes or what? Answer: YES. Frame-by-frame
remakes, one at a time, judged on the side-by-side — not on Carbon's percentage.

### Why: Carbon check-in 7:10 PM ET, Hawk3 5403a56, audited by Moth
Style 03 rendered + code-only engines for 01,02,04,05,06,09,12,13,15,16.
Claimed 86% / PASS. Honest ~30%, gate-capped 25%. Do NOT post. Other ten are
NOT built — code only, no render/preview/thumbnail/frame proof. 06 was dropped.
Defects vs source https://www.youtube.com/shorts/O2JxNc8BsnY :
- Opening: source saturated cobalt hex floor fills frame to top edge, huge ball
  on floor in dense shard ring. Ours: plain glossy pink mirror ball floating in
  top corner, pale lavender floor, black sky band the source does not have.
- Hero: source ball ~55% frame width, centered low, matte purple/green with
  black triangulated seams + 3 bowling holes; next ball drops from above and
  stacks on it. Ours: clean mirror sphere, no seams/holes, corner entry, never
  centered in ring, no stacking payoff.
- Shatter: source thin curved shell fragments, thin black edge, dense ring
  around base settling into cells. Ours: thick flat triangular prisms, heavy
  black slab sides, exploding high then floating sparse.
- Middle: source stays dense. Ours hero-less sparse stretch ~f159-442/600 —
  entertainment dies for seconds.
- Floor/camera: source hex smaller/shallower, deep cobalt, thin rims. Ours
  large deep recessed cups, pastel periwinkle, white highlights, dark pits.
- Length: master 10.0s breaks exactly-8 rule. Thumbnail has no ball, just shards.
- No FRAME-MATCH.md, no source-vs-ours side-by-side delivered. Metrics clean
  (0 escapes, -15 LUFS) — metrics were never the problem, frame match is gate 1.
Verdict: ENHANCE the engine (hex floor, shatter solver, seam, sound plumbing
are usable), SCRAP the PASS claim and the scene dressing/hero/shard shape/timing.
Worth continuing: yes. Self-grading: no.

### Mandatory method, every remake, in this order
1. Extract source frames at 8%, 40%, 72%, 93% + payoff frame. Cannot get
   frames = STOP and say so. Never build from title/mechanic description.
2. FRAME-MATCH.md BEFORE code changes: per frame — composition, background hex,
   arena shape/orientation, hero size % frame width + position, camera, counter
   position, payoff, loop point.
3. Build the SAME scene frame by frame. Scrap/enhance per element below; code
   that cannot match the frames gets scrapped and restarted, not decorated.
4. Prove it: labeled source-vs-ours.jpg, source left / ours right, matched
   phases, at 390px wide, viewed by Carbon before claiming anything. Weighted
   element table (composition/camera/hero/payoff double weight); similarity
   CAPPED at 25% if any of composition/camera/hero/payoff mismatches.
   Not visible in a phone-size frame = does not exist.
5. Exactly 8.00s every loop (speedup up to 2x; Water 11s was a one-off
   exception, not a precedent). Payoff visible in first 2s. No hero-less
   stretch over ~1s. Seam first==last, no pop/fade.
6. Only then secondary gates: real physics, 0 escapes, plinks final=first,
   -14..-16 LUFS, 1080x1920, thumbnail = literal peak with hero in frame,
   no burned English, frequent pushes after each small task, every version
   archived in loop-soup with liked/disliked verdict.

### Task 1 — Style 03 Ball Shatter fix, frame by frame
Source: https://www.youtube.com/shorts/O2JxNc8BsnY
Keep: hex floor engine, shatter solver, seam/sound plumbing.
Scrap: mirror-ball hero, thick prisms, pastel floor, black sky band, 10s timing.
Required frame match:
- Cobalt hex floor fills frame to top edge, no black band; smaller, shallower
  hex cells, thin rims, deep cobalt (not pastel periwinkle cups).
- Hero ball ~55% frame width, centered low, matte purple/green, black
  triangulated seams + 3 bowling holes, sitting in dense shard ring.
- Next ball drops from above and STACKS on the hero — that is the payoff.
- Thin curved shell shards, thin black edge, dense base ring settling into
  cells; shards toward camera; no thick slabs, no sparse float.
- Cut the hero-less middle; exactly 8.00s (10->8 = 1.25x, inside 2x cap).
- New thumbnail: ball in shard ring, hero large, no words.
Deliver FRAME-MATCH.md + source-vs-ours at 390 + weighted table capped 25%
on mismatch, with the render. Push proof, then stop for Moth/Cherie verdict.

### Cherie correction Dec 25, 2026 7:56 PM ET — pieces fall in, pop out, reassemble
The shatter pieces must FALL INTO the hex holes/cells, then POP BACK OUT and
REASSEMBLE — basically a reverse-video loop. That is the loop mechanism, not
shards floating/exploding and resetting:
- Shatter: thin curved shell pieces drop/settle INTO the hex cells (each piece
  visibly entering a hole, not resting on top or floating sparse).
- Reverse: pieces pop back OUT of the hex holes and fly back together,
  reassembling the ball/shell exactly, so last frame == first frame and the
  loop reads as reverse video.
- Timing inside exactly 8.00s: payoff/shatter early, fall-in, brief settle,
  pop-out + reassembly as the closing beat; no hero-less sparse middle.
- FRAME-MATCH.md must call out fall-in frame, fully-in frame, pop-out frame,
  and reassembled frame from the source phases; side-by-side must show all four.

### Cherie timing correction Dec 25, 2026 10:55 PM ET — slow the break, fast in/out
Replying to the Style 03 remake preview, Cherie: "Slowdown the actual
breaking of the ball but have the pieces fall into the holes more immediately
and come back out if [of] the holes faster." Apply in the Style 03 polish
pass, inside exactly 8.00s — reallocate time, do not lengthen the loop:
- SLOWER BREAK: linger on the actual breaking — seams/cracks etch and
  propagate, shell separates in readable stages, ball visibly coming apart
  before it is pieces. This is the beat to savour, not rush past.
- MORE IMMEDIATE FALL-IN: once broken, pieces fall into the hex holes right
  away — no lingering shard mound, no sparse float/dwell on top of the
  floor. Broken means dropping into holes.
- FASTER POP-OUT: pieces come back out of the holes faster — snappier
  pop-out and reassembly, brief fully-in beat only, reverse loop closes
  with energy instead of drifting back together.
- Keep payoff (stacking crush) readable in the first 2s and seam
  first==last. Minimums not limits: use best judgement for the best
  product, more frames/detail encouraged. FRAME-MATCH.md / side-by-side
  must show the timing phases with timestamps: breaking, fall-in,
  fully-in, pop-out, reassembled.

### Cherie physics correction Dec 25, 2026 11:00 PM ET — real rigid-body pieces
Cherie: "Let's make sure more real physic how the broken pieces would
explode bounce around flip and toggle into the holes." Apply in the Style
03 polish pass (with the 10:55 PM timing correction above):
- REAL PHYSICS, NOT SCRIPTED SLIDE: broken pieces are rigid bodies with
  mass, velocity, and angular velocity — they EXPLODE outward from the
  crush with varied speed/direction, BOUNCE off the hex floor and each
  other, FLIP/TUMBLE in the air (visible rotation on multiple axes, not
  flat gliding), clatter, and TOGGLE/SETTLE into the hex holes — rocking
  on rims, catching an edge, tipping in, some needing a second bounce or
  a wobble before they drop below the rim. No uniform easing curves, no
  pieces sliding flat across the floor into pre-assigned slots, no
  synchronized arrival.
- COLLISIONS: piece-vs-floor, piece-vs-rim, and piece-vs-piece collision
  with restitution (bounce decay), friction, and spin transfer. Pieces
  that land across a rim should teeter/toggle — one side dipping into
  the hole, rocking, then settling in or bouncing off to a neighbouring
  cell — exactly how real shell fragments would behave. Varied outcomes
  per piece are the point; identical trajectories read as fake.
- POP-OUT KEEPS THE PHYSICS FEEL: reverse loop still closes
  last==first, but pop-out/reassembly should read as the explosion in
  reverse — pieces launch out of holes with spin, flip back, and snap
  together with energy (faster, per 10:55 PM), not float up in formation.
- SLOW BREAK STAYS: the slower readable fracture (cracks propagate,
  shell separates in stages) comes first; the physics explosion is what
  happens the instant it lets go, then immediate fall-in per 10:55 PM.
- Minimums not limits: use best judgement for the best product — solver
  substeps, piece count, bounce/flip tuning are floors to exceed, not
  caps. Exactly 8.00s, payoff in first 2s, seam first==last.
- Evidence: FRAME-MATCH.md / 390px side-by-side must include mid-explosion
  and mid-toggle frames (pieces airborne flipping, pieces teetering on
  rims) with timestamps, not only settled phases. Metrics (0 escapes,
  stall, loudness) stay secondary to the pieces looking physically real
  at phone size.

### Task 2 — Style 05 Endless Merge, same gate
Source: https://www.youtube.com/shorts/1aj7jCBLC-c
Frame-first: source frames 8/40/72/93% + payoff, FRAME-MATCH.md before code,
magenta/cyan dice field, black dots, center hole revealing layers, dice merge
waves, instanced Three.js, exactly 8.00s, side-by-side at 390, cap 25%.
Do not start renders of anything else until 03 and 05 pass the frame gate.

### Then, in order, same gate each
3. 08 Water enhance (thin neon V tiers, translucent liquid, hero ~20% width,
   dark void, fixed camera; scrap thick pastel rails/walled box/cyan slabs).
4. 11 Spike enhance (thin lines closing, huge morphing hero, crystal spikes
   bottom only, fixed camera; scrap rails/box/crown).
5. 07 Sand enhance (fine white grains thousands, thin lines, hero buried/
   morphing, rainbow spike row; scrap macro pastel balls).
6. 08b Bottleneck as ORIGINAL format only, no replica claim.

### FROZEN
Renders of 01, 02, 04, 06, 09, 12, 13, 15, 16 are FROZEN until 03 + 05 pass
frame-match. Code engines existing is fine; rendering ten near-identical
misses is exactly the Neon failure and burns tokens. Release one at a time
after the gate, never as a batch. 06 Superzoom stays dropped.

### All five priority 3D styles are frame-by-frame remakes (Cherie Dec 25, 2026 7:58 PM ET)
03 Shatter, 05 Merge, 08 Water, 11 Spike, 07 Sand: EACH is a frame-by-frame
remake of its source, not a format-inspired original and not a metrics pass.
For every one, in order, one at a time, stop for verdict before the next:
extract source frames 8/40/72/93% + payoff BEFORE code, FRAME-MATCH.md
before code, build the same scene frame by frame (scrap code that cannot
match), labeled source-left/ours-right side-by-side at 390px, weighted
similarity capped 25% on composition/camera/hero/payoff mismatch, exactly
8.00s. No batch renders, no wiring/rendering multiple styles in one pass,
no PASS claim from escapes/LUFS/seam alone. 08b Bottleneck is the only
exception: ORIGINAL format, no replica claim, judged on its own frames
(fall-in/pool/clog/release/reverse loop) with the same side-by-side discipline
against its own first/last frames.

### SOURCE FRAMES PACK IN REPO (Dec 25, 2026 8:00 PM ET — Cherie: "Did you put lots of frames in there")
YES, now lots, actual extracted source images, not descriptions. Before this,
carbon/frame-audit/src/ held only 3 storyboard stills + thumbnail per style
(Water: thumbnail only) — that was NOT enough. New pack, 140 jpgs total:
- Hawk3: tasking/loop-recreate-unique-2026-12-25/carbon/source-frames-pack-2026-12-25/
- loop-soup mirror: docs/2026-12-25/carbon-source-frames-pack-2026-12-25/
Per style (03 Shatter 32 jpgs; 05 Merge, 08 Water, 11 Spike, 07 Sand 27 each):
source-frames/pct-000..pct-095 every 5% + pct-099 (21 dense frames),
key-08pct/40pct/72pct/93pct.jpg, key-payoff.jpg, labeled
contact-sheet-source-dense.jpg. Style 03 also phase-fall-in (pct-030),
phase-fully-in (pct-050, floor empty), phase-pop-out (pct-070),
phase-reassembling (pct-080), phase-reassembled (pct-090).
Carbon: use THESE frames. FRAME-MATCH.md references them file by file before
code; side-by-side left column is these exact images. No re-extracting, no
building from memory of the source.
