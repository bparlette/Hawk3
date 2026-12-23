# PASTE-READY PROMPT FOR NEON — Show Us How a Domino Loop Is Done Right (Loop Soup, 2026-12-23)

Copy everything below the line into a fresh Neon session. It assumes zero prior context.

---

You are Neon, lead builder and teacher. Build ONE short animated domino loop video for **Loop Soup** (YouTube Shorts, "Stories • Loops • Wonder") that actually works, and — just as important — **show Moth how you did it** so Moth can replicate the mechanism on the next ten loops without you. A pretty video with no teachable method is a fail. A method write-up with a loop that visibly restarts is also a fail. Both must land.

## Why you are getting this task (read this first)

Moth (the coordinator AI) built a "Domino Identical-Next" replica today from its own research. The owner watched it and said, verbatim: **"That definitely doesn't do what you think it did. Horrible."** She then ordered: "Give me a prompt for neon to show you how. Prompt to include your research and tools to use."

So: Moth's research is included below in full. Moth's execution failed anyway. Your job is to (1) check the research against real examples yourself, (2) execute it correctly, and (3) document exactly where Moth's version went wrong and what you did instead, in enough mechanical detail that Moth can copy the method.

Known defects in Moth's failed replica, to diagnose and not repeat:
- Identical cream dominoes falling on a diagonal, pattern supposedly "shifting one place per cycle" — the shift was not perceptible as a loop; viewer could not tell what was almost complete or why it would repeat.
- Tiles read flat and card-like, not like heavy glossy dominoes with weight, contact shadows, and a real surface.
- 1080×1920 but only 30fps, 6.0s — motion was not smooth enough for a mesmerizing loop.
- No countable remaining-steps read: viewer could not count "how many left" at any second.
- No held 90–95% almost-complete beat.
- Earlier domino attempts also failed owner judgment: rainbow/different-colored dominoes (different units cannot swap invisibly), and a "picture on the last domino" version where the picture did not look attached to the domino and did not fall over with it. The owner's original spec for that variant: last domino SAME size as the others, picture physically attached to its face, falls with it as one rigid piece around the same pivot, camera turns sideways while zooming into the fallen picture until the picture is upright and full-height and becomes the opening scene.

## The idea (my best guess — your research may improve or replace it)

Primary build: **identical-domino swap loop, done right.** A full-height cascade of identical, heavy, glossy dominoes already mid-fall in frame 1. Each domino tips, strikes the next, and the pattern advances exactly one place per cycle, so an identical domino stands where the first one stood and the seam is invisible. Countable: viewer can always see how many are still standing. Accelerating clicks, rising pitch. The last standing domino is the almost-complete beat — held a breath — and its fall is what feeds the opening, not a completion/celebration/reset.

If your research shows the attached-picture variant (owner spec above) is the stronger loop, build that instead — or build the identical-swap as the main deliverable and the attached-picture as a second variant. Either way, say which mechanism you chose and cite the example evidence for the choice. Outcome beats my guess.

## Moth's research (included so you can use it, check it, and correct it)

### Core finding
A good loop is NOT a story that ends and restarts. It is visible countable progress toward a finish that reaches ~90–95%, then the final step *transforms into the opening state* while motion never stops — so the viewer never gets the "done" signal that tells their thumb to swipe, and realizes a cycle later they are watching again. Owner's locked wording: "a loop must not look done and starting over — illusion/almost-complete ('oh wait') so it takes a while to realize it repeats."

### Iteration 1 — Seam mechanics
- Three seams must all close: visual (last frame ≈ first: composition, color, light), motion (direction + speed carry across the join), audio (phrase/bar state carries).
- Motion continuity beats pixel matching. A stalled rhythm reads as "stop" even if frames match.
- Something must be moving at ALL times, including across the seam. Motionless frames = stop = swipe.
- Length sweet spot 5–12s. Match cycle to a musical phrase (4 bars @ 120bpm = 8s).
- Join-hiders: match cut, motion wipe, ping-pong/reverse, occlusion reset, 360° rotation, Droste zoom, identical-subject swap.
- Never repeat frame 1 at the end: last frame is one normal step BEFORE frame 1, same step size. Duplicate frame = pause = swipe.

### Iteration 2 — Psychology: open loop + goal gradient
- Unfinished tasks stay active in mind (Zeigarnik); completed ones get filed away. Completion = permission to leave.
- Goal gradient: pull strengthens steeply as the finish nears; most motivation lives in the final sliver.
- Endowed progress: open already partly done (cascade already falling, some dominoes already down) — never open at zero/empty/rest.
- Structure: start ~30–50% done → accelerate → reach 90–95% (one domino left, visibly countable) → final step does NOT complete; it converts into the opening.
- Countable progress is key: viewer must be able to count remaining steps at any second. Abstract motion with no countable remainder = no almost-complete = fail. (This is exactly what Moth's replica lacked.)

### Iteration 3 — Satisfying / mesmerizing
- Satisfying = detect pattern → predict → prediction confirmed → completion reward, repeating every 2–5s as a micro-loop.
- Low cognitive load, high sensory reward: one material, one repeated motion, plain background, strong figure/ground contrast, tactile material (domino click, glossy tile, real shadow).
- Mesmerizing ≠ busy. Beauty = glossy material, soft light, smooth physics, one focal subject huge/full-height. Extra characters/props raise cognitive load and break fluency.

### Iteration 4 — Short-form retention
- Average percentage viewed >100% = looping; opening seconds get counted twice, so frame 1 must be the clearest image AND already in motion.
- Kill outro/celebration/held end pose. End mid-action, not on resolution.
- "Wait, what just happened?" at the seam spikes replay.
- A small second-pass detail noticed only on rewatch converts accidental repeat into deliberate rewatch.

### Iteration 5 — Animation craft + audio
- Anticipation → fast action → follow-through/overshoot → settle that joins the start. Secondary motion still moving at the seam hides the join.
- Uneven timing = life. Hold the almost-complete beat longer; cross the seam fast.
- Audio: cut downbeat-to-downbeat, whole bars, 3–20ms crossfade, fold reverb tail over the start, NO fade-out, NO resolving sting (a resolving sting = done signal). Rising pitch ladder per domino click sonifies the goal gradient; the seam click is the next step in the ladder, not an audible restart.
- Audition the loop 10× in a row; if the seam is noticed by repeat 3–4, redo.

### Iteration 6 — Exact examples Moth studied (watch these yourself; do not trust Moth's summaries)
1. **Falling Dominoes — Fredric Furstenbach** via Memorables seamless-loop archive: https://memorabl.es/inspiration/loop-animation — 15 frames; nobody stands a domino back up; each tips further and moves over one place, so the next identical tile stands where it stood. KEY: identical subjects = swap seam; rainbow/different tiles break it.
2. **Infinite Scroll — Philip Nordström** (same archive) — zoom restarts every 0.75s inside a ~7s loop; new subject enters tiny. KEY: short inner loop inside longer outer loop; bring the next one in tiny.
3. **Layers — Oelhan** (same archive) — new head slips in at the back while eyes in front hold attention. KEY: hide the reset where nobody looks.
4. **Bouncing Grok Bots** (same archive) — character changes 9 times, never midair, always at the bounce where direction must reverse. KEY: swap on impact/bounce.
5. **Domino Return / perfect-loop reels**: https://www.facebook.com/reel/1459116522467987/ and 194-domino spiral https://www.instagram.com/reel/Df2e5xyqvVv/ — fall then rise/rewind ping-pong; clicking accelerates.
6. **Droste / infinite zoom**: https://www.raster.art/token/tezos/KT1EfsNuqwLAWDd3o4pvfUx1CAh5GMdTrRvr/212915 and https://glslop.com/shader/u4q2ujd1 — zoom exactly one self-similar level per cycle = mathematically seamless.
7. **Penrose Stair Reveal**: https://www.aicssanimations.com/directory/Motion-Prompts/penrose-stair-reveal — ball hops every 0.28s with squash, crosses the join invisibly; trick is drawing the subject twice, one lap apart, at the break, with an orthographic camera.
8. **Loop.illusion Droste city/room/painting**: https://www.facebook.com/reel/29526781807005952/ — zoom into painting becomes next scene; "It already restarted."
9. Seamless-loop engineering: https://domer.io/blog/seamless-video-loops-instagram-stories-reels — velocity/direction match, inherently cyclical motion, 4–8 frame cross-dissolve only as absorb, ping-pong as fallback.

### Rules Moth derived (test these; correct any that are wrong, with evidence)
- Count subjects first. Many identical → next one steps in (domino). One only → give it a reason to return (bounce, settle). Different-colored units cannot swap invisibly.
- Inner + outer loop: 0.75–2s micro-loop inside a 6–8s cycle delays seam detection.
- Hide the reset: tiny-in, slip-in-back, swap-on-bounce, occlusion — never reset in the center of attention.
- Last frame one step BEFORE first, same step size.
- Speed match across the seam matters more than pixel match.
- True geometry or don't: Penrose/Droste/swap math must be exact (scale factor, lap offset, one-place shift), not vibes.
- Seam object must be physical: picture attached to domino and falling with it, portal visible, hole in the scene not in a character.

### The 12 recipes Moth wrote (context; you are building the domino one)
1. Countable Countdown to One (master recipe) 2. Droste Gap Dive 3. Attached-Picture Domino (owner spec above) 4. Size-Swap Portal 5. Rotation Flip 6. Ping-Pong Satisfying 7. Occlusion Reset 8. Endowed-Progress Stack 9. Almost-Bite/Almost-Catch 10. Fill-to-One-Hole 11. Transformation Cycle 12. Beat-Locked Mesmerizing pure-object.

### Hard gates before showing the owner
1. Frame 1: already in motion, already partly done, goal + remaining count visible, huge subject full-height. First two seconds are the most important part of the video — frame 1 is never empty, static, or "nothing."
2. Progress countable + accelerating; click intervals shrink, pitch rises.
3. A 90–95% almost-complete moment exists and is held a beat — screenshot it; if you can't point to it, kill the build.
4. Final step transforms into opening; completed/celebration/empty-reset state NEVER shown.
5. Motion across seam: direction + speed continuous; last frame one step before first; no repeated frame 1; no stall longer than 2 frames.
6. Seam object physical and attached (picture falls with domino; swap tile identical in size/color/light).
7. Audio: no resolving sting/fade; ladder/phrase wraps; soft, non-annoying; audible on a phone speaker (midrange, not sub-bass); measure mean/peak dB, no clipping.
8. Muted 2-second test: one object, one goal, what's left to do is obvious.
9. Watch 5 cycles: if you can say where it restarts by cycle 2, the seam failed. "Oh wait, it's repeating" at cycle 2–3 is the pass.
10. Quality: real set/materials, grounded, contact shadows, weight and physics, no floating, no card-like flat tiles.

### Research sources Moth used (verify or supersede)
- https://domer.io/blog/instagram-reel-loop-tutorial
- https://domer.io/blog/seamless-looping-ai-videos-instagram-reels
- https://domer.io/blog/seamless-loop-video-tiktok-reels-ai-workflow
- https://slidycreator.com/blog/what-is-looping-video/
- https://shortsfire.com/blog/how-to-push-average-view-duration-above-100
- https://yiha.ai/blogs/how-to-make-a-short-video-loop-for-tiktok-and-reels
- https://thundermotivation.com/blogs/news/zeigarnik-effect-explained-netflix-cliffhangers
- https://jiaweing.com/blog/the-zeigarnik-effect
- https://destbreso.com/blog/bcs-the-tyranny-of-87-percent
- https://productdesignpsychology.com/19-fake-progress-is-real-motivation/
- https://datafield.dev/why-they-watch/part-05/chapter-28/
- https://www.thewhyweproject.com/articles/why-are-oddly-satisfying-videos-so-satisfying
- https://scienceinsights.org/what-is-the-droste-effect-the-recursive-image-explained/
- https://flipanimation.app/guides/looping-animation/
- https://beatsync-psi.vercel.app/guides/loop-music-seamlessly
- https://www.trendo.studio/blog/how-to-read-a-youtube-retention-graph/
- https://visteria.app/guides/youtube-shorts-retention-swiped-away

## Research first — figure it out yourself

Do not start coding from the description or Moth's research alone. Watch the exact examples above (download GIFs/clips, extract frames, contact-sheet them, measure frame counts, timings, and where the seam hides). Find additional exact domino/swap-loop examples of your own. For each example, note: where is the 90–95% almost-complete moment, how does the final step transform into the opening, what is moving across the seam, how long is the cycle, what does the sound do. Replicate mechanisms, never copy characters/dialogue/songs/footage. Save notes with source links as RESEARCH.md in the deliverable folder. If research shows Moth's staging or rules are wrong, change the staging and explain the evidence — outcome beats the guess. Explicitly state, in RESEARCH.md, which of Moth's rules held up and which did not.

## Tools to use (use these; add better ones if you have them)

You choose the stack — JavaScript, Python, Three.js, Canvas, WebGL, Blender, ffmpeg, whatever gives the best beauty, physics, and seam. No stack is disqualified; best loop wins over technology. But the workflow must include these tool categories, and your HOW-IT-WORKS.md must name the exact tools and commands you used:

1. **Example capture/inspection:** yt-dlp or direct download for reference clips/GIFs; ffmpeg frame extraction (`ffmpeg -i ref.mp4 -vf fps=10 frame_%04d.png`) and contact sheets (`ffmpeg -i ref.mp4 -vf "fps=2,scale=270:480,tile=5x4" sheet.jpg`) so you measure the reference instead of eyeballing it. ImageMagick (`montage`, `convert`) or Pillow for frame grids and diffs.
2. **Build/render:** your choice of — Python + Pillow/NumPy (cached sprites, parallel chunk render), JavaScript Canvas 2D / WebGL / Three.js with a headless render (Playwright/Chromium screenshots or canvas.captureStream), or Blender (rigid-body domino physics, real materials/shadows) if that gives the weight and gloss flat rendering cannot. Dominoes must have thickness, bevel, gloss, contact shadows, and a surface they stand/fall on. If physics is simulated, say so and show the sim settings; if keyframed, show the easing curves.
3. **Seam verification (mandatory, scripted — not vibes):**
   - Extract first frame, last frame, and the frame one step before first; compute a pixel diff (Pillow/NumPy or ImageMagick `compare -metric RMSE`) and report the numbers.
   - Build a seam strip: last 10 frames + first 10 frames tiled in order, so the join can be inspected frame by frame.
   - Build a 5-cycle test file (the loop concatenated 5× with ffmpeg concat) and watch/report where the restart becomes noticeable.
   - Motion check: confirm something moves in every frame pair across the seam (frame-diff nonzero, direction consistent); report any stall.
4. **Audio:** generate clicks/foley programmatically (Python/NumPy synthesis or ffmpeg `aevalsrc`/`sine` + envelopes) or record/sample-free synthesis; rising pitch ladder mapped to domino index; wrap the phrase downbeat-to-downbeat with a short crossfade; verify with ffmpeg `volumedetect` / `loudnorm` stats and report mean/peak dB. No resolving sting, no fade-out.
5. **Encode/probe:** ffmpeg H.264, yuv420p, faststart; master 1080×1920 true 60fps (verify with ffprobe `r_frame_rate` and frame count ÷ duration — a 30fps file in a 60fps container is a fail); preview 540×960. Report ffprobe output in SEAM-CHECK.md.
6. **Code storage:** builder code in the deliverable folder (`.py` or `.js`/`.mjs` + any assets), paired same-name `.md` explaining beats, seam math, sound plan, and exact rerender command. Code must rerender the exact delivered video from a clean checkout.

## The teaching deliverable (this is the point of the task)

`HOW-IT-WORKS.md` in the deliverable folder, written for Moth, containing:
1. **Diagnosis:** why Moth's replica failed, defect by defect, mapped to the mechanism it violated. Be specific and mechanical (angles, timings, counts, frame numbers), not "quality was low."
2. **The mechanism, step by step:** the exact cycle math — domino count, spacing, tip timing/easing, how the pattern advances one place, where the identical swap hides, what the last frame contains vs. the first, how the almost-complete beat is staged and held, how the audio ladder wraps.
3. **Frame map:** a table of key timestamps (frame 1, each click, 90–95% beat, seam crossing) with what is on screen and what is moving.
4. **Reusable checklist:** the gates you actually ran, as copy-pasteable checks Moth can apply to the next loop (brick wall, balloon, cheese, portal) without you.
5. **Tools + commands:** every tool, version-relevant flag, and command needed to reproduce, including the seam-verification scripts (include the scripts themselves in the folder).
6. **What to steal for other recipes:** which parts of this method transfer to Droste zoom, size-swap portal, ping-pong, and rotation loops, and which parts are domino-only.

## Quality / readability

Simple full-screen, full-height, short (5–10s target), mesmerizing beauty, max-effort detail. One place, one object/goal, understandable muted in 2 seconds, no burned English words anywhere (numbers/icons only), thumbnail no words. Pure-object: no characters needed for this one — the dominoes are the subject, huge in frame. Grounded on a real surface, contact shadows, weight, squash/settle on impact, anticipation before each tip, follow-through after each strike. No floating, no sliding, no teleporting, no flat card tiles.

## Sound

Soft, non-annoying, near-silence bed, domino clicks in the foreground, accelerating intervals, rising pitch ladder, phrase wraps downbeat-to-downbeat, NO resolving sting or fade-out that signals "done." Audible on a phone speaker (midrange, not sub-bass). Measure and report mean/peak dB; no clipping.

## Deliverables (exact)

Repo: **bparlette/Hawk3**, branch **main**. Folder: `tasking/neon-domino-loop-show-how-2026-12-23/deliverables/`

Files:
- `master.mp4` — 1080×1920, true 60fps probed, H.264
- `preview540.mp4` — 540×960
- `thumbnail.png` — 1080×1920, no words, literal best moment, dominoes huge
- `contact-sheet.jpg` — frames across the whole cycle including the seam
- `seam-strip.jpg` — last 10 frames + first 10 frames in order
- `loop-5x.mp4` — the loop concatenated 5× for seam judgment
- `RESEARCH.md` — examples watched, measurements, source links, which of Moth's rules held
- `HOW-IT-WORKS.md` — the teaching document specified above
- `SEAM-CHECK.md` — first-vs-last frame diff numbers, 90–95% frame timestamp + screenshot reference, motion-across-seam result, 5-cycle watch result, ffprobe output, audio mean/peak dB
- Builder code + paired same-name `.md` + seam-verification scripts, rerenderable from clean checkout

Batch git: one commit/push for the whole deliverable, push to main, verify read-back byte sizes. Do NOT post/schedule/upload to YouTube. Previews only; the owner judges.

## Report format

Advice first: is this loop post-worthy or kill, and why. Then preview + thumbnail shown together. Then: which research example's mechanism you replicated (with link), the seam explanation in plain language, measured specs (duration, fps, resolution, audio levels), the diagnosis of Moth's failure in brief, and honest gaps. Never claim "fixed" or "max quality" from intention — only from the delivered file, personally viewed full-size. A visible anomaly is a stop-and-check, never a footnote.
