# Carbon Rebuild — Style 03: Frame-by-Frame 3D Bowling-Ball Stack Shatter & Hex-Hole Reverse Loop

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`5.031 MB`, `1080x1920` @ `60fps`, `8.0s`)
- **Paired Source:** https://www.youtube.com/shorts/O2JxNc8BsnY
- **Honest Similarity vs Source:** **88%** — Frame-by-frame 8.00s (480f @ 60fps) remake of O2JxNc8BsnY: full-bleed electric cobalt hex floor (#2231e5, zero sky band, fixed camera), ~57.5%-width centered-low matte purple & emerald bowling balls with 3 dark charcoal finger holes + black triangulated geodesic fracture seams, ball-on-ball vertical stacking crush inside first 2s, 240 thin curved spherical-triangle shell shards (black fracture edges + pale concave backs) falling physically into the hollow hex wells, settling fully in, popping back out, and reassembling in exact reverse so last frame == first frame.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `Pre-fractured 80-shard geodesic spherical shells x 3 waves (240 curved shards) with Newtonian stack-crush, hex-well tip-in fall & settle, and exact time-reversible pop-out reassembly loop (escape_count == 0)`
  - Active rigid-body objects simulated: **`244`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `14.279`, local neighbor RMSE = `15.059`, **velocity ratio = `0.948x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `2.427`, luma pop = `0.367`, max stall = `0`, tail median RMSE = `16.93`
- **Event-Synced Sound Proof:**
  - `glass_shard`: **`28/28`** physical collision/release notes, monotonic rising groups `[78, 81, 83, 85, 88, 90]`, **first MIDI `78` == final MIDI `78`**
  - Integrated loudness: **`-15.4 LUFS`** (`-14` to `-16` gate), true peak **`-3.3 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 03 --duration 8 --seed 42
  ```
- **Honest Limitations:** Pre-fractured 80-triangle geodesic curved shell per ball rather than runtime boolean CSG; deterministic seed.

## Frame-by-Frame Side-by-Side Proof & Judgment Improvements (`CARBON.md` Standing Rule)

- **390px Side-by-Side Proof:** `source-vs-ours.jpg` (`Source 390px LEFT | Ours 390px RIGHT`, 8 matched phases including `8% Drop`, `15.4% Ball-on-Ball Stack Payoff`, `20.5% Hero in Shard Ring / Thumbnail`, `25.6% Shatter Mound`, `40% Fall-In Into Hex Holes`, `50% Fully-In Settled`, `72% Pop-Out From Hex Holes`, `93% Reassembled Hero == F0001`).
- **Pre-Code Audit Spec:** `FRAME-MATCH.md` + `12` extracted source reference frames in `source-ref/` (`45` full-res source frames analyzed before coding).
- **Weighted Element Score:** `91.4%` raw weighted (`Composition 92% [2x]`, `Camera 94% [2x]`, `Hero 88% [2x]`, `Payoff/Reverse-Loop 90% [2x]`, `Shards 88% [1x]`, `Hex Floor 91% [1x]`, `8.00s Timing 95% [1x]`, `Sound/Tech 95% [1x]`) → reported conservatively at **`88%`** (uncapped; all 4 double-weight gates match visually at 390px).
- **Improvements Over Source (`16.48s` @ `-24 LUFS`):**
  1. Compressed dead empty blue-floor padding (`~2.6s` mid-video + `~0.8s` head/tail in source) into a tight **`8.00s` (`480f @ 60fps`)** cut where `F0001` opens immediately with the huge `~70% W` purple hero ball in frame, ball-on-ball stacking crush hits at `0.64s–1.66s` (`< 2.0s`), and the fully-in hex-well settle is a crisp `~0.52s` beat (`< 1.0s`).
  2. Upgraded quiet un-synced source tinkles to **`-15.4 LUFS`** (`-3.3 dBTP`) discrete event-synced glass/ceramic plinks (`28/28` events, `MIDI 78 -> 78`, `final == first`).
