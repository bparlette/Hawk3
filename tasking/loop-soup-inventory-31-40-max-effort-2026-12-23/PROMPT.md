# PASTE-READY PROMPT — Loop Soup Inventory #31–#40, Max Effort (2026-12-23)

Copy everything below the line into a fresh AI session. It assumes zero prior context.

---

You are building ten short animated loop videos for **Loop Soup**, a YouTube Shorts channel ("Stories • Loops • Wonder"). These are ranked ideas #31–#40 from the channel's 400-idea infinite inventory. Build all ten, max effort, mesmerizing detail and beauty, soft non-annoying sound, fast progress from frame one. Do not ask questions first — build, then report with previews. Parallelize: run independent builds in parallel lanes (about four at a time), never one slow serial queue.

## Where the work lives (exact paths)

- Tasking repo: **bparlette/Hawk3**, branch **main**. This prompt lives at `tasking/loop-soup-inventory-31-40-max-effort-2026-12-23/PROMPT.md`.
- Put your deliverables in Hawk3 `main` under `tasking/loop-soup-inventory-31-40-max-effort-2026-12-23/deliverables/`, one folder per video, in rank order: `01-glowing-cupcake-shrink-ray-snack/`, `02-cookie-jar-keep-it-up/`, `03-fry-box-hide-and-seek/`, `04-giant-sandwich-one-tiny-bite/`, `05-burger-too-tall-to-reach/`, `06-pizza-slice-it-keeps-growing/`, `07-bacon-pancake-hide-and-seek/`, `08-balloon-keep-it-up/`, `09-cookie-cat-one-tiny-bite/`, `10-waffle-shrink-ray-snack/`
- Each folder contains: `master.mp4`, `preview540.mp4`, `thumbnail.png`, `contact-sheet.jpg`, the builder code file, and a paired same-name `.md` (see "Code per video" below).
- Canonical story code also belongs in **bparlette/loop-soup** `main` at `rig/stories/<name>.py` + paired `<name>.md` if you have access to that repo; if not, the Hawk3 deliverables folder is the record and you say so plainly in your report.
- Inventory source of truth: **bparlette/loop-soup** `docs/infinite-inventory/INFINITE-INVENTORY.md` (ranks #31–#40 below are copied from it; if the file disagrees, the file wins and you note the difference).
- Batch all git operations: one commit/push for the whole pack, never one commit per file. Push to `main` directly, then verify what landed (byte sizes + a changed string read back). Do not create branches unless told.
- Do NOT upload, schedule, or post anything to YouTube. Deliver previews only. The owner judges in YouTube after scheduling; if she deletes a scheduled video it means she does not like it — never restore or reschedule deleted work, and mark deleted families judged-bad in your report.

## The ten videos (build exactly these, in rank order)

1. **#31 Glowing Cupcake Shrink Ray Snack** — Place: tiny kitchen. Story: The glowing cupcake shrinks smaller each time Boggs reaches, then Cat makes it big again. Icons minimum: ? !. Sound plan (soften all of it): zaps descending, boing. Inspiration source: Aqua Teen Hunger Force; reference: https://www.youtube.com/watch?v=xrya3fiL1v0. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
2. **#32 Cookie Jar Keep It Up** — Place: living room. Story: Boggs and Kid tap the cookie jar to keep it off the floor until Cat catches it on his head. Icons minimum: ! stars hearts. Sound plan (soften all of it): boings, gasp, marimba. Inspiration source: Family Guy kid-safe; reference: unknown — no verified isolated clip; do not invent one, inspiration is the mechanic only. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
3. **#33 Fry Box Hide And Seek** — Place: school cafeteria. Story: Boggs hides the fry box under his hat, Kid finds three decoys, then the real one pops out. Icons minimum: ? stars. Sound plan (soften all of it): tiptoes, pops, laugh. Inspiration source: Gumball; reference: https://www.youtube.com/watch?v=_kgQG2rXfbI. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
4. **#34 Giant Sandwich One Tiny Bite** — Place: park snack stand. Story: Boggs promises one tiny bite of the giant sandwich, takes a huge bite, and guiltily shares the rest. Icons minimum: heart ! sweat. Sound plan (soften all of it): crunch, gulp, sigh. Inspiration source: Regular Show; reference: https://www.youtube.com/watch?v=nMW4urUbIe4. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
5. **#35 Burger Too Tall To Reach** — Place: burger kitchen. Story: Boggs stacks stools to reach the burger, wobbles, and Kid hands it up from below. Icons minimum: ? sweat !. Sound plan (soften all of it): creaks, wobble, pop. Inspiration source: SpongeBob; reference: unknown — no verified isolated clip; do not invent one, inspiration is the mechanic only. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
6. **#36 Pizza Slice It Keeps Growing** — Place: magic RV kitchen. Story: Every tap makes the pizza slice grow until it fills the magic RV kitchen and Boggs squeezes out smiling. Icons minimum: ! stars. Sound plan (soften all of it): pops rising, squeak. Inspiration source: Uncle Grandpa; reference: https://www.youtube.com/watch?v=Ix3yWICTaI8. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
7. **#37 Bacon Pancake Hide And Seek** — Place: treehouse kitchen. Story: Boggs hides the bacon pancake under his hat, Kid finds three decoys, then the real one pops out. Icons minimum: ? stars. Sound plan (soften all of it): tiptoes, pops, laugh. Inspiration source: Adventure Time; reference: https://www.youtube.com/watch?v=TfCDr6MuR7o. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
8. **#38 Balloon Keep It Up** — Place: backyard. Story: Boggs and Kid tap the balloon to keep it off the floor until Cat catches it on his head. Icons minimum: ! stars hearts. Sound plan (soften all of it): boings, gasp, marimba. Inspiration source: Bluey; reference: unknown — no verified isolated clip; do not invent one, inspiration is the mechanic only. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
9. **#39 Cookie Cat One Tiny Bite** — Place: beach shop. Story: Boggs promises one tiny bite of the cookie cat, takes a huge bite, and guiltily shares the rest. Icons minimum: heart ! sweat. Sound plan (soften all of it): crunch, gulp, sigh. Inspiration source: Steven Universe; reference: https://www.youtube.com/watch?v=U4j4Q5Gs3iY. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.
10. **#40 Waffle Shrink Ray Snack** — Place: living room. Story: The waffle shrinks smaller each time Boggs reaches, then Cat makes it big again. Icons minimum: ? !. Sound plan (soften all of it): zaps descending, boing. Inspiration source: Teen Titans Go; reference: https://www.youtube.com/watch?v=8HOlXJ2EJxw. Never copy that source's characters, dialogue, songs, footage, or branding — Boggs cast and generic props only.

## Locked cast (never redesign, never substitute)

V3 cast, blob characters with real legs/feet, arms, and secondary motion (tails, ears, hat, tie):

1. **Boggs** — pointed hat (no feather), tie slightly higher than medium-low, tired half-lid eyes. The original best Boggs, not a "normal" redesign.
2. **Wife** — pink blob, bun/bow, lashes, dress/apron, necklace.
3. **Kid** — yellow blob, backwards cap, straight overalls, freckles.
4. **Friend** — tall teal blob, hoodie, headphones, hair tuft.
5. **Boss** — wide purple blob, suit, red tie, glasses, mustache, briefcase.
6. **Cat** — orange Boggs-style blob, ears, whiskers, collar with bell, striped curled tail.

Reference stills (if you have workspace access): `~/workspace/proactivity/loop-soup-cast-v3-2026-12-22/cast-lineup-v3.png` and `01-boggs.png` … `06-cat.png` in the same folder. Existing story code to learn the rig from: **bparlette/loop-soup** `main`, `rig/stories/loop_boggs.py`, `loop_boggs_fast.py`, `food10_*.py`, `adventure5_*.py`, `infinite10_*.py`. If you cannot access those, rebuild the cast from the descriptions above at the highest quality you can and state that limitation honestly — do not claim a match you did not verify side by side.

Honest ceiling to beat: the current rig is Pillow code-drawn art under grain/halftone — cleaner than the hand-drawn Boggs the owner loves. Max effort means closing that gap: richer dimensional shading, warm cinematic light, textured living backgrounds, glossy food detail, sparkle/steam/dust atmosphere, and detail in every frame. Real asset files and dimensional shading beat flat shapes. A prototype look is a fail; there is no prototype exemption. Mesmerizing means the eye always has a beautiful moving thing to follow: arcs, trails, ripples, steam curls, light glints, squash-and-stretch — never a static hold.

## Simplicity standard (the owner reminded us: "Remember simplicity")

The bar is the published **Microwave 0:01** (https://youtube.com/shorts/k21Iyl2e_FE): one character, one room, one object, one goal, understandable muted in two seconds, visible payoff.

- One or two characters (plus Cat only where the beat names Cat), one place, one clear object/goal per video. Cut extra cast, props, and subplots even if a source had them.
- Simple FULL-SCREEN staging: subject huge, fills the 1080×1920 frame, no tiny characters lost in empty space, no letterbox bars, no panel-over-blur.
- Solo Boggs preferred where the story allows. Best story wins; never force a character in.
- Viral and not bad for kids; better if good for kids. Inspiration only from other cartoons — never copy characters, dialogue, songs, footage, logos, or branded packaging. Generic unbranded props only (e.g. a plain red fry box, never a real brand).

## Readable with NO words and NO sound (hard gate)

Every video must tell its whole story muted, with zero burned-in English words anywhere (numbers and icons only), thumbnail included.

- **Icons and reaction bursts required:** thought bubbles showing the goal in frame one, **!** bursts, **?** bursts, sweat drops, stars, hearts, music notes, dust puffs, steam. Shape-only icons, big enough to read at thumbnail size. Each idea below lists its minimum icon set — use at least those, at every beat.
- **Facial-expression arc required:** faces must change across the story (hopeful → grin → strain/shock → delight, etc.). Boggs' tired half-lids limit emoting, so icons carry beats his face cannot — but the face still has to move.
- **Banners/reactions at every story beat:** each tap, stack, bite, growth, reveal, or payoff gets a visible reaction. A beat with no reaction reads as nothing happening.
- Test it yourself: watch muted, at phone size, and confirm a stranger gets the goal in 2 seconds and the payoff without audio. If any beat is unclear muted, fix it before delivering — do not footnote it.

## Fast progress / constant stacking (owner correction, 2026-12-23)

The published Loop Boggs stacked too slowly and people would not stick around. The fast remake is the standard now, and it applies to every mechanic in this pack:

- First action lands almost immediately (~0.02s). No slow intro, no empty opening frame, goal object huge in frame one.
- Visible progress every beat — taps, stools, bites, growth steps land with gaps starting around 0.30s and accelerating toward ~0.13s. Something satisfying must land constantly.
- The build/chase/growth is essentially complete within ~2.6s; the almost-done moment by ~2.7s; payoff starting by ~3.6s.
- Total loop roughly **8 seconds, not 12**. Shorter and stickier beats longer and prettier. If a beat does not earn its time, cut it.
- Foley pops/ticks accelerate with the action so sound and picture build together.

## Loop illusion (locked rule)

A loop must NOT look done and starting over. It creates an illusion / almost-complete "oh wait" moment.

- Visible progress plus an almost-done cliffhanger, or it is not worth posting.
- First and last frames almost identical; no visible cut, reset, celebration ending, or empty restart. Design each ending to melt back into its opening composition: the caught object floats back up, the tower's last piece is the first piece again, the bite restores as the camera pushes in, the giant object shrinks through the doorway back to start size — whatever fits the mechanic, with minimal script change.
- Where a recursive zoom fits naturally (tiny copy of the scene inside a gap/hole/portal, camera dives in, tiny becomes big), use it; where it would contort the story, keep the story clean and make the seam composition-identical instead. Say which you chose per video.
- Verify the seam: compare first vs last frame side by side and report the result honestly (composition-identical with a short melt is acceptable; a visible pop is not).
- Story first, loop second — but every idea in this pack is designed to loop, so make them loop.

## Animation quality

- Way more animation, like Boggs at his best: acting, squash and stretch, anticipation, contact, follow-through, overlapping action.
- Natural legs/feet walk and run cycles, arms that reach and grab, tails/ears/hat/tie secondary motion, weight and arcs. No sliding, no teleporting, no floating without cause.
- Slow/quick readable timing: fast progress, a held beat of suspense at the almost-done moment, then the payoff.
- Natural geography: characters move through one coherent place; if a cutaway house is ever used, never show the whole house — one full-width room upstairs, one downstairs, pan room to room.
- Physics, where used, must be real: spawn, free-fall, bounce, collide, roll, pile, settle, full silhouette, complete fill. Guided-slot fake physics is rejected on sight.

## Sound: soft, non-annoying (hard gate)

- Near-silence / room tone base; foley and SFX in the foreground; accelerating story sounds; silence beats before payoffs.
- Music only as a tiny payoff motif / signature sting (e.g. a soft marimba sting at the settle). No generic plink bed, no looped backing track.
- Nonverbal vocalizations preferred (squeaks, gasps, gulps, purrs). No dialogue, no words.
- **Non-annoying means:** no harsh highs, no clipping, no repetitive piercing ticks at full volume, no shrill zaps. Soft pops, warm thumps, gentle boings, heartbeat under suspense. Each idea below lists its sound plan — soften every element of it. Measure and report loudness (mean/peak dB); peaks comfortably below 0 dB, no clipping. If a sound would grate on the tenth loop, soften or cut it — these videos are built to repeat.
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
- Duration: ~8s target; no padding, entertaining throughout.
- Measure the delivered file, never repeat a spec sheet: ffprobe every master and report actual resolution, fps, frame count, duration, audio mean/peak.

## Speed process (how to render fast)

- Cached-sprite rig: pre-render character/prop sprites once, transform and composite them; bake static backgrounds; cache repeated prop sprites. No slow full-frame redraw composites.
- Parallel chunk rendering: split frames across **2 workers** per lane; run about four lanes in parallel.
- Recursive zoom = one crop-resize plus one inner-scene resize per frame; draw inner scenes only into the hole/gap mask crops, never full-frame.
- Target roughly 10 minutes or less per video uncontended. If renders crawl, profile before brute-forcing: per-scale sprite-cache rebuilds and full-frame composites are the known killers.

## Code per video (locked convention)

- Every video's builder code is stored linked to its story: a Python file named for the video/story (e.g. `waffle_too_tall_to_reach.py`) plus a paired same-name Markdown file (`waffle_too_tall_to_reach.md`) describing the story beats, icon/face/sound plan, and how to rerender.
- The code must rerender the exact delivered video. Python is fine; no HTML requirement.
- Save exactly how each liked version was made in code, so quality never resets. A defect the owner flags means the code/checks missed it — add or tighten the check, never just fix the one episode.

## Self-verification before you report (all ten)

1. Watch each preview muted at phone size: goal clear in 2s? payoff clear? any dead beat?
2. First-vs-last frame seam check, side by side.
3. ffprobe every master: 1080×1920, true 60fps, duration, audio levels, no clipping.
4. Contact sheet viewed full-size; thumbnail read at small size; no words anywhere (check frames, not intentions).
5. Icons/reactions/faces present at every beat; progress fast from frame one; sound soft on repeat.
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
- Fast progress, constant stacking/tapping/growing, ~8s loops, payoff early.
- Loop never looks done or restarted; almost-complete illusion only.
- Soft non-annoying sound; near-silence foley; tiny payoff sting only.
- Locked cast, never redesigned; best Boggs, pointed hat, tie slightly higher.
- Max effort beauty and detail; mesmerizing motion in every frame; no prototype exemption.
- Code + paired Markdown per video; batched git; push then verify.
- Previews only — nothing posted or scheduled by you.
