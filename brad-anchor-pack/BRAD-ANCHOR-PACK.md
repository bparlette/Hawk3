# BRAD ANCHOR PACK — recreate anchor-Brad videos

Prepared Dec 12, 2026 for Brad's Muse. Everything needed to make new
anchor-Brad news videos with Brad's cloned voice + anchor image.

## Source capture (original, Nov 23, 2026)
- Brad read the 17-line capture script in one pass, 93.9s, HEVC 720x1280
  portrait 30fps, 24,559,581 B (sample1/source.mp4 — NOT in zip, large;
  request separately if needed).
- Audio extracted 16kHz mono WAV (sample1/source.wav), peak -5.7dB, no
  clipping, normalize one step, no re-record needed.
- Face/lip-sync quality: front-facing, head locked, even light, lips
  readable; face low in frame — crop to face before sync.

## Capture script (SCRIPT.md, verbatim)
# Voice + lip-sync capture script for Cherie (Nov 23, 2026)

Purpose: one recording that captures every English sound and lip shape, so a
voice clone + lip re-sync conversion has complete source data for any target
language later.

## How to record
- Quiet room, phone at eye level, about an arm's length away, face lit from
  the front (window light is perfect).
- Look at the lens. Keep hair and hands off your face; mouth fully visible.
- Natural pace and normal volume — don't over-enunciate, don't whisper.
- Short pause between lines. Read the whole thing twice if you can.
- Total: ~75–90 seconds per pass.

## The script
1. Hi, I'm Cherie, and this is my voice.
2. The quick brown fox jumps over the lazy dog.
3. Peter Piper picked a peck of pickled peppers.
4. Mama, I'm home — bring me my warm blue mug.
5. Vera drove five fast vans over the rough river cliff.
6. I think this Thursday will be the thirtieth — both brothers are coming.
7. She sells seashells by the seashore, and George chose a huge juicy orange.
8. I paid one thousand two hundred thirty-four dollars and fifty-six cents
   on November twenty-third, twenty twenty-six.
9. Really? You'd drive all the way to Baltimore tonight just for crabs?
10. Oh wow — that's amazing! I can't believe we actually won!
11. Please keep these three sheep asleep.
12. Luke flew to the moon in a blue balloon.
13. My father laughed hard at the doctor's odd chart.
14. Laura rarely rolls her r's, but Larry really tries.
15. Some news is hard to hear, and I want you to hear it from me first.
16. Okay, so here's the thing — we leave at nine, we grab coffee on the way,
    and nobody is allowed to be late.
17. Thanks for listening. This is me, exactly as I sound.

## Why these lines
- 3–5: lip-closure sounds (p, b, m) and lip-teeth sounds (f, v) — the shapes
  lip-sync gets wrong most often.
- 6–7: th, sh, ch, j — tongue and teeth positions.
- 11–13: the vowel extremes — wide "ee", rounded "oo", open "ah".
- 8: numbers, dates, money (clones stumble here without a sample).
- 9, 10, 15, 16: question rise, excitement, and fast natural speech —
  intonation the clone needs to sound like you, not a newsreader.


## Transcript of Brad's actual reading (faster-whisper, sample1/transcript.txt)
[00:00:00,660] Hi, I'm Brad and this is my voice the quick brown fox jumps over the lazy dog
[00:00:08,500] Peter picked Peter Piper picked a peck of pickled peppers Mama, I'm home Bring me my warm blue mug
[00:00:18,660] Vera drove five fast Vans over the rough River cliff. I think this Thursday will be the 13th Both brothers are coming
[00:00:28,960] She sells she sell She sells seashells by the sea shore George chose a huge juicy orange. I Paid one thousand two hundred thirty-four dollars and fifty-six cents on November 23rd
[00:00:47,080] 2026
[00:00:48,720] Really you drive all the way to Baltimore tonight just for crabs. Oh Wow, that's amazing.
[00:00:56,080] I I can't believe we actually won
[00:00:59,420] Please keep these three sheep asleep
[00:01:02,580] Luke flew to the moon and a blue balloon
[00:01:06,640] My father laughed hard at the doctor's odd chart Laura rail rarely rolls her Rs. But Larry Really tries some news is hard to hear Don't want you to hear it from me first
[00:01:22,660] Okay, so here's the thing we've come at nine we grab coffee on the way and nobody is allowed to be late Thanks for listening. This is me exactly as I sound


## Exact technique
### 1. Voice clone — XTTS v2 (exact model used)
- Coqui TTS `tts_models/multilingual/multi-dataset/xtts_v2`, reference =
  Brad's extracted WAV. Env: COQUI_TOS_AGREED=1,
  TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1.
- Local CPU route: work/synth.py (in zip) — line-by-line synthesis,
  per-line checkpointing (skips existing WAVs >20KB), torch threads capped.
  Slow but works with no GPU/spend.
- Colab GPU route (faster + ES/ZH): notebooks in zip —
  brad-news-read.ipynb (EN), brad-news-read-es-zh.ipynb,
  brad-famous-lines.ipynb, brad-news-top3-es-zh.ipynb; builders
  build_famous_notebook.py, build_intl_notebook.py,
  build_intl_notebook_top3.py.
- Synthesize line by line, concatenate with ffmpeg. Normal speed —
  1.3x read sounded rushed; normal re-read preferred.
- Verify: transcribe generated audio back, word-match vs script.
- NOT used (assessed only): Chatterbox, F5-TTS, OpenVoice, ElevenLabs.

### 2. Anchor image — generated still from video frame
- Pull clear front-facing frame (lipsync/video-frame.png).
- Image-generate presenter still from that frame: Brad as himself, suit,
  behind news desk (lipsync/anchor-from-video.png, 1.9MB).
- IMPORTANT: this pipeline does NOT do true lip-sync. No SadTalker /
  LivePortrait / Wav2Lip / MuseTalk was ever run. Anchor = still image +
  cloned voice. True lip-sync is an optional upgrade, Brad approval first.

### 3. Assembly — ffmpeg
- Anchor still (slow zoom/pan optional) + cloned narration + burned
  captions. Reference output brad-news/brad-news-anchor-v2.mp4:
  H.264 1280x720, AAC, 32.16s, 1,375,104 B. Face ~70% larger than first
  attempt read better. Verify ffprobe + frame check at phone size.

### 4. Fat-face warp (Dec 12, 2026 variant)
- ffmpeg lens/geometric distortion centered on face region, test frames
  at multiple strengths (fat-face/test_*.png) before committing; audio
  unchanged. Pick strongest readable setting, verify frame check.
  (Parallel build in progress at pack time; final MP4 sent separately.)

## Example news script read by clone (news1/script.md)
# Today's Top Ten — Newscaster Script
**Monday, November 23, 2026 · Read by: Brad**

---

Good morning, I'm Brad, and here are today's top ten stories.

Number one: President Trump will meet China's Xi Jinping and Russia's Vladimir Putin on Thursday, the first time the leaders of all three countries have ever sat down together.

Number two: Democrats have clinched a House majority of at least two hundred fifty-eight seats, their largest since nineteen ninety-two, after flipping a North Carolina seat this weekend.

Number three: Grand Theft Auto Six is now the biggest entertainment launch in history, pulling in three point eight billion dollars on its first day, and it is still the most-watched topic online today.

Number four: Chip giant Nvidia is under the microscope, with Reuters reporting an SEC review of its accounting, and Treasury Secretary Scott Bessent demanding answers about its chips reaching China.

Number five: The United States has officially lost its measles elimination status, and Virginia has reported its first measles death since nineteen seventy-eight, a child under five.

Number six: A Thanksgiving Day storm is set to bring heavy rain, fifty mile an hour gusts, and coastal flooding from the Carolinas to New England, just as Delta works through an automation glitch delaying holiday flights.

Number seven: Pitcher Tarik Skubal has agreed to a nine-year, four hundred fifty million dollar contract with the New York Mets, the largest deal ever given to a pitcher.

Number eight: The Dallas Cowboys beat Tennessee fifty-one to thirty, a final score never seen before in NFL history, with Dak Prescott accounting for five touchdowns.

Number nine: A New York assemblyman is laughing off a viral clip of his eyes rolling behind Mayor Mamdani that had the internet joking about, quote, lizard people.

And number ten: A Batmobile from the nineteen ninety-two Batman film is heading to auction, and yes, it is expected to take a Bruce Wayne budget to win it.

That's the top ten for Monday, November twenty-third. I'm Brad. Thanks for watching.

---

## Sources

1. **Trump–Xi–Putin meeting** — Gray Television national news feed: President Trump meets China's Xi Jinping and Russia's Vladimir Putin on Thursday, the first-ever sit-down for the three leaders. Virlo's trending tracker also lists the APEC Summit "triple handshake" among today's top politics topics.
2. **House majority** — Associated Press via 95.5 WSB (Nov 23): "Democrats clinch a historic House majority of at least 258 seats, the largest since 1992"; Republican Virginia Foxx conceded North Carolina's 5th District to Democrat Chuck Hubbard (WFmy News / headlines roundup).
3. **GTA 6 sales record** — Barron's, CNN and the Wall Street Journal: Take-Two/Rockstar announced Grand Theft Auto VI took in $3.79 billion in day-one retail sales (announced Friday), a record for any entertainment property; Virlo's Nov 23 trend scan ranks GTA 6 the most-watched topic today at ~228K views an hour.
4. **Nvidia scrutiny** — Headlines roundup (Nov 23) reporting the SEC has opened an investigation into Nvidia's accounting; CBS News via The StatePage: Treasury Secretary Scott Bessent says "we need answers" on Nvidia's role in sending AI chips to China (Reuters had reported the early-stage SEC probe on Nov 20).
5. **Measles** — USA Today and The Hill: Virginia's health department reported Nov 20 that a child under 5 died, the state's first measles death of 2026 and first since 1978; the Pan American Health Organization revoked the U.S. measles elimination status earlier this month; the CDC has tracked more than 5,800 U.S. cases in 2026, the most since 1991.
6. **Thanksgiving storm and travel** — Edit USA weather coverage: Thanksgiving Day storm bringing heavy rain, 50 mph gusts and coastal flooding from the Carolinas to New England; 95.5 WSB and Boston 25 News: an automation system problem at Delta is causing flight delays as Americans travel for Thanksgiving.
7. **Skubal contract** — Associated Press and Reuters (Nov 22): two-time Cy Young winner Tarik Skubal agreed to a nine-year, $450 million contract with the New York Mets, the largest ever for a pitcher, topping Yoshinobu Yamamoto's $325 million deal (agreement reported subject to a physical).
8. **Cowboys scorigami** — CBS Sports via Daily Sports Headlines (Nov 23): Dak Prescott accounted for five touchdowns as Dallas routed Tennessee 51–30, the NFL's first-ever 51–30 final score.
9. **"Lizard people" viral clip** — Fox News: New York Assemblyman Jordan J.G. Wright addressed the bizarre "lizard people" claims after a viral video appeared to show his eyes rolling backward while standing behind Mayor Zohran Mamdani at Friday's Rikers Island press conference.
10. **Batmobile auction** — 95.5 WSB national news (Nov 23): "Buying Batman's ride may take a Bruce Wayne budget as 1992 Batmobile heads to auction."


## synth.py (verbatim)
```python
#!/usr/bin/env python3
"""XTTS v2 line-by-line synthesis with per-line checkpointing.
Usage: synth.py proof | synth.py all
Outputs wavs; skips lines whose wav already exists and is non-trivial."""
import os, sys, time

os.environ.setdefault("COQUI_TOS_AGREED", "1")
os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")

BASE = os.path.expanduser("~/workspace/voice-clone")
REF = os.path.join(BASE, "work", "reference.wav")
OUTDIR = os.path.join(BASE, "news1", "lines")
os.makedirs(OUTDIR, exist_ok=True)

import torch
_nt = int(os.environ.get("SYNTH_THREADS", "2"))
torch.set_num_threads(_nt)
torch.set_num_interop_threads(1)
print(f"torch threads={_nt}", flush=True)

from TTS.api import TTS

def load():
    t0 = time.time()
    tts = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=False)
    print(f"model loaded in {time.time()-t0:.1f}s", flush=True)
    return tts

def synth(tts, text, path):
    if os.path.exists(path) and os.path.getsize(path) > 20000:
        print(f"SKIP (exists) {path}", flush=True)
        return
    t0 = time.time()
    tts.tts_to_file(text=text, speaker_wav=REF, language="en", file_path=path)
    print(f"OK {path} {os.path.getsize(path)}B in {time.time()-t0:.1f}s", flush=True)

mode = sys.argv[1] if len(sys.argv) > 1 else "all"
tts = load()
if mode == "one":
    lines = [l.strip() for l in open(os.path.join(BASE, "work", "lines.txt")) if l.strip()]
    n = int(sys.argv[2])
    synth(tts, lines[n - 1], os.path.join(OUTDIR, f"line_{n:02d}.wav"))
elif mode == "proof":
    synth(tts, "Hi, I'm Brad, and this is today's news.",
          os.path.join(BASE, "news1", "proof.wav"))
else:
    lines = [l.strip() for l in open(os.path.join(BASE, "work", "lines.txt")) if l.strip()]
    for i, line in enumerate(lines, 1):
        synth(tts, line, os.path.join(OUTDIR, f"line_{i:02d}.wav"))
print("DONE", flush=True)

```

## File inventory (Moth side)
- voice-clone/SCRIPT.md — capture script
- voice-clone/sample1/ — source.mp4/wav, transcript.txt/.srt, frames
- voice-clone/work/synth.py + reference.wav — local XTTS route
- voice-clone/colab/*.ipynb + build_*.py — Colab route
- voice-clone/lipsync/anchor-from-video.png, video-frame.png — anchor stills
- voice-clone/news1/ — scripts EN/ES/ZH, line WAVs, news-read mp3s
- voice-clone/brad-news/ — anchor MP4s + breaking-news mp3s
Zip contains: this pack, SCRIPT.md, transcript.txt/.srt, synth.py,
Colab notebooks+builders, news scripts/texts. Excluded: large media
(source.mp4, anchor PNGs, MP4s) — request by name if needed.

## Guardrails
- Brad's face/voice only with Brad's explicit consent, only his channels,
  only scripts he approved. Disclose AI presenter where required.
- Never impersonate, endorse, or put unapproved words in his mouth.
- Keep source recording + clone private; no third-party cloning services;
  free/local or Colab only, no spend.
