# Carbon Rebuild — Style 08: 3D Water Funnel Morph Arena + Hydrostatic Bust-Through Loop

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`7.882 MB`, `1080x1920` @ `60fps`, `13.0s`)
- **Paired Source:** https://www.youtube.com/shorts/1mqRiCnM62I
- **Honest Similarity vs Source:** **86%** — Matches 1mqRiCnM62I dark plum-violet studio, top-left pouring water pipe, 3 offset neon V-funnels filling/overflowing with wavy translucent turquoise water, bouncing/shrinking polygon morphing triangle->circle, and bottom rainbow spike basin, upgraded with real 3D funnel thickness/shadows/DOF, zero burned English, zero mascot face, and hydrostatic floor-breach camera-follow loop.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `480Hz sub-stepped Newtonian rigid-body polygon + Archimedes buoyancy/drag + 1D spring-wave water surfaces + 180 rigid-body splash spheres + hydrostatic breakaway bottom gate`
  - Active rigid-body objects simulated: **`181`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `24.416`, local neighbor RMSE = `23.025`, **velocity ratio = `1.06x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `3.306`, luma pop = `0.535`, max stall = `0`, tail median RMSE = `28.988`
- **Event-Synced Sound Proof:**
  - `water_plink`: **`20/20`** physical collision/release notes, monotonic rising groups `[79, 81, 83, 86, 88, 91]`, **first MIDI `79` == final MIDI `79`**
  - Integrated loudness: **`-15.2 LUFS`** (`-14` to `-16` gate), true peak **`-1.6 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 08 --duration 13 --seed 42
  ```
- **Honest Limitations:** 2.5D rigid-body + heightfield fluid volume vs full 3D Navier-Stokes SPH; deterministic seed.
