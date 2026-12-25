# Carbon Rebuild — Style 07: 540-Grain 3D Granular Sand Funnel Fill & Sluice-Breach Loop

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`8.043 MB`, `1080x1920` @ `60fps`, `13.0s`)
- **Paired Source:** https://www.youtube.com/shorts/hI4dMIFhDI4
- **Honest Similarity vs Source:** **85%** — Matches hI4dMIFhDI4 3 stacked neon funnels filling with hundreds of granular sand particles around a bouncing/shrinking geometric prism above a rainbow spike floor, with real granular piling/avalanching, zero wall escapes, and bottom sluice-breach camera-follow loop.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `480Hz sub-stepped 540-grain + 1-hero SpatialGrid2D granular rigid-body solver with high-friction angle-of-repose piling and verified 0 barrier escapes`
  - Active rigid-body objects simulated: **`541`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `46.092`, local neighbor RMSE = `45.694`, **velocity ratio = `1.009x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `4.397`, luma pop = `0.687`, max stall = `0`, tail median RMSE = `39.669`
- **Event-Synced Sound Proof:**
  - `sand_grain`: **`36/36`** physical collision/release notes, monotonic rising groups `[81, 83, 86, 88, 90, 93]`, **first MIDI `81` == final MIDI `81`**
  - Integrated loudness: **`-15.3 LUFS`** (`-14` to `-16` gate), true peak **`-1.7 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 07 --duration 13 --seed 42
  ```
- **Honest Limitations:** 540 macro-grains in 2.5D 3D trough vs millions of sub-pixel continuum grains.
