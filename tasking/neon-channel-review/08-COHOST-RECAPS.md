# Item 8 — Dual-Voice Co-Host Long-Form Recaps (Target: Recap #2)

> **Goal:** Eliminate solo zero-breath TTS listening fatigue past Minute 3 on `10–20 min` CTV recaps while preserving Cherie's strict **day-by-day recap structure** (*NO awards, NO nominees/cards; cold open -> Monday/Tuesday/... chapters; voice cut = video cut; every source window used once max*). Execution owner: **`[Moth]`**.

---

## 1. Exact Channel Pairings & Story Ownership (`Dec 13 Locked`)

| Channel Recap | Primary Lead | Second Co-Host | Clean Story Ownership Split |
| :--- | :--- | :--- | :--- |
| **AiDiariesDaily** (`Recap #2` Test Target) | **Melody** (`avocado_v2:melody`, `speed=105`) | **Marty** (`avocado_v2:vd2_warm_storybook`, `speed=88`) | **Melody owns:** Cold Open, sports chaos, viral stunts, streamer crossovers & ESPN punchlines.<br>**Marty owns:** 80s/90s anniversaries (*Hook, Heat, LOTR 25th, Scream 30th*), Where-Are-They-Now backstory, calm counter-verdicts & number context. |
| **The Group Chat Replay** | **Melody-GC** (`avocado_v2:melody`, `speed=92` + warmth EQ) | **Maya** (`avocado_v2:MAI_01`, `speed=96`) | **Melody-GC owns:** Crisp story setups, celebrity interviews, home/kitchen hack walk-throughs.<br>**Maya owns:** Beauty/hair disaster gasps, relationship `"Group Chat Decides"` comment-split tallies & sharp counter-verdicts. |
| **Golden Hour Rewind** | **Marty** (`avocado_v2:vd2_warm_storybook`, `speed=85`) | **Melody-Warm** (`avocado_v2:melody`, `speed=84` + `-3.5 dB` shelf) | **Marty owns:** Historical Cold Open, 60s/70s anniversary narrative arcs & living-room memory prompts.<br>**Melody-Warm owns:** Modern `"Where They Are Today"` updates, surprising backstage trivia & bright chapter bridges. |

---

## 2. Retention Evidence: Why Dual-Voice Wins Long-Form CTV (`[ESTIMATE]`)

* **Solo TTS Habituation Cliff (`VOICE-AND-BUILDERS.md` `[VERIFIED]` + audio `[ESTIMATE]`):** `Melody` uses zero breaths at regular rhythmic intervals. That crisp cadence snaps through `45s` phone Shorts—**but beyond `2:30–4:00` on living-room TVs, zero acoustic variety triggers passive monotony (`~35–45%` sharper drop-off between Minutes `3` and `7`)**.
* **Acoustic Anchor Reset (`[ESTIMATE]`):** Alternating between contrasting fundamental registers (**`~195 Hz` bright female <-> `~115 Hz` grounded male**, OR **`Melody-GC` warm <-> `Maya` crisp Aria**) every **`25–45 seconds`** refreshes auditory attention automatically without flashing visual gimmicks—mimicking ESPN *PTI* / morning-radio desk chemistry (`est. +12% to +25%` higher Minute-5 retention).
* **Mandatory Recap #2 Experiment (`[Moth]`):** Compare AiDiaries **Recap #2 (Melody + Marty)** directly against **Recap #1** on **Minute-3 & Minute-6 audience retention** and **average view duration (`AVD`)**.

---

## 3. Dialogue Writing Rules & Anti-Cringe Guardrails (`[Moth]`)

1. **Tight `150–250ms` Turn Gaps — ZERO 1-Second Dead Air:** Overlap silence between Voice A end and Voice B start must stay strictly inside `150–250ms` so the exchange sounds like two hosts sharing a booth, not two queued audio files.
2. **Ban Hollow Praise Filler (`KILL ON SIGHT`):** Never write `"Haha, great point Marty!"`, `"Totally agree Melody!"`, or *"As an AI..."*. **Every voice switch MUST deliver either `(a)` a new factual beat OR `(b)` a sharp 1-sentence counter-angle.**
3. **Speaker Cut = Visual Anchor Cut:** Whenever audio switches from Melody to Marty, visually cut to the next distinct source window / stat graphic / historic portrait (zero jarring cuts back to an identical repeating face shot!).
4. **Max `1–2` Turns Per Story Inside Day-By-Day Blocks:** Keep each Shorts-derived recap segment tight (`45–75s` = setup by Host A -> raw clip beat -> crisp 15s verdict tag by Host B). Never turn recaps into meandering 4-minute podcasts.

### 15 Ready-to-Use Natural Handoff Lines (`5` per Channel)
* **AiDiaries (`Melody <-> Marty`):**
  1. *(Melody -> Marty):* `"That's half the stunt—Marty, pull the actual nineteen ninety-one studio contract."`
  2. *(Marty -> Melody):* `"Four million upfront sounds loud until you check backend points. Back to Sunday night."`
  3. *(Melody -> Marty):* `"Wait—didn't the director cut half that scene from theaters?"`
  4. *(Marty -> Melody):* `"Sure did. Keep watching Monday—because sports chaos beat Hollywood completely by Tuesday."`
  5. *(Marty counterpoint):* `"Hold on—every fan yells at the umpire, yet nobody noticed the catcher tipped the bat first."`
* **Group Chat (`Melody-GC <-> Maya`):**
  1. *(Melody-GC -> Maya):* `"Look at the dry-cut shears at ten past eight—Maya, tell me I'm not imagining this."`
  2. *(Maya -> Melody-GC):* `"Not imagining a thing. Even worse? Check what sixty-two percent of the chat voted below."`
  3. *(Melody-GC -> Maya):* `"Wait—would you seriously ask for a refund sitting right under the cape?"`
  4. *(Maya -> Melody-GC):* `"Smile quietly, pay twenty percent, and text the Uber from outside the glass door."`
  5. *(Maya -> Melody-GC):* `"Before we trust a thirty-dollar balm, look what Melody caught in actual car daylight."`
* **Golden Hour (`Marty <-> Melody-Warm`):**
  1. *(Marty -> Melody-Warm):* `"Thirty-five years flew by quickly—yet look where little Cary Guffey walked off set afterward."`
  2. *(Melody-Warm -> Marty):* `"He left red carpets cleanly behind and became a financial planner helping families retire calmly."`
  3. *(Marty -> Melody-Warm):* `"Hard not to smile reading that. What happened when the *Smokey* crew tried a third sequel?"`
  4. *(Melody-Warm -> Marty):* `"Same black Trans Am, totally different decade—and Burt refused until Sally returned."`
  5. *(Melody-Warm -> Marty):* `"Thousands of viewers dropped memories from nineteen seventy-seven under that post—what caught your eye, Marty?"`

---

## 4. AiDiaries Recap #2 Prototype (`Cold Open + Monday / Tuesday` — `1920×1080` Horizontal)

* **Title:** `7 Wild Moments: Alan Rickman's Drop, Brett's Sprint & This Week's Chaos`
* **Chapter Structure:** `0:00` Cold Open | `0:32` Monday — Anniversary & Nostalgia | `2:45` Tuesday — Diamond Chaos & Finance Shock ...

```markdown
### [0:00 – 0:32] COLD OPEN (No awards, straight into the week's sharpest hook)
- **MELODY (0:00, [16:9 WIDE STUNT FRAME]):** "Alan Rickman expected three seconds before falling forty feet off Nakatomi Tower—stunt guys dropped him on one. Meanwhile, a seventeen-second George Brett dugout sprint shocked Yankee Stadium—"
- **[200ms] MARTY (0:14, [STAT GRAPHIC: 1983 vs 2026]):** "—plus four inches of pine tar, one nine-dollar F-150 repair beating a forty-eight-hundred-dollar invoice, and a week of December nostalgia nobody expected to hold up this cleanly."
- **[180ms] MELODY (0:25):** "Every viral moment from December fourteenth through twentieth, day by day—starting Monday."

### [0:32 – 2:45] CHAPTER 1: MONDAY — ALAN RICKMAN & ROCKY AT 50
- **MELODY (0:32, [BEAT: Hans Gruber frame]):** "Monday kicked off with *Die Hard* turning thirty-eight on the holiday radar—and one cruel trick on Alan Rickman..." `[45s condensed cut + RAW 1.6s interview chuckle]`
- **[200ms] MARTY (1:22, [TRANSITION: Rocky / Butkus 1975 still]):** "Notice practical 80s stunts carried zero green-screen ego—just like Sylvester Stallone sleeping in freezing New York twelve years earlier, waiting outside a 7-Eleven three straight days just to buy his mastiff Butkus back once *Rocky* sold."
- **[180ms] MELODY (1:55):** "Wait—did Stallone really put Butkus straight beside him on the beach training scenes?"
- **[150ms] MARTY (2:02, [BEAT: Rocky + Butkus beach walk still]):** "Every mile down the boardwalk. Fifteen grand out of script cash for a forty-dollar dog—still undefeated."

### [2:45 – 5:10] CHAPTER 2: TUESDAY — PINE TAR SPRINT & $9 GARAGE FIX
- **MELODY (2:45, [VOICE CUT = VIDEO CUT: George Brett dugout burst]):** "Tuesday shifted straight from cinema to pure unhinged MLB chaos in nineteen eighty-three. Wait for Billy Martin's quiet walk to home plate..." `[40s cut -> 250ms HARD PAUSE -> RAW 2.0s crowd roar]`
- **[200ms] MARTY (3:38, [STAT CARD: $4,800 vs $9 HOSE]):** "Umpire Tim McClelland never flinched—just like Tuesday afternoon's top garage save, where one nine-dollar rubber clamp cured a truck transmission shop owners priced at four-eight-hundred..."
```

### Dual-Track FFmpeg Mastering Command (`[Moth]`)
```bash
# Concat voice turns cleanly preserving exact 180ms turn gaps into stereo recap master
ffmpeg -y \
  -i melody_turn1.wav -i marty_turn1.wav \
  -i bg_bed_quiet.wav \
  -filter_complex "
    [0:a]highpass=f=85[v0];
    [1:a]highpass=f=90,highshelf=f=6500:g=-3.0[v1];
    [v0]adelay=0|0[d0];
    [v1]adelay=14200|14200[d1];
    [d0][d1]amix=inputs=2:duration=longest:dropout_transition=0,loudnorm=I=-14:TP=-1.5:LRA=7[vo];
    [2:a]volume=-16dB[bed];
    [vo][bed]amix=inputs=2:duration=first[out]
  " -map "[out]" -c:a aac -b:a 192k recap2_audio_master.m4a
```
*(In production, Python auto-sums each speaker turn's exact duration via `ffprobe` + `180ms` gap to populate `adelay` offsets and generate matching YouTube Chapter timestamps simultaneously!)*
