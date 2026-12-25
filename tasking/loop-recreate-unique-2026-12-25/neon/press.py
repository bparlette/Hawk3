#!/usr/bin/env python3
"""
press.py — Reusable Style Recreation CLI for tasking/loop-recreate-unique-2026-12-25/neon/
Moth can rerun any style, swap character packs, or tweak duration/seed by config alone.

Usage:
  ./press --style 01 [--pack design_matte|chrome_studio|none] [--char cubie] [--duration 9]
  ./press --style 01 --swap-proof
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

NEON_DIR = Path(__file__).resolve().parent
if str(NEON_DIR) not in sys.path:
    sys.path.insert(0, str(NEON_DIR))

from lib.bootstrap import ensure_env

ensure_env()

from PIL import Image  # noqa: E402
from lib import qa, sound  # noqa: E402


def _load_style_class(style_num: int):
    if style_num == 1:
        from styles.s01_grid_hole_zoom import Style01GridHoleZoom
        return "01-grid-hole-zoom-anomaly", Style01GridHoleZoom
    if style_num == 2:
        from styles.s02_table_hop_floor import Style02TableHopFloor
        return "02-table-hop-floor-fill", Style02TableHopFloor
    if style_num == 3:
        from styles.s03_ball_shatter_hex import Style03BallShatterHex
        return "03-ball-shatter-hex-grid", Style03BallShatterHex
    if style_num == 4:
        from styles.s04_gold_cube_layers import Style04GoldCubeLayers
        return "04-gold-cube-layers-white-anomaly", Style04GoldCubeLayers
    if style_num == 5:
        from styles.s05_endless_dice_layers import Style05EndlessDiceLayers
        return "05-endless-dice-layers-merge", Style05EndlessDiceLayers
    if style_num == 6:
        from styles.s06_macro_superzoom_arrow import Style06MacroSuperzoomArrow
        return "06-macro-superzoom-arrow", Style06MacroSuperzoomArrow
    if style_num == 7:
        from styles.s07_sand_arena_fill import Style07SandArenaFill
        return "07-sand-arena-fill", Style07SandArenaFill
    if style_num == 8:
        from styles.s08_water_funnel_morph import Style08WaterFunnelMorph
        return "08-water-funnel-morph", Style08WaterFunnelMorph
    if style_num == 9:
        from styles.s09_infinite_cube_droste import Style09InfiniteCubeDroste
        return "09-infinite-cube-droste", Style09InfiniteCubeDroste
    if style_num == 10:
        from styles.s10_crowd_anomaly import Style10CrowdAnomaly
        return "10-crowd-anomaly-reaction", Style10CrowdAnomaly
    if style_num == 11:
        from styles.s11_closing_spike_arena import Style11ClosingSpikeArena
        return "11-closing-spike-arena-escape", Style11ClosingSpikeArena
    if style_num == 12:
        from styles.s12_shape_morph_circle import Style12ShapeMorphCircle
        return "12-shape-morph-circle-guess", Style12ShapeMorphCircle
    if style_num == 13:
        from styles.s13_maze_reboot_spark import Style13MazeRebootSpark
        return "13-maze-reboot-spark-escape", Style13MazeRebootSpark
    if style_num == 14:
        from styles.s14_dice_slot_steal import Style14DiceSlotSteal
        return "14-dice-slot-steal-flip", Style14DiceSlotSteal
    if style_num == 15:
        from styles.s15_color_escape_race import Style15ColorEscapeRace
        return "15-color-escape-race-guess", Style15ColorEscapeRace
    if style_num == 16:
        from styles.s16_hazard_acid_arena import Style16HazardAcidArena
        return "16-hazard-acid-arena", Style16HazardAcidArena
    if style_num == 80:
        from styles.s08b_hundreds_balls_bottleneck import Style08bHundredsBallsBottleneck
        return "08b-hundreds-balls-bottleneck", Style08bHundredsBallsBottleneck
    raise ValueError(f"Style #{style_num:02d} not implemented yet")


def run_style(
    style_num: int,
    pack_id: str | None = None,
    char_id: str | None = None,
    duration_s: float | None = None,
    seed: int = 101,
    out_subdir: str | None = None,
    engine: str = "auto",
) -> dict[str, Any]:
    if engine == "three" or (engine == "auto" and style_num in (1, 10, 14)):
        from three.run_three_style import run_three_style
        return run_three_style(
            style_num=style_num,
            pack_id=pack_id,
            char_id=char_id,
            duration_s=duration_s,
            seed=seed,
            out_subdir=out_subdir,
        )
    slug, cls = _load_style_class(style_num)
    kwargs: dict[str, Any] = {"seed": seed}
    if pack_id is not None:
        kwargs["pack_id"] = pack_id
    if char_id is not None:
        kwargs["char_id"] = char_id
    if duration_s is not None:
        kwargs["duration_s"] = float(duration_s)

    eng = cls(**kwargs)
    out_dir = NEON_DIR / (out_subdir or slug)
    out_dir.mkdir(parents=True, exist_ok=True)

    timbre, events, scale_groups = eng.build_audio_events()
    wav_path = out_dir / "_tmp_audio.wav"
    audio_meta = sound.render_locked_event_audio(
        out_wav=wav_path,
        duration_s=eng.duration_s,
        events=events,
        timbre=timbre,
        scale_groups=scale_groups,
        seed=seed,
    )

    thumb_idx = max(1, min(eng.total_frames, int(round(eng.total_frames * 0.72))))
    custom_thumb = getattr(eng, "render_thumbnail_rgb", None)
    metrics = qa.render_verify_package(
        out_dir=out_dir,
        total_frames=eng.total_frames,
        audio_wav=wav_path,
        audio_meta=audio_meta,
        draw_frame_fn=eng.render_frame_bytes,
        thumb_frame_idx=thumb_idx,
        notes_dict=eng.notes_dict(),
        custom_thumb_fn=custom_thumb,
    )
    print(json.dumps({
        "style": style_num,
        "slug": out_dir.name,
        "pass": metrics["pass"],
        "size_mb": metrics["size_mb"],
        "lufs": metrics["mp4_lufs"],
        "peak_db": metrics["mp4_true_peak_db"],
        "notes": f"{audio_meta['note_count']}/{audio_meta['event_count']} ({audio_meta['first_midi']}->{audio_meta['final_midi']})",
        "seam_rmse": metrics["seam_rmse"],
        "vr": metrics["velocity_ratio"],
        "stall": metrics["max_stall_frames"],
        "sec": metrics["render_seconds"],
    }))
    return metrics


def main() -> int:
    ap = argparse.ArgumentParser(description="NEON Unique Proven Styles Recreation Press")
    ap.add_argument("--style", type=int, required=True)
    ap.add_argument("--pack", default=None)
    ap.add_argument("--char", default=None)
    ap.add_argument("--duration", type=float, default=None)
    ap.add_argument("--seed", type=int, default=101)
    ap.add_argument("--out", default=None)
    ap.add_argument("--swap-proof", action="store_true")
    args = ap.parse_args()

    if args.swap_proof:
        slug, _ = _load_style_class(args.style)
        packs_list = ("design_matte", "chrome_studio", "none")
        thumbs = []
        for pid in packs_list:
            sub = f"{slug}/swap_{pid}"
            run_style(args.style, pack_id=pid, char_id=args.char, duration_s=args.duration, seed=args.seed, out_subdir=sub)
            thumbs.append(Image.open(NEON_DIR / sub / "thumbnail.png").convert("RGB").resize((360, 640), Image.Resampling.LANCZOS))
        strip = Image.new("RGB", (360 * len(thumbs), 640), (14, 15, 20))
        for i, im in enumerate(thumbs):
            strip.paste(im, (i * 360, 0))
        strip.save(NEON_DIR / slug / "swap_proof_3packs.jpg", quality=92)
        print(f"SWAP_PROOF_OK -> {NEON_DIR / slug / 'swap_proof_3packs.jpg'}")
        return 0

    run_style(args.style, pack_id=args.pack, char_id=args.char, duration_s=args.duration, seed=args.seed, out_subdir=args.out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
