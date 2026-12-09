# STYLE LAW — the TikTok MiMi quality constitution

These are Cherie's locked directives. They outrank taste, convenience, and deadlines.
If a change would break one of these laws, don't ship it — flag it instead.

## 1. Match the originals' look language

The side-by-side compares in `compares/` are the yardstick. The originals side is the
target: composition, palette, UI placement, scale, and feel. **A build that plays right
but looks generic is a failure.** When your version and the original disagree, the
original wins unless a law below says otherwise.

## 2. Chunky, friendly scale

Assets run BIG. Miniature assets are a defect. Reference numbers from the shipped builds
(390px-wide playfield):

- Star Destroyer pod: drawn **105px wide**
- Flick Hoops ball: **~124px across**; player **~224px tall**
- Peek Patrol round-1 faces: **~114px**

If a player has to squint, it's too small. Scale the hitbox honestly with the visual —
never a small sprite on a big invisible target, or the reverse.

## 3. Soft and friendly beats techy

Rounded corners, soft shadows, friendly palettes, big rounded numerals. The FRVR lesson:
their backboard and numbers look better than our first pass because they are *softer* —
big board, huge friendly digits, gentle shadow. Hard edges, thin lines, and sci-fi
chrome are the wrong language for this set.

## 4. Shadows, lighting, and depth — in every game

- Every actor gets a **soft contact shadow grounded under it**, which shrinks and
  lightens as the actor leaves the ground (jump arcs, flight height).
- **One consistent light direction per scene.** Shadows fall the same way for every
  object, including the ones you add.
- Depth is mandatory: parallax layers, atmosphere, scale falloff, water/sky planes —
  whatever the game's view supports. Flat sticker-on-flat-background is a defect.

## 5. House technical standards

- Full-vertical phone fill at **390×844**; the game fills the phone screen.
- Simple menus: menu → play → results, local best score.
- HTML UI at **z-index ≥ 1100** (touch overlays sit at 1000 and eat anything below).
- Double-tap zoom and browser gestures blocked.
- three.js only from CDN or the repo's one shared copy — **never inlined per game**.
- Games must stay fully playable if an image asset fails to load (drawn fallback).

## 6. Audio — soothing ASMR, no voices

Cherie's direction (Dec 8, 2026): **no voice clips in these games.** A voice-fit list
was prepared and is shelved — do not wire announcer, character, or commentary voices
into any MiMi game.

Every game's audio is **soothing ASMR-style**: soft ambient music loops and gentle
tactile sound effects — soft pops, muted swishes, quiet clicks, soft chimes. Close,
calm, satisfying textures. Nothing harsh, loud, or startling; if an effect would make
a player flinch, it is wrong for this set.

Built with WebAudio (synthesized, no audio files needed) and **iOS-safe**:
`navigator.audioSession.type = 'playback'`, a silent-buffer unlock on the first
gesture, and resume the context on pointerdown. A game that stays silent on iPhone is
a defect. Per-game audio palettes are noted in GAMES.md.

## 7. Honesty

- Report defects plainly, in the report, every time. Name what you did *not* verify.
- Never claim a check you didn't run. "Verified" means: the served build, played with
  real input, at phone size.
- **Real-phone feel and FPS are Cherie's gate** — headless passes do not close them.

## 8. Your license

You may improve **anything you can** inside these laws — art, animation, juice, layout,
polish, performance. That license is the point of this pack.

One boundary: **design-level changes (new mechanics, new rules, changed scoring) are
Cherie's call, not yours.** Flag them as proposals; never smuggle them into an
"improvement." (Example of a locked item: Follower Run's jump/slide strip stays unused
until Cherie decides the mechanic.)
