# Video & Framing Precision Critique (`07-video-critique.md`)

> **Reviewed From Delivered Pixels & Audio:** `ep72` (`H6J2TulMDaQ`, `48.36s`), `ep73` (`c7J7Esymvx4`, `53.12s`), `ep71` (`M0LB0N3tny8`, `38.58s`), `ep60` Rick Moranis (`cie0yMgKcsg`, `41.16s`), `ep53` Ed O'Neill (`_LLEJHdOjp0`, `76.58s`), `Recap #1` (`rJ71gYOc7lA`, `658.56s`), plus root pipeline script `tools/yt-clip/clip_vertical.sh`.
> **Executor Tagging (`06-two-muse-setup.md`):** Framing/caption/audio build gates = **`[Moth]`**; cross-post cover-crop sanity checks = **`[Brad]`**.

---

## 1. Root Cause Analysis (Why People End Up Half Off Screen)

Inspecting the actual delivered frames alongside `tools/yt-clip/clip_vertical.sh` identifies **two structural defects** in `[Moth]`'s vertical build pipeline:

1. **Defect A — Blind Geometric Center-Crop (`clip_vertical.sh` line 16):**
   ```bash
   vf="crop=ih*9/16:ih,scale=1080:1920:flags=lanczos"
   ```
   On any standard `1920×1080` landscape video, `ih * 9 / 16 = 607.5px` wide — meaning blind center-cropping **throws away 68.4% of the horizontal frame** and keeps only the middle `31.6%`. Any rule-of-thirds interview, two-shot, sports cage/court composition, or corner webcam puts real human faces squarely in the left/right edges (`x < 0` or `x > 607`) and mechanically slices heads down the middle of the nose.
2. **Defect B — Broken Vertical Compositing Stack (`ep71`–`ep73` Regression vs `ep60`):**
   - Look at `ep60` (Rick Moranis, `21K YT`): clean pure-black letterboxing (`16:9` intact inside `y ≈ 20%–73%`), Frame-1 title cleanly **above** Dark Helmet (`y ≈ 16%`), caption cleanly **below** the mask (`y ≈ 73%–81%`), wide title card preserved uncropped (`0:30–0:32`).
   - Look at the newer template used on `ep71`, `ep72`, and `ep73`: the builder places a cropped foreground video (`~y=10%–77%`), stamps an **opaque black caption rectangle (`y ≈ 77%–90%`) on top of a blurred background**, leaving an awkward **orphaned blur strip from `y = 90%–100%`** directly underneath Shorts UI chrome, while stamping giant Frame-1 yellow hook text at **`y ≈ 41%` dead center across subjects' eyes and noses**. It looks noticeably *less* finished than `ep60`.

---

## 2. Per-Video Critique (Verified Timestamps & Severity)

> Severity key: **`[RETENTION-KILLER]`** = triggers immediate `0–3s` swipe-away or trust break; **`[CHEAPENING]`** = reads amateur/unpolished and suppresses shares/subs; **`[NITPICK]`** = minor polish loss.

### Video 1: `ep72` — UFC 335 / Joe Rogan (`H6J2TulMDaQ`, `48.36s`, Integrated `-14.0 LUFS`)
* `0:00–0:01` **`[RETENTION-KILLER]`** — **Frame 1 failure:** Yellow `ROGAN DANCED` is stamped directly across Alex Pereira's eyes/face (`y ≈ 41%`), **showing Pereira's night-night hand gesture instead of Rogan dancing**. Top-left shows a sliced ESPN `+` bug (`x=0%, y=16%`). Bottom black box sits awkwardly above an orphaned blur strip (`y=90%–100%`).
* `0:02` **`[CHEAPENING]`** — Joe Rogan pushed into the bottom-left edge (`y=55%–80%`), leaving ~55% empty dark arena blur above his headset; captions drop to a 2-line white block inside the black bar.
* `0:08` **`[RETENTION-KILLER]`** — **Beat-sync #1 + Crop:** Blind center-crop slices the left fighter down the shoulder. VO says *"One left hook, Charles Oliveira down"*, **but no knockdown punch lands on screen**; at `0:08` caption also collides with `4:08` broadcast clock and splits across 4 cramped lines.
* `0:10–0:12` **`[RETENTION-KILLER]`** — Dana White's face is **sliced vertically down the right frame edge** (`x ≈ 85%–100%`) at `0:12` while the center shows empty dark arena crowd.
* `0:14` **`[CHEAPENING]`** — Referee sliced in half vertically at left edge (`x = 0%`).
* `0:22` **`[CHEAPENING]`** — Left-side fighter's shoulder/arm cropped cleanly off left border; bottom 4-line caption shrinks font size and sits on top of octagonside signage (`PRO-125`).
* `0:26–0:34` **`[RETENTION-KILLER — WORST SEGMENT]`** — **Double beat-sync + framing failure:** VO says *"Then coach Plinio Cruz pulled Joe Rogan into the dance. Listen to that crowd."*
  - Visually: `0:26` & `0:32` show an **upside-down bare chest/neck** (`head cut off bottom-right`, yellow `ROGAN JOINS IN` stamped on chest); `0:28` shows two backs hugging; `0:30` & `0:34` **slice both men's heads off at the nose/chin along the top border**.
  - Audio verification (`ebur128`/`astats` per-sec RMS): `0:26–0:31` measures flat `-24.7 to -33.1 dB` (quiet commentary bed). The actual roaring crowd spike (`-10.5 dB` at `0:34`, **`-9.4 dB`** at `0:36`) arrives **7–8 seconds after** Melody says *"Listen to that crowd"* (`0:28–0:29`)!
* `0:36, 0:44` **`[CHEAPENING]`** — `0:36` stamps `RECORD GATE` right across Pereira's cowboy hat; `0:44` slices Pereira's face cleanly in half on the right border (`x = 88%–100%`).
* `0:46` **`[NITPICK]`** — `NEXT EPISODE / GOING VIRAL` badge overlaps the main bottom caption area (`STARTED WITH 58 SECONDS`).

### Video 2: `ep73` — Punch (`c7J7Esymvx4`, `53.12s`, Integrated `-15.2 LUFS`)
* `0:00–0:01` **`[RETENTION-KILLER]`** — **Frame 1 shows backs of two strangers in dark coats** with yellow `HUNDREDS LINED UP` across their jackets, plus sliced Japanese TV chyrons (`パンチくん`, `きのう午後`). **Zero Punch, zero emotional face in the first 2 seconds.**
* `0:02` **`[CHEAPENING]`** — Top card `16 MONTHS OLD` directly collides with the red Japanese news banner (`x=50%–100%, y=18%`).
* `0:18–0:20` **`[RETENTION-KILLER]`** — Speaker's face is **half off the right edge at `0:18`** and **100% outside the frame at `0:20`**, leaving a blurry beige coat sleeve centered.
* `0:22–0:26` **`[CHEAPENING]`** — Top card `HIS STUFFED ORANGUTAN` collides directly onto the sliced Japanese news chyron (`「悔しい...`); at `0:22` red/white TV graphics cover the top-right quadrant while caption fills bottom.
* `0:32–0:34` **`[RETENTION-KILLER]`** — Zoo director Takashi Yasunaga has his **right ear and side of head sliced off at `x = 0%`** (left border) while tiny Japanese broadcast text (`園長`) collides directly underneath your English caption (`ZOO HEAD TAKASHI YASUNAGA...`).
* `0:40, 0:44, 0:48` **`[RETENTION-KILLER]`** — Woman sliced in half on right border (`0:40`); **mother's head sliced off above the upper lip/nose at `y = 0%` with `BIGGEST OF 2026?` stamped across her face (`0:44`)**; praying visitor sliced down the center at right edge (`0:48`).
* `0:50–0:52` **`[CHEAPENING]`** — End frame is blurry backs of pedestrians + Japanese signage + `NEXT EPISODE / GOING VIRAL` badge sitting directly above the final caption line.

### Video 3: `ep71` — Kai Cenat / RDJ (`M0LB0N3tny8`, `38.58s`, Integrated `-13.8 LUFS`)
* `0:00` **`[RETENTION-KILLER]`** — Yellow **`DONT CLICK RDJ`** (also missing apostrophe `DON'T`) stamped **directly over Kai Cenat's eyes and nose bridge** (`y ≈ 41%`).
* `0:02, 0:14, 0:34` **`[RETENTION-KILLER]`** — Classic two-shot casualty: **Kai Cenat's head sliced in half along the right frame edge** (`0:02`, `0:14`) and pushed half-out bottom-right while RDJ talks center (`0:34`).
* `0:04, 0:12, 0:20, 0:32` **`[RETENTION-KILLER]`** — **RDJ sliced off left edge (`0:04`, `0:20`, `0:32`)** and **Pedro Pascal / Vanessa Kirby sliced off right edge (`0:04`, `0:12`, `0:32`)** because center-crop aims between two actors seated on opposite sides of the room!
* `0:10` **`[CHEAPENING]`** — Beat-sync slip: VO introduces *"Pedro Pascal, Vanessa Kirby"* while showing the back of an arm/torso and side of heads rather than a clear face shot.
* `0:28` **`[RETENTION-KILLER]`** — **Cropped payoff text:** The climax `"Stream has ended"` screen is horizontally sliced by the blind `9:16` crop into **`"ream has end"`** — destroying the payoff joke visually!
* `0:36` **`[CHEAPENING]`** — `NEXT: STREAMERS LOST IT / EPISODE 2` collides cleanly over RDJ's shoulder and just above the bottom caption.

### Video 4: `ep60` — Rick Moranis (`cie0yMgKcsg`, `41.16s`, Integrated `-13.6 LUFS`, `~21K YT`)
* **Why `ep60` outperformed `ep71–73`:**
  - `0:00`: Pure black letterbox background (NO orphaned blur strip under black bar!), clean `DARK HELMET IS BACK` safely **above** the helmet (`y ≈ 16%`), caption cleanly **below** chin (`y ≈ 73%–81%`), Dark Helmet centered cleanly filling `y ≈ 20%–73%`.
  - `0:28–0:32`: Kept widescreen letterbox intact so `SPACEBALLS` title card and `ONLY IN THEATERS APRIL 23, 2027` remained 100% legible and uncropped!
* **Remaining defects in `ep60`:**
  - `0:08–0:10` **`[CHEAPENING]`** — Tiny unreadable cyan cast credits inside a massive top/bottom void with a blurred cyan smear above it.
  - `0:12` **`[CHEAPENING]`** — Stacked miniature box for Mel Brooks (`MEL BROOKS - AGE 100` above a tiny 16:9 clip) jumps inconsistently to a full-width zoomed frame at `0:14` (`1.6x` jump).
  - `0:14` **`[NITPICK]`** — Font size shifts slightly smaller across shots (`0:12` vs `0:14` vs `0:30`).

### Video 5: `ep53` — Ed O'Neill (`_LLEJHdOjp0`, `76.58s`, Integrated ~`-14 LUFS`, `81K+ TikTok`)
* Proves Cherie's point (*"forgiving ≠ free"*): celebrity hook + funny mom/daughter rhythm carried it to 81K despite **9 severe framing/safety failures**:
  - `0:00–1:14` **`[RETENTION-KILLER on YT]`** — Top captions (`75 MILLION VIEWS`, etc.) sit at **`y ≈ 4%–8%`**, squarely under TikTok/Reels/Shorts top UI gradients & notch! Plus **`76.58s` violates YouTube's `<=60s` Content ID safety ceiling** and Shorts length sweet spot.
  - `0:02` **`[RETENTION-KILLER]`** — Daughter Claire's left eye/cheek sliced on right frame border (`x = 92%–100%`).
  - `0:12–0:14` **`[RETENTION-KILLER]`** — Co-host sliced on right (`0:12`); Ed's face sliced vertically through his glasses at `x = 0%` (`0:14`) leaving *The View* city skyline center-frame.
  - `0:26–0:28` **`[RETENTION-KILLER]`** — **Two-shot disaster:** Ed's left eye sliced on left edge AND daughter's left eye sliced on right edge (`both faces bisected simultaneously`) while empty background fills the center; `0:28` exposes cropped embedded text reading `'F----!` (`profanity` risk!).
  - `0:38–0:40` **`[RETENTION-KILLER]`** — Ed pushed `85%` off right edge (`0:38–0:40`), centering a coffee mug on *The View* desk instead of the speaker!
  - `0:54, 1:08, 1:10` **`[RETENTION-KILLER]`** — Ed sliced on right (`0:54`); Ed's **entire head cropped off** showing only suit/tie (`1:08`, `"He Played Jay Pritchett"`); two-shot cropped down middle again (`1:10`).
  - `1:12` **`[CHEAPENING]`** — Ed sliced in half on left border + unstripped **`@clair3on3ill` TikTok watermark & yellow caption box** sitting on top of your own cut!

### Video 6: `Recap #1` (`rJ71gYOc7lA`, `1280×720`, `658.56s`)
* *(Excluding already-killed Awards format; strictly visual/framing/sync critique):*
  - `0:00` **`[CHEAPENING]`** — TikTok corner bug (`top-left`) + yellow `ET` watermark (`bottom-left`) inside giant blurry sidebars.
  - `1:40, 2:00` **`[RETENTION-KILLER]`** — *The View* `abc` & `30` chyrons + repeated Ed O'Neill shot (6× confirmed) + unmuted source audio bleed.
  - `3:20–3:40` **`[RETENTION-KILLER]`** — Vertical phone video squeezed into a tiny center column (`~18%` of 16:9 width) flanked by massive dull grey blur; text completely illegible on CTV. (For vertical clips inside `16:9` Recaps, run a crisp **3-up side-by-side layout** or place a clean contextual stat/verdict card beside a `45%`-width clip!)
  - `4:00, 5:00, 9:20` **`[CHEAPENING]`** — Burned-in bottom subtitle bar overlaps the bottom text line of the awards slide card.
  - `8:40–9:00` **`[CHEAPENING]`** — Bottom caption (`2:1 DECISION...`) collides directly with raw `FURY v JOSHUA` broadcast lower-third chyron.
  - `10:40` **`[NITPICK]`** — End screen slide (`GOING VIRAL PLAYLIST`) puts text dead-center without designated `16:9` End Screen card safe boxes (`25–45%` / `55–75%` zones) for clickable YouTube end-screen elements.

---

## 3. Mechanical Framing & Pipeline Rules (`[Moth]` Build Spec — Numbers, Not Adjectives)

Implement inside a single parameterized **`smart_frame.py`** replacing `clip_vertical.sh`'s blind center-crop, accepting `--profile aidiaries | groupchat | goldenhour`:

### A. YouTube Shorts UI Safe-Zone Grid (`1080×1920`)
| Zone | Coordinates (`x`, `y` in `1080×1920`) | Hard Rule |
| :--- | :--- | :--- |
| **Top UI Chrome Exclusion** | `x: 0..1080`, **`y: 0..250`** (top `13%`) | **ZERO** captions, **ZERO** top hook titles, **ZERO** eye-lines. |
| **Bottom UI Chrome Exclusion** | `x: 0..1080`, **`y: 1360..1920`** (bottom `29.2%`) | Covers YT title, channel handle, audio pill, progress bar. **ZERO** text/faces below `y = 1340`. |
| **Right Action Rail Exclusion** | **`x: 910..1080`**, `y: 850..1920` (right `15.7%`) | Covers Like/Dislike/Comment/Share/Remix icons. **ZERO** faces or card badges inside. |
| **Primary Subject Safe Box** | **`x: 60..910` (`w=850`), `y: 260..1120` (`h=860`)** | All active speaker eyes, primary action, and product details must sit inside this box. |
| **Fixed Caption Zone** | **`x: 60..900`, `y: 1140..1320`** | Strictly ABOVE `y = 1360` UI chrome! Single solid/pill caption zone — **KILL the `ep71–73` black-bar-over-bottom-blur artifact completely**. |
| **Frame-1 Hook Card Zone** | **`x: 60..940`, `y: 255..375`** | Rendered ONLY `0.0s–1.8s` and **ONLY above detected face crown (`IoU(hook_box, face_box) == 0.0`)**. |

### B. Face-Tracking & Layout Decision Tree (`clip_vertical.sh` Replacement — `[Moth]`)
Run lightweight **OpenCV YuNet / MediaPipe Face Detection at `2 fps`** + **OCR bounding box scan (`PaddleOCR` / `Tesseract`)** on every candidate raw clip before cropping:

1. **Case 1 — Single Prominent Face (`n_faces == 1` or primary speaker):**
   - Crop width `cw = ih * 9 / 16` centered horizontally at **`smoothed_face_cx`** (`EMA alpha = 0.15`, clamped max pan speed **`<= 60 px/s`** so pans feel cinematic, never jittery).
   - Clamp crop box so **horizontal face margin is `>= 86px` (`>= 8%` of `1080`)** on left/right edges (`>= 120px` on Group Chat!).
   - Enforce **vertical headroom `>= 190px` (`10%`)** above crown, eye-line inside **`y = 580..860` (`30%–45%`)**, and output **face height `18%–38%`** (`345–730px`).
2. **Case 2 — Wide Two-Shot / Group Interaction (`two_faces_span > 0.45 * src_w`) OR Text-Heavy Screen (`ocr_text_span > 0.45 * src_w`, e.g., `"Stream has ended"`, Japanese chyrons, sports scorebugs):**
   - **FORBIDDEN to blind-crop `9:16`!** Choose automatically:
     - **Option 2A (`Two Speakers Reacting`):** **Stacked 2-Face Split** — Track Face A into top card (`1080×520` at `y = 260..780`) and Face B into bottom card (`1080×520` at `y = 796..1316`) separated by a crisp `4px` brand divider (`y = 788`). Neither RDJ nor Kai is ever cut in half again!
     - **Option 2B (`Wide Sports / Group / Text Payoff`):** **Clean Context-Box Mode** (`ep60` style upgraded) — Fit full `16:9` (`1080×608`) or `4:3` (`1080×810`) frame centered cleanly inside **`y = 380..1120`** against a dark branded studio backdrop (`0%` bottom-blur seam!), placing the hook badge cleanly in **`y = 260..350`** above the video window and captions cleanly in **`y = 1140..1310`** below the video window!
3. **Case 3 — Foreign Chyron / Watermark Gate (`[Moth]`):**
   - Check outer `15%` perimeter via OCR/logo-template detection for TikTok `@user` handle, `ET`, broadcast `abc`/`ESPN+`, or large Japanese/foreign news chyrons (`ep73`, `ep53`, `Recap #1`).
   - If trimming `10%–12%` removes the bug while keeping output height `>= 720px` (or `>= 900px` for Group Chat) and preserving face margins, trim cleanly; **otherwise REJECT the clip and pull an alternate creator/clean source**.
4. **Zoom & Motion Limits:**
   - **Max upscaling on `<1080p` clips:** `<= 1.35x` (AiDiaries/Golden Hour); **`<= 1.15x` (Group Chat — no blurry 360p upscales!)**.
   - **Ken Burns still zoom speed:** `<= 2.5%/s` (AiDiaries), `<= 1.5%/s` (Group Chat), **`<= 0.8%/s` (Golden Hour)**.
   - **Adjacent-shot scale jump:** Never punch in `> 1.25x` on the same subject without a hard visual angle change (`cuts_diff >= 35°` or shot switch).

### C. Caption, Card & Badge Standardization (`[Moth]`)
* **Fixed Line-Wrap, Never Auto-Shrink:** Lock font size per channel profile (`62px` AiDiaries, `56px` Group Chat, `68px` Golden Hour). Wrap strictly to **`<= 2 lines`**, **`<= 26 chars/line`** (`<= 20` on Golden Hour). **Fail build** if any caption wraps to 3+ lines (kills `ep72`'s tiny 4-line squeeze).
* **Stats / Verdict / Telestrator Cards:** Place strictly inside **`y = 265..385`** (above face) OR **`y = 960..1110`** (above captions), max dwell **`2.0–2.8s`**, hard assertion `IoU(card, face_box) == 0.0`.
* **Kill the Overlapping `"NEXT EPISODE / GOING VIRAL"` Stamp (`0:46–0:53`):** On YouTube Shorts, use YouTube Studio's native **Related Video** pill (pinned cleanly at the bottom UI by YouTube) instead of stamping a yellow sticker over footage! If keeping a visual callout on cross-posts, render it only on a clean dedicated `0.6s` top pill (`y = 265..335`).

### D. Mechanical Beat-Sync, Mute & Dedupe Gates (`[Moth]` — Permanently Prevents `ep72` & `Recap #1`)
1. **Default Global Source Mute:** Initialize every source video stream at **`volume=0`** in FFmpeg. Only `[RAW_AUDIO: t0..t1]` explicitly tagged beats open source audio (`0 dB`) while VO simultaneously mutes or ducks `-20 dB` with a `250ms` lead pause! *(Permanently eliminates `Recap #1` ET/lyric bleed.)*
2. **Acoustic Promise Assertion (`ep72` killer):** Scan script text for acoustic promise regex (`listen to|hear that|crowd|roar|scream|silence|cheer|applause|boo`). Require a matching `[RAW_AUDIO]` marker within `±0.5s` of the Whisper word timestamp where **measured 1-sec RMS exceeds clip median by `>= +6.0 dB`**. If false, **abort build and force clip/timestamp re-alignment or line rewrite**!
3. **Word-Level Visual Alignment (`±0.25s`):** Run `transcribe_fw.py` word timestamps against EDL cut times: every `[BEAT: <name>]` tag must fire within `±0.25s` of its matching visual clip cut (catches `ep72` missing first knockout and `ep71` naming Pascal/Kirby over random backs).
4. **Frame-1 Thumbnail Check:** Extract exact `t = 0.04s` PNG + inspect automatically: must contain `>= 1` face OR primary hero object with sharpness (`Laplacian variance >= 80`), Hook text `IoU(text, face) == 0.0`, and zero backs-of-heads (`ep73` killer!).
5. **Perceptual Dedupe Gate (`Recap #1` killer):** Compute 64-bit `dHash`/`pHash` at `1 fps` across all clips inside an episode or Weekly Recap. Hard-fail any clip window whose minimum Hamming distance to a previously used clip window is `<= 6` (alongside URL/timestamp window ledger).

---

## 4. Per-Demographic Precision Bar (`07-video-critique.md`)

### A. Confirming & Sharpening Cherie's Hypothesis
**Verdict: Cherie's ranking is RIGHT — Women 25–44 > Adults 55–75 > Men 35–54 — with one critical distinction in *what* triggers the swipe:**
* *Estimated Behavioral Basis (platform norm patterns across Reels/TikTok/YT Shorts, labelled as empirical pattern estimates vs internal Studio data):*
  * **Women 25–44 (`The Group Chat Replay` — Strictest Editorial Standard):** High daily exposure to *The Cut*, Sephora/Revolve creator tutorials, and lifestyle creators trains an unconscious **"editorial trust filter."** Visually messy edges, blown-out compression, or faces sliced off screen immediately classify the channel as *"low-effort content farm"* — suppressing both completion and **DM/Story shares** (the #1 growth lever for Group Chat!).
  * **Adults 55–75 (`Golden Hour Rewind` — Strictest Legibility & Calm Standard):** Tolerate stills + Ken Burns far better than younger demos, **provided** contrast is high, type is large, motion is unhurried, and **nothing flickers or hides behind tiny print**. Over-60s have ~1/3 high-frequency hearing loss and higher presbyopia incidence — tiny text, frantic cuts (`<1.5s`), or harsh loud stings cause instant abandonment.
  * **Men 35–54 (`AiDiariesDaily` — Most Forgiving of Raw Source Grain, NOT Forgiving of Missing Payoff):** Will forgive low-res ring-side/bleacher footage (`41K` on *9th Ejection*, `81K` on *Ed O'Neill*) when the narrative/star punch hits hard — **but** missing the promised visual (`ep72` KO #1 + crowd) or slicing a speaker out of frame (`ep53` `0:38` mug shot) still measurably leaks `0–3s` hold and mid-roll APV.

### B. Defect Damage Ranking for Women 25–44 (Group Chat)
| Rank | Visual Defect | Viewer Reaction | Classification |
| :---: | :--- | :--- | :--- |
| **1** | **Hook text / caption stamped across eyes or mouth** (`ep71`, `ep72` Frame 1) | Feels broken/bot-made; unreadable chaos in `0.5s` | **Instant Swipe-Away (`0–2s`)** |
| **2** | **Person half off screen / head sliced at border** (`ep53`, `ep73`) | Immediately cheapens visual craft; breaks emotional reaction read | **Instant Swipe-Away (`0–3s`)** |
| **3** | **Foreign news chyrons / TikTok `@user` / `ET` / paparazzi watermarks** (`ep73`, `ep53`) | Screams stolen uncurated re-upload; kills DM share pride | **Instant Swipe-Away + Trust/Share Killer** |
| **4** | **Blocky `<720p` upscaled fuzz / `ep71–73` black-bar-over-blur-strip seam** | Looks visually muddy vs crisp iPhone beauty/creator feeds | **Trust & Share Killer** |
| **5** | **Clashing neon-yellow ESPN font / bouncing 4-line micro-captions** | Looks like a sports highlight account, not lifestyle editorial | **Trust & Share Killer (Audience Mismatch)** |
| **6** | **Abrupt audio volume spikes / unmuted background chatter bleed** | Annoying in headphones or quiet evening scroll | **Retention Drop (`-10%` to `-20%` APV)** |
| **7** | **Inconsistent color warmth / cropped card borders** | Subconscious lower polish; hurts follow/sub conversion (`subs/1k`) | **Cheapening** |

### C. Side-by-Side Shared Build Profiles (`--profile`)

One unified `smart_frame.py` + `build_viral_vertical.py` builds all three channels cleanly via config presets without slowing AiDiaries:

| Build Parameter (`1080×1920`) | **`--profile aidiaries`** (Men 35–54) | **`--profile groupchat`** (Women 25–44) | **`--profile goldenhour`** (55–75) |
| :--- | :--- | :--- | :--- |
| **Target Length** | `42–58s` YT (`65s+` cleared TT) | **`28–44s`** (`APV >=85%` target) | **`42–58s`** strict (`<=59s` hard cap) |
| **Minimum Source Height** | `>= 640px` (allow vintage sports viral if clear) | **`>= 960px` (Reject low-res grain)** | `>= 720px` (prefer `1500px+` high-res stills) |
| **Max Upscale Factor** | `<= 1.35x` | **`<= 1.15x` (Strict Context-Box fallback)** | `<= 1.25x` |
| **Horizontal Face Margin** | `>= 86px` (`8%`) | **`>= 120px` (`11.1%` — generous editorial breathing room)** | `>= 108px` (`10%`) |
| **Target Face Height** | `16%–40%` (`307–768px`) | **`22%–38%` (`422–730px` centered/rule-of-3rds)** | **`30%–48%` (`576–922px` big & clear)** |
| **Two-Shot Handling** | Stacked Split OR Context-Box | **Stacked Editorial Split (`8px` cream gap) OR Context-Box** | Context-Box ONLY (no frantic split motion) |
| **Watermark / Foreign Chyron** | Crop if clean, else warn/replace | **HARD REJECT (zero tolerance for bugs/chyrons)** | Crop clean or use PD still |
| **Ken Burns / Zoom Speed** | `<= 2.5%/s` | `<= 1.5%/s` | **`<= 0.8%/s` (calm steady drift)** |
| **Cut Cadence** | `1.5–2.8s` | `1.6–2.6s` | **`3.0–4.5s` (never rapid-fire strobe)** |
| **Frame-1 Hook Style** | `y: 255..365` bold yellow `#FFD600` w/ dark outline (`IoU(face)==0`) | **`y: 255..355` crisp warm cream `#FAF4EC` pill w/ deep espresso `#24141D` type (`<=3` words, `IoU(face)==0`)** | **`y: 255..365` huge high-contrast amber/cream `#F6EFE2` on `#1F1714` pill (`2–3` words, `IoU(face)==0`)** |
| **Caption Style & Speed** | `58px` bold white/black stroke at `y: 1140..1310`, `<= 26 chars/line`, `<= 2 lines` | **`54px` clean modern sans `#FFFFFF` on subtle `65%` espresso pill (`y: 1150..1310`), `<= 24 chars/line`, `<= 2 lines`** | **`66px` bold `#FFD84D` yellow on `85%` solid black box (`y: 1130..1320`), `<= 15–17 chars/sec`, `<= 20 chars/line`, `<= 2 lines`** |
| **Backdrop (Context-Box)** | Deep navy `#0B132B` subtle vignette (ZERO orphaned blur strip!) | **Soft warm cream-blush `#F4ECE4` or deep plum `#24141D` matte (zero muddy grey blur!)** | **Warm walnut/mahogany `#1F1714` soft vignette** |
| **Audio Master** | `-14.0 LUFS`, music `-16 dB`, `250ms` silence before `[RAW_AUDIO]` | **`-14.0 LUFS`, lo-fi warm bed `-16 dB`, soft pop/breath preserved** | **`-14.0 LUFS`, soft bed `-16 to -18 dB`, ZERO sharp SFX stings** |
