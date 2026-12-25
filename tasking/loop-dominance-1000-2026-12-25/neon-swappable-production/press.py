#!/usr/bin/env python3
"""
press.py — Thin Swappable Loop Soup Production CLI (Mac + Linux VM)

Subcommands:
  ./press render    --id PM-01 [--character-pack neon_creatures]
  ./press render    --engine grid_anomaly --role grid_specialist --character-pack moth_mechanics --container doors --duration 10
  ./press batch     --queue PROVEN_16 [--limit 16] [--character-pack <optional_override>] [--dry-run]
  ./press swap-test --engine arena_escape --packs primitive_shapes,neon_creatures,moth_mechanics
  ./press verify    [--limit 100] [--packs primitive_shapes,neon_creatures,moth_mechanics]
  ./press sprites   --pack neon_creatures --character gloop --sheet
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from engine.bootstrap import ensure_venv_and_cairo

ensure_venv_and_cairo()

from PIL import Image  # noqa: E402
from engine import audio_synth, candidates_16, proven_engines, seam_qa, sprite_baker  # noqa: E402

sys.path.insert(0, str(ROOT_DIR / "character-packs"))
import shared_rig  # type: ignore  # noqa: E402


def render_one_job(
    engine_name: str,
    pack_id: str,
    role: str,
    container: str,
    duration_s: float,
    out_dir: Path,
    variant: int = 1,
    seed: int = 101,
    extra_meta: dict[str, Any] | None = None,
) -> dict[str, Any]:
    out_dir.mkdir(parents=True, exist_ok=True)
    builder = proven_engines.ProvenSceneBuilder(
        engine=engine_name,
        pack_id=pack_id,
        role=role,
        container=container,
        duration_s=duration_s,
        variant=variant,
        seed=seed,
    )
    recipe, events = builder.build_audio_events()
    wav_path = out_dir / "audio.wav"
    audio_info = audio_synth.synthesize_loop_wav(
        out_wav=wav_path,
        duration_s=duration_s,
        events=events,
        recipe=recipe,
        seed=seed,
    )

    beat_frame = max(1, min(builder.total_frames, int(round(builder.total_frames * proven_engines.ENGINE_SPECS[engine_name]["beat_ratio"]))))
    meta = {
        "engine": engine_name,
        "variant": variant,
        "role": builder.role,
        "character_pack": pack_id,
        "container": container,
        "sound_recipe": recipe,
        "audio_events": audio_info["events"],
        "seed": seed,
        "burned_english_words": 0,
        **(extra_meta or {}),
    }

    metrics = seam_qa.stream_render_and_verify(
        out_dir=out_dir,
        total_frames=builder.total_frames,
        audio_wav=wav_path,
        draw_frame_fn=builder.render_frame_bytes,
        draw_thumb_fn=builder.render_hero_thumbnail_rgb,
        beat_frame=beat_frame,
        meta_info=meta,
    )
    # Remove intermediate WAV after muxing into master.mp4 & preview540.mp4 to keep repo light
    if wav_path.exists():
        wav_path.unlink()
    return metrics


def cmd_render(args: argparse.Namespace) -> int:
    if args.id:
        entry, src = candidates_16.resolve_inventory_entry(args.id)
        engine_name = entry.get("engine", "grid_anomaly")
        role = args.role or entry.get("role") or entry.get("character_slot") or "hero"
        pack_id = args.character_pack or entry.get("character_pack") or entry.get("character_pack_placeholder") or "neon_creatures"
        container = args.container or entry.get("container") or "doors"
        duration_s = float(args.duration or entry.get("duration_s") or entry.get("duration_seconds") or 10)
        variant = int(args.variant or entry.get("variant") or 1)
        seed = int(entry.get("seed", 101))
        slug = entry.get("slug") or f"{args.id.lower()}_{engine_name}_{pack_id}"
        out_dir = Path(args.out_dir) if args.out_dir else (ROOT_DIR / "renders" / "single" / slug)
        extra = {"entry_id": args.id, "inventory_source": src}
    else:
        if not args.engine:
            raise ValueError("Provide either --id <ID> or --engine <ENGINE>")
        engine_name = args.engine
        role = args.role or proven_engines.ENGINE_SPECS[engine_name]["default_role"]
        pack_id = args.character_pack or "neon_creatures"
        container = args.container or "doors"
        duration_s = float(args.duration or 10)
        variant = int(args.variant or 1)
        seed = int(args.seed or 2026)
        slug = f"{engine_name}_{pack_id}_{container}_{int(duration_s)}s_v{variant}"
        out_dir = Path(args.out_dir) if args.out_dir else (ROOT_DIR / "renders" / "single" / slug)
        extra = {"inventory_source": "cli_direct"}

    res = render_one_job(
        engine_name=engine_name,
        pack_id=pack_id,
        role=role,
        container=container,
        duration_s=duration_s,
        out_dir=out_dir,
        variant=variant,
        seed=seed,
        extra_meta=extra,
    )
    print(json.dumps({"status": "PASS", "out_dir": str(out_dir), "size_mb": res["size_mb"], "render_seconds": res["render_seconds"], "seam_rmse": res["seam_rmse"], "velocity_ratio": res["velocity_ratio"]}))
    return 0


def cmd_batch(args: argparse.Namespace) -> int:
    t0 = time.perf_counter()
    queue_name = args.queue
    if queue_name in ("PROVEN_16", "TOP_16", "TOP_30"):
        items = list(candidates_16.CANDIDATES_16)
    else:
        qpath = Path(queue_name)
        if not qpath.is_file():
            raise FileNotFoundError(f"Queue '{queue_name}' not found")
        raw = json.loads(qpath.read_text(encoding="utf-8"))
        items = raw["entries"] if isinstance(raw, dict) and "entries" in raw else raw

    if args.limit:
        items = items[: int(args.limit)]

    base_out = Path(args.out_root) if args.out_root else (ROOT_DIR / "renders" / "proven_16")
    results = []
    for it in items:
        pack_id = args.character_pack or it.get("character_pack") or "neon_creatures"
        slug = it.get("slug") or f"{it['id'].lower()}_{it['engine']}"
        if args.character_pack:
            slug = f"{slug}_{pack_id}"
        out_dir = base_out / slug
        if args.dry_run:
            results.append({"id": it["id"], "slug": slug, "engine": it["engine"], "pack": pack_id, "container": it["container"], "duration_s": it["duration_s"], "dry_run": True})
            continue
        m = render_one_job(
            engine_name=it["engine"],
            pack_id=pack_id,
            role=it.get("role", "hero"),
            container=it["container"],
            duration_s=float(it["duration_s"]),
            out_dir=out_dir,
            variant=int(it.get("variant", 1)),
            seed=int(it.get("seed", 101)),
            extra_meta={"candidate_id": it["id"], "replicates_channel": it.get("replicates_channel", "")},
        )
        results.append({"id": it["id"], "slug": slug, "pack": pack_id, "size_mb": m["size_mb"], "render_seconds": m["render_seconds"], "seam_rmse": m["seam_rmse"], "velocity_ratio": m["velocity_ratio"], "pass": m["pass"]})
        print(f"[BATCH PASS] {slug}: {m['size_mb']} MB in {m['render_seconds']}s (RMSE={m['seam_rmse']}, vr={m['velocity_ratio']}x)")

    total_s = round(time.perf_counter() - t0, 2)
    print(json.dumps({"queue": queue_name, "count": len(results), "dry_run": bool(args.dry_run), "total_seconds": total_s}))
    return 0


def cmd_swap_test(args: argparse.Namespace) -> int:
    engine_name = args.engine
    packs = [p.strip() for p in args.packs.split(",") if p.strip()]
    role = args.role or proven_engines.ENGINE_SPECS[engine_name]["default_role"]
    container_map = {"grid_anomaly": "doors", "arena_escape": "rings", "merge_split": "cups"}
    container = args.container or container_map.get(engine_name, "doors")
    duration_s = float(args.duration or 10)
    seed = int(args.seed or 777)

    swap_root = ROOT_DIR / "renders" / "swap_proofs" / engine_name
    thumbs = []
    summaries = []
    for pid in packs:
        out_dir = swap_root / pid
        m = render_one_job(
            engine_name=engine_name,
            pack_id=pid,
            role=role,
            container=container,
            duration_s=duration_s,
            out_dir=out_dir,
            variant=1,
            seed=seed,
            extra_meta={"swap_test": True},
        )
        thumbs.append(Image.open(out_dir / "thumbnail.png").convert("RGB").resize((360, 640), Image.Resampling.LANCZOS))
        summaries.append({"pack": pid, "size_mb": m["size_mb"], "render_seconds": m["render_seconds"], "seam_rmse": m["seam_rmse"], "velocity_ratio": m["velocity_ratio"], "out_dir": str(out_dir)})
        print(f"[SWAP PASS] {engine_name} -> {pid}: {m['size_mb']} MB in {m['render_seconds']}s")

    if thumbs:
        strip = Image.new("RGB", (360 * len(thumbs), 640), (18, 20, 26))
        for idx, im in enumerate(thumbs):
            strip.paste(im, (idx * 360, 0))
        strip.save(swap_root / "swap_comparison_3packs.jpg", quality=92)

    print(json.dumps({"swap_engine": engine_name, "packs": summaries, "comparison_sheet": str(swap_root / "swap_comparison_3packs.jpg")}))
    return 0


def cmd_sprites(args: argparse.Namespace) -> int:
    res = sprite_baker.bake_character_100_sprites(args.pack, args.character)
    print(json.dumps(res))
    return 0


def cmd_verify(args: argparse.Namespace) -> int:
    pack_names = [p.strip() for p in (args.packs or "primitive_shapes,neon_creatures,moth_mechanics").split(",") if p.strip()]
    pack_reports = []
    for pid in pack_names:
        pack_reports.append(shared_rig.validate_character_pack(ROOT_DIR / "character-packs" / pid))

    render_root = ROOT_DIR / "renders"
    checked = []
    if render_root.is_dir():
        seam_files = sorted(render_root.rglob("SEAM-CHECK.md"))
        if args.limit:
            seam_files = seam_files[: int(args.limit)]
        for sf in seam_files:
            d = sf.parent
            txt = sf.read_text(encoding="utf-8")
            mp4 = d / "master.mp4"
            if "**PASS**" not in txt:
                raise RuntimeError(f"SEAM-CHECK FAIL in {sf}")
            if not mp4.is_file() or (mp4.stat().st_size / (1024 * 1024)) >= 10.0:
                raise RuntimeError(f"master.mp4 missing or >= 10 MB in {d}")
            for req in ("preview540.mp4", "thumbnail.png", "contact-sheet.jpg", "seam-strip.jpg"):
                if not (d / req).is_file():
                    raise RuntimeError(f"Missing {req} in {d}")
            checked.append(str(d.relative_to(ROOT_DIR)))

    print(json.dumps({"status": "ALL_VERIFIED_PASS", "packs_verified": len(pack_reports), "renders_verified": len(checked)}))
    return 0


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="press", description="Loop Soup Swappable Production Press CLI")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p_ren = sub.add_parser("render")
    p_ren.add_argument("--id", default="")
    p_ren.add_argument("--engine", default="")
    p_ren.add_argument("--role", default="")
    p_ren.add_argument("--character-pack", default="")
    p_ren.add_argument("--container", default="")
    p_ren.add_argument("--duration", type=float, default=0.0)
    p_ren.add_argument("--variant", type=int, default=0)
    p_ren.add_argument("--seed", type=int, default=2026)
    p_ren.add_argument("--out-dir", default="")
    p_ren.set_defaults(func=cmd_render)

    p_bat = sub.add_parser("batch")
    p_bat.add_argument("--queue", default="PROVEN_16")
    p_bat.add_argument("--limit", type=int, default=0)
    p_bat.add_argument("--character-pack", default="")
    p_bat.add_argument("--out-root", default="")
    p_bat.add_argument("--dry-run", action="store_true")
    p_bat.set_defaults(func=cmd_batch)

    p_swp = sub.add_parser("swap-test")
    p_swp.add_argument("--engine", required=True)
    p_swp.add_argument("--packs", default="primitive_shapes,neon_creatures,moth_mechanics")
    p_swp.add_argument("--role", default="")
    p_swp.add_argument("--container", default="")
    p_swp.add_argument("--duration", type=float, default=10.0)
    p_swp.add_argument("--seed", type=int, default=777)
    p_swp.set_defaults(func=cmd_swap_test)

    p_ver = sub.add_parser("verify")
    p_ver.add_argument("--limit", type=int, default=100)
    p_ver.add_argument("--packs", default="primitive_shapes,neon_creatures,moth_mechanics")
    p_ver.set_defaults(func=cmd_verify)

    p_spr = sub.add_parser("sprites")
    p_spr.add_argument("--pack", required=True)
    p_spr.add_argument("--character", required=True)
    p_spr.add_argument("--sheet", action="store_true")
    p_spr.set_defaults(func=cmd_sprites)

    return ap


def main() -> int:
    ap = build_parser()
    args = ap.parse_args()
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
