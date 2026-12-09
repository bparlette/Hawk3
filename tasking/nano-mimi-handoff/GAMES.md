# GAMES — play specs, art state, improve lists

Ten games. Live URLs are the served GitHub Pages builds. Sections marked **IN FLIGHT**
describe the intended spec from the build brief while a lane is still landing it —
verify against the live build before trusting details.

Improve-list status tags: `OPEN` = not addressed · `PARTIAL` = partly addressed ·
`IN FLIGHT` = a lane is on it · `DESIGN-LOCKED` = Cherie's decision required, not yours.

---

## 1. Flick Hoops — #426

**Live:** https://bparlette.github.io/Hawk3/games/flick-hoops/
**Original:** Basketball FRVR (FRVR). Reference: `compares/flick-hoops-compare.png`.

**How it plays.** Tap to play. The player idles in a dribble pose; you drag/swipe upward
to aim — a dotted arc preview traces the shot — and release to shoot with real rim and
backboard physics. After every make, the whole hoop assembly repositions. Consecutive
makes build a streak multiplier ×1–×5 (shown as a soft yellow pill on the board); a
swish (no rim) pays a bonus. The first miss of a run is forgiven ("Saved!"); the next
miss ends the run. The score lives as huge numerals on the backboard face, with
crown/best and makes counters; best score persists locally.

**Art state.** Real sprite art throughout: 12-frame ball spin (seamless 11-frame loop),
6-pose player sheet driven by game state (dribble → crouch on drag → release →
follow-through → celebration after a make → disappointed at game over; ground-registered
so jump poses leave the floor, contact shadow shrinks with the atlas ground offset),
and a 12-frame hoop swish strip that takes over at the rim on every make (physics ball
hidden while it plays). The board itself is code-drawn to Cherie's chosen original
palette: big rounded dark-teal board, huge centered white numerals, yellow shooting
square, soft drop shadow.

**Improve.**
- `OPEN` — A **front-view swish strip** (ball dropping through a front-facing net,
  board-less, compositing over the big board) to replace the current side-view strip,
  which overlays the front board at a mismatched angle for its 0.55s.
- `OPEN` — **Ball-free player idle/crouch variant**: every pose in the current sheet has
  a ball baked in, so next to the separate game ball he sometimes reads as holding two.
- `OPEN` — Cast the **ball's shadow onto the board face** when it passes in front of it
  (ball and board shadows currently only land on floor/wall).
- `OPEN` — The white "+N" floater passes behind the multiplier pill at some hoop
  positions and loses contrast for a few frames.

---

## 2. Spot It! Tap the Difference — #427

**Live:** https://bparlette.github.io/Hawk3/games/spot-it-difference/
**Original:** Tap the Difference (Lotum). References: `compares/spot-it-difference-compare.png`,
`compares/spot-it-original-panel1..4.jpg` (bright orange pop-art frame, one surreal
picture pair stacked, big hanging difference counter, blue timer bar, yellow starburst
on found differences).

**How it plays.** Two stacked panels show the same scene; the bottom panel carries
exactly **5 differences**, judged from the seeded scene graph (color / size / shift /
missing / added / flip mutations — never pixel-diffed). Tap a difference on either
panel; a ring marks it on both. A wrong tap costs **+5 seconds**. A run is 7 rounds:
5 generated rounds that escalate (12→20 objects, subtler mutations), then two hand-made
levels — **Beach Bonus** (round 6) and **Moth's Sky Parade** (round 7) — certified
image pairs with exactly 5 verified differences and zero drift. Score rewards speed;
best persists locally.

**Art state.** Generated rounds are flat icon-style canvas objects (11 hand-drawn
types) on a sky/grass backdrop. The two hand-made levels are rich generated scene
paintings (beach; sky parade composed from the sprite library).

**Improve.**
- `OPEN` — **The big ask: richer scene art for generated rounds** that keeps the
  seeded-difference guarantee. Scenes must stay graph-generated (differences are data,
  never pixels), but the objects and backdrop can look like the original's rich
  picture scenes instead of flat icons.
- `OPEN` — Presentation language from the original: hanging difference counter, blue
  timer bar, starburst on found differences, pop-art frame.
- `OPEN` — More hand-made certified levels are welcome *only* if differences are
  authored by construction (same composition script ± parameter changes) and verified
  by pixel diff to exactly 5 clusters. Generation is for making scenes; surgery is
  for changing them.

---

## 3. Star Destroyer Run — #428

**Live:** https://bparlette.github.io/Hawk3/games/star-destroyer-run/
**Original:** Space Destroyer (Nitro Games) — a pod-ascent coin collector, *not* a
shooter (the first build got this wrong; it was rebuilt). Reference:
`compares/star-destroyer-run-compare.png` (Nitro promo strip: character riding a red
planet-pod, ascending through purple space, hearts top-left, coin counter, %
progress track).

**How it plays.** A cartoon rider in a glass dome on a round red planet-pod ascends
through deep-purple nebula. Drag to steer (the pod rides ~115px above your finger,
velocity-capped follow, banking tilt). A three-layer cyan plume burns under the pod,
growing with vertical speed. Coins spawn in patterns (lines, snakes, arcs, full rings)
with a magnet pull inside 130px; the goal counter reads n/50. Hearts ×3 top-left;
a % progress track runs down the left edge with a pod marker. Hazards are asteroids
and space junk, drifting and rotating; a hit costs a heart (1.6s blink-invulnerability,
screen shake, red flash), and grazing one without touching pays a near-miss
("CLOSE! +25"). Score = coins×100 + near-misses×25 + progress×2. A full run is ~90s:
scroll speed ramps 250→540 px/s. Win at 100% progress ("Orbit Reached!"); lose all
hearts ("Pod Down"). Results screen: coins, progress, near misses, score, best.
In the final stretch (80–100% progress) a huge destroyer silhouette crosses the
nebula at parallax depth behind the play.

**Art state.** Fully sprite-driven: pod sheets (cruise loop, bank-left/right as
frame-stepped tilt, scared on near-miss, celebrate on the win screen — centroid-anchored
from the atlas), 12-frame spinning coin, three asteroid + two junk props, destroyer
silhouette. The plume is code-drawn (three nested flickering layers + glow + sparks).
Pod drawn 105px wide; coins 56px; hazards up to ~99px.

**Improve.**
- `OPEN` — The coin sheet's **edge-on spin frames read as plain gold bars** at game
  size. A coin sheet with a thicker, more detailed rim fixes it.
- `OPEN` — **No audio at all** — the most obvious feel gap in the game. Per
  STYLE-LAW §6 it arrives as ASMR synth, not arcade beeps: a soft engine hum under
  everything, gentle coin chimes (never blips), a muted whoosh on near-miss.
- `OPEN` — At the far-left clamp the pod overlaps the progress track (track stays
  readable underneath, but it's a visual collision — move the track or narrow the clamp).
- `OPEN` — **Richer coin choreography**: current patterns are functional, not playful.
  Spirals, coin tunnels threaded between asteroids, risk/reward lines.
- `OPEN` — **Win-state fanfare is minimal** (headline swap only). In-world celebration
  — fireworks/confetti + the rider's celebrate frames in the world, not just the overlay.
- `PARTIAL` — Destroyer backdrop moment: silhouette art is finished and in the game
  assets; confirm the 80–100% crossing reads at phone size and tune its dimming.

---

## 4. Peek Patrol — #429 — REBUILD IN FLIGHT

**Live:** https://bparlette.github.io/Hawk3/games/peek-patrol/
**Original:** Peek a Who (Nitro Games). References: `compares/peek-patrol-compare.png`,
`compares/peek-patrol-original-panel1..4.jpg` (panel 2 is the keyhole peek; the title
screen carries the Nitro logo).

**How it plays — target spec (the rebuild).** You're the party door bouncer. One guest
at a time appears behind a door, seen through a giant **keyhole** that masks most of
them. Each party has an invited set (guest list, x/5 per party); decide **LOCK** (red,
turn away) or **OPEN** (green, let in) by swipe or the big buttons. Invited guests must
be let in; uninvited must be turned away; near-miss decoys (one trait off) escalate.
Letting an uninvited guest in is a party foul (the original ends the party). Coins are
earned per correct call and spent on a **hint** that widens the peek for that guest.
Parties escalate: more guests, sneakier decoys, less peek time. Score, streaks, results,
local best.

**Current live build (being replaced).** A find-the-face crowd search: target portrait
in a top bar over a packed crowd of the 30 generated busts (12→48 faces per round,
near-duplicate decoys, wrong tap −3s, timer 20s→8s). It is verified and playable, but
it is a different game from the original — hence the rebuild.

**Art state.** The 30 Nano Banana character busts carry straight over as the guest
cast (they were always portraits). Contact-shadow and portrait plumbing from the crowd
build also carries over.

**Improve.**
- `IN FLIGHT` — The rebuild itself (keyhole peek + LOCK/OPEN loop above).
- `OPEN` — **Door and keyhole art**: the door, keyhole mask edge, and doorway light
  spill are code-drawn; a generated door/keyhole treatment is the top art ask.
- `OPEN` — **Guest-list presentation polish**: the invited set must be readable at a
  glance mid-party (portraits vs trait icons — match the original panels' language).
- `OPEN` — Guest reaction art on correct/wrong calls (delight, outrage) would sell
  every decision; current busts are static portraits.
- `OPEN` — **Audio (ASMR, no voices — STYLE-LAW §6)**: a soft knock when a guest
  arrives at the door, a gentle party-horn puff on a correct OPEN, a muted click on
  LOCK. Calm throughout; the tension in this game is visual, not sonic.

---

## 5. Parade Run — #430

**Live:** https://bparlette.github.io/Hawk3/games/parade-run/
**Original:** Pride Run (Voodoo). References: `compares/parade-run-compare.png`,
`compares/parade-run-original-panel1..4.jpg` (minimalist Voodoo 3D: white track over
water, solid-color mannequin runners laying paint trails, GOAL color-sequence bar,
purple gem pickups, saw-blade hazards, checkered finish).

**How it plays.** A 2.5D behind-runner: you lead a parade down a bunting-lined street.
Swipe/drag to change lanes. Paired gates offer a choice — the rainbow side adds
marchers (+5/+10/×2), the gray side removes them (−4/−6/−10); barriers and cones cost
marchers and trigger the leader's stumble animation. The crowd renders behind the
leader (visual cap 30, with a "+N" overflow badge). Score = parade size × distance
(peak-scored). A restyle toward the original is in flight: white track over water,
paint trails behind the parade, a GOAL color-sequence bar (march through gates in the
goal order to score/multiply; wrong color breaks the sequence), saw-blade hazards,
gem pickups — with the marcher economy kept as the consequence layer.

**Art state.** Real sprite art: band-leader back-view run cycle + stumble strip, four
follower cycles (flag / drum / trumpet / pom-pom) phase-shifted behind the leader,
22 sliced obstacle props (barriers, cones, barricades, confetti cannons, flag gates).
Grounding is measured from the atlases (feet land on the caller's ground line).
Gates are still canvas-drawn.

**Improve.**
- `OPEN` — **Gate art is flat canvas.** A two-part design — stretchable banner +
  separate posts — would fit the existing variable-span gate geometry and carry a
  clean label zone.
- `OPEN` — **Color-language clash**: the finished cone/barrier props are cheerful
  orange, but the game's language is gray = bad. A gray/red-slash recolor of the
  hazard props restores the language (hits already pop the cost and stumble).
- `OPEN` — **Actors could go bigger** (leader ~36 CSS px today; detail is near the
  readability floor) — but crowd row spacing must grow with them or the parade mushes.
- `OPEN` — **Roadside dressing** from the unused kit: confetti cannons and flag poles
  have a natural home along the route; depth placement needs design judgment.
- `OPEN` — The leader's "+N" badge anchor can overlap the stumble strip's widest
  frame. Cosmetic.

---

## 6. Follower Run — #431

**Live:** https://bparlette.github.io/Hawk3/games/follower-run/
**Original:** Influencer Run (Voodoo). References: `compares/follower-run-compare.png`,
`compares/follower-run-original-panel1..4.jpg` (white runway over water, one character
from behind, chunky like/follower/dislike tiles with big +5000 floaters, rank hashtag
+ progress bar recoloring per rank, door/dance set-pieces, magenta podium finish,
soft blob shadows).

**How it plays.** A 2.5D lane runner over a fixed 3,000m. Followers *are* the score.
Collect like/follower pickups, dodge CANCEL barriers and hater blocks (they cost
followers), and choose paired gates (+50 vs ×2, ×3 vs +20…). A rank ladder climbs
#nobody → #drip → #viral → #trending → #famous, shown as a hashtag with a progress bar
that recolors per rank. Cosmetic outfit arches fire along the way (cap → shades →
gold chain). The run ends at a checkered finish / magenta podium with a results screen
(followers, rank, best). End pose: celebrate strip at ≥150 followers, flop strip below.

**Art state.** Real sprite art: influencer run cycle, lean strip on lane changes,
celebrate and flop strips, 8-frame pulsing hearts, four follower-badge tokens,
cancel signs, hater blocks, banner gates — all grounded with measured atlas offsets.
The world was restyled to the original's white-runway-over-water with blob shadows
and chunky tiles.

**Improve.**
- `OPEN` — **Outfit upgrades don't render on the sprite.** The cap/shades/chain
  arches fire toasts and set state, but the sprite path draws no overlay. Real fix:
  outfit-variant run strips (or draw the items onto the sprite frames).
- `DESIGN-LOCKED` — The **jump/slide strip is unused** (8 frames: jump → land →
  slide → recover) because the game has no jump/slide mechanic. It needs a mechanic
  decision from Cherie (e.g. swipe-up to jump, swipe-down to slide under drones).
  Do not invent the mechanic.
- `OPEN` — **Unused kit with natural homes**: camera drones (flying obstacles or a
  filming-companion flourish), barricades, and the puddle-splash strip have no
  matching game objects yet.
- `OPEN` — **Celebrate/flop poses sit behind the results overlay's blur**, so the end
  pose is dimmed exactly when it should star. Give the overlay a cutout or move the
  pose into it.
- `OPEN` — Lean mapping is approximate (the lean strip is a weave cycle; halves are
  mapped by lane-change direction). A frame-by-frame ordering pass could make a
  cleaner directional lean.
- `OPEN` — The flop ending (finish <150 followers) is code-verified but has never
  been screenshot-caught; eyeball one forced low-follower finish.

---

## 7. Nightmare Aim Lab — #432 — REBUILD IN FLIGHT

**Live:** https://bparlette.github.io/Hawk3/games/nightmare-aim-lab/
**Original:** Mr. Aim Lab's Nightmare (Aim Lab). References:
`compares/nightmare-aim-lab-compare.png`,
`compares/nightmare-aim-lab-original-panel1..4.jpg` (panel 4 is the boss-fight HUD:
giant stitched plush boss on a bed, moonlit navy bedroom, segmented boss-health bar,
purple splat UI).

**How it plays — target spec (the rebuild).** A boss fight in a moonlit bedroom. A
giant stitched plush boss (our own original design, same spirit — not their character)
sits on a bed and flings haunted toys at the camera. Tap toys mid-flight to pop them:
points per pop, and pops drain the boss's segmented health bar. A toy that reaches
the camera splats it purple and costs a life. A decoy toy (a sleeping sheep, in the
spirit of the current build's nurse rule) costs points + combo if popped. Phases
escalate: faster throws, double throws, fake-outs. Win = health empty, the boss
deflates and falls asleep. Keep the aim-trainer readouts: accuracy, average reaction
time, best combo, 60–90s fight length, local best.

**Current live build (being replaced).** Spooky spring-targets (pumpkin / ghost /
vampire / spider strips with appear → idle-wobble → shatter animation, a 3× gold
bonus target, and a nurse decoy at −150 + combo reset) fly at the camera over 60s
with 3 lives and a full session summary. Verified and playable; the strips retire to
the sprite library with the rebuild.

**Art state.** The rebuild's boss and bedroom are code-drawn placeholders by design —
the generated art is the top ask (below). Lighting is the game's whole look: moonlight
shaft, lamp glow, plush shadow on the bed, vignette.

**Improve.**
- `OPEN` — **Generated boss sprite sheet** — the #1 ask for this game: our plush boss
  with throw / hit-flinch / phase-rage / deflating-asleep frames, consistent across
  frames, transparent background.
- `OPEN` — **Bedroom backdrop art**: moonlit window, bed, toy-shelf silhouettes — one
  rich backdrop plate (gameplay objects stay separate sprites).
- `OPEN` — Toy set as sprites (ball, bottle, blocks, duck + the decoy sheep) to
  replace code-drawn toys, with pop/splat frames.
- `OPEN` — **Audio (ASMR, no voices — STYLE-LAW §6)**: soft pops when toys burst, a
  quiet muted splat when one reaches the camera (never a bang), and a lullaby-dark
  music-box loop under the bedroom — the music box fits the moonlit nursery mood and
  keeps the fight soothing instead of startling.
- `OPEN` — Carry over from the current build's handoff: hit-testing should be an
  ellipse matched to each sprite's tall shape, not a circle; hold the final dissolve
  frame ~120ms so deaths land; measure reaction time from when a target is fully
  visible, not from spawn.

---

## 8. Kitten Force — #433 — IN FLIGHT

**Live:** https://bparlette.github.io/Hawk3/games/kitten-force/
**Original:** Kitten Force (FRVR). No public original screenshots found — no compare
in this pack (PENDING).

**How it plays (from the build).** A laser kitten to the rescue: drag to fly, auto-fire
laser, blast the numbered hull blocks (each block takes its number in hits), dodge
hares and alien dogs, and drop the **Boss Pig** at the end of every level. Coins drop
from kills and buy permanent upgrades between levels (coin bank persists). Hearts are
your hull. Levels escalate in block numbers, enemy mix, and boss health.

**Art state.** All canvas-drawn (original art, no sprite sheets exist yet).

**Improve.**
- `OPEN` — **Full sprite kit** — the ask: (1) kitten hero sheet (fly cycle, bank
  left/right, laser muzzle frames, hurt flash); (2) numbered hull-block set with
  crack states; (3) hare + alien-dog enemy sheets (fly/attack); (4) **Boss Pig sheet**
  (idle, hit-flinch, phase rage, defeat); (5) coin + heart pickups with spin/pulse
  cycles; (6) upgrade-shop icons. Chunky and friendly per STYLE-LAW — the kitten is
  the face of the game and should be the biggest, softest thing on screen.

---

## 9. Disco Loco 3D — #434 — IN FLIGHT

**Live:** https://bparlette.github.io/Hawk3/games/disco-loco/
**Original:** Disco Loco 3D (Zynga), a High Heels-style stack runner. No public
original screenshots found — no compare in this pack (PENDING).

**How it plays (from the build).** A disco catwalk stack runner: drag/swipe to steer
down the runway, collecting high heels that stack under the runner — she towers
higher with every pair (heels come in a rainbow of colors). Walls cost stack height
(you pass only what your stack clears, losing the difference); speakers are dodge
obstacles. Disco medallions charge **Fever Mode** — while it burns, you smash through
everything. At the finish, climb the podium stairs as high as your remaining stack
allows and strike a pose ("DISCO ROYALTY!" at the top). Score = heels collected +
podium step + fever smashes; local best.

**Art state.** All canvas-drawn (2.5D treatment, no sprite sheets exist yet).

**Improve.**
- `OPEN` — **Full sprite kit** — the ask: (1) runner character (run cycle whose legs
  honestly extend with stack height, pose frames for the podium); (2) heel set — the
  five stack colors as chunky shoe sprites with a pickup sparkle; (3) podium + disco
  set dressing (mirror ball, light beams, speaker stacks); (4) medallion with a
  pulse/spin cycle for Fever charging. Shadows must stretch with stack height —
  the contact shadow is the height gauge, keep it honest.

---

## 10. Crazy Disc 3D — #435 — IN FLIGHT

**Live:** https://bparlette.github.io/Hawk3/games/crazy-disc/
**Original:** Crazy Disc 3D (Zynga), a disc-throwing game. No public original
screenshots found — no compare in this pack (PENDING).

**How it plays (from the build brief and code).** Flick/swipe to throw the disc down
the range: the throw's speed and angle set the flight, and the disc banks and spins
(visible bank/spin physics) as it travels. A moving ground shadow tracks the disc so
you can judge where it will land. Hit/knock down the targets for score; rounds
escalate (distance, moving targets, wind). Score + accuracy per round, session
summary, local best.

**Art state.** All canvas-drawn (the disc is drawn with bank/spin shading; no sprite
sheets exist yet).

**Improve.**
- `OPEN` — **Full sprite kit** — the ask: (1) disc designs (2–3 chunky discs with
  spin-cycle frames that read at speed); (2) target sets (standing targets with
  hit/knock-down frames, moving-target carriers); (3) range backdrop plates with
  real depth (near/mid/far layers) so the flight reads; (4) landing/skip effects.
  The ground shadow stays code-drawn and honest — it is a gameplay instrument,
  not decoration.

---

*End of pack. STYLE-LAW.md governs all of the above; where this file and the law
disagree, the law wins.*
