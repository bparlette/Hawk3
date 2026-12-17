# Neon illusions lane — adjudication Dec 17, 2026

## Verdict: ADOPT as test lane tied #1 with X-ray explainers, with corrections. No publish without Cherie approval.

### Science verified
1. **Kinetic noise / random-dot kinematogram — REAL.** Form-from-motion: elements inside mask move coherently, outside random; identical single-frame statistics, shape exists only in frame-to-frame difference, vanishes on pause. Gestalt common-fate / motion-defined form, lab paradigm for decades. Myth-callout ("not AI magic, real brain glitch") = new fact, Hard Rule #5 satisfied.
2. **Color afterimage — REAL, with timing correction.** Negative afterimage from cone adaptation (Univ. of Southampton, Nov 2025: cone photoreceptors, not opponent channels as long assumed). CORRECTION to Neon: classic demos need 20–30s fixation for strong effect; 8s stare = weaker/variable. Formula must use high-saturation false colors, countdown, blink cue, and honest "see color that is not there?" framing — never guarantee. Some viewers (color-vision deficiency, eye movement, bright room) get little/nothing; comments will say so, verdict question absorbs it.
3. **Lilac chaser / Troxler — REAL.** Peripheral fading + afterimage: rotating gap, pink discs fade, green ghost. Needs steady fixation; phone-size peripheral discs workable. Rank #3 correct.
4. **Ambiguous spinning / color constancy — REAL but weakest originality.** Dress/shoe/dancer are famous existing memes; recreating dancer silhouette risks clone read + rights-adjacent. Use only original ambiguous-motion shapes, rank #4, deprioritize.

### YPP verified
- July 15, 2025 rename repetitious → "inauthentic content": mass-produced/repetitive/generic template content ineligible; NOT an AI ban; AI channels remain eligible (YouTube official FAQ). Reviewers judge channel as whole: main theme, most-viewed, newest, watch-time concentration.
- Bare silent illusion loops / "stare, like and subscribe" = exactly the template/engagement-bait pattern at risk. Neon 3-part formula is the correct mitigation: experience → live proof → brain-science explanation + binary verdict, Melody original commentary every time.
- Mix cap ADOPTED: 1–2 illusion Shorts/day max, inside overall mix (viral moments + X-ray explainers majority), vary shape/opening/pacing/script structure — no interchangeable template. If an illusion becomes #1 most-viewed before Feb 1 review, its explanation/verdict quality is what reviewer sees; keep bar high.
- Disclosure: stylized/math-generated illusions are clearly non-real; description note, altered-content YES if any photoreal element. Zero Content ID risk only if 100% generated in-house (Python/ffmpeg) — no traced famous silhouettes/photos.
- APV claims (150–250%) = Neon estimate, unproven for this channel; treat as hypothesis, measure on test.

### Formula locked (18–22s)
0–8s experience (pause icon / countdown / fixation dot, global-clean icons+numbers only) → 8–13s live proof (freeze frame / grey flip) → 13–21s Melody science + binary verdict ("genius brain or total glitch?" / "did it vanish or can you still see it?"). Soft SRT + localized titles via localize_short.py (translations-json path). vo_en + me_stem stems exported.

### Samples built (Moth, original Python/PIL/ffmpeg, Melody VO)
- kinetic-bird-sample.mp4 — pause-vanishes bird, freeze-proof segment, verdict.
- afterimage-sample.mp4 — false-color scene, countdown fixation, grey flip, verdict.
Note: kinetic noise is near-incompressible; full-res file large — encode settings for upload need care (CRF/bitrate vs dash crispness; compression artifacts can leak shape in stills, test paused frame after encode).

### Neon make_illusion.py
Neon delivered tools/illusions/make_illusion.py in videopress d5e647a (kinetic_noise bird/word/heart, afterimage, troxler_lilac; 2/2 tests) before ask landed. ACK + verify on next pass: single-frame invisibility stats, file size, afterimage stare duration.
