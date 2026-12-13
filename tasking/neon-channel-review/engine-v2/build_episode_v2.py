#!/usr/bin/env python3
"""
build_episode_v2.py — One-command gated episode builder (manifest + source clip -> verified 1080x1920 master MP4).

Usage:
  uv run --with "opencv-python-headless<5" --with "numpy<2.3" --with pillow --with scipy --with rapidocr-onnxruntime --with faster-whisper \
    python3 build_episode_v2.py --manifest ep.json --out ./dist/ep01
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_engine import mix_episode_audio
from gates import CHANNEL_CAPTION_RULES, run_all_gates
from overlay_guard import evaluate_policy, scan_video
from smart_frame_v2 import OUT_H, OUT_W, render_framed

STYLE_COLORS = {
    "aidiaries": {"hook_bg": (20, 24, 42, 235), "hook_fg": (255, 214, 0, 255), "cap_bg": (12, 16, 30, 220), "cap_fg": (255, 255, 255, 255), "font_sz": 56},
    "groupchat": {"hook_bg": (250, 244, 236, 242), "hook_fg": (36, 20, 29, 255), "cap_bg": (36, 20, 29, 220), "cap_fg": (255, 255, 255, 255), "font_sz": 54},
    "goldenhour": {"hook_bg": (31, 23, 20, 242), "hook_fg": (246, 239, 226, 255), "cap_bg": (16, 12, 10, 235), "cap_fg": (255, 216, 77, 255), "font_sz": 60},
}


def load_font(sz: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (
        "/Users/braidpairlette/readdash_v2/fonts/Andika-Bold.ttf",
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def draw_hook_png(hook_text: str, profile: str, out_png: Path, hook_y: int = 258) -> None:
    st = STYLE_COLORS[profile]
    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = load_font(st["font_sz"] + 4)
    bb = d.textbbox((0, 0), hook_text.upper(), font=fnt)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    bw, bh = min(920, tw + 72), th + 34
    bx = (OUT_W - bw) // 2
    by = hook_y
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=18, fill=st["hook_bg"])
    d.text((bx + (bw - tw) // 2 - bb[0], by + (bh - th) // 2 - bb[1]), hook_text.upper(), font=fnt, fill=st["hook_fg"])
    img.save(out_png)


def draw_caption_png(text: str, profile: str, y_center: int, out_png: Path) -> None:
    st = STYLE_COLORS[profile]
    rule = CHANNEL_CAPTION_RULES[profile]
    words = text.split()
    lines, cur = [], ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= rule["max_chars"]:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)

    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    fnt = load_font(st["font_sz"])
    boxes = [d.textbbox((0, 0), ln, font=fnt) for ln in lines[:2]]
    ws = [b[2] - b[0] for b in boxes]
    hs = [b[3] - b[1] for b in boxes]
    bw = min(840, max(ws) + 56)
    bh = sum(hs) + max(0, len(lines[:2]) - 1) * 14 + 34
    bx = max(60, min(900 - bw, 480 - bw // 2))
    by = y_center - bh // 2
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16, fill=st["cap_bg"])
    cy = by + 17
    for ln, lw, lh, b in zip(lines[:2], ws, hs, boxes):
        d.text((bx + (bw - lw) // 2 - b[0], cy - b[1]), ln, font=fnt, fill=st["cap_fg"])
        cy += lh + 14
    img.save(out_png)


def build_episode(manifest_path: Path, out_dir: Path, verify_asr: bool = True) -> dict[str, Any]:
    t_start = time.time()
    timings: dict[str, float] = {}
    manifest = json.loads(manifest_path.read_text())
    profile = manifest["profile"]
    src_video = Path(manifest["source_video"])
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Source overlay guard
    t0 = time.time()
    ov_scan = scan_video(src_video)
    ov_action = manifest.get("overlay_policy", "reject")
    ov_pol = evaluate_policy(ov_scan, action=ov_action)
    clean_y = tuple(ov_pol["clean_y"]) if ov_pol.get("clean_y") else None
    source_overlay_rep = {
        "passed": ov_pol["passed"],
        "action_taken": ov_pol["action_taken"],
        "reason": ov_pol["reason"],
        "overlay_hits": ov_scan["total_overlay_hits"],
        "has_cjk": ov_scan["has_cjk"],
        "has_network_bug": ov_scan["has_network_bug"],
    }
    timings["overlay_guard_s"] = round(time.time() - t0, 2)
    if not ov_pol["passed"]:
        raise RuntimeError(f"SOURCE OVERLAY GUARD FAILED: {ov_pol['reason']}")

    # 2. Full-bleed smart framing
    t0 = time.time()
    framed_mp4 = out_dir / "framed_base.mp4"
    sa = tuple(manifest["subject_anchor"]) if manifest.get("subject_anchor") else None
    fr_rep = render_framed(
        src_video, framed_mp4, profile_name=profile,
        force_mode=manifest.get("force_mode"),
        allow_context_box=bool(manifest.get("allow_context_box", False)),
        clean_y=clean_y,
        subject_anchor=sa,
        anchor_time_s=float(manifest.get("anchor_time_s", 0.0)),
        subject_text=manifest.get("subject_text"),
        subject_number=manifest.get("subject_number"),
        subject_role=manifest.get("subject_role", "player"),
        overlay_policy=ov_action,
    )
    timings["smart_frame_s"] = round(time.time() - t0, 2)

    vid_dur = float(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(framed_mp4),
    ], text=True).strip())

    # 3. Full audio graph (TTS + cohost room mix + bed ducking + pre-RAW drop + RAW windows + loudnorm)
    t0 = time.time()
    audio_m4a = out_dir / "master_audio.m4a"
    audio_rep = mix_episode_audio(
        manifest.get("dialogue", []),
        manifest.get("raw_audio_windows", []),
        src_video,
        vid_dur,
        audio_m4a,
        cohost=bool(manifest.get("cohost", False)),
        music_bed_wav=Path(manifest["music_bed_wav"]) if manifest.get("music_bed_wav") else None,
    )
    timings["audio_mix_s"] = round(time.time() - t0, 2)

    # 4. Safe-zone Pillow overlays + Final Mux
    t0 = time.time()
    final_mp4 = out_dir / f"{manifest['episode_id']}_{profile}.mp4"
    mode = fr_rep["strategy"]["mode"]
    cap_y = 960 if mode == "split_2face_1080x1920" else 1260

    with tempfile.TemporaryDirectory() as tmpd:
        td = Path(tmpd)
        inputs = ["-i", str(framed_mp4), "-i", str(audio_m4a)]
        hook_png = td / "hook.png"
        hook_y = int(fr_rep["output_metrics"].get("recommended_hook_y", 258))
        draw_hook_png(manifest["hook_card"], profile, hook_png, hook_y=hook_y)
        inputs.extend(["-i", str(hook_png)])
        caps = manifest.get("captions", [])
        for idx, c in enumerate(caps):
            cp = td / f"cap_{idx}.png"
            draw_caption_png(c["text"], profile, cap_y, cp)
            inputs.extend(["-i", str(cp)])

        fg = ["[0:v][2:v]overlay=0:0:enable='between(t,0,1.6)'[v0]"]
        prev = "[v0]"
        for idx, c in enumerate(caps):
            nxt = f"[v{idx+1}]" if idx + 1 < len(caps) else "[vout]"
            fg.append(f"{prev}[{idx+3}:v]overlay=0:0:enable='between(t,{c['start']},{c['end']})'{nxt}")
            prev = nxt
        if not caps:
            fg = ["[0:v][2:v]overlay=0:0:enable='between(t,0,1.6)'[vout]"]

        subprocess.run([
            "ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", ";".join(fg),
            "-map", "[vout]", "-map", "1:a:0",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-shortest", "-movflags", "+faststart", str(final_mp4),
        ], check=True)
    timings["overlay_mux_s"] = round(time.time() - t0, 2)

    # 5. Re-run ALL hard gates on actual FINAL MP4
    t0 = time.time()
    gate_rep = run_all_gates(manifest, final_mp4, source_overlay_rep, fr_rep["output_metrics"], verify_asr=verify_asr)
    timings["gates_s"] = round(time.time() - t0, 2)
    timings["total_wall_clock_s"] = round(time.time() - t_start, 2)

    # Emit SRT + Cover + Report
    srt_lines = []
    for i, c in enumerate(caps, 1):
        def _ts(sec: float) -> str:
            ms = int(round(sec * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
            return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"
        srt_lines.append(f"{i}\n{_ts(c['start'])} --> {_ts(c['end'])}\n{c['text']}\n")
    (out_dir / f"{manifest['episode_id']}_{profile}.srt").write_text("\n".join(srt_lines))

    cover_jpg = out_dir / "cover.jpg"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "0.1", "-i", str(final_mp4), "-frames:v", "1", "-q:v", "3", str(cover_jpg)], check=True)

    full_rep = {
        "episode_id": manifest["episode_id"],
        "profile": profile,
        "final_mp4": str(final_mp4),
        "framing": fr_rep,
        "audio": audio_rep,
        "gates": gate_rep,
        "timings_s": timings,
    }
    (out_dir / "build_report.json").write_text(json.dumps(full_rep, indent=2))
    return full_rep


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--no-asr", action="store_true")
    args = ap.parse_args()

    rep = build_episode(args.manifest, args.out, verify_asr=not args.no_asr)
    print(json.dumps({"all_passed": rep["gates"]["all_passed"], "timings_s": rep["timings_s"], "gates": {k: (v.get("passed") if isinstance(v, dict) else v) for k, v in rep["gates"].items()}}, indent=2))
    if not rep["gates"]["all_passed"]:
        sys.exit(2)


if __name__ == "__main__":
    main()
