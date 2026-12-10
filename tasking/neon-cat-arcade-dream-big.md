# NEON TASKING — Cat Arcade: DREAM BIG (next round)

**From:** Cherie (via Moth) · **Date:** Dec 10, 2026
**Target:** Cat Arcade — https://bparlette.github.io/Hawk/brad-demos/g/arcade/
**Source:** bparlette/Hawk, `brad-demos/g/arcade/` (work on main; this tasking file lives in Hawk3 per Cherie's standing rule — the BUILD lands in Hawk)
**Supersedes:** `tasking/neon-cat-arcade-beauty.md` (Dec 9, 2026). Where that brief said "visual pass only," "audio is done — out of scope," and "the hub page itself is not part of this pass," **this brief overrides all three.** Gameplay mechanics, controls, timing, and scoring still stay as they are; everything about presentation — art, animation, juice, sound, hub, menus, transitions — is now in scope.

## Cherie's order, verbatim

> "I don't want modest. I want to dream big."
> "Task for next round. How to make it do dramatically better."

## Verdict on the current state (why this round exists)

The beauty pass landed (Hawk main `1e02265c`, `1afda477`, `26307d30`, `c993dcde`, roster now 34 at `da5701c9`) and was independently verified Dec 10, 2026. It is **real but modest — a polish coat, below the bar:**

- All 31 then-roster games share one code-drawn helper, `beauty-cat.js`; per-game diffs are only **9–26 lines**.
- The improvement is canvas gradients, soft ellipses, and Three.js material/texture tweaks: gradient skies, sun glow, lit windows, textured ground. **Zero painted or generated asset files ship in any game.**
- Characters have no animation cycles, no squash-and-stretch, no anticipation or follow-through. There is no juice system (no particles, hit-stop, combo popups), no per-game sound design, no title/win/high-score screens worth the name, and the hub tiles still show pre-pass GIFs.
- Honest label from the verification: *"visibly real, but a polish coat, not an art pass… Below the Sky Stacker bar; honest as a 'beauty pass,' not a rebuild."*

Modest is the failure mode this round exists to kill. Do not ship another coat.

## The bar — Sky Stacker standard, Nintendo ambition

Cherie, Dec 9, 2026: *"This is the standard level of effort."* The art-pass level is the **first-pass** level for every game. No prototype exemption.

Every game, at 390×844 on a phone, must have:

1. **Real painted/generated asset files** — sprite sheets, painted backgrounds, painted props — committed to the repo as image files and loaded by the game. Code-drawn imitation of painted art does not count, however clever the gradients.
2. **Lighting, shadow, depth** — one consistent light direction, contact + cast shadows, at least two planes beyond the play plane (parallax background, foreground dressing, atmosphere).
3. **A character with presence** — the hero cat reads instantly at phone size, has a face with expression, and animates: idle, move, jump/action, hurt, celebrate.
4. **A rich HUD** — score, lives/progress, combo — chunky, readable, styled to the game, never debug-text in a corner.
5. **A living menu** — title screen with the character alive in it, animated transitions into play, win/lose celebration, high-score board.
6. **Acceptance = full-size side-by-side.** Before/after screenshots at 390×844, same moment, same framing, personally viewed by the builder before claiming done — and judged by Cherie at the samples gate. A visible anomaly is a stop-and-check, never a footnote.

Ambition reference: Nintendo first-party polish — every screen alive, every action answered with animation + sound, nothing flat, nothing placeholder. If a screen could pass for homework, it fails.

## HOW to do dramatically better (techniques, not adjectives)

### 1. Build the shared pipeline ONCE, apply it 34 times

Do not hand-craft 34 one-offs. First deliverable of the samples phase is a reusable kit (gamepress style) under `brad-demos/g/arcade/` (e.g. `dream/` or extending `_vendor/` — your call, document it):

- **Asset pipeline:** how sprite sheets/backgrounds are generated or painted, sliced, registered (ground-line / center anchors), atlased, and loaded with drawn-rendering fallback if an image fails. One documented command or script per step, repeatable by the next AI from paper.
- **Animation system:** frame-cycle player with squash-and-stretch, anticipation (wind-up before jump/strike), follow-through (ears/tail/scarf lag), blink/idle breathing. Easing library (ease-out-back, elastic, anticipation curves) shared by all games.
- **Juice system:** particle emitter (confetti, dust, sparkles, impact stars), screen shake (trauma-based, decays), hit-stop (brief freeze on big events), combo/score popups that scale-and-fade, flash/vignette pulses, slow-mo on near-miss/win where the genre supports it.
- **Sound kit:** WebAudio synth SFX per event class (jump, collect, hit, win, lose, UI tap) with per-game pitch/timbre variation, plus a music bed per game family. **iOS fix mandatory:** set `navigator.audioSession.type = 'playback'`, unlock with a 1-sample silent buffer inside the first gesture, resume on pointerdown/touchend and visibilitychange. (The hub's existing ambient bed in `arcade/audio.js` may be replaced or layered — but never double-play; document what you did. The old "do not touch audio" rule is lifted by this brief.)
- **Screen kit:** title screen, countdown/ready, pause, win celebration, lose, high-score board (localStorage), animated transitions (wipe/scale/fade with the hero cat) between all of them.

Each game then becomes: painted assets + animation cycles + juice hooks on its existing events + sound mapping + screens. If applying the kit to game #20 takes as long as game #2, the pipeline failed — say so and fix the pipeline.

### 2. Per-game art (the part that was skipped last round)

- **Painted sprite sheet per hero/enemy/prop set**, with real animation frames (as many frames as the motion needs — do not limit frame counts). Ships as image files in the repo.
- **Painted parallax background** per game (2–3 layers), genre-true: the kart game is a kart track, the dungeon is a dungeon, the farm is a farm — one family light/shadow language across all 34 so it reads as one arcade.
- **Binary files:** push binaries only via a binary-safe route (real git push from a clone, or the GitHub Git Data API blob route). **Never** push PNG/JPG through the GitHub MCP/connector `push_files`/`create_or_update_file` — it UTF-8-corrupts binaries (verified repeatedly; a 5,273-byte PNG came back 7,920 bytes of garbage). After pushing assets, fetch one back and verify byte size.
- **Fallbacks:** if an asset fails to load, the game falls back to its drawn rendering — never blank, never broken.

### 3. Living hub

The hub is in scope this round and is one of the three samples:

- Animated arcade room: cats at machines, blinking marquee lights, ambient motion — the front door should feel occupied, not like a grid of cards.
- **Live-preview tiles** replacing static GIFs where feasible (the `?auto=1` bot mode already drives games; a tile that actually plays is the dream — if performance forbids 34 live tiles, do a rotating subset + painted key-art tiles for the rest, and say which).
- Hero cast present in the hub (unlocks/gacha/save stay hub-side and intact — presentation changes only, save format untouched).

### 4. Feel

- Every player action gets an answer within one frame: animation + sound + (where earned) particles/shake.
- Landing, collecting, scoring, dying, winning — each has a distinct, readable beat. Combo escalation visibly and audibly ramps.
- Menus are alive: idle animation, button squash on tap, transitions that move.

## Samples-first gate (hard stop)

1. **Build exactly 3 samples to the full bar:** one 2D game, one 3D game (CAT KART or CAT OBBY), and the hub. Suggested 2D pick: a flagship with a hero cat front and center (CAT DASH or FLAP CAT) — state your picks and why.
2. **STOP.** Push the samples, then report with: before/after side-by-side screenshots at 390×844 for each sample (same moment/framing), live links, what the shared pipeline consists of, per-sample honest weaknesses, and your estimated per-game cost for the remaining 31.
3. **No rollout to the other 31 games before Cherie approves the samples.** A stop after samples needs no justification; a rollout without approval is a defect.
4. After approval: roll out in batches by type (2D action / puzzle & drop / arena / 3D), push per batch, served-verify each batch, report per batch with compares + weaknesses. All 34 accounted for by name at the end, including CROWD RUNNER, GLASS DROP, VOXEL DEMOLITION (no beauty compares exist for those three yet — they get the full treatment, not a pass).

## Hard rules (non-negotiable)

- **Full-vertical phone fill:** every game and the hub fill 390×844; nothing letterboxed, nothing tiny.
- **Controls:** gamepress standard where applicable — gptouch floating joystick (left half) + circular A/B buttons (bottom-right), PointerEvent pointerId isolation. Never invent a custom pad.
- **HTML UI z-index ≥ 1100** in touch games (the touch overlay sits at 1000; anything below is unreachable on phones).
- **Zoom/gestures blocked:** double-tap zoom and browser gestures disabled in-game.
- **Three.js shared/CDN only** — never inline a private copy per game.
- **Hub contract preserved:** `?hold=1` frozen until first tap, `?auto=1` bot mode runs, `postMessage` win/lose + score end events fire. `verify_cat_hub_contract.mjs` must stay **8/8, ERRORS: 0, FAILED_URLS: 0** — run it locally and against the served build, paste the result in every DONE entry.
- **Roster stays 34.** No game dropped, renamed out, or silently excluded.
- **Push then verify:** push to Hawk main first, then verify the **served** build (live URL, production path depth, real input at 390×844) — byte-checking is not run-verifying. Report what was checked before vs after the push.
- **Batched git:** combine file changes into the fewest possible pushes; never one commit per file.
- **SHOW YOUR WORK:** every DONE entry describes HOW — method, tools/commands, asset generation route, output locations, pipeline scripts created — in recreate-from-paper detail. Name the runnable repo tools repeatable steps were scripted into.
- **Engine care:** games run on `_vendor/gp2d.js`. Engine-level helpers are allowed and encouraged (that's the pipeline), but gameplay APIs/semantics must not change, and any engine change is verified against every Cat Arcade game afterward.

## Acceptance evidence required per game

No game counts as done without all of:

1. Before/after compare sheet (`brad-demos/g/arcade/beauty-compares/<game>-before-after.png` or a new `dream-compares/` — pick one, document it), viewed full-size by the builder.
2. Live link to the served game + hub link.
3. Phone-size (390×844) screenshot of title, gameplay, and win/lose screens.
4. Hub-contract verification result (8/8) for the batch.
5. Asset inventory: which painted files ship for this game, byte sizes, generation route.
6. Honest weaknesses: what is still below bar, in plain language. Cherie's physical phone is the final touch/FPS gate — headless numbers are necessary, not sufficient; say so.

## Banned anti-patterns

- **Code-drawn imitation of painted art** — gradients pretending to be paintings. If it looks painted, it must BE a painted asset file.
- **Gradient-only "beauty"** — another shared-helper coat with 9–26-line per-game diffs. That was last round; it was judged modest; repeating it is failing the brief.
- **Claiming done from spec sheets, test hooks, or builder summaries** — done means served build, real input, screenshots viewed.
- **Flat characters** — single-frame heroes, no idle, no expression, no squash.
- **Silent games** — actions without sound, or sound that dies on iOS silent switch (see audioSession fix above).
- **Modest.** If the honest description of a sample is "nicer," it is not done. The description we're after is "dramatically better."

## Deliverables

- Samples: 3 builds on Hawk main + compares + report + STOP for Cherie.
- After approval: batched rollout to all 34, per-batch compares and reports.
- `brad-demos/g/arcade/BEAUTY-PASS.md` updated (or a new `DREAM-BIG.md` log — pick one) with per-game method, assets, compare links, weaknesses; refresh its now-stale 31-game accounting to 34.
- The shared pipeline (asset/animation/juice/sound/screen kits) committed as runnable repo tools with a README a future AI can execute from paper.
