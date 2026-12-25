# Loop Soup — Swappable Character Production & Proven-Match Press (`neon-swappable-production/`)

> **Cast Lock Status:** Final characters are **NOT locked**. Characters are swappable plugins (`character-packs/<pack_id>/`). Swapping `--character-pack primitive_shapes | neon_creatures | moth_mechanics` changes **only** character visuals while keeping rule, timing, container, sound, and zero-fade seam identical.

## Quick Setup (Mac & Linux VM)

```bash
cd tasking/loop-dominance-1000-2026-12-25/neon-swappable-production
bash setup_venv.sh   # Creates local .venv (no PEP 668 system pip breakage)
```

*(On Cherie's Mac, `./press` and `python3 press.py` also auto-discover the existing `.venv` cleanly via `engine/bootstrap.py`.)*

---

## Thin `press` CLI Commands (Exact Mac & Linux VM Usage)

```bash
# 1. Render a single candidate or Carbon inventory ID (swappable pack)
./press render --id PM-01 --character-pack neon_creatures
./press render --id LS-0001 --character-pack neon_creatures
./press render --engine grid_anomaly --role grid_specialist --character-pack moth_mechanics --container doors --duration 10

# 2. Batch render the 16 beautified proven-match candidates (or dry-run)
./press batch --queue PROVEN_16 --limit 5 --dry-run
./press batch --queue PROVEN_16 --limit 16

# 3. Swap-test proof across all 3 placeholder packs (identical rule, seed, timing, container, sound)
./press swap-test --engine grid_anomaly --packs primitive_shapes,neon_creatures,moth_mechanics
./press swap-test --engine arena_escape --packs primitive_shapes,neon_creatures,moth_mechanics
./press swap-test --engine merge_split --packs primitive_shapes,neon_creatures,moth_mechanics

# 4. Bake 100 transparent 512x512 sprites + 10x10 sprite-sheet.png + sprites.json
./press sprites --pack neon_creatures --character gloop --sheet

# 5. Verify all character packs (24/44/64/128/512px readability) and all rendered masters (<10 MB, SEAM-CHECK PASS)
./press verify --limit 100

# 6. Run automated pack contract & bad-pack failure tests
python3 tests/test_press_and_packs.py -v
```

---

## Folder Map

- `character-packs/` — Shared JS + Python rig (`shared_rig.js`, `shared_rig.py`) + 3 swappable placeholder packs (`primitive_shapes`, `neon_creatures`, `moth_mechanics`), each with `pack.json`, `characters.js`, `characters.py`, `readability_strip.png`, and `100` transparent `512×512` proof sprites (`300` total).
- `engine/` — `proven_engines.py` (8 proven-match archetypes + `merge_split`, true zero-fade 2-level Droste hole-zoom & analytical periodic closure), `containers.py` (10 thematic containers), `audio_synth.py` (measured Shepard rising-pitch circular Foley, final note == first), `seam_qa.py` (direct-pipe `<10 MB` 1080p60 verifier), `sprite_baker.py`, `measure_proven_channels.py`, `candidates_16.py`.
- `SOUND.md` — Live RAM acoustic measurements (`LUFS`, peak dBFS, hit density, spectral centroid) and synth recipes per format.
- `SPRITE_PIPELINE.md` — Hybrid AI-turnaround + locked vector rig workflow to bake 100 sprites for any final cast in `< 25 min`.
- `PROVEN_16_RANKED.md` — All 16 beautified proven-match candidates ranked against verified recent medians of `@BallVerse22`, `@GridLoops`, `@oddlumelab`, and `@zackdfilms`.
- `renders/swap_proofs/` — 9 swap-proof renders (`grid_anomaly`, `arena_escape`, `merge_split` × 3 packs + 3-pack side-by-side comparison strips).
- `renders/proven_16/` — 16 beautified proven-match renders (`master.mp4 < 10 MB`, `preview540.mp4`, wordless huge-character `thumbnail.png`, `contact-sheet.jpg`, `seam-strip.jpg`, `SEAM-CHECK.md` **PASS**).
