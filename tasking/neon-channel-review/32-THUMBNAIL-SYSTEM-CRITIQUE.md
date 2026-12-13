# 32 · THUMBNAIL SYSTEM CRITIQUE (`PIPELINE.md` & BATCH REGEN AUDIT)

> **Audit Scope (`Item 10`, Cherie Dec 13):** Critiques Moth's newly adopted thumbnail specification in `viralpress/PIPELINE.md` (`lines 600–620`) without relitigating adoption. Note: Moth's batch sheet (`thumbnail-batch/output/contact-sheet.jpg`) resides on Moth's separate host and was not in this repo, so we inspected **5 real existing handoff thumbnails on disk** (`brad-handoff-{ep72,ep73,ep74,ep75,gh01}`) AND built **`engine-v2/thumb_audit.py`** to faithfully render Moth's exact template (`9`-tile `3x3` phone shelf `engine-v2/proof/r3_thumb_grid_phone.jpg`, UI-chrome + Deuteranopia/Protanopia sheet `engine-v2/proof/r3_thumb_grid_ui_cb.jpg`, and measured metrics `engine-v2/proof/r3_thumb_audit_metrics.json`). Numbers are labeled `[measured]`, `[estimated]`, or `[target]`.

---

## 1. Legacy Inspection (`Why the Adoption Was Necessary`)

Visual `read_file` inspection of legacy handoff thumbnails on disk confirms every defect Moth's new template eliminates:
- **`brad-handoff-ep73/thumbnail.png`:** Shows backs of three strangers' black jackets (`KIAST`), half-cut Japanese news banner (`パンチくん`), thick `~22%` black bottom letterbox, and yellow `"HUNDREDS LINED UP"` Impact text blocking the frame.
- **`brad-handoff-ep74/thumbnail.png` & `ep72-en-thumbnail.png` & `ep75/thumbnail.png`:** Yellow Impact headlines (`"83 AND 83"`, `"ROGAN DANCED"`, `"1,099 DAYS"`) stamped dead-center over faces/jerseys, unremoved floating `@AiDiariesDaily` handle text, and thick black bottom bars.
- **`brad-handoff-gh01/gh01-thumbnail.png`:** Clean Travolta still, but lower box `"DISCO TOOK OVER / John Travolta, 1977"` extends down into the YouTube Shorts bottom title chrome (`y ~ 1650–1850`).

---

## 2. 9-Tile Phone Grid Test (`r3_thumb_grid_phone.jpg`)

Inspecting the faithful `3x3` (`1056x1848`) simulated multi-channel phone grid reveals 4 clear architectural verdicts:
1. **Reads as One Corporation / Media Network? YES (`Strong Pass`).** Shared horizontal top+base color bars, locked top-left pill slot, `y=190 h=960` sharp horizon band, and uniform lower-third typography read immediately as one disciplined multi-brand publisher.
2. **Viewer Eye Path:** **`Sharp Subject Band (0.0s)` -> `High-Contrast Accent Word/Number (0.2s)` -> `White Line 1–2` -> `Top-Left Brand Pill (last)`**.
3. **Does Logo-Bug Pill Earn Space or Steal Face Area?** **Earns space (`1.19%` footprint `[measured]`).** A `158x78 px` pill above `y=190` occupies just `12,324 px^2` inside the darkened top margin, stealing **`0%`** of sharp subject area whenever faces sit properly inside `y=190..1150`. Far superior to floating `@handle` text.
4. **Is the Kicker (`VIRAL MOMENT / THE VERDICT / MEMORY LANE`) Useful or Noise?** **Phone-scale noise (`Weakest typographic element`).** At `340 px` cell width (`r3_thumb_grid_phone.jpg`) the `42px` tracked kicker barely clears `7.5 px`; shrunk further onto a real `~115 px` wide phone profile grid tile (`3`-across YT Shorts shelf), the kicker shrinks to **`< 4 px` cap height** — functionally illegible colored confetti that consumes `~66 px` of vertical margin above Line 1.

---

## 3. UI Overlap, Demo CTR Mechanics & TV Legibility (`r3_thumb_grid_ui_cb.jpg`)

### A. Concrete `84.5%` Bottom-Lock Collision vs YouTube Shorts Chrome
Moth's spec ends headline text at **`84.5%` height (`y = 1622 px` on `1920`)**:
- **Profile Shelf / Channel Grid:** Looks clean and bold (`0%` UI overlap on YT channel Shorts tab / TT grid).
- **Live Player `First Frame = Thumbnail` (`r3_thumb_grid_ui_cb.jpg` Col 1 `[measured]`):** Because `first_frame == thumbnail`, anyone seeing the video auto-play/pause in the live Shorts feed sees YouTube's bottom channel handle + **2-line video title** climb up to **`y ~ 1500 px` (`78.1%` height)** — overlapping Line 2 (`y=1494..1622`) by **`122 px` (`[measured]`)** on normal 2-line titles (`50–70` chars)!
- **Fix to Test:** Shift headline bottom stop up from **`84.5%` (`1622px`) -> `77.5%` (`1488px`)** (easily fits once tiny noisy kicker is removed!), clearing BOTH the 2-line Shorts feed UI AND Channel Grid simultaneously.

### B. Per-Demo CTR Mechanics & Live-Checked Competitor Comps (`2026-12-13`)
- **Men 35–54 (`@espn` & `@NFL` `HTTP 200`):** Winning sports/viral thumbs pair **close-up emotional face / crisp ball-carrier action** with **`1–3` huge uppercase punch words (`15 CONVERTS` / `1,099 DAYS`)**. Never let wide multi-player broadcast chaos sit uncropped; anchor on the hero torso/face.
- **Women 25–44 (`@HannahLouisePoston` & `@KellyGooch` `HTTP 200`):** Beauty/consumer audit CTR hinges on **trustworthy direct eye contact + concrete dollar contrast (`$48` vs `$71`, `+353%`)**. Row 2 Left (`ABC10` direct camera face) pops `3x` sharper at shelf scale than Row 2 Right (`back-of-head` grocery cart).
- **Adults 55–75 (`@RecollectionRoad`, `@DYR`, `@HISTORY` `HTTP 200`) + 65" TV / CTV Legibility:**
  - Headline legibility on living-room CTV (`#FFFFFF` & `#FFE8B0` over `#111114` scrim) scores **`18.85:1` and `15.64:1` `[measured]`** — passes **WCAG AAA** comfortably for aging eyes.
  - **HOWEVER:** Golden Hour's **`#C97800` amber pill fails WCAG AA `4.5:1` if rendered with white text (`3.40:1` `[measured]`)**! Switching GH pill text to dark espresso **`#1B1204`** (`5.44:1` `[measured]`) OR darkening amber band fixes CTV/mobile legibility immediately.

---

## 4. Measured Colorway WCAG Contrast & Colorblind Audit (`r3_thumb_audit_metrics.json`)

| Color Pair Measured `[measured WCAG 2.1]` | Ratio | Standard (`AA >= 4.5` small / `>= 3.0` large) | Verdict |
|---|---:|:---:|---|
| Headline White `#FFFFFF` on dark scrim `#111114` | **`18.85:1`** | AAA | Excellent across all demos |
| AiD Accent Yellow `#FFD400` on scrim `#111114` | **`13.17:1`** | AAA | High shelf pop |
| GC Accent Blush `#FFB3C7` on scrim `#111114` | **`11.24:1`** | AAA | Crisp & distinct |
| GH Accent Cream `#FFE8B0` on scrim `#111114` | **`15.64:1`** | AAA | Ideal for 55–75 eyes |
| AiD Pill White `#FFFFFF` on Red `#E10600` | **`4.97:1`** | AA Pass | Clean |
| GC Pill White `#FFFFFF` on Plum `#5E2750` | **`11.16:1`** | AAA Pass | Cleanest pill |
| **GH Pill White `#FFFFFF` on Amber `#C97800` *(if used)*** | **`3.40:1`** | **AA FAIL** | **Do not put white small text on `#C97800`!** |
| GH Pill Dark Ink `#1B1204` on Amber `#C97800` | **`5.44:1`** | **AA Pass** | Fix for `#C97800` badge |

### Colorblind Distinguishability Alert (`r3_thumb_grid_ui_cb.jpg` Cols 2–3 `[measured]`)
- **Finding:** Under **Deuteranopia** (affecting `~6%` of AiDiaries' male 35–54 audience!), `AiDiaries Red (#E10600)` and `Golden Hour Amber (#C97800)` **collapse by `75%` (`RGB Euclidean distance drops 116.5 -> 29.3` `[measured]`)** — visually merging Rows 1 and 3 in `r3_thumb_grid_ui_cb.jpg` Col 2! Only `Group Chat Plum (#5E2750)` retains strong separation (`102.4–157.0`).
- **One-Accent-Word Rule Verdict:** **KEEP (`90%` default)** — `1` bright number/verdict (`$71`, `1,099`, `353%`) creates immediate semantic scan. Grant a single exception (`two adjacent words`, e.g., `MR. ED` or `$48 -> $71`) ONLY when splitting a two-word famous name or price pair breaks grammar.

---

## 5. Failure Cases Observed Live & Mechanical Frame-Selection Rules

Looking directly at `ep72–ep75` legacy artifacts and our `r3_thumb_grid_phone.jpg` test cases yields 5 strict pre-render rules:
1. **Batch Regen Burned-Caption Contamination:** Never extract frames from rendered `episode_vertical.mp4` (`ep73`/`ep74`/`ep75` already carry Impact/captions). Always pull frame candidate timestamps from `clean_master_pre_captions` OR `clean_source` raw clips gated by `overlay_guard` (`clean_pass` / `crop_clean`).
2. **Standing Action Head-Clipping *(visible on `Row 1 Mid` UFC fighters in `r3_thumb_grid_phone.jpg`!)*:** Fixed center-banding inside `y=190 h=960` clips crowns off standing athletes. **Rule:** Align subject band vertically around **`head_top_y - 0.08 * band_h`** (from `smart_frame_v2` bbox) rather than blind center Y.
3. **Backs-of-Heads & Blurry Mid-Aisle Rejects *(visible on legacy `ep73 KIAST` & `Row 2 Right` / `Row 3 Mid`)*:** Enforce `face_score > 0` OR sharp foreground keypoint density (`Laplacian variance >= 120` inside ROI) — reject any candidate frame without visible frontal/3-quarter eyes or recognizable object focal center.
4. **Two-Face / Split-Shot Framing:** Never crop middle center (`x=50%`) between two speakers; use horizontal `y=190..1150` `smart_frame_v2 split` placing both eyes on `y ~ 480–580` across thirds.
5. **Weak / Dark Silhouette Frame Fallback:** Reject frames with mean ROI luminance `< 45/255` before color grade, or swap immediately to `diagram_card` / clean Wikimedia PD portrait (Golden Hour).

---

## 6. Mechanical A/B Test Protocol & `$0` Network Evolution

- **A/B Protocol (New Episodes on `AiDiariesDaily`, `20` Episodes = `10` Paired Slots `[target]`):**
  - **Control (`Current Template`):** Kicker visible + headline bottom `84.5%` (`1622px`).
  - **Treatment (`Critique Variant`):** No tiny kicker + headline bottom raised to `77.5%` (`1488px`) + head-top aligned subject band (`head_top_y` anchor).
  - **Metric & Ship Bar:** Compare YT Studio **Reach CTR** (`120px` shelf impressions) & **Stayed-to-Watch (`3s`)**: **Ship Treatment** if Stayed-to-Watch gains `>= +2.5 pp` OR Shelf CTR gains `>= +1.0 pp` cleanly without reducing APV by `> 1.5 pp`. **Kill** if `< +0.5 pp` across 10 pairs.
- **Network-Grade `$0` Evolution (When Ready Without Breaking 1-Product Grid):**
  1. **Golden Hour `1280x720` / `Wednesday Spotlight` Long-Form Adaptation:** Right `60%` clean sharp image, left `40%` dark gradient fade + `2–3` huge words + top-left bug pill (`Zero` tiny kicker, zero center overlay).
  2. **Episodic / Serial Pill Mark (`[EP 75]` / `[PART 2]`):** Place inside top-right opposite the top-left brand pill (`balance symmetry`, only on breakouts/revisits!).
  3. **TikTok / FB Clean Cover Export:** Render clean top-centered variant at `y <= 74%` for TikTok profile grid where captions/titles consume bottom `26%`.

---

## [Cherie decision]
- `[Cherie decision]` Switch **Golden Hour (`#C97800`) logo pill text ink** immediately from white (`3.40:1` WCAG AA fail) to **`#1B1204` dark ink (`5.44:1` pass)** — or shift Golden Hour accent colorway slightly deeper/navy so AiD Red (`#E10600`) & GH Amber don't merge (`29.3` RGB distance) for deuteranopic male/female viewers? (**Adopt Pill Ink Fix Immediately** / Also Shift Band Palette)
- `[Cherie decision]` Authorize Moth's **10-pair Thumbnail A/B Test** comparing **`No tiny kicker + 77.5% UI-safe text bottom`** against the current **`Kicker + 84.5%`** template? (**Adopt** / Keep `84.5%` as-is)
- `[Cherie decision]` Enforce **head-top alignment (`head_top_y`) + clean pre-caption source frame lock (`overlay_guard` clean)** during Moth's ongoing `ep01–ep51` & `ep52–ep75` batch thumbnail rebuild? (**Adopt** / Reject)
- `[Cherie decision]` Approve `2-word` name/price-pair exception (`$48 -> $71`, `MICK JAGGER`) to the strict one-accent-word headline rule when a 1-word highlight splits a proper noun? (**Adopt Exception** / Keep Strict 1-Word)
