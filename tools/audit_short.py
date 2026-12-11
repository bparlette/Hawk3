#!/usr/bin/env python3
"""
tools/audit_short.py — Quantitative YouTube Shorts auditor for Hawk3 / AiDiariesDaily.
Measures cuts/sec, words/sec, VO breathing gaps, audio dynamic range, and builds 1fps contact sheets.

Usage:
  python3 tools/audit_short.py https://youtube.com/shorts/Q2_iyvoff6Y https://youtube.com/shorts/JqdEe9YTiVs
  python3 tools/audit_short.py --out-dir tasking/audits --model base.en <url1> <url2>
"""

import argparse
import json
import math
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any

from faster_whisper import WhisperModel


def run_cmd(cmd: list[str], check: bool = True) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def check_deps() -> None:
    for binary in ("yt-dlp", "ffmpeg", "ffprobe"):
        if not shutil.which(binary):
            sys.exit(f"Missing required binary: {binary}. Install with: brew install ffmpeg yt-dlp")


def fetch_video(target: str, work_dir: Path) -> tuple[Path, dict[str, Any]]:
    """Download YouTube Short via yt-dlp or load a local mp4."""
    p = Path(target)
    if p.exists() and p.is_file():
        meta = {
            "id": p.stem,
            "title": p.stem,
            "channel": "local",
            "url": str(p.resolve()),
            "view_count": None,
            "like_count": None,
        }
        return p, meta

    info_proc = run_cmd(["yt-dlp", "--dump-single-json", "--no-warnings", target])
    info = json.loads(info_proc.stdout)
    vid_id = info["id"]
    out_dir = work_dir / vid_id
    out_dir.mkdir(parents=True, exist_ok=True)
    video_path = out_dir / f"{vid_id}.mp4"

    if not video_path.exists():
        run_cmd([
            "yt-dlp",
            "-f", "bv*[ext=mp4]+ba[ext=m4a]/b[ext=mp4]/b",
            "--merge-output-format", "mp4",
            "-o", str(video_path),
            "--no-warnings",
            target,
        ])

    meta = {
        "id": vid_id,
        "title": info.get("title", ""),
        "channel": info.get("channel") or info.get("uploader", ""),
        "url": info.get("webpage_url", target),
        "view_count": info.get("view_count"),
        "like_count": info.get("like_count"),
    }
    return video_path, meta


def probe_duration(video_path: Path) -> float:
    proc = run_cmd([
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(video_path),
    ])
    return float(proc.stdout.strip())


def detect_cuts(video_path: Path, thresh: float) -> list[float]:
    """Return timestamps (sec) of scene cuts exceeding threshold."""
    proc = run_cmd([
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-vf", f"select='gt(scene,{thresh})',showinfo",
        "-f", "null", "-",
    ], check=False)
    pts = [float(m) for m in re.findall(r"pts_time:([0-9.]+)", proc.stderr)]
    return pts


def build_contact_sheet(video_path: Path, out_png: Path, duration: float, cols: int = 6) -> None:
    """Generate a 1fps contact sheet with burned-in timestamps."""
    rows = max(1, math.ceil(duration / cols))
    vf = (
        f"fps=1,scale=270:-1,"
        f"drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=18:fontcolor=white:box=1:boxcolor=black@0.6,"
        f"tile={cols}x{rows}"
    )
    run_cmd([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(video_path),
        "-vf", vf,
        "-frames:v", "1",
        str(out_png),
    ])


def measure_audio_dynamics(video_path: Path) -> dict[str, float | None]:
    """Measure integrated loudness (LUFS) and loudness range (LRA) via ebur128."""
    proc = run_cmd([
        "ffmpeg", "-hide_banner", "-i", str(video_path),
        "-af", "ebur128=framelog=quiet",
        "-f", "null", "-",
    ], check=False)
    i_match = re.search(r"I:\s+([-\d.]+)\s+LUFS", proc.stderr)
    lra_match = re.search(r"LRA:\s+([-\d.]+)\s+LU", proc.stderr)
    return {
        "integrated_lufs": float(i_match.group(1)) if i_match else None,
        "loudness_range_lu": float(lra_match.group(1)) if lra_match else None,
    }


def analyze_speech(video_path: Path, model: WhisperModel, duration: float) -> dict[str, Any]:
    """Run word-level Whisper to compute words/sec, hook words, and VO breathing gaps."""
    segments, _ = model.transcribe(str(video_path), word_timestamps=True, vad_filter=True)
    words = []
    lines = []
    for seg in segments:
        lines.append(f"[{seg.start:05.2f}-{seg.end:05.2f}] {seg.text.strip()}")
        if seg.words:
            for w in seg.words:
                words.append({"word": w.word.strip(), "start": w.start, "end": w.end})

    gaps = []
    for i in range(1, len(words)):
        gap = words[i]["start"] - words[i - 1]["end"]
        if gap >= 0.8:
            gaps.append({
                "start": round(words[i - 1]["end"], 2),
                "end": round(words[i]["start"], 2),
                "sec": round(gap, 2),
            })

    total_words = len(words)
    first_2s = [w["word"] for w in words if w["start"] <= 2.0]
    breathing_gaps = [g for g in gaps if g["sec"] >= 1.5]

    return {
        "total_words": total_words,
        "words_per_sec": round(total_words / duration, 2) if duration > 0 else 0.0,
        "first_2s_words": " ".join(first_2s),
        "longest_vo_gap_sec": max((g["sec"] for g in gaps), default=0.0),
        "vo_gaps_over_1_5s": len(breathing_gaps),
        "gaps": gaps,
        "transcript_lines": lines,
    }


def write_markdown_report(results: list[dict[str, Any]], out_md: Path) -> None:
    headers = [
        "Video", "Dur (s)", "Views", "Like %", "Cuts/s", "Avg Shot (s)",
        "Words/s", "Max VO Gap (s)", "Gaps >=1.5s", "LRA (LU)", "First 2s Hook"
    ]
    lines = [
        "# Shorts Audit Report",
        "",
        "| " + " | ".join(headers) + " |",
        "| " + " | ".join(["---"] * len(headers)) + " |",
    ]
    for r in results:
        views = f"{r['view_count']:,}" if r["view_count"] is not None else "-"
        like_pct = (
            f"{(r['like_count'] / r['view_count'] * 100):.2f}%"
            if r["view_count"] and r["like_count"] is not None
            else "-"
        )
        label = f"[{r['id']}]({r['url']})"
        row = [
            label,
            f"{r['duration_sec']:.1f}",
            views,
            like_pct,
            f"{r['cuts_per_sec']:.2f}",
            f"{r['avg_shot_sec']:.2f}",
            f"{r['speech']['words_per_sec']:.2f}",
            f"{r['speech']['longest_vo_gap_sec']:.2f}",
            str(r["speech"]["vo_gaps_over_1_5s"]),
            f"{r['audio']['loudness_range_lu']:.1f}" if r["audio"]["loudness_range_lu"] is not None else "-",
            r["speech"]["first_2s_words"].replace("|", "/"),
        ]
        lines.append("| " + " | ".join(row) + " |")

    out_md.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Audit YouTube Shorts for pacing, VO, and framing.")
    parser.add_argument("targets", nargs="+", help="YouTube Short URLs or local .mp4 paths")
    parser.add_argument("--out-dir", default="audit_out", help="Output directory (default: audit_out)")
    parser.add_argument("--scene-thresh", type=float, default=0.30, help="FFmpeg scene cut threshold (default: 0.30)")
    parser.add_argument("--model", default="base.en", help="faster-whisper model (default: base.en)")
    args = parser.parse_args()

    check_deps()
    out_root = Path(args.out_dir)
    out_root.mkdir(parents=True, exist_ok=True)

    print(f"Loading Whisper model '{args.model}'...", file=sys.stderr)
    whisper_model = WhisperModel(args.model, device="cpu", compute_type="int8")

    all_results = []
    for target in args.targets:
        print(f"Auditing: {target}", file=sys.stderr)
        video_path, meta = fetch_video(target, out_root)
        vid_dir = out_root / meta["id"]
        vid_dir.mkdir(parents=True, exist_ok=True)

        duration = probe_duration(video_path)
        cuts = detect_cuts(video_path, args.scene_thresh)
        build_contact_sheet(video_path, vid_dir / "contact_sheet.png", duration)
        audio = measure_audio_dynamics(video_path)
        speech = analyze_speech(video_path, whisper_model, duration)

        (vid_dir / "transcript.txt").write_text("\n".join(speech["transcript_lines"]) + "\n", encoding="utf-8")

        result = {
            **meta,
            "duration_sec": round(duration, 2),
            "cut_count": len(cuts),
            "cuts_per_sec": round(len(cuts) / duration, 3) if duration > 0 else 0.0,
            "avg_shot_sec": round(duration / max(1, len(cuts) + 1), 2),
            "cut_timestamps": [round(c, 2) for c in cuts],
            "audio": audio,
            "speech": {k: v for k, v in speech.items() if k != "transcript_lines"},
            "contact_sheet": str(vid_dir / "contact_sheet.png"),
        }
        (vid_dir / "metrics.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        all_results.append(result)

    report_path = out_root / "report.md"
    write_markdown_report(all_results, report_path)
    print(f"\nDone. Report written to: {report_path}")


if __name__ == "__main__":
    main()
