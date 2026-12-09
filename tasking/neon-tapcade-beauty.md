# NEON TASKING — Tapcade 112: full visual beauty pass, all 112 games

**From:** Cherie (via Moth) · **Date:** Dec 8, 2026
**Target:** Tapcade 112 — https://bparlette.github.io/Hawk/games/tapcade-20/
**Source:** bparlette/Hawk, `games/tapcade-20/` (work on main; this tasking file lives in Hawk3 per Cherie's standing rule — the BUILD lands in Hawk)

## The order

Improve **every one of the 112 games** visually and **dramatically** — beauty, lighting, shadows, depth. This is a visual pass only: gameplay, mechanics, controls, timing, and scoring stay exactly as they are. If a change would alter how a game plays, it is out of scope.

**You may create assets any way you want** — painted, sprite, pixel, vector, gradient, procedural — anything that fits each game's vibe. There is no house style imposed across the 112; there is a house QUALITY bar (below). Per deck:

- **Ad deck (20 hyper-casual):** chunky, soft, friendly — big readable shapes, soft shadows, glossy highlights, the mobile-ad look done *well*.
- **Classics deck (20 arcade classics):** respectful retro glow-up — keep the pixel soul, add cabinet glow, scanline-free crispness, neon bloom, depth in the playfield framing. Do not turn them into glossy mobile games.
- **Micro-sports deck (52):** bright stadium energy — field/court depth, crowd or environment suggestion, athlete readability, dramatic light (floodlights, arena glow) scaled to each sport.
- **Archetype deck (20 core micro-games):** each game its own vibe — the method follows the game.

## The quality bar (every game, no exceptions)

1. **Lighting:** one consistent light direction per game; lit vs shadow sides on actors/props; highlights where the light would land. Flat single-fill shapes are a fail.
2. **Shadows:** contact shadows under everything that touches a ground/floor (soft ellipse or better), plus cast/drop shadows where the scene supports them.
3. **Depth:** at least two planes beyond the play plane where the game allows it (background layer + foreground dressing, parallax, vignette, atmospheric gradient). A single flat backdrop is a fail.
4. **Scale & readability:** chunky and readable at phone size — nothing important renders tiny or muddy at 390×844.
5. **Phone frame:** every game still fills the full vertical phone screen (390×844), menus stay simple, HTML UI z-index ≥ 1100, double-tap zoom/browser gestures stay blocked, the existing touch controls (gptouch standard) are untouched.
6. **No inlined three.js** — if a game ever needs it, CDN or the shared copy only.
7. **Fallbacks:** any image asset that fails to load must fall back to the game's drawn rendering — never a broken/blank game.

## Process (staged — read carefully)

1. **Samples first.** Pick **6 games (at least one per deck)** and do the full beauty pass on those. Push them, and produce **before/after side-by-side screenshots at 390×844** for each (same game moment, same framing). These go to Cherie for a verdict BEFORE the remaining 106 are touched. File the compares in the Hawk repo under `games/tapcade-20/beauty-compares/` and link them in your report.
2. **Then deck by deck.** After Cherie's go, finish one deck at a time: push per deck, served-verify the live page plays (real input, each sampled game in the deck), and add that deck's before/after compares. Report per deck: what changed, what's still weak, honestly.
3. **Final report:** all 112 accounted for by name with their compare link or an explicit "unchanged because ___" (there should be none without a reason), plus the served-verification evidence.

## Honesty rules

- Before/after compares are the yardstick — never describe an improvement you didn't screenshot.
- If a game's art is code-drawn, the improved version must still be real rendering work (gradients, shadow passes, layered scenes), not a filter or a tint.
- Name remaining differences/weaknesses per deck in the report. Cherie's phone is the final feel gate; headless verification is necessary, not sufficient.

## Deliverables

- Commits on bparlette/Hawk main under `games/tapcade-20/` (batched, descriptive).
- `games/tapcade-20/beauty-compares/` — before/after PNGs, named `<deck>-<game>-before-after.png`.
- A running `games/tapcade-20/BEAUTY-PASS.md` log: per game — method used (paint/sprite/pixel/vector), what changed, compare link.

## Quality baseline — the three arcade homepages (Cherie, Dec 8, 2026)

Before starting, study these three arcade pages. **They are the quality baseline** — the look, polish, and presentation standard this pass is measured against:

- **TikTok MiMi** — https://bparlette.github.io/Hawk3/games/tiktok-mimi/
- **Ad Marathon** — https://bparlette.github.io/Hawk-Ads/brad-demos/ad-marathon.html
- **Cat Arcade** — https://bparlette.github.io/Hawk/brad-demos/g/arcade/

(Ad Marathon and Cat Arcade received their MiMi-style homepages the same night as this tasking; check them live, not from memory.)

What "baseline" means concretely:

- **Presentation:** logo masthead with a real share card (Open Graph), a clean grid of games with **gameplay images** (not menu art) and name bars — if Tapcade's deck/game picker is plainer than these grids, bringing the picker up to this standard is part of the pass.
- **Play frame:** games fill the phone screen edge-to-edge; chrome is ONE thin control row, never stacked headers and button rows eating the game.
- **Art direction:** chunky, friendly, readable at phone size; soft shadows, consistent lighting, layered depth — the same laws as the quality bar above, with these pages as the worked examples.
- **Motion/transitions:** straight swaps between games, no interstitial "next up" cards or dead air.

If any Tapcade game or the Tapcade shell falls visibly below these three pages, that gap is the work. In the per-deck reports, name where Tapcade now matches the baseline and where it still doesn't.
