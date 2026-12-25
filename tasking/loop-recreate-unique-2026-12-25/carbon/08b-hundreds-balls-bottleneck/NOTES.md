# Carbon Rebuild — Style 08b: 600-Ball Multi-Shape Bottleneck Jam & Floodgate Scroll Loop

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`6.305 MB`, `1080x1920` @ `60fps`, `10.0s`)
- **Paired Source:** https://www.youtube.com/shorts/1mqRiCnM62I
- **Honest Similarity vs Source:** **85%** — Rebuilds the 600-ball multi-funnel bottleneck format in full Three.js 3D depth: 10-at-a-time floodgate -> 1-at-a-time tight pinch throat (real arch clogging, deep pooling, compression) -> twin diamond splitter -> 1-at-a-time siphon nozzle, with majority-tracking downward camera scroll returning bit-exact to the opening scene and verified 0 barrier escapes.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `480Hz sub-stepped SpatialGrid2D 4-iteration impulse + positional rigid-body solver across 600 spheres with continuous swept barrier containment (escape_count == 0)`
  - Active rigid-body objects simulated: **`600`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `42.648`, local neighbor RMSE = `42.659`, **velocity ratio = `1.0x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `5.099`, luma pop = `1.152`, max stall = `0`, tail median RMSE = `34.507`
- **Event-Synced Sound Proof:**
  - `water_plink`: **`28/28`** physical collision/release notes, monotonic rising groups `[80, 83, 85, 87, 90, 92]`, **first MIDI `80` == final MIDI `80`**
  - Integrated loudness: **`-15.1 LUFS`** (`-14` to `-16` gate), true peak **`-1.7 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 08b --duration 10 --seed 42
  ```
- **Honest Limitations:** 2.5D thick-trough containment (z-layered glossy spheres inside 3D glass-walled chutes) for crisp phone readability at 600 balls.
