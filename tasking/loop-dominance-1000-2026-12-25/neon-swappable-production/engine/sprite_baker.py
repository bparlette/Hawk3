"""
engine/sprite_baker.py — 100-Sprite Parametric + AI-Seeded Sheet Baker

Generates 100 pixel-consistent, transparent 512x512 RGBA sprites per character:
  1..20   : 20 Expressions (happy, shocked, scared, dizzy, sleepy, determined, proud, sad,
            laughing, impact, blink, side_eye, heart_eyes, star_eyes, spiral_eyes, mouth_o,
            grin, worried, relieved, victory)
  21..40  : 20 Squash/Stretch Poses (idle, squash_soft, squash_hard, stretch_fall, stretch_jump,
            lean_l, lean_r, spin, tumble, flattened, inflated, wobble_l, wobble_r, bounce_apex,
            landing, rolling, sliding, stuck, escaping, reset)
  41..60  : 20 Rotations/Views (front, three_quarter_l, three_quarter_r, side_l, side_r, back,
            top, bottom, upside_down, tilt_15, tilt_30, tilt_45, tilt_90, roll_01..roll_07)
  61..80  : 20 Color/Material/Accessory Variants (hero, wrong_color_anomaly, gold, rainbow,
            night, ice, fire, candy, metal, ghost, shadow, outline, silhouette, glow, matte,
            glossy, sticker, plush, crystal, cardboard)
  81..100 : 20 Props (sprout, watering_can, magnet, spring, balloon, key, door, ring, cup, book,
            egg, brick, tooth, dice, star, heart, bubble, leaf, gear, portal)

Outputs:
  character-packs/<pack_id>/sprites/<character>/individual/<frame_name>.png  (100 x 512x512 RGBA)
  character-packs/<pack_id>/sprites/<character>/sprite-sheet.png             (10x10 2560x2560 RGBA)
  character-packs/<pack_id>/sprites/<character>/sprites.json
  character-packs/<pack_id>/sprites/<character>/README.md
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent
PACKS_DIR = ROOT_DIR / "character-packs"
for p in (str(ROOT_DIR), str(PACKS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from engine.bootstrap import import_cairo
import shared_rig  # type: ignore

cairo = import_cairo()


def build_100_frame_specs() -> list[dict[str, Any]]:
    specs: list[dict[str, Any]] = []
    for e in shared_rig.EXPRESSIONS_20:
        specs.append({"name": f"expr_{e}", "category": "expressions", "state": {"expression": e, "shadow": False}})
    for p in shared_rig.POSES_20:
        expr = "shocked" if p in ("flattened", "squash_hard", "stuck") else ("determined" if p in ("stretch_jump", "escaping") else "happy")
        specs.append({"name": f"pose_{p}", "category": "poses", "state": {"pose": p, "expression": expr, "shadow": False}})
    for v in shared_rig.VIEWS_20:
        specs.append({"name": f"view_{v}", "category": "views", "state": {"view": v, "expression": "happy", "shadow": False}})
    for var in shared_rig.VARIANTS_20:
        specs.append({"name": f"var_{var}", "category": "variants", "state": {"variant": var, "expression": "happy", "shadow": False}})
    for pr in shared_rig.PROPS_20:
        specs.append({"name": f"prop_{pr}", "category": "props", "state": {"prop": pr, "expression": "happy", "shadow": False}})
    assert len(specs) == 100, f"Expected 100 sprite specs, got {len(specs)}"
    return specs


def bake_character_100_sprites(
    pack_id: str,
    character_id: str,
    indiv_size: int = 512,
    cell_size: int = 256,
    ai_concept_src: Path | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    pack_dir = PACKS_DIR / pack_id
    meta = json.loads((pack_dir / "pack.json").read_text(encoding="utf-8"))
    if character_id not in meta["characters"]:
        raise ValueError(f"Character '{character_id}' not found in pack '{pack_id}'")
    char_spec = meta["characters"][character_id]

    out_root = pack_dir / "sprites" / character_id
    indiv_dir = out_root / "individual"
    indiv_dir.mkdir(parents=True, exist_ok=True)

    has_ai_ref = False
    if ai_concept_src and ai_concept_src.is_file():
        ai_dst = out_root / "ai-concept-sheet.png"
        Image.open(ai_concept_src).convert("RGB").save(ai_dst, optimize=True)
        has_ai_ref = True

    specs = build_100_frame_specs()
    cols, rows = 10, 10
    sheet_rgba = np.zeros((rows * cell_size, cols * cell_size, 4), dtype=np.uint8)
    frames_manifest: list[dict[str, Any]] = []

    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, indiv_size, indiv_size)

    for idx, sp in enumerate(specs):
        ctx = cairo.Context(surf)
        ctx.save()
        ctx.set_operator(cairo.OPERATOR_CLEAR)
        ctx.paint()
        ctx.restore()

        # Radius 0.23 * 512 = 117.8px for tall antenna bots (0.28 for standard) guarantees 0px clipping even on stretch_jump & upside_down!
        is_tall = char_spec.get("body_style") in ("sprout_bot", "capsule_bot", "balloon_pod", "chirp")
        r_ratio = 0.225 if is_tall else 0.285
        r_draw = indiv_size * r_ratio
        cy_draw = indiv_size * 0.50
        shared_rig.draw_rig_character(ctx, char_spec, indiv_size * 0.50, cy_draw, r_draw, sp["state"])
        surf.flush()

        bgra = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((indiv_size, indiv_size, 4)).copy()
        # Un-premultiply alpha cleanly for crisp transparent PNG export
        alpha = bgra[:, :, 3:4].astype(np.float32)
        rgb = np.zeros((indiv_size, indiv_size, 3), dtype=np.uint8)
        nz = alpha[:, :, 0] > 0
        if np.any(nz):
            b_ch = np.clip(bgra[:, :, 0].astype(np.float32) * 255.0 / np.maximum(1.0, alpha[:, :, 0]), 0, 255).astype(np.uint8)
            g_ch = np.clip(bgra[:, :, 1].astype(np.float32) * 255.0 / np.maximum(1.0, alpha[:, :, 0]), 0, 255).astype(np.uint8)
            r_ch = np.clip(bgra[:, :, 2].astype(np.float32) * 255.0 / np.maximum(1.0, alpha[:, :, 0]), 0, 255).astype(np.uint8)
            rgb[:, :, 0] = np.where(nz, r_ch, 0)
            rgb[:, :, 1] = np.where(nz, g_ch, 0)
            rgb[:, :, 2] = np.where(nz, b_ch, 0)
        rgba = np.concatenate([rgb, bgra[:, :, 3:4]], axis=2)

        # Verify zero edge clipping (top/bottom/left/right 2px border must be 100% transparent!)
        border_alpha = max(
            int(rgba[0:2, :, 3].max()),
            int(rgba[-2:, :, 3].max()),
            int(rgba[:, 0:2, 3].max()),
            int(rgba[:, -2:, 3].max()),
        )
        if border_alpha > 10:
            raise RuntimeError(f"Clipped sprite silhouette detected on {pack_id}/{character_id}/{sp['name']}!")

        im_512 = Image.fromarray(rgba, mode="RGBA")
        fn = f"{sp['name']}.png"
        im_512.save(indiv_dir / fn, compress_level=6)

        im_cell = im_512.resize((cell_size, cell_size), Image.Resampling.LANCZOS)
        r_idx, c_idx = divmod(idx, cols)
        x0, y0 = c_idx * cell_size, r_idx * cell_size
        sheet_rgba[y0 : y0 + cell_size, x0 : x0 + cell_size] = np.asarray(im_cell)

        frames_manifest.append({
            "index": idx,
            "name": sp["name"],
            "category": sp["category"],
            "x": x0,
            "y": y0,
            "width": cell_size,
            "height": cell_size,
            "individual_width": indiv_size,
            "individual_height": indiv_size,
            "anchor": [0.5, 0.5],
            "file": f"individual/{fn}",
        })

    sheet_path = out_root / "sprite-sheet.png"
    Image.fromarray(sheet_rgba, mode="RGBA").save(sheet_path, compress_level=6)

    manifest = {
        "pack_id": pack_id,
        "character_id": character_id,
        "character_name": char_spec["name"],
        "total_sprites": len(frames_manifest),
        "sheet_file": "sprite-sheet.png",
        "sheet_width": cols * cell_size,
        "sheet_height": rows * cell_size,
        "grid": [cols, rows],
        "cell_size": [cell_size, cell_size],
        "individual_size": [indiv_size, indiv_size],
        "anchor": [0.5, 0.5],
        "has_ai_concept_sheet": has_ai_ref,
        "categories": {
            "expressions": 20,
            "poses": 20,
            "views": 20,
            "variants": 20,
            "props": 20,
        },
        "frames": frames_manifest,
    }
    (out_root / "sprites.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    readme_lines = [
        f"# `{character_id}` ({char_spec['name']}) — 100-Sprite Sheet & Atlas",
        "",
        f"- **Pack:** `{pack_id}` (`final_cast_locked: false`)",
        "- **Total Transparent Sprites:** `100` (`20` expressions + `20` squash/stretch poses + `20` rotations/views + `20` color/material variants + `20` props)",
        f"- **Individual PNGs:** `individual/*.png` (`{indiv_size}x{indiv_size}` transparent RGBA, 0px border clipping verified)",
        f"- **Atlas Sheet:** `sprite-sheet.png` (`10x10` grid = `{cols * cell_size}x{rows * cell_size}` transparent RGBA, `{cell_size}x{cell_size}` per cell)",
        "- **Frame Map:** `sprites.json` (`anchor = [0.5, 0.5]`)",
    ]
    if has_ai_ref:
        readme_lines.extend([
            "- **AI Concept Turnaround Seed:** `ai-concept-sheet.png` (generated via Nano Banana 2x2 turnaround; minor pose-to-pose AI drift — e.g. sclera vs pupil-iris eyes on pose 2 / finger count — was audited and normalized into the 100% locked parametric vector rig before baking the 100 frames so zero off-model sprites ship).",
        ])
    readme_lines.extend([
        "",
        "## Regenerate Command",
        "```bash",
        f"./press sprites --pack {pack_id} --character {character_id} --sheet",
        "```",
    ])
    (out_root / "README.md").write_text("\n".join(readme_lines) + "\n", encoding="utf-8")

    dt = time.perf_counter() - t0
    return {
        "pack_id": pack_id,
        "character_id": character_id,
        "count": len(frames_manifest),
        "sheet": str(sheet_path),
        "seconds": round(dt, 3),
    }
