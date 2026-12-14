# Thumbnail System — one product, distinct style/colorway per channel (Dec 13, 2026)

Problem it fixes: Shorts grid looked chaotic — black bars, burned handles/captions
at random heights, yellow text wherever, no recognizable family.

## The template (identical geometry on every thumb, every channel)
Canvas 1080×1920 (Shorts). Long-form 1280×720 uses same elements, bug top-left,
headline bottom-left.

1. **Full-bleed, no black bars.** Image reaches every edge. Landscape source =
   blurred + darkened fill of the same frame behind a sharp subject band
   (fixed height 960px, top at y=190). Never letterbox, never stretch.
2. **Channel strip:** 16px bar top + 20px bar base, full width, channel color.
   The corporate frame — grid reads as rows of one brand.
3. **Logo bug:** pill top-left (x=48, y=52), play-dot + channel name, white on
   channel color. Same spot/size always. Replaces burned @handle text.
4. **Kicker (variant A only):** tracked small caps above headline + 72px accent rule.
   AiDiaries `VIRAL MOMENT` · Group Chat `THE VERDICT` / `DEBATE ROUND 2` ·
   Golden Hour `MEMORY LANE` / `WHERE ARE THEY NOW`.
5. **Headline:** max 4 words, 2 lines, left-aligned x=64, uppercase
   Noto Sans Display Condensed ExtraBold (free, installed), auto-fit ≤196px,
   white with exactly ONE accent word (the number or verdict word).
   **Narrow 2-word exception ADOPTED (Cherie, Dec 13, 2026):** the accent
   may span TWO words ONLY when they are a proper name or inseparable phrase
   (e.g. MICK JAGGER, ARMY NAVY) — never two separate emphasis words.
   Proper names are the hook; splitting one in color reads as a mistake at
   phone size. Grid coherence comes from geometry/colorway, not accent count.
6. **A/B test ADOPTED (Cherie, Dec 13, 2026):** A = text ends 84.5% + kicker
   (control); B = text ends 77.5%, NO kicker (Neon R3 measured A overlaps
   2-line Shorts title chrome by 122px). Accent rule kept in both. Assign
   alternating per channel in publish/inventory order, log assigned_variant
   in manifest, review after 20 uploads or 14 days (median 48h views +
   viewed-vs-swiped where available), Cherie picks winner before either
   becomes sole default. Generator: make(..., variant="A"|"B").
7. **Grade:** saturation 1.10, contrast 1.06, sharpen; Golden Hour +warm.
   Bottom gradient scrim (not a bar) under headline only.

## Colorways (only thing that changes per channel)
| Channel | Bar/bug | Accent word/kicker |
|---|---|---|
| AiDiariesDaily | red `#E10600` | yellow `#FFD400` |
| The Group Chat Replay | plum `#5E2750` | blush `#FFB3C7` |
| Golden Hour Rewind | amber `#C97800` | cream `#FFE8B0` |
| ReadDash | orange `#EE7928` on cream | navy `#1B3F63` Andika Bold, word-as-headline, no photo |

## Production rules
- Grab the thumb frame from the CLEAN source clip before captions/handle burn-in.
  Finished-video frames are compromised (captions, chyrons, letterbox) — mockup
  here had to crop around them; production won't.
- Face/subject in the sharp band, eyes above headline, never covered by text.
- Headline ≠ title: thumb sells the number/verdict, title carries name+search terms.
- No other text on the thumb. No arrows, circles, emojis, fake UI.
- First frame of the video = this thumbnail (existing improvement #1), so grid,
  feed, and opening frame match.

## Files
- `grid-9.jpg` — 3×3 mockup (3 per channel) at Shorts-shelf proportions
- `anatomy.jpg` — labeled template sheet
- `thumbs/01–09-*.jpg` — individual 1080×1920 samples
- `build_thumbs.py` — reusable generator: `make(frame, channel, kicker, lines, accent_words, out, box=clean_region)`
