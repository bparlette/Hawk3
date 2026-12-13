# Item 7 — Production Voice Bible (`Melody`, `Melody-GC`, `Marty`, `Maya`)

> **Locked Voices (Cherie Dec 13):**
> 1. **`Melody`** (`avocado_v2:melody`, speed `105`) — **AiDiariesDaily** Lead
> 2. **`Melody-GC`** (`avocado_v2:melody`, speed `~92`) — **The Group Chat Replay** Lead (`+` Golden Hour Co-Host `Melody-Warm` @ `~84`)
> 3. **`Marty`** (`avocado_v2:vd2_warm_storybook`, speed `~85`) — **Golden Hour Rewind** Lead + **AiDiaries** Recap Co-Host (`@ 88`)
> 4. **`Maya`** (`avocado_v2:MAI_01` / Aria, speed `~96`) — **The Group Chat Replay** Recap Co-Host
>
> **Execution Owner:** **`[Moth]`** (`tts.sh` + FFmpeg voice mastering chain). Labels: baseline `184 WPM / 195 Hz` `[VERIFIED]` from `VOICE-AND-BUILDERS.md`; EQ/WPM retention targets `[ESTIMATE]`.

---

## 1. Acoustic Mastering & TTS Parameters Matrix (`[Moth]`)

| Voice Preset | TTS Engine & Speed | Target WPM | Pause Budget | FFmpeg Filter Chain (`44.1/48 kHz` Mono -> Stereo Mix) | Music Bed Level & Ducking |
| :--- | :--- | :---: | :--- | :--- | :--- |
| **`Melody`** (`AiDiaries`) | `avocado_v2:melody`, `speed=105` | **`178–190 WPM`** (`~162 WPM` on stats/years) | `150–200ms` setup; **`250ms` HARD SILENCE before `[RAW_AUDIO]`** | `highpass=f=85,compand=attacks=0.01:decays=0.15:points=-70/-70\|-24/-18\|0/-3,loudnorm=I=-14:TP=-1.5:LRA=7` | `-16 dB` energetic bed; sidechain `-18 dB` on speech |
| **`Melody-GC`** (`Group Chat`) | `avocado_v2:melody`, `speed=92` | **`156–168 WPM`** (conversational edge, zero sports yell) | `200–320ms` before verdict punchline; `250ms` pre-RAW | `highpass=f=90,equalizer=f=240:width_type=o:width=1.2:g=1.5,highshelf=f=4500:g=-2.0,loudnorm=I=-14:TP=-1.5:LRA=7` | `-16 dB` warm lo-fi/soft beat; zero harsh brass stings |
| **`Marty`** (`Golden Hour`) | `avocado_v2:vd2_warm_storybook`, `speed=85` *(floor check `>=125 WPM`; bump `88` if slow)* | **`130–145 WPM`** (`125–130` on exact 1970s years/names) | **`300–500ms`** clean pauses after dates & before memory prompts | `highpass=f=90,highshelf=f=6500:g=-3.0,loudnorm=I=-14:TP=-1.5:LRA=6` | **`-16 to -18 dB`** gentle warm piano/acoustic ONLY; **0** loud stings |
| **`Maya`** (`GC Co-Host` / `Aria`) | `avocado_v2:MAI_01`, `speed=96` | **`162–175 WPM`** (lively best-friend banter counterbalance) | `150–250ms` conversational turn gap vs `Melody-GC` | `highpass=f=95,deesser=i=0.4:m=0.5:f=0.5,loudnorm=I=-14:TP=-1.5:LRA=7` | Matches GC `-16 dB` bed |
| **`Melody-Warm`** (`GH Co-Host`) | `avocado_v2:melody`, `speed=84` | **`132–142 WPM`** (softened pitch match beside Marty) | `300–400ms` before handoffs back to Marty | `highpass=f=90,equalizer=f=220:width_type=o:width=1.2:g=2.0,highshelf=f=5500:g=-3.5,loudnorm=I=-14:TP=-1.5:LRA=6` | Matches GH `-18 dB` gentle bed |

**Critical Acoustic Rule (`[Moth]`):** Notice `Melody` (`105`, flat brightness) and `Melody-GC` (`92`, `+1.5 dB @ 240 Hz`, `-2 dB >= 4.5 kHz`) intentionally shift **both pitch/cadence timing AND spectral curve** so YouTube's cross-channel automated repetitive-content fingerprinting reads them as distinct shows!

---

## 2. Emotion & Pace Curve Across All 8 Beat Types

| Beat | `Melody` (`AiD`) | `Melody-GC` (`GC`) | `Marty` (`GH`) | `Maya` (Recap Co-Host) |
| :--- | :--- | :--- | :--- | :--- |
| **1. Cold-Open Hook (`0–2s`)** | Crisp declarative punch, `1.0x` speed (`"Four inches too much..."`) | Confident insider lean-in (`"Wait — he itemized..."`) | Unhurried warm gravity (`"Fifty years ago next month..."`) | Playful sharp banter (`"Wait, hold on — skip that..."`) |
| **2. Context Setup (`3–14s`)** | Brisk ESPN play-by-play (`185 WPM`) | Conversational friend (`164 WPM`) | Fireside documentary (`135 WPM`) | Adds sharp second-perspective color |
| **3. Number / Exact Year Reveal** | **Dip to `162 WPM`** + clean `150ms` breath spacing | Slight emphasis slow (`152 WPM`) | **`125–130 WPM` + `350ms` post-date pause** | Quick comic disbelief echo |
| **4. Pre-Raw Lead-In** | **`250ms` HARD SILENCE** right after last syllable before `[RAW_AUDIO]` | **`250ms` HARD SILENCE** -> clip laughs/reactions play clear | **`350ms` gentle pause** (only clean warm applause/laughs, zero song clips) | Quick crisp cue (`"Watch right here—"`) |
| **5. Post-Raw Recovery** | Instant deadpan snap (`"Zero CGI."`) | Warm wry aside (`"Look at her hands freeze."`) | Affectionate reflection (`"You couldn't script that today."`) | Contrasting hot take (`"Honestly, I'm on her side."`) |
| **6. Verdict** | Confident sports-desk callout | Grounded downward landing (no upspeak!) | Calm, zero-snark appreciation | Punchy `"Group Chat Decides"` frame |
| **7. Comment Bait** | Clean binary bar argument (`A or B?`) | 50/50 dilemma people DM friends | Open living-room memory question (`Where were you?`) | Polls viewer side vs Melody-GC side |
| **8. Loop Ending** | Tight 6-word clause -> Frame 1 seamlessly | Flowing incomplete clause -> Frame 1 (`"because she paid..."`) | Calm closing echo -> Frame 1 (`0.25s` clean fade/loop) | Recaps only: smooth pass back to host! |

---

## 3. Sample Lines Per Pillar (Ready for `tts.sh` Regression Testing — `[Moth]`)

### Voice 1: `Melody` (`avocado_v2:melody`, `speed=105`)
* **Sports Viral:** `"Four inches too much pine tar — [150ms] and the fastest sprint out of an MLB dugout ever recorded. Watch Brett clear the stairs in four flat seconds — [250ms]"`
* **Nostalgia / Film:** `"Alan Rickman expected a count of three. Director John McTiernan dropped him forty feet on *one*. [180ms] Pure nineteen eighty-eight shock caught live."`
* **Auto / Finance CPM:** `"Four thousand eight hundred dollars at the dealership — fixed cleanly with one nine-dollar rubber hose and a garage flashlight."`

### Voice 2: `Melody-GC` (`avocado_v2:melody`, `speed=92` + warmth EQ)
* **Beauty / Hair Fail:** `"Four hundred dollars at a top salon — [220ms] and she walked out wearing *this*? Honestly, look at her smile trying to survive the receipt."`
* **Relationship Dilemma:** `"Wait — he itemized the sparkling water on Venmo after date three? Splitting upfront is fair. Retroactive accounting at nine AM is instant archive."`
* **Celebrity Unscripted:** `"Watch Law Roach's hand disappear in half a second. Zero broken pose, total creative trust before two hundred cameras even blinked."`

### Voice 3: `Marty` (`avocado_v2:vd2_warm_storybook`, `speed=85` + `-3 dB` high-shelf)
* **Anniversary / Where-Are-They-Now:** `"Fifty years ago next month, television stopped quiet for eight straight nights. [350ms] Every living room in America watched nineteen-year-old LeVar Burton step onto screen in *Roots*."`
* **Classic TV Story:** `"In nineteen seventy-five, *Barney Miller* proved you didn't need sirens or car chases — just smart writing behind one green wooden railing."`
* **Memory Prompt:** `"Be honest with me — whose living room were you sitting in when that aired? [400ms] Drop your hometown and the year below."`

### Voice 4: `Maya` (`avocado_v2:MAI_01`, `speed=96` — Group Chat Recap Co-Host)
* **Story Verdict Hand-off:** `"Okay pause — wait until you see the comment split on that Venmo bill. Sixty percent of the group chat chose pettiness over closure, and honestly I respect it."`
* **Beauty / Home Wrap:** `"Right—and for three minutes of dish-soap soaking? That cloudy glassware filter trick genuinely beat every forty-dollar kitchen gadget we tested this week."`
