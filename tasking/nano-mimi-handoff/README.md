# NANO HANDOFF PACK — TikTok MiMi

This pack hands the ten TikTok MiMi games to Nano for an improvement pass.
Cherie's orders for the handoff: **max effort, no shortcuts** — and the compares in
this pack define the style, quality, scale, and friendly feel to aim at.

## What's in here

| File / folder | What it is |
|---|---|
| `STYLE-LAW.md` | The quality constitution. Read it first; it outranks everything else here. |
| `compares/` | Side-by-side compares (original vs our build) + the genuine original screenshot panels for five games, with `*-original-SOURCES.md` provenance notes. This is the visual yardstick. |
| `GAMES.md` | Per-game: live URL, exactly how it plays, current art state, and the IMPROVE list to work from. |

## Order of work

1. **STYLE-LAW.md** — internalize the laws (chunky friendly scale, soft > techy,
   shadows/lighting/depth everywhere, honesty in reporting).
2. **compares/** — study the originals. Your target is their look language, not our
   first pass. Note: the "our build" side of the compares predates the latest sprite
   and restyle work on several games — the **originals panels are the primary
   reference**; GAMES.md describes each game's *current* state.
3. **GAMES.md**, game by game — play spec, art state, improve list.

## Shipping improvements back

Improvements ship through the **same served-verification standard** as the original
builds: push to Hawk3 main, then play-verify the *served* GitHub Pages build at
390×844 with real input, and report what was checked, what changed, and what remains
unverified. Real-phone feel/FPS stays Cherie's gate.

## Pending compares (not yet in this pack)

No genuine original imagery or compare exists yet for:

- **Kitten Force**, **Disco Loco 3D**, **Crazy Disc 3D** — brand-new builds, still in
  flight; no public original screenshots were found for any of the three.
- **Peek Patrol v2** (keyhole-bouncer rebuild) and **Nightmare Aim Lab v2**
  (bedroom boss-fight rebuild) — rebuilds in flight; fresh compares get made against
  `peek-patrol-original-*` and `nightmare-aim-lab-original-*` when they land.
- **Parade Run v2 compare** — restyle toward the found original in flight;
  fresh compare pending.

## Follower Run v2 — restyle shipped (2026-12-08)

Commit `7b5ec44`, live and served-verified at 390×844 (real swipes, pickup
floaters, rank recolors, podium finish all exercised on the served build).
Compare: `compares/follower-run-v2-compare.png` (original panel 3 vs the
restyled build mid-run).

The world is now the original's language: white runway over sparkly water
with soft blob shadows; chunky tiles — black like tiles carrying the
pulsing-heart sprite, purple follower tiles with a person-plus glyph, red
dislike (thumbs-down) and ban tiles for hazards; big green/red floating
gain/loss numbers in the original's +5000 style; the rank hashtag as big
coloured text over a flat progress bar that **recolors per rank** and now
measures progress to the *next* rank (#nobody rust → #drip olive-gold →
#viral purple → #trending green → #famous pink); gates as gold doors;
outfit events as coloured doors on magenta discs; and the checkered finish
replaced by a **magenta podium** over the water. Scoring math, gate values,
swipe feel and the influencer sprite states (run/lean/celebrate/flop) are
unchanged.

Still open for Nano:

- **Tile density** — the original packs the runway with tiles; our track
  reads sparser.
- **VIP side-lane** — the original's tan carpet lane with purple rope
  railing, and its mid-run dance/door set-piece scene, are not replicated;
  the outfit doors are only an echo of the door moment.
- **Tile posture** — original tiles lie flatter with a stronger lean-back;
  ours stand upright.
- **Outfit upgrades still don't render on the influencer sprite**
  (pre-existing; the drawn fallback shows cap/shades/chain, the sprite
  doesn't).
- **`influencer_jump_slide` remains unused** — no jump/slide mechanic
  exists; adding one is a design decision, not a restyle.
- The cancel-sign, hater-block, banner-gate and badge sprite props were
  retired from obstacle/gate/pickup duty by the tile language (readability
  call); the PNGs remain in `games/follower-run/assets/` if a future pass
  wants them.

The ten games: Flick Hoops · Spot It! · Star Destroyer Run · Peek Patrol · Parade Run ·
Follower Run · Nightmare Aim Lab · Kitten Force · Disco Loco 3D · Crazy Disc 3D.
All live under https://bparlette.github.io/Hawk3/games/ and collected by the
TikTok MiMi arcade page (2×5 grid, pick your starter, rotation after each play).
