# NEON — Loop Soup Unique Proven Styles Recreation (`bparlette/Hawk3`)

Recreated all **16 unique silent viral loop styles** from `../NEON.md` (1–10 silent slate + 11–16 second slate) **plus Style 08b** (Cherie's Dec 25 10:04 AM ET 180-ball bottleneck downward-scroll variant) and **two 3-pack character swap proofs** (`01-grid-hole-zoom-anomaly/swap_proof_3packs.jpg` and `08-water-funnel-morph/swap_proof_3packs.jpg`).

## Verification Summary
- **All 17 builds PASS:** `True` (1080×1920, 60fps, every master `< 10 MB`, integrated loudness `-14.0` to `-16.0 LUFS`, true peak `<= -1.0 dB`, discrete event-synced MIDI plinks `note_count == event_count` with `final_midi == first_midi`, zero voice, zero burned English, zero baby tropes, zero borrowed IP, `0` stall frames).
- **Character packs (adult 20–34 minimal design-objects, swappable):** `design_matte`, `chrome_studio`, `none` (`cubie`, `bolt`, `nib`, `sprout_v2`).
- **Moth Water Arena HTML note:** `~/workspace/proactivity/neon-water-arena-2026-12-25/index.html` (referenced in `NEON.md` line 313) is not currently committed in `bparlette/Hawk3`; Style `08-water-funnel-morph` already ships Cherie's bust-through-bottom camera-follow loop + adult character swap + zero burned English, and once Moth pushes that HTML into `Hawk3`, Neon can patch it in place too.

## Moth Rerun Commands (Mac & Linux VM)
```bash
cd tasking/loop-recreate-unique-2026-12-25/neon
./press --style 01
./press --style 08 --pack chrome_studio --char nib --duration 13
./press --style 80 --pack none
./press --style 01 --swap-proof --char cubie --duration 9
./press --style 08 --swap-proof --char nib --duration 13
```

## Complete 17-Build Delivery Table (Paired Sources, Metrics & Verified Commits)

| # | Folder | Paired Source | Sim % | Character | Dur | Size (MB) | LUFS / Peak | Notes (First→Final) | Seam RMSE / VR / Stalls | QA | Commit |
|---|---|---|---:|---|---:|---:|---|---|---|---:|---|
| 01 | `01-grid-hole-zoom-anomaly/` |  |  |  | 9s | 5.991 | -15.8 / -1.9 dB | `31/31 (85->85)` | `43.4` / `1.00x` / `0` | PASS | `ff8bf9b` |
| 02 | `02-table-hop-floor-fill/` |  |  |  | 7s | 3.111 | -14.8 / -1.7 dB | `13/13 (76->76)` | `27.5` / `1.03x` / `0` | PASS | `b7497ba` |
| 03 | `03-ball-shatter-hex-grid/` |  |  |  | 10s | 6.358 | -14.7 / -2.1 dB | `26/26 (78->78)` | `41.6` / `5.84x` / `0` | PASS | `e476800` |
| 04 | `04-gold-cube-layers-white-anomaly/` |  |  |  | 7s | 4.878 | -14.7 / -1.2 dB | `25/25 (82->82)` | `14.1` / `1.01x` / `0` | PASS | `3a99c5b` |
| 05 | `05-endless-dice-layers-merge/` |  |  |  | 7s | 4.800 | -14.8 / -1.6 dB | `19/19 (84->84)` | `22.7` / `1.10x` / `0` | PASS | `b40e40d` |
| 06 | `06-macro-superzoom-arrow/` |  |  |  | 10s | 2.374 | -15.1 / -1.4 dB | `17/17 (78->78)` | `9.4` / `1.17x` / `0` | PASS | `25a5d49` |
| 07 | `07-sand-arena-fill/` |  |  |  | 13s | 3.134 | -14.8 / -1.5 dB | `32/32 (81->81)` | `10.0` / `1.29x` / `0` | PASS | `ff01347` |
| 08 | `08-water-funnel-morph/` |  |  |  | 13s | 1.946 | -14.7 / -1.2 dB | `28/28 (79->79)` | `22.1` / `6.52x` / `0` | PASS | `43a2ff4` |
| 08b | `08b-hundreds-balls-bottleneck/` |  |  |  | 13s | 6.720 | -14.8 / -1.4 dB | `30/30 (80->80)` | `25.5` / `1.10x` / `0` | PASS | `9057525` |
| 09 | `09-infinite-cube-droste/` |  |  |  | 7s | 1.553 | -15.1 / -1.0 dB | `14/14 (83->83)` | `8.1` / `0.99x` / `0` | PASS | `1cf2cfc` |
| 10 | `10-crowd-anomaly-reaction/` |  |  |  | 7s | 4.897 | -14.7 / -1.3 dB | `24/24 (85->85)` | `55.2` / `0.99x` / `0` | PASS | `09f9843` |
| 11 | `11-closing-spike-arena-escape/` |  |  |  | 13s | 1.365 | -15.1 / -1.3 dB | `26/26 (76->76)` | `1.4` / `0.37x` / `0` | PASS | `b73676d` |
| 12 | `12-shape-morph-circle-guess/` |  |  |  | 13s | 1.858 | -14.8 / -1.4 dB | `24/24 (74->74)` | `5.0` / `0.55x` / `0` | PASS | `56e972b` |
| 13 | `13-maze-reboot-spark-escape/` |  |  |  | 8s | 5.486 | -14.8 / -1.3 dB | `25/25 (84->84)` | `33.6` / `6.02x` / `0` | PASS | `ad834e9` |
| 14 | `14-dice-slot-steal-flip/` |  |  |  | 7s | 2.341 | -14.7 / -1.2 dB | `20/20 (80->80)` | `12.1` / `3.58x` / `0` | PASS | `64ed897` |
| 15 | `15-color-escape-race-guess/` |  |  |  | 13s | 1.091 | -14.8 / -1.5 dB | `24/24 (78->78)` | `9.0` / `5.71x` / `0` | PASS | `4866e72` |
| 16 | `16-hazard-acid-arena/` |  |  |  | 13s | 2.093 | -14.9 / -2.0 dB | `26/26 (76->76)` | `10.4` / `4.35x` / `0` | PASS | `ed4f801` |

## Character Swap Proofs
- **Style 01 (`01-grid-hole-zoom-anomaly/swap_proof_3packs.jpg`):** `design_matte` (`cubie`) vs `chrome_studio` (`cubie`) vs `none` — identical 9× Euclidean fractal grid, timing, audio (`31/31`, `85->85`), and seam.
- **Style 08 (`08-water-funnel-morph/swap_proof_3packs.jpg`):** `design_matte` (`nib`) vs `chrome_studio` (`nib`) vs `none` — identical 3-funnel water physics, bust-through-bottom camera-follow loop, and pentatonic plinks (`28/28`, `79->79`).

## Three.js 3D Depth Rebuilds (Shared jsDelivr CDN v0.170.0 — Never Inlined)

Rebuilt **Styles 10, 14, and 01** in real Three.js WebGL (`three/render_three.mjs`, `three/packs3d.mjs`, `three/run_three_style.py`, auto-dispatched by `./press --style <10|14|01>`) with real 3D geometry, `RoomEnvironment` IBL reflections, `PCFSoftShadowMap` shadows, foreground occlusion parallax, GPU `BokehPass` depth of field, subtle `UnrealBloomPass`, and exact frame-wrap loop geography (`F_{N+1} == F_1`).

| # | Folder | Paired Source | Sim % | Size (MB) | LUFS / Peak | Notes (First→Final) | Seam RMSE / Wrap RMSE / VR / Stalls | Commit |
|---|---|---|---:|---:|---|---|---|---|
| 10 | `10-crowd-anomaly-reaction/` | https://www.youtube.com/shorts/AoQE5Nk1Q0U | 87% | 4.550 | -14.8 / -1.4 dB | `25/25 (85->85)` | `24.72` / `4.05` / `1.066x` / `0` | `a2b4dde` |
| 14 | `14-dice-slot-steal-flip/` | https://www.youtube.com/shorts/svM8Ie0LrSM | 88% | 4.339 | -14.7 / -1.2 dB | `20/20 (80->80)` | `12.58` / `2.90` / `1.272x` / `0` | `4d14608` |
| 01 | `01-grid-hole-zoom-anomaly/` | https://www.youtube.com/shorts/mx_89Vcytag | 88% | 5.739 | -14.8 / -1.6 dB | `31/31 (85->85)` | `13.88` / `4.36` / `0.936x` / `0` | `fd75ffe` |

- **3D Character Swap Proofs (`design_matte` / `chrome_studio` / `none`):**
  - Style 10 (`0393a30`): `10-crowd-anomaly-reaction/swap_proof_3packs.jpg`
  - Style 01 (`68b6eee`): `01-grid-hole-zoom-anomaly/swap_proof_3packs.jpg`
