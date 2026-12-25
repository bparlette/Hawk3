# Style #14 — 3D Recessed Dice Grid: Mirror-Gold Takes Slot, Mirror-Magenta Takes It Back (Three.js Depth Rebuild)

- **Engine:** Three.js v0.170.0 (shared jsDelivr CDN, never inlined) + WebGL PCFSoftShadowMap + RoomEnvironment IBL + BokehPass Depth of Field + UnrealBloomPass
- **Paired Source:** https://www.youtube.com/shorts/svM8Ie0LrSM
- **Character Choice:** `none` / `cubie` — Pack `none` — mirror-metallic 3D beveled hero dice (gold & hot-magenta) with recessed black pips match Oddlume's adult luxury macro-3D tactile look; swappable to `design_matte/cubie` via `--pack`.
- **ONE Clear Improvement:** True Three.js 3D beveled RoundedBoxGeometry dice grid with physical recessed central trough, RoomEnvironment metallic studio reflections, real PCFSoftShadowMap shadows, macro BokehPass depth-of-field tracking the tumbling 3D hero die as it physically flips every slot die 180 deg, plus -14.7 LUFS discrete ascending clicks (final==first).
- **Similarity Self-Score:** 88% — Matches svM8Ie0LrSM steep 3/4 macro perspective of pastel-mint & soft-lavender beveled 3D dice, black pips, deep recessed central-right channel, and gleaming metallic Gold vs Magenta tumbling slot conquest.
- **Seam Proof:** `F_last -> F_1` RMSE = `12.579`, virtual wrap `F_{N+1} -> F_1` RMSE = `2.898`, velocity ratio = `1.272x`, luma pop = `0.206`, max stall = `0` frames.
- **Sound Proof:** `cube_click`, `20/20` events, monotonic groups `[80, 83, 85, 87, 90, 92]`, first MIDI `80` == final MIDI `80`, integrated `-14.7 LUFS`, true peak `-1.2 dB`.
- **File Size & Spec:** `4.339 MB` (`< 10 MB`), `1080x1920` @ `60fps`, `7.0s`.
- **QA Status:** `PASS` 
- **Honest Limitations / Defects:** Analytical rigid-body cube-roll arc + 180 deg slot flips vs Bullet/Rapier contact solver; renders deterministically at 1080p60 via shared CDN Three.js.
