#!/usr/bin/env python3
"""
carbon/press.py — Parametric Carbon Three.js + Real Rigid-Body Physics Press CLI

Moth can rerun any rebuilt style alone by config flags (bad config fails loudly with exit code 2):
  ./press --style 08 [--duration 13] [--speed 1.0] [--palette neon] [--seed 42]
  ./press --style 08b [--count 600] [--throat 1.0] [--speed 1.0] [--duration 13] [--palette neon]
  ./press --style 11 [--duration 13] [--speed 1.0] [--gap 1.0]
  ./press --style 03 [--duration 10] [--shards 34] [--palette purple_emerald]
  ./press --style 07 [--count 520] [--duration 13] [--palette gold_cyan]
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

CARBON_DIR = Path(__file__).resolve().parent
NEON_DIR = CARBON_DIR.parent / "neon"
for p in (str(CARBON_DIR), str(NEON_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from lib.bootstrap import ensure_env  # noqa: E402

ensure_env()

if str(CARBON_DIR) not in sys.path:
    sys.path.insert(0, str(CARBON_DIR))
from qa_carbon import verify_and_package_carbon  # noqa: E402

VALID_PALETTES = {"neon", "cyber", "gold_cyan", "purple_emerald", "crimson_ice", "industrial"}

STYLE_REGISTRY: dict[str, dict[str, Any]] = {
    "08": {
        "slug": "08-water-funnel-morph",
        "sim": "styles/s08_sim.mjs",
        "scene": "styles/s08_scene.html",
        "default_duration": 13.0,
        "default_count": 180,
        "timbre": "water_plink",
        "scale_groups": [79, 81, 83, 86, 88, 91],
        "thumb_frac": 0.06,
        "title": "3D Water Funnel Morph Arena + Hydrostatic Bust-Through Loop",
        "source_url": "https://www.youtube.com/shorts/1mqRiCnM62I",
        "similarity_pct": 86,
        "similarity_notes": "Matches 1mqRiCnM62I dark plum-violet studio, top-left pouring water pipe, 3 offset neon V-funnels filling/overflowing with wavy translucent turquoise water, bouncing/shrinking polygon morphing triangle->circle, and bottom rainbow spike basin, upgraded with real 3D funnel thickness/shadows/DOF, zero burned English, zero mascot face, and hydrostatic floor-breach camera-follow loop.",
        "physics_summary": "480Hz sub-stepped Newtonian rigid-body polygon + Archimedes buoyancy/drag + 1D spring-wave water surfaces + 180 rigid-body splash spheres + hydrostatic breakaway bottom gate",
        "limitations": "2.5D rigid-body + heightfield fluid volume vs full 3D Navier-Stokes SPH; deterministic seed.",
    },
    "08b": {
        "slug": "08b-hundreds-balls-bottleneck",
        "sim": "styles/s08b_sim.mjs",
        "scene": "styles/s08b_scene.html",
        "default_duration": 10.0,
        "default_count": 600,
        "timbre": "water_plink",
        "scale_groups": [80, 83, 85, 87, 90, 92],
        "thumb_frac": 0.44,
        "title": "600-Ball Multi-Shape Bottleneck Jam & Floodgate Scroll Loop",
        "source_url": "https://www.youtube.com/shorts/1mqRiCnM62I",
        "similarity_pct": 85,
        "similarity_notes": "Rebuilds the 600-ball multi-funnel bottleneck format in full Three.js 3D depth: 10-at-a-time floodgate -> 1-at-a-time tight pinch throat (real arch clogging, deep pooling, compression) -> twin diamond splitter -> 1-at-a-time siphon nozzle, with majority-tracking downward camera scroll returning bit-exact to the opening scene and verified 0 barrier escapes.",
        "physics_summary": "480Hz sub-stepped SpatialGrid2D 4-iteration impulse + positional rigid-body solver across 600 spheres with continuous swept barrier containment (escape_count == 0)",
        "limitations": "2.5D thick-trough containment (z-layered glossy spheres inside 3D glass-walled chutes) for crisp phone readability at 600 balls.",
    },
    "11": {
        "slug": "11-closing-spike-arena-escape",
        "sim": "styles/s11_sim.mjs",
        "scene": "styles/s11_scene.html",
        "default_duration": 13.0,
        "default_count": 1,
        "timbre": "oddlume_plink",
        "scale_groups": [76, 79, 81, 84, 88, 91],
        "thumb_frac": 0.58,
        "title": "3D Closing V-Funnel & Crystal Spike Escape Arena",
        "source_url": "https://www.youtube.com/shorts/ChWH4ZfeCHM",
        "similarity_pct": 85,
        "similarity_notes": "Matches ChWH4ZfeCHM 3 stacked neon V-funnels with closing escape throats and 3 giant faceted shifting-color crystal spikes at bottom, rebuilt with real thick 3D neon rails, real rigid-body wall bounces (zero line-clipping), no borrowed IP/character face, and vertical camera-follow loop.",
        "physics_summary": "480Hz sub-stepped rigid-body polygon colliding against moving closing-throat thick 3D wall segments + crystal spike deflectors (escape_count == 0)",
        "limitations": "Deterministic seed tuned so shrinking polygon narrowly clears closing throats via real bounces without getting permanently crushed.",
    },
    "03": {
        "slug": "03-ball-shatter-hex-grid",
        "sim": "styles/s03_sim.mjs",
        "scene": "styles/s03_scene.html",
        "default_duration": 8.0,
        "default_count": 244,
        "timbre": "glass_shard",
        "scale_groups": [78, 81, 83, 85, 88, 90],
        "thumb_frac": 0.208,
        "title": "Frame-by-Frame 3D Bowling-Ball Stack Shatter & Hex-Hole Reverse Loop",
        "source_url": "https://www.youtube.com/shorts/O2JxNc8BsnY",
        "similarity_pct": 88,
        "similarity_notes": "Frame-by-frame 8.00s (480f @ 60fps) remake of O2JxNc8BsnY: full-bleed electric cobalt hex floor (#2231e5, zero sky band, fixed camera), ~57.5%-width centered-low matte purple & emerald bowling balls with 3 dark charcoal finger holes + black triangulated geodesic fracture seams, ball-on-ball vertical stacking crush inside first 2s, 240 thin curved spherical-triangle shell shards (black fracture edges + pale concave backs) falling physically into the hollow hex wells, settling fully in, popping back out, and reassembling in exact reverse so last frame == first frame.",
        "physics_summary": "Pre-fractured 80-shard geodesic spherical shells x 3 waves (240 curved shards) with Newtonian stack-crush, hex-well tip-in fall & settle, and exact time-reversible pop-out reassembly loop (escape_count == 0)",
        "limitations": "Pre-fractured 80-triangle geodesic curved shell per ball rather than runtime boolean CSG; deterministic seed.",
    },
    "07": {
        "slug": "07-sand-arena-fill",
        "sim": "styles/s07_sim.mjs",
        "scene": "styles/s07_scene.html",
        "default_duration": 13.0,
        "default_count": 540,
        "timbre": "sand_grain",
        "scale_groups": [81, 83, 86, 88, 90, 93],
        "thumb_frac": 0.52,
        "title": "540-Grain 3D Granular Sand Funnel Fill & Sluice-Breach Loop",
        "source_url": "https://www.youtube.com/shorts/hI4dMIFhDI4",
        "similarity_pct": 85,
        "similarity_notes": "Matches hI4dMIFhDI4 3 stacked neon funnels filling with hundreds of granular sand particles around a bouncing/shrinking geometric prism above a rainbow spike floor, with real granular piling/avalanching, zero wall escapes, and bottom sluice-breach camera-follow loop.",
        "physics_summary": "480Hz sub-stepped 540-grain + 1-hero SpatialGrid2D granular rigid-body solver with high-friction angle-of-repose piling and verified 0 barrier escapes",
        "limitations": "540 macro-grains in 2.5D 3D trough vs millions of sub-pixel continuum grains.",
    },
}


def _fail_config(msg: str) -> None:
    sys.stderr.write(f"CARBON CONFIG ERROR: {msg}\n")
    raise SystemExit(2)


def main() -> int:
    ap = argparse.ArgumentParser(description="Carbon Three.js + Real Physics Parametric Press")
    ap.add_argument("--style", required=True, help="Style ID e.g. 08, 08b, 11, 03, 07")
    ap.add_argument("--duration", type=float, default=None, help="Duration in seconds (e.g. 7, 10, 13)")
    ap.add_argument("--count", type=int, default=None, help="Rigid-body object/ball count")
    ap.add_argument("--throat", type=float, default=1.0, help="Throat/hole width multiplier (0.5..2.0)")
    ap.add_argument("--speed", type=float, default=1.0, help="Physics gravity/speed multiplier (0.5..2.0)")
    ap.add_argument("--palette", default="neon", help="Color palette preset")
    ap.add_argument("--seed", type=int, default=42, help="Deterministic simulation seed")
    ap.add_argument("--out", default=None, help="Optional custom output directory relative to carbon/")
    args = ap.parse_args()

    st_key = args.style.lstrip("0") if args.style not in ("08", "08b", "03", "07", "01", "02", "04", "05", "06", "09") else args.style
    if args.style in STYLE_REGISTRY:
        st_key = args.style
    elif f"0{args.style}" in STYLE_REGISTRY:
        st_key = f"0{args.style}"
    else:
        _fail_config(f"Unknown or unimplemented style '{args.style}'. Available: {sorted(STYLE_REGISTRY.keys())}")

    reg = STYLE_REGISTRY[st_key]
    dur = float(args.duration if args.duration is not None else reg["default_duration"])
    cnt = int(args.count if args.count is not None else reg["default_count"])

    if not (4.0 <= dur <= 20.0):
        _fail_config(f"--duration {dur} out of valid range [4.0, 20.0]")
    if not (1 <= cnt <= 2000):
        _fail_config(f"--count {cnt} out of valid range [1, 2000]")
    if not (0.45 <= args.throat <= 2.2):
        _fail_config(f"--throat {args.throat} out of valid range [0.45, 2.2]")
    if not (0.5 <= args.speed <= 2.0):
        _fail_config(f"--speed {args.speed} out of valid range [0.5, 2.0]")
    if args.palette not in VALID_PALETTES:
        _fail_config(f"--palette '{args.palette}' invalid; choose from {sorted(VALID_PALETTES)}")

    out_dir = CARBON_DIR / (args.out or reg["slug"])
    out_dir.mkdir(parents=True, exist_ok=True)
    sim_json = out_dir / "_sim_cache.json"

    cfg = {
        "style": st_key,
        "durationS": dur,
        "fps": 60,
        "totalFrames": int(round(dur * 60)),
        "count": cnt,
        "throatScale": round(float(args.throat), 3),
        "speedScale": round(float(args.speed), 3),
        "palette": args.palette,
        "seed": int(args.seed),
    }

    # Step 1: Run deterministic Node rigid-body simulator -> writes _sim_cache.json + prints sim summary!
    sim_script = CARBON_DIR / reg["sim"]
    if not sim_script.exists():
        _fail_config(f"Simulator script missing: {sim_script}")

    subprocess.run([
        "node", str(sim_script),
        "--out", str(sim_json),
        "--config", json.dumps(cfg),
    ], check=True)

    sim_data = json.loads(sim_json.read_text())
    sim_meta = sim_data["meta"]

    # Step 2: Render Three.js (shared CDN) + synthesize event-exact audio + enforce all CARBON.md gates!
    verify_and_package_carbon(
        out_dir=out_dir,
        scene_rel=reg["scene"],
        sim_json_path=sim_json,
        sim_meta=sim_meta,
        config=cfg,
        duration_s=dur,
        timbre=reg["timbre"],
        scale_groups=reg["scale_groups"],
        thumb_frac=reg["thumb_frac"],
        notes_info={
            "style_code": st_key,
            "title": reg["title"],
            "source_url": reg["source_url"],
            "similarity_pct": reg["similarity_pct"],
            "similarity_notes": reg["similarity_notes"],
            "physics_summary": reg["physics_summary"],
            "limitations": reg["limitations"],
        },
        seed=int(args.seed),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
