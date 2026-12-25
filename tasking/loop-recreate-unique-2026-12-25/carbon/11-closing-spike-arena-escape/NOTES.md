# Carbon Rebuild — Style 11: 3D Closing V-Funnel & Crystal Spike Escape Arena

- **Preview:** `preview540.mp4` | **Master:** `master.mp4` (`5.967 MB`, `1080x1920` @ `60fps`, `13.0s`)
- **Paired Source:** https://www.youtube.com/shorts/ChWH4ZfeCHM
- **Honest Similarity vs Source:** **85%** — Matches ChWH4ZfeCHM 3 stacked neon V-funnels with closing escape throats and 3 giant faceted shifting-color crystal spikes at bottom, rebuilt with real thick 3D neon rails, real rigid-body wall bounces (zero line-clipping), no borrowed IP/character face, and vertical camera-follow loop.
- **Characters:** **NONE** (pure glossy 3D geometric objects/balls/tiles only; zero faces, zero mascots, zero borrowed IP, zero burned English).
- **Physics & Barrier Containment Proof:**
  - Solver: `480Hz sub-stepped rigid-body polygon colliding against moving closing-throat thick 3D wall segments + crystal spike deflectors (escape_count == 0)`
  - Active rigid-body objects simulated: **`1`**
  - Verified barrier escapes (`escape_count`): **`0`** (checked on every substep)
- **Frame-Exact Seam Proof:**
  - `F_last -> F_1` seam RMSE = `19.774`, local neighbor RMSE = `18.647`, **velocity ratio = `1.06x`** (gate `0.50–2.00`)
  - Virtual wrap `F_{N+1} -> F_1` RMSE = `2.194`, luma pop = `0.348`, max stall = `0`, tail median RMSE = `23.068`
- **Event-Synced Sound Proof:**
  - `oddlume_plink`: **`29/29`** physical collision/release notes, monotonic rising groups `[76, 79, 81, 84, 88, 91]`, **first MIDI `76` == final MIDI `76`**
  - Integrated loudness: **`-15.3 LUFS`** (`-14` to `-16` gate), true peak **`-2.3 dB`** (`<= -1.0 dB`)
- **Rerun Command (Moth Parametric Press):**
  ```bash
  ./press --style 11 --duration 13 --seed 42
  ```
- **Honest Limitations:** Deterministic seed tuned so shrinking polygon narrowly clears closing throats via real bounces without getting permanently crushed.
