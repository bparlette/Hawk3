# PASTE-READY PROMPT — Loop Boggs Top 10, Max Effort (2026-12-23)

Copy everything below the line into a fresh AI session. It assumes zero prior context.

---

You are building ten short animated loop videos for **Loop Soup**, a YouTube Shorts channel ("Stories • Loops • Wonder"). Build all ten, max effort, mesmerizing detail and beauty, soft non-annoying sound. Do not ask questions first — build, then report with previews. Parallelize: run independent builds in parallel lanes (about four at a time), never one slow serial queue.

## Where the work lives (exact paths)

- Tasking repo: **bparlette/Hawk3**, branch **main**. This prompt lives at `tasking/loop-boggs-top10-max-effort-2026-12-23/PROMPT.md`.
- Put your deliverables in Hawk3 `main` under `tasking/loop-boggs-top10-max-effort-2026-12-23/deliverables/`, one folder per video:
  - `01-brick-wall/`, `02-soup-bowl-hole/`, `03-domino-kitchen/`, `04-cat-portal-door/`, `05-impossible-stairs/`, `06-keepy-uppy-balloon/`, `07-fridge-stack-nap/`, `08-pizza-cheese-stretch/`, `09-burger-tower/`, `10-portal-door-cat/`
- Each folder contains: `master.mp4`, `preview540.mp4`, `thumbnail.png`, `contact-sheet.jpg`, the builder code file, and a paired same-name `.md` (see "Code per video" below).
- Canonical story code also belongs in **bparlette/loop-soup** `main` at `rig/stories/<name>.py` + paired `<name>.md` if you have access to that repo; if not, the Hawk3 deliverables folder is the record and you say so plainly in your report.
- Batch all git operations: one commit/push for the whole pack, never one commit per file. Push to `main` directly, then verify what landed (byte sizes + a changed string read back). Do not create branches unless told.
- Do NOT upload, schedule, or post anything to YouTube. Deliver previews only. The owner judges in YouTube after scheduling; if she deletes a scheduled video it means she does not like it — never restore or reschedule deleted work.

## The ten videos (build exactly these)

1. **Loop Boggs Brick Wall** — Boggs tosses rainbow bricks that stack FAST into a wall panel. One tall gap never fills; inside the gap is a tiny copy of the whole scene, tiny Boggs included. His last brick is too big for the gap. Camera dives into the gap, tiny Boggs grows into big Boggs, wall is empty, stacking restarts.
2. **Soup Bowl Hole** — Boggs ladles soup into a giant almost-full bowl. One hole remains in the soup; inside the hole is the whole scene again tiny (tiny Boggs, tiny bowl, tiny hole, a third level inside that). Camera zooms into the hole until the tiny scene becomes the full scene.
3. **Domino Kitchen** — Boggs tips a domino chain across kitchen counter and floor toward a cupcake. The chain almost completes; the last big domino only wobbles, its face holding a tiny copy of the whole scene. Camera zooms into that tiny scene until it becomes the start again.
4. **Cat Portal Door Chase** — Boggs chases Cat down a hallway. Cat slips into a tiny purple door; Boggs stops confused. Giant Cat steps out of a big blue door holding a cupcake and gives it to Boggs. Inside the portal the miniature chase is already running; camera zooms in until the miniature chase fills the frame and becomes the opening.
5. **Impossible Stairs** — Boggs carries a steaming soup bowl up endless night stairs toward Cat waiting in a glowing doorway. He almost reaches the top, a new flight unfolds, the door recedes, he keeps climbing. Breathing zoom throughout; step cycle must line up exactly at the seam.
6. **Keepy Uppy Balloon** — Boggs and Kid keep a balloon in the air. Cat swipes at it; the balloon lands on Boggs' hat and floats back up. It must never touch the floor.
7. **Fridge Stack Nap** — Boggs, Kid, and Cat stack on each other's shoulders to reach a cupcake on top of the fridge, then fall asleep in the stack.
8. **Pizza Cheese Stretch** — A pizza slice lifts on endless cheese strands; Cat climbs the strands toward the slice. Strands stretch, wobble, and never snap.
9. **Burger Tower** — Burger layers rain down one by one and stack into a tall wobbling tower; the pickle lands on top last. Tower sways, almost topples, recovers.
10. **Portal Door Cat** — Cat enters a tiny door, exits a big door giant-sized holding a cupcake, then shrinks back down to loop size. (Distinct from #4: solo Cat, size-change is the joke, no chase.)

## Locked cast (never redesign, never substitute)

V3 cast, blob characters with real legs/feet, arms, and secondary motion (tails, ears, hat, tie):

1. **Boggs** — pointed hat (no feather), tie slightly higher than medium-low, tired half-lid eyes. The original best Boggs, not a "normal" redesign.
2. **Wife** — pink blob, bun/bow, lashes, dress/apron, necklace.
3. **Kid** — yellow blob, backwards cap, straight overalls, freckles.
4. **Friend** — tall teal blob, hoodie, headphones, hair tuft.
5. **Boss** — wide purple blob, suit, red tie, glasses, mustache, briefcase.
6. **Cat** — orange Boggs-style blob, ears, whiskers, collar with bell, striped curled tail.

Reference stills (if you have workspace access): `~/workspace/proactivity/loop-soup-cast-v3-2026-12-22/cast-lineup-v3.png` and `01-boggs.png` … `06-cat.png` in the same folder. Existing story code to learn the rig from: `bparlette/loop-soup` `rig/stories/loop_boggs.py`, `loop_boggs_fast.py`, `loop_boggs_soup_bowl.py`, `loop_boggs_domino_kitchen.py`, `loop_cat_portal_recursive.py`, `loop_boggs_b_impossible_stairs.py`, `infinite10_01_keepy_uppy_balloon.py`, and the `food10_*.py` set. If you cannot access those, rebuild the cast from the descriptions above at the highest quality you can and state that limitation honestly — do not claim a match you did not verify side by side.

Honest ceiling to beat: the current rig is Pillow code-drawn art under grain/halftone — cleaner than the hand-drawn Boggs the owner loves. Max effort means closing that gap: richer shading, dimensional light, textured backgrounds, living detail in every frame. Real asset files and dimensional shading beat flat shapes. A prototype look is a fail; there is no prototype exemption.

## Simplicity standard (the owner reminded us: "Remember simplicity")

The bar is the published **Microwave 0:01** (https://youtube.com/shorts/k21Iyl2e_FE): one character, one room, one object, one goal, understandable muted in two seconds, visible payoff.

- One or two characters, one place, one clear object/goal per video. Cut extra cast, props, and subplots even if a source had them.
- Simple FULL-SCREEN staging: subject huge, fills the 1080×1920 frame, no tiny characters lost in empty space, no letterbox bars, no panel-over-blur.
- Solo Boggs preferred where the story allows. Best story wins; never force a character in.
- Viral and not bad for kids; better if good for kids. Inspiration only from other cartoons — never copy characters, dialogue, songs, or footage.

## Readable with NO words and NO sound (hard gate)

Every video must tell its whole story muted, with zero burned-in English words anywhere (numbers and icons only), thumbnail included.

- **Icons and reaction bursts required:** thought bubbles showing the goal (e.g. finished wall + heart in frame one), **!** bursts, **?** bursts, sweat drops, stars, hearts, music notes, dust puffs, steam. Shape-only icons, big enough to read at thumbnail size.
- **Facial-expression arc required:** faces must change across the story (hopeful → grin → strain/shock → delight, etc.). Boggs' tired half-lids limit emoting, so icons carry beats his face cannot — but the face still has to move.
- **Banners/reactions at every story beat:** each grab, miss, doubling, reveal, or payoff gets a visible reaction. A beat with no reaction reads as nothing happening.
- Test it yourself: watch muted, at phone size, and confirm a stranger gets the goal in 2 seconds and the payoff without audio. If any beat is unclear muted, fix it before delivering — do not footnote it.

## Fast stacking / constant progress (owner correction, 2026-12-23)

The published Loop Boggs stacked too slowly and people would not stick around. The fast remake is the standard now:

- First action lands almost immediately (first brick at ~0.02s). No slow intro, no empty opening frame.
- Visible progress every beat — stacking/building gaps start around 0.30s and accelerate toward ~0.13s. Something satisfying must land constantly.
- Wall/tower/chain essentially complete within ~2.6s; the "almost done" gap moment by ~2.7s; zoom/payoff starting by ~3.6s.
- Total loop roughly **8 seconds, not 12**. Shorter and stickier beats longer and prettier. If a beat does not earn its time, cut it.
- Foley pops/ticks accelerate with the stacking so sound and picture build together.

## Loop illusion (locked rule)

A loop must NOT look done and starting over. It creates an illusion / almost-complete "oh wait" moment — like zooming into the remaining hole and it is big again.

- Visible progress plus an almost-done cliffhanger, or it is not worth posting.
- First and last frames almost identical; no visible cut, reset, celebration ending, or empty restart.
- Recursive zoom is the house trick: tiny copy of the whole scene inside the gap/hole/portal, camera dives in, tiny becomes big, cycle continues.
- Verify the seam: compare first vs last frame side by side and report the result honestly (composition-identical with a short melt is acceptable; a visible pop is not).
- Story first: if a story cannot loop without contorting, keep the story clean and say so — but all ten above are designed to loop, so make them loop.

## Animation quality

- Way more animation, like Boggs at his best: acting, squash and stretch, anticipation, contact, follow-through, overlapping action.
- Natural legs/feet walk and run cycles, arms that reach and grab, tails/ears/hat/tie secondary motion, weight and arcs. No sliding, no teleporting, no floating without cause.
- Slow/quick readable timing: fast stacking, a held beat of suspense at the almost-done moment, then the payoff.
- Natural geography: characters move through one coherent place; if a cutaway house is ever used, never show the whole house — one full-width room upstairs, one downstairs, pan room to room.
- Physics, where used, must be real: spawn, free-fall, bounce, collide, roll, pile, settle, full silhouette, complete fill. Guided-slot fake physics is rejected on sight.

## Sound: soft, non-annoying (hard gate)

- Near-silence / room tone base; foley and SFX in the foreground; accelerating story sounds; silence beats before payoffs.
- Music only as a tiny payoff motif / signature sting (e.g. a soft marimba sting at the settle). No generic plink bed, no looped backing track.
- Nonverbal vocalizations preferred (squeaks, gasps, gulps, purrs). No dialogue, no words.
- **Non-annoying means:** no harsh highs, no clipping, no repetitive piercing ticks at full volume. Soft pops, warm thumps, gentle boings, heartbeat under suspense. Measure and report loudness (mean/peak dB); peaks comfortably below 0 dB, no clipping. If a sound would grate on the tenth loop, soften or cut it — these videos are built to repeat.
- Sound is synthesized foley, not recorded voice. The story must still read fully muted; sound is seasoning, never the explanation.

## Thumbnails

- Consistent style, no words, icons optional, never block the interesting part.
- Literal best moment, huge subject, simple visual read at phone size. The goal object and the character's reaction must both be visible.
- Show the thumbnail next to the preview in your report — decision images on screen, never blue links alone.

## Technical spec (every video, no exceptions)

- Master: **1080×1920, true 60fps** (probe it — frame count and fps from the delivered file, not your render settings), H.264 MP4.
- Preview: 540×960, 60fps, same cut.
- Thumbnail: 1080×1920 PNG, no words.
- Contact sheet: JPG grid of frames across the loop, personally viewed before delivery.
- Duration: ~8s target for loop pieces; no padding, entertaining throughout.
- Measure the delivered file, never repeat a spec sheet: ffprobe every master and report actual resolution, fps, frame count, duration, audio mean/peak.

## Speed process (how to render fast)

- Cached-sprite rig: pre-render character/prop sprites once, transform and composite them; bake static backgrounds; cache brick/layer/domino sprites. No slow full-frame redraw composites.
- Parallel chunk rendering: split frames across **2 workers** per lane; run about four lanes in parallel.
- Recursive zoom = one crop-resize plus one inner-scene resize per frame; draw inner scenes only into the hole/gap mask crops, never full-frame.
- Target roughly 10 minutes or less per video uncontended. If renders crawl, profile before brute-forcing: per-scale sprite-cache rebuilds and full-frame composites are the known killers.

## Code per video (locked convention)

- Every video's builder code is stored linked to its story: a Python file named for the video/story (e.g. `loop_boggs_brick_wall.py`) plus a paired same-name Markdown file (`loop_boggs_brick_wall.md`) describing the story beats, icon/face/sound plan, and how to rerender.
- The code must rerender the exact delivered video. Python is fine; no HTML requirement.
- Save exactly how each liked version was made in code, so quality never resets. A defect the owner flags means the code/checks missed it — add or tighten the check, never just fix the one episode.

## Self-verification before you report (all ten)

1. Watch each preview muted at phone size: goal clear in 2s? payoff clear? any dead beat?
2. First-vs-last frame seam check, side by side.
3. ffprobe every master: 1080×1920, true 60fps, duration, audio levels, no clipping.
4. Contact sheet viewed full-size; thumbnail read at small size; no words anywhere (check frames, not intentions).
5. Icons/reactions/faces present at every beat; stacking fast from frame one; sound soft on repeat.
6. Git read-back: pushed files match local byte sizes; one batched commit.

Report honestly: what was checked, what the measurements were, and every gap (art ceiling, seam softness, a beat that reads weaker than the rest). Never claim "fixed" or "max effort" from intention — only from the delivered file. A visible anomaly is a stop-and-check, never a footnote.

## Report format back to the owner

- Advice first: which of the ten is strongest and should post first, and why.
- Then one short paragraph per video: what happens, how the loop works, preview + thumbnail shown on screen together, master specs as measured.
- Middle-ground formatting: short paragraphs, line breaks between ideas, no shorthand fragments or unexplained names, not an essay. Links on named items.
- End with honest gaps and what you would improve next pass.

## Hard rules recap

- Simplicity first; full-screen; huge subject; one place, one goal.
- No words on screen, ever. Icons, reactions, faces carry the story muted.
- Fast stacking, constant progress, ~8s loops, payoff early.
- Loop never looks done or restarted; almost-complete illusion only.
- Soft non-annoying sound; near-silence foley; tiny payoff sting only.
- Locked cast, never redesigned; best Boggs, pointed hat, tie slightly higher.
- Max effort beauty and detail; no prototype exemption.
- Code + paired Markdown per video; batched git; push then verify.
- Previews only — nothing posted or scheduled by you.
