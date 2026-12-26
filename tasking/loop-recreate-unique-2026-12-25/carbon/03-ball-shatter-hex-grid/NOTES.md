# Carbon Rebuild — Style 03: 3D Glossy Sphere Shatter on Thick Recessed Cobalt Hex Grid

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`6.292 MB`, `1080x1920` @ `60fps`, `10.0s`)
- **Paired Source:** https://www.youtube.com/shorts/O2JxNc8BsnY
- **Honest Similarity vs Source:** **86%** — Matches O2JxNc8BsnY thick extruded cobalt-blue 3D honeycomb hex floor, glossy purple & emerald 3D spheres dropping with real gravity, shattering on impact into 3D beveled black-interior shards that fly outward & toward camera with BokehPass depth blur and real shadows, plus reverse-impulse magnetic reassembly seam.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `3D rigid-body projectile & floor/hex-rim impulse shatter solver (44 tumbling 3D polyhedral shards with angular momentum, restitution, friction, and exact time-reversible seam closure)`
  - Active rigid-body objects simulated: **`46`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `22.387`, local neighbor RMSE = `13.806`, **velocity ratio = `1.622x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `3.278`, luma pop = `0.259`, max stall = `0`, tail median RMSE = `6.115`
- **Event-Synced Sound Proof:**
  - `glass_shard`: **`34/34`** physical collision/release notes, monotonic rising groups `[78, 81, 83, 85, 88, 90]`, **first MIDI `78` == final MIDI `78`**
  - Integrated loudness: **`-15.0 LUFS`** (`-14` to `-16` gate), true peak **`-3.0 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 03 --duration 10 --seed 42
  ```
- **Honest Limitations:** Pre-fractured Voronoi shard hulls rather than real-time boolean mesh CSG.
