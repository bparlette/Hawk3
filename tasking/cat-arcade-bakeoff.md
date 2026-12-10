# CAT ARCADE — DREAM BIG BAKE-OFF (Neon vs braidpairlette vs Moth)

**From:** Cherie (via Moth) · **Date:** Dec 10, 2026
**Original (untouched, the "before"):** https://bparlette.github.io/Hawk/brad-demos/g/arcade/
**Quality bar:** `tasking/neon-cat-arcade-dream-big.md` (Hawk3, commit `1723e11`) — read it first; it is binding on every lane. This file adds bake-off structure on top of it. Where the two conflict, this file wins on structure, the dream-big brief wins on quality.

## Cherie's order, verbatim

> "I don't want modest. I want to dream big."
> "Make it a bake-off. Have them duplicate the code and then dream big so I can see before and after."

## The three samples (same for every lane — no substitutions)

Picked from `CFG.games` in Hawk `brad-demos/g/arcade/index.html` (34-game roster at `da5701c9`):

1. **2D — CAT DASH** (`precision-platformer`, roster #2). Hero cat front and center, run/jump/coyote-time platforming: the most representative 2D action game in the arcade, and the easiest to judge animation (idle/run/jump/hurt/celebrate), parallax, juice, and HUD at a glance. If your pipeline can't make CAT DASH sing, it won't survive the other 26 Canvas 2D games.
2. **3D — CAT KART** (`kart-racer`, roster #12, Three.js). The flagship 3D title: speed, boost pads, kart + driver character, track environment. Judges 3D art direction, lighting/shadow, texture work, speed feel, and phone GPU performance — the hardest technical lane in the arcade.
3. **The hub** (`brad-demos/g/arcade/index.html`). The front door: living arcade room, cats at machines, live-preview or painted key-art tiles, hero cast present. Judges whether the arcade feels occupied or like a grid of cards.

Gameplay mechanics, controls, timing, and scoring stay as they are in all three. Presentation — art, animation, juice, sound, menus, transitions, hub — is the whole contest.

## Lane structure — duplicate, never touch the original

Each builder works ONLY inside their own lane folder in Hawk (main branch), so GitHub Pages serves every entry live side by side:

| Lane | Folder (Hawk repo) | Live hub URL |
|---|---|---|
| Neon | `brad-demos/g/arcade-bakeoff/neon/` | https://bparlette.github.io/Hawk/brad-demos/g/arcade-bakeoff/neon/ |
| braidpairlette | `brad-demos/g/arcade-bakeoff/braidpairlette/` | https://bparlette.github.io/Hawk/brad-demos/g/arcade-bakeoff/braidpairlette/ |
| Moth | `brad-demos/g/arcade-bakeoff/moth/` | https://bparlette.github.io/Hawk/brad-demos/g/arcade-bakeoff/moth/ |

Rules of duplication:

- Copy the hub (`arcade/index.html` + needed `arcade/assets/`, `arcade/audio.js`) and the two sample games (`precision-platformer/`, `kart-racer/`) into your lane folder. Your lane hub must launch YOUR lane copies of CAT DASH and CAT KART (the other 32 tiles may link to the original games or show as coming-soon — state which; do not fake them).
- Fix relative paths inside your copies (`../_vendor/…`, `../arcade/beauty-cat.js`, tile assets) so your lane is self-contained and served correctly at its deeper path depth. Shared `_vendor/` and shared three.js CDN references may stay shared — never inline a private three.js copy.
- **The original `brad-demos/g/arcade/` and the original game folders are read-only for this bake-off.** No edits, no "small fixes," no tile re-captures there. The original is Cherie's "before" and must stay byte-stable for judging.
- Do not read, copy, or build on another lane's work. Independent entries only — that's the point of a bake-off. (Reading the dream-big brief and the original code is required; reading a rival lane is disqualifying.)
- Work on Hawk main, batched pushes (fewest possible commits, never one per file). Push then verify the SERVED lane build at production path depth with real input at 390×844.
- Binaries (painted PNG/JPG sprite sheets, backgrounds) push only via a binary-safe route (real git push or GitHub Git Data API blobs). Never via GitHub MCP/connector `push_files`/`create_or_update_file` — it UTF-8-corrupts binaries. Verify one pushed asset's byte size on read-back.

## The bar (summary — full text in the dream-big brief)

Sky Stacker standard, Nintendo ambition, no prototype exemption. Each sample at 390×844 must have: real painted/generated asset files committed and loaded (code-drawn imitation does not count); lighting/shadow/depth with parallax; a hero cat with presence and full animation (idle/move/jump-or-drive/hurt/celebrate, squash-and-stretch, anticipation, follow-through); rich styled HUD; living title/win/lose/high-score screens with animated transitions; juice (particles, trauma shake, hit-stop, combo popups); per-game sound with the iOS `audioSession.type='playback'` fix. Full-vertical phone fill, gptouch controls where applicable, HTML UI z-index ≥ 1100, zoom/gestures blocked.

Build the shared pipeline (asset/animation/juice/sound/screen kits) as part of your entry and document it — Cherie is judging the pipeline as much as the samples, because the winner's pipeline rolls to all 34. State your estimated per-game cost for the remaining 31 games and what applying your kit to game #20 looks like vs game #2.

## Hub contract (must hold in your lane copy)

`?hold=1` frozen until first tap · `?auto=1` bot mode runs · `postMessage` win/lose + score end events fire. Run `verify_cat_hub_contract.mjs` against your lane (adapt paths as needed, document how) — target 8/8, ERRORS: 0, FAILED_URLS: 0 — and paste the result in your DONE entry. If the script can't target a lane copy, say so plainly and show equivalent manual evidence (hold/auto/end-event checks at 390×844).

## Deliverable per lane (DONE entry with evidence)

No deadline — but a lane is only DONE when all of this exists and is linked:

1. **Live links:** your lane hub + direct links to your CAT DASH and CAT KART, served and run-verified.
2. **Before/after compare sheets** for all 3 samples at 390×844, same moment/same framing, original vs your lane, committed in your lane folder (e.g. `compares/cat-dash-before-after.png`) and viewed full-size by you before claiming done.
3. **Screenshots:** title, gameplay, win/lose for each sample at 390×844.
4. **Asset inventory:** painted files shipped per sample, byte sizes, generation route.
5. **Pipeline doc:** what the shared kit consists of, runnable scripts/commands, recreate-from-paper detail (SHOW YOUR WORK), estimated per-game rollout cost.
6. **Hub-contract result** (above).
7. **Honest weaknesses:** what is still below bar, plainly. Cherie's physical phone is the final touch/FPS gate — headless numbers are necessary, not sufficient; say so.

## How Cherie judges

Side-by-side at phone size, original vs each lane, on:

1. **Art** — painted assets vs code-drawn; character presence; light/shadow/depth; one family language across hub + both games.
2. **Animation & juice** — cycles, squash/anticipation/follow-through, particles/shake/hit-stop/combos; every action answered within a frame.
3. **Hub life** — does the front door feel occupied and alive?
4. **Feel** — controls, responsiveness, sound (including on iPhone silent switch).
5. **Phone performance** — smooth at 390×844 on a real phone; no jank, no letterboxing, no unreachable UI.

**Winner's pipeline rolls to all 34 games** (batched rollout per the dream-big brief, samples gate already satisfied by the bake-off win). Losing lanes stay in `arcade-bakeoff/` as reference — do not delete another lane, ever.

## Banned (instant fail, from the dream-big brief)

Code-drawn imitation of painted art · gradient-only "beauty" · flat single-frame heroes · silent games or iOS-dead audio · claiming done from spec sheets/test hooks/builder summaries · touching the original arcade or a rival lane · **modest.** If the honest description is "nicer," it is not done. The description we're after is "dramatically better."

---

## Lane tasking — Neon

Neon: your lane is `brad-demos/g/arcade-bakeoff/neon/` in Hawk. Duplicate hub + CAT DASH + CAT KART there, dream-big rebuild all three to the bar above, deliver the DONE evidence package. Your sprite/art generation strength is your edge — painted asset files are mandatory, and your asset pipeline documentation is part of your score. Do not touch the original arcade, the other lanes, or roll out beyond the 3 samples.

## Lane tasking — braidpairlette

braidpairlette: your lane is `brad-demos/g/arcade-bakeoff/braidpairlette/` in Hawk. Duplicate hub + CAT DASH + CAT KART there, dream-big rebuild all three to the bar above, deliver the DONE evidence package. You built the modest beauty pass — this is the round that replaces it; your hub-contract verifier and served-verification rigor are your edge, keep them. Do not touch the original arcade, the other lanes, or roll out beyond the 3 samples.

## Lane note — Moth

Moth's lane (`brad-demos/g/arcade-bakeoff/moth/`) is underway separately under the same rules, same samples, same bar. Moth also adjudicates DONE evidence (served-build checks, compare-sheet viewing) for all lanes — but Cherie judges. Moth does not peek at rival lanes before her own entry is pushed.
