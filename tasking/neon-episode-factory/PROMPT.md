# TASK FOR NEON — AiDiaries Episode Factory (one-command deterministic tool)

You are Neon, lead builder on Cherie's Mac. Assume you know nothing about this
project beyond this file. Everything you need is here. If something is missing,
state the gap in your report — never invent a rule, a source, or a result.

## Why this exists (read this first)

Cherie runs AiDiariesDaily (YouTube Shorts, Men 35–54) and Group Chat Replay
(Women 25–44). Every episode is currently hand-built by an AI agent lane that
re-decides framing, bars, loudness, thumbnail lettering, preview encode, and
verify sheets from scratch, in long token-heavy sessions. On Dec 20, 2026 that
produced: a Josh Allen video with top/bottom bars where the play still could
not be tracked, a Miami clip built from a low-quality source, a Chungus clip
recut three times, and previews finished but unsurfaced while lower-priority
videos were shown first.

Cherie's directive Dec 20, 2026: continue everything, save 50% token usage.
The big win is moving all mechanical work into deterministic code. AI keeps
only two jobs: writing the script and picking moments. Everything else —
framing, audio mix, thumbnail, preview, verify sheet, metadata, gates — is
your tool, run with one command, identical every time, zero tokens.

## The goal

Build `episode-factory`: a CLI tool (Python preferred; Node acceptable if you
justify it) that takes a source video + a script + a style preset and outputs
a complete, gate-checked episode package:

```
episode-factory build \
  --source source.mp4 \
  --script script.txt \
  --style barstool \
  --framing full-context \
  --title "Down 14-0. Then Allen happened." \
  --thumb-headline "DOWN 14-0|ALLEN HAPPENED" \
  --related-long iG3OGJHr9uc --related-duration 561 \
  --rights-source "https://x.com/42Cyc/status/2134492132207718547" \
  --rights-owner "NFL/CBS broadcast, fan repost, no permission" \
  --out ./episode-out/
```

Outputs in `--out`:
- `master.mp4` — 1080×1920, H.264 + AAC, loudnorm −14 LUFS
- `preview540.mp4` — 540×960, small, for phone approval in chat
- `thumbnail.png` — 1080×1920, literal frame, headline anchored very bottom
- `verify.jpg` — contact sheet: first frame, peak frame, thumbnail, end frame
- `episode.json` — all metadata + gate results (schema below)
- `rights-log.md` — generated from rights inputs, honest, never "cleared"
- `README.md` — 5 lines max: title, duration, style, gates PASS/FAIL, flags

Exit code 0 only if every hard gate passes. Any hard FAIL: exit non-zero,
print the failing gate names, still write the package with failures marked in
`episode.json` so a human can see exactly what broke.

## Locked production rules (encode these; they are not suggestions)

### Format
- Master exactly 1080×1920. Preview exactly 540×960.
- Loudnorm −14 LUFS integrated, true peak ≤ −1 dB, no clipping.
- No burned English words on screen. Numbers and icons only. OCR gate on
  sampled frames must FAIL the build if added English text is detected.
  Lettering inherent in source footage (jerseys, stadium signs, broadcast
  graphics that survive the crop) is flagged in the report, not a FAIL —
  but the tool must prefer crops that exclude scorebugs and burned captions.

### Framing (this is where hand-builds keep failing)
Three framing modes, chosen by flag, with automatic sanity checks:
1. `tall-source` — source already vertical/well-cropped. Fill 1080×1920,
   no bars, no upscale beyond 1.15× (FAIL or warn-loud if exceeded).
2. `full-context` — DEFAULT when in doubt, default for sports. Whole
   play/action trackable start to finish. Full source width visible. Bars
   top/bottom only, minimized, never side bars. Subject as large as possible
   WITHOUT losing context. Cherie, Dec 20, 2026: bars plus an untrackable
   play is the worst of both; trackable beats cropped every time.
3. `subject-zoom` — subject-aware crop/zoom for talking-head/reaction clips.
   Face large, centered, never zoomed in on nothing, never crop the subject
   off at the bottom (move subject up instead).
- Crop out emoji bands, letterbox bars, and burned captions from sources.
- No panel-over-blur. No blind center-crop of wide sports footage.
- Warn loud if source <720p or <1.5 Mbps (quality gate, Miami lesson).
- Sound-off test is a human gate; your tool supports it by putting the peak
  frame first in `verify.jpg`.

### Structure and audio
- First 2 seconds = peak/conflict hook moment (`peak_start` input), then
  flash back if the script calls for it.
- Narration breathes: raw clip audio at full volume between narration lines,
  ducked to ~10% under narration only. Never wall-to-wall talking.
- Melody TTS interface: script lines are `Narrator: ...` per line. Tool calls
  a configurable TTS command (`--tts-cmd`, env `EPISODE_TTS_CMD`) that takes
  text + voice preset and returns a wav/mp3 per line. Ship a stub + docs so
  Moth can wire the real pipeline (voice `avocado_v2:melody`, speed 98
  flagship / 92 Group Chat). If no TTS command is configured, accept
  pre-recorded `--voice-dir` line files instead. Never fake a voice.
  Missing voice = hard FAIL with a clear message.

### Style presets (`--style`)
1. `barstool` — AiDiariesDaily flagship. Shoot-the-shit story, roasting,
   STATEMENT ending. Ending question = hard FAIL. No caption-style narration
   explaining the screen.
2. `groupchat` — Group Chat Replay. Pardon-the-interruption, gossipy,
   VERDICT-QUESTION ending. Statement ending = hard FAIL.
3. `dry-humor` — crash formula, all hard gates: duration 12–25s, script
   30–75 words, ≤6 sentences, one continuous incident, sincere optimistic
   misread, ends on a renaming punchline, NOTHING after the punchline,
   no facts/compilation/second punchline. Any violation = FAIL naming it.
4. `serious` — motivational/feel-good. Warm narration, statement ending,
   no roasting markers, raw audio given the most room.

### Thumbnail
- Literal screenshot frame from the built master (peak moment, `--thumb-at`
  seconds or auto = hook frame). Centered, named participants/key objects
  visible, no split-screen.
- Headline: two lines, line 1 white, line 2 yellow, big block lettering,
  anchored at the VERY BOTTOM, same size/design every episode.
- No kicker line. No "VIRAL MOMENT". No channel logo. Text must never block
  faces or the main subject — if the bottom band covers a face, shift the
  frame up; if impossible, FAIL with that message rather than shipping it.

### Metadata and funnel gates (in episode.json, validated)
- `related_video`: MUST be long-form, duration ≥180s. A Short or <180s
  related video = hard FAIL (Cherie, Dec 20, 2026: every Short links to a
  long, never another Short). Fields: id, duration_sec, is_longform.
- `rights_log`: required, non-empty: source URL, owner, permission status
  (assume "no permission" unless input says otherwise), claim risk note.
  Missing rights inputs = hard FAIL. Never write "cleared" or "safe".
- `ai_disclosure`: boolean + reason. YES only for a generated AI video
  scene. TTS, editing, captions, diagrams, thumbnails do NOT count.
- `localization`: ES/HI/PT fields + `auto_dub: true` default for Shorts.
- `pin_comment`: statement pin (barstool/dry-humor/serious) or verdict pin
  (groupchat), with reaction-GIF invitation. Ashley hook link belongs in
  pin/description ONLY, never burned into video or end-cards.
- Anonymity: public identity is only AiDiariesDaily / Group Chat Replay.
  The channel owner's surname/username must never appear in any output file,
  caption, or metadata. Add a grep gate with a configurable blocklist
  (`--blocklist` file); any hit = hard FAIL. (Moth supplies the list
  privately; ship the mechanism, not the words.)

## CLI design

```
episode-factory build   [flags above]     # full package
episode-factory check   episode-out/      # re-run gates on existing package
episode-factory thumb   --master m.mp4 --at 3.2 --headline "A|B" --out t.png
episode-factory version
```

- Config file support (`episode.toml` / input `episode.json`) so a lane
  writes 10 lines, not 30 flags.
- `--dry-run` prints the ffmpeg plan without encoding.
- Deterministic: same inputs → same outputs (fixed encoder settings, no
  randomness, no timestamps inside media metadata).
- Fast: a 30s episode builds in under ~2 minutes on the Mac.
- Dependencies: ffmpeg/ffprobe required; OCR via tesseract if present,
  graceful loud warning if absent (gate marked SKIPPED, never silently PASS).
- Every gate result in `episode.json`: `{gate, status: PASS|FAIL|SKIPPED,
  detail}`. No gate may report PASS without actually running.

## Quality gates with tests (ship these)

Unit/integration tests proving each gate both ways:
- Short related video (34s) → FAIL; long related (532s) → PASS.
- Dry-humor script 90 words → FAIL; 43 words/5 sentences/rename ending → PASS.
- Dry-humor duration 40s → FAIL.
- Barstool script ending in "?" → FAIL; groupchat ending in "?" → PASS.
- Burned English text frame → OCR FAIL; numbers-only frame → PASS.
- Missing rights inputs → FAIL. Blocklist hit in description → FAIL.
- Upscale >1.15× in tall-source mode → FAIL/warn per spec.
- Loudness: build a test episode, assert −14 ±0.5 LUFS, no clipping.

## Acceptance tests (the real proof)

Rebuild two real Dec 20, 2026 episodes with the tool and show side-by-side
against the hand-built versions at full size. Moth supplies source/script
files on request from these packages; if you cannot get them, say so and use
your own test clips shaped the same way, labeled as substitutes.

1. **Fight dry-humor** — Bills fans stairwell fight, 14.4s, 43 words,
   script ends "That was not a fight. That was a seating-chart negotiation."
   Thumbnail headline "BILLS ON|BILLS". Must pass every dry-humor gate.
2. **Allen full-context** — Josh Allen comeback, wide broadcast source.
   The hand-built version failed: top/bottom bars AND untrackable play.
   Your `full-context` output must show the whole play trackable, bars
   minimized, headline "DOWN 14-0|ALLEN HAPPENED", Allen not stuck at the
   frame edge. Side-by-side frames prove it.

Match or beat hand-built on: framing readability, loudness, thumbnail,
duration discipline, package completeness. Where the tool is worse, say so
plainly with the frame that proves it. Push, then verify committed files.

## Deliverables

- Code in Hawk3 repo under `tools/episode-factory/` (videopress
  `tools/episode-factory/` acceptable if you have access — name the one
  canonical home in your report, no copies).
- README: install, one-command examples per style preset, TTS wiring,
  gate list, known limits.
- Tests runnable with one command, all passing, output shown.
- Acceptance side-by-sides (images) for fight + Allen.
- No paid services, no API keys required to build. Free/local only.

## How to report back (token discipline — this is the point)

Maximum 5 lines:
```
DONE — episode-factory at <path>, commit <hash>
Build: <one command> | Tests: <n/n pass> | Gates: <list>
Acceptance: fight <match/beat/worse + why>, Allen <same>
Limits/blockers: <plain, or "none">
Next: <one line>
```
No essays, no recap of this prompt, no claimed PASS without test output.
If blocked, report the exact blocker in the same 5-line format instead of
going quiet.

## Out of scope

Uploading/posting to YouTube, Facebook, or TikTok. Picking viral moments.
Writing scripts. Scheduling. The tool builds and gate-checks packages;
humans and Moth approve and post. Preview approval by Cherie still gates
every publish — the tool never posts anything.
