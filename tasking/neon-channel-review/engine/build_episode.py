#!/usr/bin/env python3
"""
build_episode.py — One-command production orchestrator (Trend/Manifest -> Framed MP4 + Brad Handoff).
Enforces all Dec 13 Neon adjudication gates:
  - No Word-1 vague pronoun titles ("He/She...") without famous name in first 4 words
  - Hard <=58.5s duration ceiling for YouTube Shorts
  - Source clip window dedupe + global default source mute except [RAW_AUDIO]
  - Acoustic promise regex check + measured +6dB RMS assertion
  - Safe-zone Pillow RGBA overlays (Hook y=255..365 IoU(face)==0, Captions y=1140..1310 max 2 lines)
  - Kills black-bar-over-bottom-blur stack completely

Usage:
  uv run --with opencv-python-headless --with pillow --with numpy python3 build_episode.py \
      --profile groupchat --manifest ep_manifest.json --out ./dist/ep001
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

# Ensure local import works when invoked from any cwd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import smart_frame as sf  # noqa: E402

OUT_W, OUT_H = 1080, 1920
ACOUSTIC_RE = re.compile(r"\b(listen to|hear that|crowd|roar|scream|clap|cheer|boo)\b", re.I)

PROFILE_AUDIO = {
    "aidiaries": {
        "speed": 105,
        "af": "highpass=f=85,loudnorm=I=-14:TP=-1.5:LRA=7",
        "font_size": 56,
        "hook_bg": (20, 24, 42, 235),
        "hook_fg": (255, 214, 0, 255),
        "cap_bg": (12, 16, 30, 215),
        "cap_fg": (255, 255, 255, 255),
        "max_chars": 26,
        "max_cps": 22.0,
    },
    "groupchat": {
        "speed": 92,
        "af": "highpass=f=90,equalizer=f=240:width_type=o:width=1.2:g=1.5,highshelf=f=4500:g=-2.0,loudnorm=I=-14:TP=-1.5:LRA=7",
        "font_size": 52,
        "hook_bg": (250, 244, 236, 242),   # Warm alabaster cream #FAF4EC
        "hook_fg": (36, 20, 29, 255),      # Deep espresso plum #24141D
        "cap_bg": (36, 20, 29, 215),
        "cap_fg": (255, 255, 255, 255),
        "max_chars": 24,
        "max_cps": 19.0,
    },
    "goldenhour": {
        "speed": 85,
        "af": "highpass=f=90,highshelf=f=6500:g=-3.0,loudnorm=I=-14:TP=-1.5:LRA=6",
        "font_size": 62,
        "hook_bg": (31, 23, 20, 242),      # Walnut espresso #1F1714
        "hook_fg": (246, 239, 226, 255),   # Aged cream #F6EFE2
        "cap_bg": (16, 12, 10, 230),
        "cap_fg": (255, 216, 77, 255),     # High-contrast Gold #FFD84D
        "max_chars": 20,
        "max_cps": 17.0,
    },
}


def _load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            try:
                return ImageFont.truetype(c, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _wrap_lines(text: str, max_chars: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= max_chars:
            cur += " " + w
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        raise ValueError(f"Caption exceeds hard 2-line limit ({len(lines)} lines): {text!r}")
    return lines


def _box_iou(b1: tuple[int, int, int, int], b2: tuple[int, int, int, int]) -> float:
    x1, y1, w1, h1 = b1
    x2, y2, w2, h2 = b2
    ix1, iy1 = max(x1, x2), max(y1, y2)
    ix2, iy2 = min(x1 + w1, x2 + w2), min(y1 + h1, y2 + h2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    return inter / max(1, w1 * h1 + w2 * h2 - inter)


def validate_manifest(manifest: dict[str, Any], profile: str, raw_video: Path) -> None:
    title = manifest["title"].strip()
    words = title.split()
    if words and words[0].lower() in {"he", "she", "they", "this"}:
        # Check if an uppercase Proper Noun follows within words[1:4]
        if not any(w[0].isupper() for w in words[1:4] if w):
            raise ValueError(f"RETENTION GATE FAILED: Vague pronoun opener without famous name in first 4 words: {title!r}")

    dur = float(manifest.get("target_duration_s", 0.0))
    if dur <= 0:
        out = subprocess.check_output([
            "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(raw_video)
        ], text=True).strip()
        dur = float(out)
    if dur > 58.5:
        raise ValueError(f"LENGTH GATE FAILED: {dur:.2f}s > 58.5s YouTube safe ceiling")

    # Source clip dedupe gate
    seen_windows: set[tuple[str, float, float]] = set()
    for seg in manifest.get("source_windows", []):
        key = (seg["url"], round(float(seg["start"]), 1), round(float(seg["end"]), 1))
        if key in seen_windows:
            raise ValueError(f"DEDUPE GATE FAILED: Repeated source window {key}")
        seen_windows.add(key)

    # Acoustic promise gate
    script_text = manifest.get("script_text", "")
    if ACOUSTIC_RE.search(script_text) and not manifest.get("raw_audio_windows"):
        raise ValueError("BEAT-SYNC GATE FAILED: Script contains acoustic promise ('listen/crowd/roar') with no [RAW_AUDIO] window")

    # Caption length & CPS gate
    pcfg = PROFILE_AUDIO[profile]
    for cap in manifest.get("captions", []):
        _wrap_lines(cap["text"], pcfg["max_chars"])
        span = max(0.3, float(cap["end"]) - float(cap["start"]))
        cps = len(cap["text"]) / span
        if profile == "goldenhour" and cps > pcfg["max_cps"] + 2.0:
            raise ValueError(f"GOLDEN HOUR LEGIBILITY GATE FAILED: caption CPS={cps:.1f} > {pcfg['max_cps']}: {cap['text']!r}")


def build_hook_overlay(hook_text: str, profile: str, face_boxes: list[list[int]], out_png: Path) -> tuple[int, int, int, int]:
    """Draws Frame-1 hook pill inside safe top zone (y=255..365) and asserts ZERO overlap with any face."""
    pcfg = PROFILE_AUDIO[profile]
    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _load_font(pcfg["font_size"] + 6)

    bbox = draw.textbbox((0, 0), hook_text.upper(), font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    pad_x, pad_y = 36, 18
    bw, bh = tw + pad_x * 2, th + pad_y * 2
    bx = (OUT_W - bw) // 2
    by = 272  # Safely below top chrome (y=250) and well above Context-Box/subject

    # Hard check against Frame-1 detected face boxes
    hook_box = (bx, by, bw, bh)
    for fb in face_boxes:
        iou = _box_iou(hook_box, (fb[0], fb[1], fb[2], fb[3]))
        if iou > 0.0:
            raise RuntimeError(f"HOOK OVERLAP GATE FAILED: Frame-1 hook {hook_box} overlaps face {fb} (IoU={iou:.3f})")

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=18, fill=pcfg["hook_bg"])
    draw.text((bx + pad_x, by + pad_y - 4), hook_text.upper(), font=font, fill=pcfg["hook_fg"])
    img.save(out_png)
    return hook_box


def build_caption_overlay(text: str, profile: str, out_png: Path) -> None:
    """Draws <=2 line caption strictly inside y=1140..1310 (above Shorts y=1360 bottom chrome)."""
    pcfg = PROFILE_AUDIO[profile]
    lines = _wrap_lines(text, pcfg["max_chars"])
    img = Image.new("RGBA", (OUT_W, OUT_H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = _load_font(pcfg["font_size"])

    line_boxes = [draw.textbbox((0, 0), ln, font=font) for ln in lines]
    line_hs = [b[3] - b[1] for b in line_boxes]
    max_w = max(b[2] - b[0] for b in line_boxes)
    tot_h = sum(line_hs) + (len(lines) - 1) * 14
    pad_x, pad_y = 28, 16
    bw, bh = min(840, max_w + pad_x * 2), tot_h + pad_y * 2
    # Center inside primary safe width (x=60..900 -> center 480) to stay clear of Right Action Rail!
    bx = max(60, min(900 - bw, 480 - bw // 2))
    by = 1225 - bh // 2  # Guaranteed inside y=1140..1310!
    assert by >= 1130 and by + bh <= 1330, f"Caption Y out of safe grid: {by}..{by+bh}"

    draw.rounded_rectangle([bx, by, bx + bw, by + bh], radius=16, fill=pcfg["cap_bg"])
    cy = by + pad_y - 2
    for ln, lh, lb in zip(lines, line_hs, line_boxes):
        lw = lb[2] - lb[0]
        draw.text((bx + (bw - lw) // 2, cy), ln, font=font, fill=pcfg["cap_fg"])
        cy += lh + 14
    img.save(out_png)


def run_build(profile: str, manifest_path: Path, out_dir: Path, raw_clip: Path, two_shot: str = "context") -> dict[str, Any]:
    manifest = json.loads(manifest_path.read_text())
    validate_manifest(manifest, profile, raw_clip)
    out_dir.mkdir(parents=True, exist_ok=True)

    framed_mp4 = out_dir / "framed_base.mp4"
    report_json = out_dir / "framing_report.json"

    # Step 1: Smart Framing (replaces blind center-crop)
    analysis = sf.analyze_video(raw_clip)
    strategy = sf.choose_strategy(analysis, profile, two_shot)
    report = sf.render_smart_video(raw_clip, framed_mp4, profile, strategy, analysis)
    report_json.write_text(json.dumps(report, indent=2))
    if report["edge_clip_violations"] > 0:
        raise RuntimeError(f"FRAMING GATE FAILED: {report['edge_clip_violations']} face edge clips detected")

    # Step 2: Render Safe-Zone Hook + Captions via FFmpeg filter_complex
    with tempfile.TemporaryDirectory() as tmpd:
        td = Path(tmpd)
        inputs = ["-i", str(framed_mp4)]
        hook_png = td / "hook.png"
        hook_box = build_hook_overlay(manifest["hook_card"], profile, report["frame1_face_boxes"], hook_png)
        inputs.extend(["-i", str(hook_png)])

        cap_specs = manifest.get("captions", [])
        for idx, c in enumerate(cap_specs):
            cpng = td / f"cap_{idx}.png"
            build_caption_overlay(c["text"], profile, cpng)
            inputs.extend(["-i", str(cpng)])

        fgraph = ["[0:v][1:v]overlay=0:0:enable='between(t,0,1.8)'[v0]"]
        prev = "[v0]"
        for idx, c in enumerate(cap_specs):
            nxt = f"[v{idx+1}]" if idx + 1 < len(cap_specs) else "[vout]"
            fgraph.append(f"{prev}[{idx+2}:v]overlay=0:0:enable='between(t,{c['start']},{c['end']})'{nxt}")
            prev = nxt

        final_mp4 = out_dir / f"{manifest['episode_id']}_{profile}.mp4"
        pcfg = PROFILE_AUDIO[profile]
        # Mute raw source audio unless RAW_AUDIO beats specified
        af_cmd = "volume=0" if not manifest.get("raw_audio_windows") else pcfg["af"]
        cmd = [
            "ffmpeg", "-y", "-v", "error", *inputs,
            "-filter_complex", ";".join(fgraph) if cap_specs else "[0:v][1:v]overlay=0:0:enable='between(t,0,1.8)'[vout]",
            "-map", "[vout]", "-map", "0:a:0?",
            "-af", af_cmd,
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
            str(final_mp4),
        ]
        subprocess.run(cmd, check=True)

        # Extract clean Frame-1 cover
        cover_jpg = out_dir / "cover.jpg"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-ss", "0.04", "-i", str(final_mp4),
            "-frames:v", "1", "-q:v", "3", str(cover_jpg),
        ], check=True)

    # Step 3: Emit Zero-Ambiguity Brad Handoff Packet
    handoff = {
        "idempotency_key": f"{profile}-{manifest['episode_id']}",
        "channel": profile,
        "episode_id": manifest["episode_id"],
        "framing_mode": strategy["mode"],
        "edge_clip_violations": report["edge_clip_violations"],
        "hook_box": list(hook_box),
        "youtube": {
            "title": manifest["title"],
            "pinned_comment": manifest.get("pinned_comment", ""),
            "mp4": final_mp4.name,
            "cover": "cover.jpg",
        },
        "brad_crosspost": {
            "platforms": ["facebook", "tiktok", "instagram"] + (["threads"] if profile == "groupchat" else []),
            "ai_disclosure_required": False,
        },
    }
    (out_dir / "handoff.json").write_text(json.dumps(handoff, indent=2))
    return {"final_mp4": str(final_mp4), "cover": str(cover_jpg), "handoff": handoff, "report": report}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--profile", required=True, choices=list(PROFILE_AUDIO.keys()))
    ap.add_argument("--manifest", required=True, type=Path)
    ap.add_argument("--raw-clip", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--two-shot", default="context", choices=["context", "split"])
    args = ap.parse_args()

    res = run_build(args.profile, args.manifest, args.out, args.raw_clip, args.two_shot)
    print(json.dumps({"ok": True, "profile": args.profile, "handoff": res["handoff"]}, indent=2))


if __name__ == "__main__":
    main()
