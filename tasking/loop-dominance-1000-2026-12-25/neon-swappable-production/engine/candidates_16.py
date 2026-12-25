"""
engine/candidates_16.py — The 16 Beautified Proven-Match Production Candidates (8 Ideas x 2 Variants)
+ Carbon Inventory Bridge (`../carbon-swappable-engines/inventory_1000.json` auto-discovery).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CARBON_INVENTORY_PATH = ROOT_DIR.parent / "carbon-swappable-engines" / "inventory_1000.json"

CANDIDATES_16: list[dict[str, Any]] = [
    {
        "id": "PM-01",
        "slug": "01_grid_anomaly_doors_v1",
        "engine": "grid_anomaly",
        "variant": 1,
        "role": "grid_specialist",
        "character_pack": "neon_creatures",
        "container": "doors",
        "duration_s": 10,
        "seed": 2501,
        "replicates_channel": "GridLoops (@GridLoops)",
        "channel_median_views": 467192,
        "channel_median_vpd": 188716,
        "improvement": "Active character builder (Nori) slams 6 doors around awake wrong-color Gloop + true 0-fade optical hole zoom + -2.0 dBFS Shepard wood-hop mix (+10 dB clearer than GridLoops -24.7 LUFS).",
    },
    {
        "id": "PM-02",
        "slug": "02_grid_anomaly_bricks_v2",
        "engine": "grid_anomaly",
        "variant": 2,
        "role": "grid_specialist",
        "character_pack": "moth_mechanics",
        "container": "bricks",
        "duration_s": 7,
        "seed": 2502,
        "replicates_channel": "Oddlume (@oddlumelab)",
        "channel_median_views": 66171,
        "channel_median_vpd": 29098,
        "improvement": "4x6 studded brick spiral with Dice-Cube mechanic builder hesitating over live recursive well + 2,045 Hz rapid snap-clicks matching Oddlume's 33.6M outlier.",
    },
    {
        "id": "PM-03",
        "slug": "03_arena_escape_rings_v1",
        "engine": "arena_escape",
        "variant": 1,
        "role": "physics_specialist",
        "character_pack": "neon_creatures",
        "container": "rings",
        "duration_s": 10,
        "seed": 2503,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "Expressive velocity-eyed Pip swarm (4->8->13) inside shrinking gold ring + seamless survivor-core hole zoom instead of hard cut end.",
    },
    {
        "id": "PM-04",
        "slug": "04_arena_escape_cups_v2",
        "engine": "arena_escape",
        "variant": 2,
        "role": "physics_specialist",
        "character_pack": "moth_mechanics",
        "container": "cups",
        "duration_s": 13,
        "seed": 2504,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "Triple counter-rotating notched ceramic shells with liquid droplet swarm + rising 2,060 Hz kalimba bounce notes wrapping final==first.",
    },
    {
        "id": "PM-05",
        "slug": "05_ski_slope_tables_v1",
        "engine": "ski_slope_balls",
        "variant": 1,
        "role": "light",
        "character_pack": "neon_creatures",
        "container": "tables",
        "duration_s": 10,
        "seed": 2505,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "Twin walnut ski-jump ramps with huge parabolic air-time & wrong-color Chirp lead racer draining into a zero-fade vortex portal.",
    },
    {
        "id": "PM-06",
        "slug": "06_ski_slope_dice_v2",
        "engine": "ski_slope_balls",
        "variant": 2,
        "role": "light",
        "character_pack": "primitive_shapes",
        "container": "dice",
        "duration_s": 7,
        "seed": 2506,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "Fast 7s 4-ledge switchback waterfall slalom with 13 racers banking tight corners into recursive bottom throat.",
    },
    {
        "id": "PM-07",
        "slug": "07_push_bigger_bricks_v1",
        "engine": "push_bigger_off",
        "variant": 1,
        "role": "heavy",
        "character_pack": "neon_creatures",
        "container": "bricks",
        "duration_s": 10,
        "seed": 2507,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "4-stage size escalation (1x->4.8x colossal Crusty boss) with 0.45s cliff-edge teeter suspense before plunge into zero-fade abyss portal.",
    },
    {
        "id": "PM-08",
        "slug": "08_push_bigger_drawers_v2",
        "engine": "push_bigger_off",
        "variant": 2,
        "role": "heavy",
        "character_pack": "moth_mechanics",
        "container": "drawers",
        "duration_s": 13,
        "seed": 2508,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "Heavy anvil-block mechanic stair cascade on apothecary drawers with escalating sub-thump impacts + clean cliff-portal loop.",
    },
    {
        "id": "PM-09",
        "slug": "09_washer_brick_doors_v1",
        "engine": "washing_machine_brick",
        "variant": 1,
        "role": "hero",
        "character_pack": "neon_creatures",
        "container": "doors",
        "duration_s": 10,
        "seed": 2509,
        "replicates_channel": "Zack D. Films (@zackdfilms)",
        "channel_median_views": 2739863,
        "channel_median_vpd": 2866073,
        "improvement": "100% wordless global-feed destruction loop: spinning washer drum + violent red brick shaking cabinet 4px->36px, cracking glass door, and zooming straight down the porthole.",
    },
    {
        "id": "PM-10",
        "slug": "10_washer_brick_bricks_v2",
        "engine": "washing_machine_brick",
        "variant": 2,
        "role": "hero",
        "character_pack": "moth_mechanics",
        "container": "bricks",
        "duration_s": 7,
        "seed": 2510,
        "replicates_channel": "Zack D. Films (@zackdfilms)",
        "channel_median_views": 2739863,
        "channel_median_vpd": 2866073,
        "improvement": "7s twin-brick overdrive spin dryer tossing capsule bots with accelerating 3->9/s metallic thumps into zero-fade hub dive.",
    },
    {
        "id": "PM-11",
        "slug": "11_splash_heights_cups_v1",
        "engine": "splash_water_heights",
        "variant": 1,
        "role": "heavy",
        "character_pack": "neon_creatures",
        "container": "cups",
        "duration_s": 10,
        "seed": 2511,
        "replicates_channel": "Zack D. Films (@zackdfilms)",
        "channel_median_views": 2739863,
        "channel_median_vpd": 2866073,
        "improvement": "Sound-off readable 1/2/3 height dive tank with instant ✗/✗/✓ depth-threshold payoff, turquoise crown spray, and submerged bubble-well loop.",
    },
    {
        "id": "PM-12",
        "slug": "12_splash_heights_eggs_v2",
        "engine": "splash_water_heights",
        "variant": 2,
        "role": "heavy",
        "character_pack": "moth_mechanics",
        "container": "eggs",
        "duration_s": 13,
        "seed": 2512,
        "replicates_channel": "Zack D. Films (@zackdfilms)",
        "channel_median_views": 2739863,
        "channel_median_vpd": 2866073,
        "improvement": "13s heavy mechanic block hydro-plunge test with longer suspense hang-time and sparkling target-bell chord.",
    },
    {
        "id": "PM-13",
        "slug": "13_death_gears_rings_v1",
        "engine": "internal_death_gears",
        "variant": 1,
        "role": "splitter",
        "character_pack": "neon_creatures",
        "container": "rings",
        "duration_s": 10,
        "seed": 2513,
        "replicates_channel": "BallVerse (@BallVerse22) + Zack D. Films",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "4 counter-rotating crusher gears with > < impact faces & spark bursts as Inky swarm threads the central axle portal.",
    },
    {
        "id": "PM-14",
        "slug": "14_death_gears_teeth_v2",
        "engine": "internal_death_gears",
        "variant": 2,
        "role": "light",
        "character_pack": "moth_mechanics",
        "container": "teeth",
        "duration_s": 7,
        "seed": 2514,
        "replicates_channel": "BallVerse (@BallVerse22) + Zack D. Films",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "7s diamond-layout molar crusher chamber with spring-puck dodgers & crisp metallic tooth-ricochet Shepard notes.",
    },
    {
        "id": "PM-15",
        "slug": "15_gear_rain_books_v1",
        "engine": "gear_rain",
        "variant": 1,
        "role": "counter",
        "character_pack": "neon_creatures",
        "container": "books",
        "duration_s": 10,
        "seed": 2515,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "24 continuous Buzz/Gloop droplets chiming at 6.8 notes/s down 5 spinning paddle-gears into a zero-fade collector throat.",
    },
    {
        "id": "PM-16",
        "slug": "16_gear_rain_dice_v2",
        "engine": "gear_rain",
        "variant": 2,
        "role": "counter",
        "character_pack": "primitive_shapes",
        "container": "dice",
        "duration_s": 13,
        "seed": 2516,
        "replicates_channel": "BallVerse (@BallVerse22)",
        "channel_median_views": 106269,
        "channel_median_vpd": 22678,
        "improvement": "32-orb dense 7-pinwheel ASMR rain cascade proving primitive_shapes pack hits full visual/seam parity.",
    },
]


def resolve_inventory_entry(entry_id: str) -> tuple[dict[str, Any], str]:
    """
    Reads Carbon's `../carbon-swappable-engines/inventory_1000.json` if present in repo,
    otherwise resolves against `CANDIDATES_16` / deterministic `LS-0001..LS-1000` bridge.
    """
    if CARBON_INVENTORY_PATH.is_file():
        data = json.loads(CARBON_INVENTORY_PATH.read_text(encoding="utf-8"))
        items = data["entries"] if isinstance(data, dict) and "entries" in data else data
        for it in items:
            if it.get("id") == entry_id:
                return it, "carbon_inventory_1000.json"

    for c in CANDIDATES_16:
        if c["id"] == entry_id or c["slug"] == entry_id:
            return dict(c), "neon_proven_16"

    # Map LS-0001..LS-1000 deterministically onto our proven-match archetypes while awaiting Carbon push
    if entry_id.startswith("LS-") and entry_id[3:].isdigit():
        idx = max(0, int(entry_id[3:]) - 1)
        base = dict(CANDIDATES_16[idx % len(CANDIDATES_16)])
        base["id"] = entry_id
        base["slug"] = f"{entry_id.lower()}_{base['engine']}_{base['container']}"
        base["seed"] = 5000 + idx
        return base, "neon_bridge_awaiting_carbon_inventory"

    raise KeyError(f"Entry '{entry_id}' not found in Carbon inventory or Neon PROVEN_16")
