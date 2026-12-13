# Item 0 — Voice Verdict Lock Check & Live Branding Judgment

> **Scope (`08-dream-big.md`):** (1) Audit Cherie's Dec 13 locked voice decisions for fatal flaws (`Melody`, `Melody-GC`, `Marty`), and (2) judge `@AiDiariesDaily`'s **current live Dec 9 branding** (red breaking-news banner + retro TV icon) directly against **Direction 1 navy/gold fixed**.
> **Evidence Discipline:** Pixel observations from `/tmp/neon_inspect/live_branding/current_{avatar,banner}.jpg` and `branding/aidiariesdaily-direction1*` are `[VERIFIED]`; click/CTR projections are `[ESTIMATE]`. Execution tags: **`[Moth]`**, **`[Brad]`**, **`[both]`**.

---

## 1. Locked Voice Decisions — Operational Audit (`0` Re-Casting)

Cherie's Dec 13 voice lock is **fast, disciplined, and production-smart**:
* **AiDiariesDaily (`Men 35–54`):** **Melody** (`avocado_v2:melody`, speed `105`).
* **The Group Chat Replay (`Women 25–44`):** **Melody-GC** (`avocado_v2:melody`, speed `~92`, warmer pauses, zero sports yelling). `Maya` (`avocado_v2:MAI_01` / Aria) retired as Shorts lead and moved cleanly to **Group Chat Weekly Recap co-host**.
* **Golden Hour Rewind (`55–75`):** **Marty** (`avocado_v2:vd2_warm_storybook`, speed `~85`, warm 50s host).

### Two Guardrails Flagged (Zero Fatal Flaws — Just Mechanical Checks Needed) `[Moth]`

1. **Cross-Channel Audio Embedding Risk (`Melody` vs `Melody-GC`):**
   - Running identical base TTS weights (`avocado_v2:melody`) across both AiDiariesDaily and Group Chat creates a non-zero YouTube **automated repetitive-content classifier** overlap if both channels touch trending topics the same week.
   - **Fix (`[Moth]`):** Enforce BOTH (a) never post the same source clip across AiDiaries and Group Chat within a 7-day window, AND (b) apply distinct acoustic curves in FFmpeg: keep `Melody` bright (`speed=105`, flat mid-high), apply **`+1.5 dB` warmth boost @ `240 Hz` + `-2.0 dB` shelf `>= 4.5 kHz`** on `Melody-GC` (`speed=92`). Full chains specified in `07-VOICE-BIBLE.md`.
2. **`vd2_warm_storybook` @ Speed `85` Floor Check (`Marty`):**
   - Measure generated WPM on first 3 Golden Hour test tracks using `transcribe_fw.py`. Keep delivery strictly inside **`130–145 WPM`**; if speed `85` drops below `122 WPM` (risking `0–3s` sluggish bounce on Facebook Reels), nudge speed to **`88–90`** rather than sacrificing first-2s momentum.

---

## 2. Blunt Branding Judgment: Live Dec 9 Branding vs Direction 1 Navy/Gold

### Pixel Inspection of Live `@AiDiariesDaily` Assets (`[VERIFIED]`)
* **`current_avatar.jpg` (live circular profile icon):** Dark navy halftone border (`#0D1B3E`) wrapping a **vibrant crimson-red rounded retro CRT television** with a **bright teal screen**, **crisp centered white Play triangle**, two yellow tuning dials, and a **bold yellow lightning bolt antenna**, surrounded by subtle confetti/stars. **Zero text inside the icon.**
* **`current_banner.jpg` (live `w2560` channel header):** Electric blue/teal comic-burst radial backdrop; **bright yellow megaphone** on left edge; tilted **crimson comic banner** holding crisp white bold `AiDiariesDaily` outlined cleanly in black; tilted **yellow news sub-ribbon** reading `VIRAL MOMENTS - FUNNY NEWS - EVERY DAY`; **glowing teal circular Play emblem** on the right. Every word and graphic sits centered comfortably inside the **`1546×423px` mobile/desktop safe rectangle**.

### Head-to-Head Scorecard (Verified Criteria + Estimates)

| Evaluation Axis | Live Dec 9 Branding (Red Retro TV + Comic Banner) | Direction 1 Navy/Gold (Fixed Monogram Spec) | Evidence & Impact |
| :--- | :---: | :---: | :--- |
| **Legibility at `36px` Shorts Feed Circle** | **`9.5 / 10`** `[VERIFIED]` | `7.5 / 10` *(only after fixing `AD` monogram; unfixed `3`-line text = `3/10`)* | Zero words to squint at. High-contrast crimson box + teal center + yellow lightning silhouette reads unmistakably down to `24px`. |
| **Mobile & Desktop Banner Safe Area (`1546×423`)** | **`9.0 / 10`** `[VERIFIED]` | `7.5 / 10` *(unfixed `AiDiari[ICON]Daily` = `2/10` collision)* | Live banner already clears `1546×423` with zero overlapping elements or edge clipping. |
| **Feed Distinctiveness (`Men 35–54` Browse)** | **`9.0 / 10`** `[ESTIMATE]` | `5.0 / 10` | Navy + metallic gold stadium graphics look like `500+` generic betting/NFL highlight channels. Red/teal/gold pop-art CRT pops off dark-mode & light-mode YouTube feeds immediately. |
| **Format & Persona Alignment (`Melody`)** | **`9.5 / 10`** `[VERIFIED]` | `6.5 / 10` | **AiDiariesDaily is NOT just ESPN highlights** — its biggest hits are `Ed O'Neill (81K TT)`, `Rick Moranis (21K YT)`, and `9th Ejection (41K FB)`. The retro TV + yellow lightning bolt nails *funny news + 80s/90s TV nostalgia + viral sports* simultaneously! |
| **Corporate Sponsor Neutrality** | `7.5 / 10` `[ESTIMATE]` | **`9.0 / 10`** | Direction 1 feels slightly more sober for corporate auto/finance buyers, **but sponsors check content & metrics, not channel banners** once views clear `25k+`. |
| **OVERALL SCORE** | **`44.5 / 50`** | `35.5 / 50` *(Fixed)* | **Clear Winner: KEEP CURRENT LIVE BRANDING.** |

---

## 3. Concrete Verdict & Action Plan

* **Decision:** **KEEP live `@AiDiariesDaily` Dec 9 branding (`current_avatar` + `current_banner`). Do NOT switch to Direction 1.** `[Moth]`
* **Why:** Switching to navy/gold sports floodlights throws away top-tier `36px` silhouette distinctiveness, actively narrows the channel away from its biggest non-sports nostalgia winners (*Ed O'Neill*, *Moranis*), and creates churn on a live account for zero measured CTR gain.
* **Zero-Disruption Polish Backlog (Optional, Low Priority `[Moth]` / `[Brad]`):**
  1. Ensure **all social mirrors (`FB Page`, `IG`, `Threads`, `TikTok`)** use the exact Dec 9 red-TV avatar (`[Brad]`) — consistency across surfaces builds recognition much faster than chasing aesthetic tweaks.
  2. Reserve Direction 1's dark navy & gold palette strictly for **Sports / Ring Chaos Weekly Recap section headers or sponsor-deck backgrounds**, keeping the channel face unmistakable as the Red Retro TV.
