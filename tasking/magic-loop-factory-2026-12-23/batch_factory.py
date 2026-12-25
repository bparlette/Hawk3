#!/usr/bin/env python3
"""
batch_factory.py — Zero-Token Shorts Batch Factory Runner.

Reads a JSON queue (e.g. presets_30day.json) and for each preset:
  1. Skips if <out_dir>/SEAM-CHECK.md already contains **PASS**.
  2. Runs the configured 2D Python or 3D Blender engine with parameterized CLI kwargs.
  3. Synthesizes audio via synth_audio.py (unless the engine wrote collision-synced audio.wav).
  4. Runs seam_check.py --mode r4 to produce master.mp4, preview540.mp4, loop-5x.mp4,
     thumbnail.png, contact-sheet.jpg, seam-strip.jpg, and SEAM-CHECK.md.
  5. Cleans up intermediate _frames_r3/ on PASS.

Usage:
  .venv/bin/python batch_factory.py --queue presets_30day.json [--limit N] [--only slug] [--skip-blender]
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

FACTORY_DIR = Path(__file__).resolve().parent
PYTHON_BIN = FACTORY_DIR / ".venv" / "bin" / "python"
BLENDER_BIN = Path("/opt/homebrew/bin/blender")


def already_passed(out_dir: Path) -> bool:
    sc = out_dir / "SEAM-CHECK.md"
    return sc.exists() and "**PASS**" in sc.read_text(encoding="utf-8", errors="ignore")


def kwargs_to_cli(args_dict: dict) -> list[str]:
    cli = []
    for k, v in args_dict.items():
        flag = "--" + str(k).replace("_", "-")
        if isinstance(v, bool):
            if v:
                cli.append(flag)
        else:
            cli.extend([flag, str(v)])
    return cli


def run_preset(preset: dict, rnd: str = "r3", keep_frames: bool = False, dry_run: bool = False) -> dict:
    slug = preset["slug"]
    engine_path = FACTORY_DIR / preset["engine"]
    engine_type = preset.get("engine_type", "python")
    out_dir = FACTORY_DIR / preset.get("out_dir", f"out_batch/{slug}")
    beat_frame = int(preset.get("beat_frame", 240))
    extra_args = preset.get("args", {})

    if already_passed(out_dir):
        print(f"[SKIP] {slug} -> already PASS ({out_dir / 'SEAM-CHECK.md'})")
        return {"slug": slug, "status": "skipped_pass"}

    if not engine_path.exists():
        print(f"[FAIL] {slug} -> missing engine: {engine_path}")
        return {"slug": slug, "status": "missing_engine"}

    out_dir.mkdir(parents=True, exist_ok=True)
    py = str(PYTHON_BIN if PYTHON_BIN.exists() else sys.executable)

    if engine_type == "blender":
        cmd_render = [
            str(BLENDER_BIN), "-b", "--factory-startup",
            "--python", str(engine_path), "--",
            "--round", rnd, "--out-dir", str(out_dir),
            *kwargs_to_cli(extra_args),
        ]
    else:
        cmd_render = [
            py, str(engine_path),
            "--round", rnd, "--out-dir", str(out_dir),
            *kwargs_to_cli(extra_args),
        ]

    audio_wav = out_dir / "audio.wav"
    audio_mode = preset.get("audio_mode", "engine_generated")
    audio_preset = preset.get("audio_preset", "")
    cmd_audio = None
    if audio_mode == "preset" and audio_preset:
        cmd_audio = [py, str(FACTORY_DIR / "synth_audio.py"), "--preset", audio_preset, "--out", str(audio_wav)]

    frames_dir = out_dir / f"_frames_{rnd}"
    cmd_verify = [
        py, str(FACTORY_DIR / "seam_check.py"),
        "--mode", "r4" if rnd == "r3" else rnd,
        "--frames", str(frames_dir),
        "--loop-dir", str(out_dir),
        "--beat", str(beat_frame),
    ]
    if rnd == "r3":
        cmd_verify.extend(["--audio", str(audio_wav)])

    if dry_run:
        print(f"[DRY-RUN] {slug}")
        print("  render:", " ".join(cmd_render))
        if cmd_audio:
            print("  audio :", " ".join(cmd_audio))
        print("  verify:", " ".join(cmd_verify))
        return {"slug": slug, "status": "dry_run"}

    print(f"=== [BUILD] {slug} ({engine_type}: {preset['engine']}) ===")
    r1 = subprocess.run(cmd_render, cwd=str(FACTORY_DIR))
    if r1.returncode != 0:
        return {"slug": slug, "status": "render_failed", "rc": r1.returncode}

    if cmd_audio:
        r_a = subprocess.run(cmd_audio, cwd=str(FACTORY_DIR))
        if r_a.returncode != 0:
            return {"slug": slug, "status": "audio_failed", "rc": r_a.returncode}
    elif not audio_wav.exists():
        print(f"[FAIL] {slug} -> engine did not generate {audio_wav}")
        return {"slug": slug, "status": "missing_audio"}

    r_v = subprocess.run(cmd_verify, cwd=str(FACTORY_DIR))
    passed = (r_v.returncode == 0)
    if passed and not keep_frames and frames_dir.exists():
        shutil.rmtree(frames_dir, ignore_errors=True)

    return {"slug": slug, "status": "pass" if passed else "gate_fail", "rc": r_v.returncode}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--queue", required=True, type=Path)
    ap.add_argument("--limit", type=int, default=0, help="Max non-skipped presets to run (0 = all)")
    ap.add_argument("--only", default="", help="Comma-separated slug filter")
    ap.add_argument("--round", choices=["r1", "r2", "r3"], default="r3")
    ap.add_argument("--skip-blender", action="store_true", help="Skip 3D Blender presets (CPU-only mode)")
    ap.add_argument("--keep-frames", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    q_path = args.queue if args.queue.is_absolute() else (FACTORY_DIR / args.queue)
    presets = json.loads(q_path.read_text(encoding="utf-8"))
    only_set = {s.strip() for s in args.only.split(",") if s.strip()}

    results = []
    executed = 0
    for p in presets:
        if only_set and p["slug"] not in only_set:
            continue
        if args.skip_blender and p.get("engine_type") == "blender":
            results.append({"slug": p["slug"], "status": "skipped_blender"})
            continue
        res = run_preset(p, rnd=args.round, keep_frames=args.keep_frames, dry_run=args.dry_run)
        results.append(res)
        if res["status"] not in ("skipped_pass", "skipped_blender"):
            executed += 1
            if args.limit > 0 and executed >= args.limit:
                break

    print(json.dumps({"total": len(results), "results": results}, indent=2))
    failed = [r for r in results if r["status"] in ("render_failed", "audio_failed", "missing_audio", "missing_engine", "gate_fail")]
    return 0 if not failed else 2


if __name__ == "__main__":
    raise SystemExit(main())
