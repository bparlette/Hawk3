# NEON TASKING — Cat Arcade: full visual beauty pass, all games

**From:** Cherie (via Moth) · **Date:** Dec 9, 2026
**Target:** Cat Arcade — https://bparlette.github.io/Hawk/brad-demos/g/arcade/
**Source:** bparlette/Hawk, `brad-demos/g/arcade/` (work on main; this tasking file lives in Hawk3 per Cherie's standing rule — the BUILD lands in Hawk)

## The order

Do to Cat Arcade what the Tapcade tasking (`tasking/neon-tapcade-beauty.md`) asks for Tapcade: improve **every game** visually and **dramatically** — beauty, lighting, shadows, depth. This is a visual pass only: gameplay, mechanics, controls, timing, and scoring stay exactly as they are. If a change would alter how a game plays, it is out of scope.

**Roster:** read the rotation roster from the hub page code when you start — it is **34 games** (the original 30 plus HOLE EATER, CROWD RUNNER, GLASS DROP, VOXEL DEMOLITION, added Dec 9, 2026). Every game in the rotation gets the pass, by name, no exceptions without a stated reason.

**You may create assets any way you want** — painted, sprite, pixel, vector, gradient, procedural — anything that fits each game. Unlike Tapcade's four separate decks, Cat Arcade is **one family**: a shared hero cast and a bright, toy-like world. The pass should make the 34 feel like one polished arcade — same light, same shadow language, same chunky friendliness — while each game keeps its own genre look (the kart game is a kart game, the dungeon is a dungeon).

## The quality bar (every game, no exceptions)

1. **Lighting:** one consistent light direction per game (upper-left is the arcade's house light); lit vs shadow sides on actors/props; highlights where the light would land. Flat single-fill shapes are a fail.
2. **Shadows:** contact shadows under everything that touches a ground/floor (soft ellipse or better), plus cast/drop shadows where the scene supports them.
3. **Depth:** at least two planes beyond the play plane where the game allows it (background layer + foreground dressing, parallax, vignette, atmospheric gradient). A single flat backdrop is a fail.
4. **Scale & readability:** chunky and readable at phone size — nothing important renders tiny or muddy at 390×844.
5. **Phone frame:** every game still fills the full vertical phone screen (390×844), menus stay simple, HTML UI z-index ≥ 1100, double-tap zoom/browser gestures stay blocked.
6. **No inlined three.js** — the 3D games (CAT OBBY, SUBWAY CAT, CAT KART) use the shared/CDN copy only; their pass is in-engine lighting, shadows, and environment depth.
7. **Fallbacks:** any image asset that fails to load must fall back to the game's drawn rendering — never a broken/blank game.

## Do-not-break contracts (read twice)

1. **Hub integration:** each game loads frozen under `?hold=1` and starts on first tap; it posts win/lose + score to the parent hub; the `?auto=1` bot mode must keep working (the hub's tile captures and testing drive it). The hero roster, unlocks/gacha, and the localStorage save are hub-side — untouched.
2. **Shared vendor engine:** all games run on `_vendor/gp2d.js`. Engine-level visual helpers (shadow/lighting utilities) are high-leverage and allowed, but any engine change must be verified against **every** Cat Arcade game afterward — and the engine's gameplay APIs/semantics must not change. When in doubt, do the work in the game's own layer, not the engine.
3. **Audio is DONE — out of scope.** The hub owns a continuous ambient bed (`arcade/audio.js`) and `_vendor/gpaudio.js` was just re-voiced soft on Dec 8, 2026. Do not touch gpaudio.js, the hub audio, the mute wiring, or any sound calls. Visual pass only.
4. **The hub page itself is not part of this pass** — its grid/masthead/player were rebuilt Dec 8, 2026. BUT: the hub's tiles are gameplay GIFs of the *current* look. Every game whose look you change goes on a **"tiles to re-capture"** list in BEAUTY-PASS.md so Moth can re-shoot its tile.

## Process (staged — read carefully)

1. **Samples first.** Pick **6 games spanning the range** — suggested: FLAP CAT (simple 2D), CAT DASH (runner), CAT OBBY (3D), CAT PLINKO (drop physics), ZOMBIE SURVIVORS (crowded arena), CAT STACK (stacking) — and do the full beauty pass on those. Push them, and produce **before/after side-by-side screenshots at 390×844** for each (same game moment, same framing). These go to Cherie for a verdict BEFORE the remaining games are touched. File the compares in the Hawk repo under `brad-demos/g/arcade/beauty-compares/` and link them in your report.
2. **Then in batches by type** (2D action / puzzle & drop / arena / 3D). After Cherie's go: push per batch, served-verify the live games play (real input, each sampled game in the batch, hub contract intact — `?hold=1` start, win/lose post, `?auto=1` still runs), and add that batch's before/after compares. Report per batch: what changed, what's still weak, honestly.
3. **Final report:** all 34 accounted for by name with their compare link or an explicit "unchanged because ___" (there should be none without a reason), the tiles-to-re-capture list, plus the served-verification evidence.

## Honesty rules

- Before/after compares are the yardstick — never describe an improvement you didn't screenshot.
- If a game's art is code-drawn, the improved version must still be real rendering work (gradients, shadow passes, layered scenes), not a filter or a tint.
- Name remaining differences/weaknesses per batch in the report. Cherie's phone is the final feel gate; headless verification is necessary, not sufficient.

## Deliverables

- Commits on bparlette/Hawk main under `brad-demos/g/arcade/` (batched, descriptive).
- `brad-demos/g/arcade/beauty-compares/` — before/after PNGs, named `<game>-before-after.png`.
- A running `brad-demos/g/arcade/BEAUTY-PASS.md` log: per game — method used (paint/sprite/pixel/vector), what changed, compare link, and the running **tiles to re-capture** list.

## Quality baseline — the three arcade homepages (Cherie, Dec 8, 2026)

Before starting, study these three arcade pages. **They are the quality baseline** — the look, polish, and presentation standard this pass is measured against:

- **TikTok MiMi** — https://bparlette.github.io/Hawk3/games/tiktok-mimi/
- **Ad Marathon** — https://bparlette.github.io/Hawk-Ads/brad-demos/ad-marathon.html
- **Cat Arcade** — https://bparlette.github.io/Hawk/brad-demos/g/arcade/

Note the pleasant embarrassment: Cat Arcade's own front door is one of the baselines. The games inside should rise to the standard of their own homepage — masthead polish, gameplay-image tiles with name bars, full-screen play behind one thin control row, chunky/friendly/shadowed art direction, straight transitions. In the per-batch reports, name where each game now matches that baseline and where it still doesn't.
