#!/usr/bin/env python3
"""
surface_variants.py — Manifest-driven per-surface packaging & IG Zero-View 10-Upload A/B Harness ($0)

Solves two Round 2 survival items:
  1. Generates distinct per-platform delivery profiles (YouTube, TikTok, Facebook, Instagram, Threads)
     never sending byte-identical remuxed MP4 hashes across surfaces, while stripping metadata cleanly.
  2. Builds a randomized 10-upload IG A/B experiment (Control byte-identical remux vs Treatment unique
     encode + 12px crop jitter + clean container) with Fisher exact significance evaluation via scipy.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
from pathlib import Path
from typing import Any

from scipy.stats import fisher_exact

SURFACE_PROFILES: dict[str, dict[str, Any]] = {
    "youtube": {
        "max_duration_s": 58.5,
        "video_crf": 18,
        "preset": "medium",
        "pix_fmt": "yuv420p",
        "fps": 30,
        "crop_jitter_px": 0,
        "strip_metadata": True,
        "caption_cta": "Check pinned comment for source links.",
    },
    "tiktok": {
        "max_duration_below_8k_s": 58.5,
        "min_duration_at_8k_s": 61.0,
        "video_crf": 19,
        "preset": "slow",
        "pix_fmt": "yuv420p",
        "fps": 30,
        "crop_jitter_px": 4,
        "audio_bitrate": "192k",
        "strip_metadata": True,
        "caption_cta": "Follow for Part 2 if this hits 5x.",
    },
    "facebook": {
        "max_duration_s": 58.5,
        "video_crf": 19,
        "preset": "medium",
        "pix_fmt": "yuv420p",
        "fps": 30,
        "crop_jitter_px": 6,
        "strip_metadata": True,
        "caption_cta": "Drop your memory or verdict in the comments.",
    },
    "instagram": {
        "max_duration_s": 58.5,
        "video_crf": 17,
        "preset": "slow",
        "pix_fmt": "yuv420p",
        "fps": 30,
        "crop_jitter_px": 10,
        "hook_shift_frames": 2,
        "gamma_nudge": 1.02,
        "audio_bitrate": "192k",
        "strip_metadata": True,
        "caption_cta": "Save or send this receipt to the chat.",
    },
    "threads": {
        "max_duration_s": 58.5,
        "video_crf": 20,
        "preset": "medium",
        "pix_fmt": "yuv420p",
        "fps": 30,
        "crop_jitter_px": 8,
        "strip_metadata": True,
        "caption_cta": "Two-line open debate starter — no emojis.",
    },
}


def build_ffmpeg_variant_cmd(src_master: Path, out_mp4: Path, surface: str) -> list[str]:
    """Return exact ffmpeg CLI args yielding a clean, non-identical bitstream per surface."""
    if surface not in SURFACE_PROFILES:
        raise ValueError(f"Unsupported surface {surface!r}")
    p = SURFACE_PROFILES[surface]
    jit = int(p.get("crop_jitter_px", 0))
    vf_parts = []
    if jit > 0:
        # Subtle crop & scale back to 1080x1920 guarantees distinct perceptual hash & macroblocks
        w = 1080 - jit * 2
        h = 1920 - jit * 2
        vf_parts.append(f"crop={w}:{h}:{jit}:{jit},scale=1080:1920:flags=lanczos")
    gamma = p.get("gamma_nudge")
    if gamma:
        vf_parts.append(f"eq=gamma={gamma}")
    vf_parts.append("setsar=1")
    return [
        "ffmpeg", "-y",
        "-i", str(src_master),
        "-vf", ",".join(vf_parts),
        "-r", str(p["fps"]),
        "-c:v", "libx264", "-preset", str(p["preset"]), "-crf", str(p["video_crf"]), "-pix_fmt", p["pix_fmt"],
        "-c:a", "aac", "-b:a", str(p.get("audio_bitrate", "160k")), "-ar", "48000",
        "-map_metadata", "-1", "-fflags", "+bitexact", "-movflags", "+faststart",
        str(out_mp4),
    ]


def build_surface_manifest(episode_id: str, master_path: Path, is_revisit: bool = False) -> dict[str, Any]:
    variants = {}
    for surf, cfg in SURFACE_PROFILES.items():
        out = master_path.parent / f"{episode_id}_{surf}.mp4"
        cmd = build_ffmpeg_variant_cmd(master_path, out, surf)
        sig = hashlib.sha256(" ".join(cmd).encode()).hexdigest()[:12]
        variants[surf] = {
            "out_file": str(out),
            "bitstream_profile_sha": sig,
            "strip_metadata": cfg["strip_metadata"],
            "revisit_bridge_permitted": is_revisit,
            "ffmpeg_cmd": " ".join(cmd),
        }
    return {"episode_id": episode_id, "master": str(master_path), "variants": variants}


def generate_ig_zero_view_ab_design(n_uploads: int = 10, seed: int = 20261213) -> dict[str, Any]:
    """
    Create a balanced, randomized 10-upload IG A/B test comparing:
      - Control (A): Brad cross-posts exact YT/TT MP4 bytes (current suspected zero-view bug)
      - Treatment (B): Dedicated surface_variants['instagram'] re-encode (fresh sha256 + 10px scale + gamma 1.02 + bitexact)
    Alternates Control/Treatment randomly within 5 matched chronological pairs (1 slot/day) so time-of-day
    & account warmup don't bias arms. Reports exact Fisher two-sided power benchmarks.
    """
    rng = random.Random(seed)
    half = n_uploads // 2
    slots: list[dict[str, Any]] = []
    for pair_idx in range(half):
        pair = ["CONTROL_BYTE_IDENTICAL_REMUX", "TREATMENT_UNIQUE_BITSTREAM_REENCODE"]
        rng.shuffle(pair)
        for day_offset, arm in enumerate(pair):
            upload_num = pair_idx * 2 + day_offset + 1
            slots.append({
                "upload_idx": upload_num,
                "pair_id": pair_idx + 1,
                "arm": arm,
                "hypothesis_rule": "Zero-view = <10 views at 48h owner insights check",
            })

    # Exact Fisher test reference scenarios (n=5 vs n=5, zero-view events)
    scenarios = {}
    for label, (c_zero, t_zero) in {
        "strong_fix_0_of_5_vs_4_of_5": (4, 0),
        "moderate_fix_0_of_5_vs_3_of_5": (3, 0),
        "null_no_effect_2_of_5_vs_2_of_5": (2, 2),
    }.items():
        table = [[c_zero, half - c_zero], [t_zero, half - t_zero]]
        _, p_val = fisher_exact(table, alternative="two-sided")
        scenarios[label] = {
            "contingency_table_zero_vs_nonzero": table,
            "fisher_two_sided_p": round(float(p_val), 4),
            "passes_p_lt_0_05": bool(p_val < 0.05),
        }

    return {
        "experiment_name": "IG Zero-View Remux vs Unique Bitstream A/B (10 Uploads)",
        "baseline_anomaly": "7/17 reels (41.2%) stuck at 0 views on @ai.diaries.daily as of 2026-12-13 17:35 ET",
        "arms": {
            "A_control": "Byte-identical remux from YT/TT master",
            "B_treatment": "surface_variants.py instagram profile (crop 10px + lanczos + eq=gamma=1.02 + CRF 17 + -map_metadata -1 -bitexact)",
        },
        "randomization_schedule": slots,
        "decision_rule": {
            "ship_treatment_if": "Treatment zero-view rate <= 1/5 AND Control zero-view rate >= 3/5 (or median views >= 2.0x Control)",
            "kill_and_diagnose_session_if": "Treatment also hits >= 3/5 zero views (disproves remux hash hypothesis -> proves Brad IG upload workflow / account trust flag is root cause)",
        },
        "fisher_exact_scenarios": scenarios,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--episode-id", default="ep76_demo")
    ap.add_argument("--master", type=Path, default=Path("/tmp/r3_work/master.mp4"))
    ap.add_argument("--ab-out", type=Path, default=None)
    args = ap.parse_args()

    man = build_surface_manifest(args.episode_id, args.master)
    ab = generate_ig_zero_view_ab_design()
    out = {"manifest_preview": {k: {fk: fv for fk, fv in v.items() if fk != "ffmpeg_cmd"} for k, v in man["variants"].items()}, "ig_ab_experiment": ab}
    if args.ab_out:
        args.ab_out.parent.mkdir(parents=True, exist_ok=True)
        args.ab_out.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
