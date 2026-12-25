# CARBON — Three.js depth + real-physics rebuild of Neon styles (ONE FILE, Dec 25 2026, updated 11:08 AM ET)

STOP all prior Carbon tasking (generic engines, combinatoric inventory, Blender one-offs, harden-only). This file replaces it.
Repo: bparlette/Hawk3, branch main. Work folder: tasking/loop-recreate-unique-2026-12-25/carbon/
Neon file: tasking/loop-recreate-unique-2026-12-25/NEON.md (19 unique styles, exact links, sound).
Neon builds to rebuild: tasking/loop-recreate-unique-2026-12-25/neon/ (styles 01-16 + 08b, tip c19b545; Three.js 10/14/01 at 630a6bc).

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
