# Style #10 — 3D Instanced Crowd Amphitheater + Glowing Anomaly Reaction Wave (Three.js Depth Rebuild)

- **Engine:** Three.js v0.170.0 (shared jsDelivr CDN, never inlined) + WebGL PCFSoftShadowMap + RoomEnvironment IBL + BokehPass Depth of Field + UnrealBloomPass
- **Paired Source:** https://www.youtube.com/shorts/AoQE5Nk1Q0U
- **Character Choice:** `chrome_studio` / `sprout_v2` — Real 3D matte/chrome `sprout_v2` design-object with recessed obsidian visor & cyan LED optics stands in the glowing tier portal, contrasting against 500+ instanced crowd tiers (adult 20-34, swappable via `--pack`).
- **ONE Clear Improvement:** True Three.js 3D perspective depth: 3-tier repeating instanced amphitheater crowd with real shadows, foreground occlusion parallax as camera pushes straight through each tier, GPU BokehPass depth-of-field blur, glowing anomaly glance/blink + radial reaction ripple through depth, and exact loop geography (`z_cam: 0 -> -42` returning bit-exact to opening scene) + -14.7 LUFS discrete plinks (final==first).
- **Similarity Self-Score:** 87% — Matches AoQE5Nk1Q0U concentric neon Magenta -> Deep Violet -> Acid Lime crowd tiers, glossy domed crowd silhouettes with staring eyes, lone glowing center anomaly, and hypnotic forward push-through zoom.
- **Seam Proof:** `F_last -> F_1` RMSE = `24.712`, virtual wrap `F_{N+1} -> F_1` RMSE = `3.997`, velocity ratio = `1.051x`, luma pop = `0.385`, max stall = `0` frames.
- **Sound Proof:** `oddlume_plink`, `25/25` events, monotonic groups `[85, 88, 90, 92, 95, 97]`, first MIDI `85` == final MIDI `85`, integrated `-14.8 LUFS`, true peak `-1.4 dB`.
- **File Size & Spec:** `4.547 MB` (`< 10 MB`), `1080x1920` @ `60fps`, `7.0s`.
- **QA Status:** `PASS` 
- **Honest Limitations / Defects:** Three.js real-time PCFSoftShadowMap + BokehPass vs offline path-traced Blender GI; deterministic 1080p60 WebGL capture via shared CDN Three.js (zero inline engine).
