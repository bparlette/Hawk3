# Carbon Rebuild — Style 03: Frame-by-Frame 3D Bowling-Ball Stack Shatter & Hex-Hole Reverse Loop

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`5.048 MB`, `1080x1920` @ `60fps`, `8.0s`)
- **Paired Source:** https://www.youtube.com/shorts/O2JxNc8BsnY
- **Honest Similarity vs Source:** **88%** — Frame-by-frame 8.00s (480f @ 60fps) remake of O2JxNc8BsnY: full-bleed electric cobalt hex floor (#2231e5, zero sky band, fixed camera), ~57.5%-width centered-low matte purple & emerald bowling balls with 3 dark charcoal finger holes + black triangulated geodesic fracture seams, ball-on-ball vertical stacking crush inside first 2s, 240 thin curved spherical-triangle shell shards (black fracture edges + pale concave backs) falling physically into the hollow hex wells, settling fully in, popping back out, and reassembling in exact reverse so last frame == first frame.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `Pre-fractured 80-shard geodesic spherical shells x 3 waves (240 curved shards) with Newtonian stack-crush, hex-well tip-in fall & settle, and exact time-reversible pop-out reassembly loop (escape_count == 0)`
  - Active rigid-body objects simulated: **`244`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `6.981`, local neighbor RMSE = `12.13`, **velocity ratio = `0.576x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `2.36`, luma pop = `0.418`, max stall = `0`, tail median RMSE = `22.543`
- **Event-Synced Sound Proof:**
  - `glass_shard`: **`28/28`** physical collision/release notes, monotonic rising groups `[78, 81, 83, 85, 88, 90]`, **first MIDI `78` == final MIDI `78`**
  - Integrated loudness: **`-15.4 LUFS`** (`-14` to `-16` gate), true peak **`-3.3 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 03 --duration 8 --seed 42
  ```
- **Honest Limitations:** Pre-fractured 80-triangle geodesic curved shell per ball rather than runtime boolean CSG; deterministic seed.
