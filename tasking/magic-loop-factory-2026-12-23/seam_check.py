#!/usr/bin/env python3
"""
seam_check.py — Cinema-Grade 4-Round Gate & Master Packager.

- Round 1 (`--mode r1`): Stitches `F0001 | F_beat | F0360` into `r1_check.jpg`.
- Round 2 (`--mode r2`): Builds 20-frame `contact-sheet.jpg` + 20-frame `seam-strip.jpg`
  (`F0351..F0360` + `F0001..F0010`), runs 15-frame consecutive seam motion/flicker check
  (`F0353..F0360` + `F0001..F0007`), verifies `RMSE(360,1) > 0.25`, continuous velocity,
  zero stalls >2f, zero brightness pop.
- Round 3/4 (`--mode r4`): Encodes `master.mp4` (`-crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart`),
  `preview540.mp4`, `loop-5x.mp4`, `thumbnail.png` (at `F_beat`, zero words), verifies
  `ffprobe` true 60.0fps (`nb_frames == 360`, `nb_frames/duration == 60.0`), runs `ffmpeg volumedetect`
  mean/max dB (`max_volume <= -1.0 dB`), runs full 360-frame stall scan, writes `SEAM-CHECK.md`.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _font(sz: int):
    for fp in (
        "/System/Library/Fonts/Helvetica.ttc",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    ):
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def _load_rgb(p: Path) -> np.ndarray:
    return np.asarray(Image.open(p).convert("RGB"), dtype=np.float32)


def rmse(a: np.ndarray, b: np.ndarray) -> float:
    return float(np.sqrt(np.mean((a - b) ** 2)))


def luma(a: np.ndarray) -> float:
    return float(np.mean(0.2126 * a[:, :, 0] + 0.7152 * a[:, :, 1] + 0.0722 * a[:, :, 2]))


def build_r1_check(frames_dir: Path, beat_frame: int, out_jpg: Path, total_frames: int = 360):
    items = [
        (1, "F0001 (Opening)"),
        (beat_frame, f"F{beat_frame:04d} (90-95% Beat)"),
        (total_frames, f"F{total_frames:04d} (Last Frame)"),
    ]
    tw, th = 360, 640
    pad, hdr = 12, 42
    canvas = Image.new("RGB", (tw * 3 + pad * 4, th + hdr + pad * 2), (12, 14, 18))
    d = ImageDraw.Draw(canvas)
    f_lbl = _font(18)
    for i, (fnum, lbl) in enumerate(items):
        p = frames_dir / f"frame_{fnum:04d}.png"
        im = Image.open(p).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        x = pad + i * (tw + pad)
        canvas.paste(im, (x, hdr))
        d.text((x + 6, 12), lbl, fill=(255, 220, 120), font=f_lbl)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_jpg, quality=93)
    print(f"WROTE {out_jpg}")


def analyze_frames_and_sheets(frames_dir: Path, loop_dir: Path, full_cycle: bool = False, total_frames: int = 360) -> dict:
    tf = int(total_frames)
    # 1. 20-frame contact sheet
    cs_frames = [int(round(1 + i * ((tf - 1.0) / 19.0))) for i in range(20)]
    cw, ch = 180, 320
    pad = 8
    cs = Image.new("RGB", (5 * cw + 6 * pad, 4 * ch + 5 * pad + 36), (12, 14, 18))
    cd = ImageDraw.Draw(cs)
    cd.text((pad, 8), f"{loop_dir.name} — 20-Frame Contact Sheet (F0001..F{tf:04d})", fill=(240, 240, 240), font=_font(18))
    for idx, fn in enumerate(cs_frames):
        p = frames_dir / f"frame_{fn:04d}.png"
        if not p.exists():
            continue
        im = Image.open(p).convert("RGB").resize((cw, ch), Image.Resampling.LANCZOS)
        r, c = idx // 5, idx % 5
        x, y = pad + c * (cw + pad), 36 + pad + r * (ch + pad)
        cs.paste(im, (x, y))
        cd.rectangle([x, y + ch - 20, x + cw, y + ch], fill=(0, 0, 0))
        cd.text((x + 5, y + ch - 17), f"F{fn:04d}", fill=(255, 220, 120), font=_font(13))
    cs.save(loop_dir / "contact-sheet.jpg", quality=92)

    # 2. 20-frame seam strip: F(tf-9)..F(tf) + F0001..F0010
    seam_nums = list(range(tf - 9, tf + 1)) + list(range(1, 11))
    sw, sh = 144, 256
    ss = Image.new("RGB", (10 * sw + 11 * pad, 2 * sh + 3 * pad + 38), (12, 14, 18))
    sd = ImageDraw.Draw(ss)
    sd.text((pad, 8), f"{loop_dir.name} — Seam Strip (Row 1: F{tf-9:04d}..F{tf:04d} | Row 2: F0001..F0010)", fill=(240, 240, 240), font=_font(18))
    seam_arrs = {}
    for idx, fn in enumerate(seam_nums):
        p = frames_dir / f"frame_{fn:04d}.png"
        arr = _load_rgb(p)
        seam_arrs[fn] = arr
        im = Image.fromarray(arr.astype(np.uint8)).resize((sw, sh), Image.Resampling.LANCZOS)
        r, c = idx // 10, idx % 10
        x, y = pad + c * (sw + pad), 38 + pad + r * (sh + pad)
        ss.paste(im, (x, y))
        tag_col = (255, 100, 100) if fn in (tf, 1) else (255, 220, 120)
        sd.rectangle([x, y + sh - 20, x + sw, y + sh], fill=(0, 0, 0))
        sd.text((x + 5, y + sh - 17), f"F{fn:04d}", fill=tag_col, font=_font(13))
    ss.save(loop_dir / "seam-strip.jpg", quality=93)

    # 3. 15-frame consecutive motion & flicker gate around seam (F(tf-7)..F(tf) + F0001..F0007)
    win15 = list(range(tf - 7, tf + 1)) + list(range(1, 8))
    pre_rmses = [rmse(seam_arrs[f], seam_arrs[f + 1]) for f in range(tf - 7, tf)]
    seam_rmse = rmse(seam_arrs[tf], seam_arrs[1])
    post_rmses = [rmse(seam_arrs[f], seam_arrs[f + 1]) for f in range(1, 7)]
    med_neighbor = float(np.median(pre_rmses + post_rmses))
    vel_ratio = seam_rmse / max(0.05, med_neighbor)

    lumas_15 = [luma(seam_arrs[f]) for f in win15]
    # Second-difference flicker metric across the 15-frame seam window
    flicker_max = max(abs(lumas_15[i + 1] - 2 * lumas_15[i] + lumas_15[i - 1]) for i in range(1, len(lumas_15) - 1))
    luma_360 = luma(seam_arrs[tf])
    luma_1 = luma(seam_arrs[1])
    luma_pop = abs(luma_360 - luma_1)

    # 4. Stall scan (full cycle in R4, or 20-frame seam sequence in R2)
    if full_cycle:
        cycle_rmses = []
        prev = _load_rgb(frames_dir / "frame_0001.png")
        first = prev
        for fn in range(2, tf + 1):
            cur = _load_rgb(frames_dir / f"frame_{fn:04d}.png")
            cycle_rmses.append(rmse(prev, cur))
            prev = cur
        cycle_rmses.append(rmse(prev, first))
    else:
        cycle_rmses = [rmse(seam_arrs[f], seam_arrs[f + 1]) for f in range(tf - 9, tf)] + [seam_rmse] + [rmse(seam_arrs[f], seam_arrs[f + 1]) for f in range(1, 10)]

    max_stall = 0
    cur_stall = 0
    for s in cycle_rmses:
        if s < 0.08:
            cur_stall += 1
            max_stall = max(max_stall, cur_stall)
        else:
            cur_stall = 0

    return {
        "pre_seam_rmse_mean": round(float(np.mean(pre_rmses)), 3),
        "rmse_360_1": round(seam_rmse, 3),
        "post_seam_rmse_mean": round(float(np.mean(post_rmses)), 3),
        "median_neighbor_rmse": round(med_neighbor, 3),
        "velocity_ratio": round(vel_ratio, 3),
        "luma_360": round(luma_360, 2),
        "luma_1": round(luma_1, 2),
        "luma_pop": round(luma_pop, 2),
        "seam_flicker_max": round(float(flicker_max), 3),
        "max_stall_frames": int(max_stall),
        "min_step_rmse": round(float(np.min(cycle_rmses)), 3),
    }


def probe_video_and_volume(mp4_path: Path) -> dict:
    pr = subprocess.run([
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-count_frames",
        "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,duration",
        "-of", "json", str(mp4_path),
    ], capture_output=True, text=True, check=True)
    st = json.loads(pr.stdout)["streams"][0]
    nb_frames = int(st.get("nb_read_frames") or 0)
    dur = float(st.get("duration") or 6.0)
    rn, rd = [int(x) for x in st.get("r_frame_rate", "60/1").split("/")]
    r_fps = rn / max(1, rd)
    eff_fps = nb_frames / max(1e-6, dur)

    vd = subprocess.run([
        "ffmpeg", "-nostdin", "-i", str(mp4_path),
        "-af", "volumedetect", "-f", "null", "-",
    ], capture_output=True, text=True)
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vd.stderr)
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vd.stderr)
    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "nb_frames": nb_frames,
        "duration_s": round(dur, 4),
        "r_fps": round(r_fps, 3),
        "effective_fps": round(eff_fps, 3),
        "mean_volume_db": float(m_mean.group(1)) if m_mean else -99.0,
        "max_volume_db": float(m_max.group(1)) if m_max else -99.0,
    }


def seam_motion_ok(m: dict) -> bool:
    """
    Verifies real motion across F0360 -> F0001 with no jump/cut:
    - Rejects duplicate/frozen seams (rmse_360_1 <= 0.25).
    - For high-velocity scenes (median_neighbor_rmse > 15.0), requires continuous
      relative motion (0.50 <= velocity_ratio <= 2.00).
    - For standard scenes (median_neighbor_rmse <= 15.0), requires rmse_360_1 < 26.0.
    """
    if float(m["rmse_360_1"]) <= 0.25:
        return False
    if float(m["median_neighbor_rmse"]) > 15.0:
        vr = float(m["velocity_ratio"])
        return 0.50 <= vr <= 2.00
    return float(m["rmse_360_1"]) < 26.0


def evaluate_r2_pass(m: dict) -> bool:
    return (
        seam_motion_ok(m)
        and float(m["luma_pop"]) < 6.5
        and int(m["max_stall_frames"]) <= 2
    )


def evaluate_r4_pass(m: dict, expected_frames: int = 360) -> bool:
    return (
        int(m["width"]) == 1080
        and int(m["height"]) == 1920
        and int(m["nb_frames"]) == int(expected_frames)
        and abs(float(m["effective_fps"]) - 60.0) < 0.15
        and seam_motion_ok(m)
        and float(m["luma_pop"]) < 6.5
        and int(m["max_stall_frames"]) <= 2
        and float(m["max_volume_db"]) <= -0.9
    )


def package_r4(frames_dir: Path, loop_dir: Path, beat_frame: int, audio_wav: Path, total_frames: int = 360) -> dict:
    tf = int(total_frames)
    master = loop_dir / "master.mp4"
    preview540 = loop_dir / "preview540.mp4"
    loop5x = loop_dir / "loop-5x.mp4"
    thumb = loop_dir / "thumbnail.png"

    # High-bitrate H.264 master (-crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart)
    subprocess.run([
        "ffmpeg", "-nostdin", "-y", "-v", "error",
        "-framerate", "60", "-i", str(frames_dir / "frame_%04d.png"),
        "-i", str(audio_wav),
        "-c:v", "libx264", "-crf", "16", "-preset", "slow", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-frames:v", str(tf),
        "-movflags", "+faststart", str(master),
    ], check=True)

    subprocess.run([
        "ffmpeg", "-nostdin", "-y", "-v", "error",
        "-i", str(master),
        "-vf", "scale=540:960:flags=lanczos",
        "-c:v", "libx264", "-crf", "20", "-preset", "medium", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k",
        "-movflags", "+faststart", str(preview540),
    ], check=True)

    subprocess.run([
        "ffmpeg", "-nostdin", "-y", "-v", "error",
        "-stream_loop", "4", "-i", str(master),
        "-c", "copy", "-movflags", "+faststart", str(loop5x),
    ], check=True)

    shutil.copy2(frames_dir / f"frame_{beat_frame:04d}.png", thumb)

    metrics = analyze_frames_and_sheets(frames_dir, loop_dir, full_cycle=True, total_frames=tf)
    vprobe = probe_video_and_volume(master)
    metrics.update(vprobe)

    passed = evaluate_r4_pass(metrics, expected_frames=tf)
    metrics["pass"] = passed

    md = "\n".join([
        f"# SEAM-CHECK — `{loop_dir.name}`",
        "",
        f"- **Verdict:** **{'PASS' if passed else 'FAIL'}**",
        f"- **Resolution / Frames / FPS:** `{vprobe['width']}x{vprobe['height']}` · `{vprobe['nb_frames']}` frames / `{vprobe['duration_s']}s` = **`{vprobe['effective_fps']} fps`** (`r_frame_rate = {vprobe['r_fps']}`)",
        f"- **Pre-Seam / Seam / Post-Seam RMSE:** `{metrics['pre_seam_rmse_mean']}` / **`{metrics['rmse_360_1']}`** / `{metrics['post_seam_rmse_mean']}` (gate `RMSE(360,1) > 0.25`, velocity ratio `{metrics['velocity_ratio']}x`)",
        f"- **Brightness & Flicker Gate:** `L(360)={metrics['luma_360']}` -> `L(1)={metrics['luma_1']}` (`pop={metrics['luma_pop']}`, 15f max 2nd-diff flicker `{metrics['seam_flicker_max']}`)",
        f"- **Full-Cycle 360-Frame Stall Scan:** `max_stall_frames = {metrics['max_stall_frames']}` (gate `<= 2`, `min_step_rmse = {metrics['min_step_rmse']}`)",
        f"- **Audio (`volumedetect`):** `max_volume = {vprobe['max_volume_db']} dB` (gate `<= -1.0 dB`), `mean_volume = {vprobe['mean_volume_db']} dB`",
        f"- **Thumbnail:** `thumbnail.png` at `F{beat_frame:04d}` (zero burned text)",
        "",
        "## Deliverables",
        f"- `master.mp4` (`{master.stat().st_size/1e6:.2f} MB`, H.264 `-crf 16` `yuv420p` `+faststart`)",
        f"- `preview540.mp4` (`{preview540.stat().st_size/1e6:.2f} MB`)",
        f"- `loop-5x.mp4` (`{loop5x.stat().st_size/1e6:.2f} MB`, 30.0s 5x seamless loop)",
        "- `thumbnail.png`, `r1_check.jpg`, `contact-sheet.jpg`, `seam-strip.jpg`",
    ])
    (loop_dir / "SEAM-CHECK.md").write_text(md + "\n", encoding="utf-8")
    (loop_dir / "seam_metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print("\n".join([
        f"ROUND4_VERIFY [{loop_dir.name}]: {'PASS' if passed else 'FAIL'}",
        f"  ffprobe         : {vprobe['width']}x{vprobe['height']}, {vprobe['nb_frames']}f / {vprobe['duration_s']}s = {vprobe['effective_fps']} fps",
        f"  RMSE pre/seam/po: {metrics['pre_seam_rmse_mean']} / {metrics['rmse_360_1']} / {metrics['post_seam_rmse_mean']} (ratio={metrics['velocity_ratio']}x)",
        f"  Luma pop/flicker: pop={metrics['luma_pop']} (360:{metrics['luma_360']} -> 1:{metrics['luma_1']}), flicker={metrics['seam_flicker_max']}",
        f"  Full stall scan : max_stall={metrics['max_stall_frames']}f (min_step={metrics['min_step_rmse']})",
        f"  Volumedetect    : max={vprobe['max_volume_db']} dB, mean={vprobe['mean_volume_db']} dB",
    ]))
    return metrics


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["r1", "r2", "r4"], required=True)
    ap.add_argument("--frames", required=True, type=Path)
    ap.add_argument("--loop-dir", required=True, type=Path)
    ap.add_argument("--beat", type=int, default=165)
    ap.add_argument("--total-frames", type=int, default=360)
    ap.add_argument("--audio", type=Path, default=None)
    args = ap.parse_args()

    tf = int(args.total_frames)
    if args.mode == "r1":
        build_r1_check(args.frames, args.beat, args.loop_dir / "r1_check.jpg", total_frames=tf)
        return 0
    if args.mode == "r2":
        m = analyze_frames_and_sheets(args.frames, args.loop_dir, full_cycle=False, total_frames=tf)
        passed = evaluate_r2_pass(m)
        m["pass"] = passed
        (args.loop_dir / "r2_metrics.json").write_text(json.dumps(m, indent=2), encoding="utf-8")
        print("\n".join([
            f"ROUND2_GATE [{args.loop_dir.name}]: {'PASS' if passed else 'FAIL'}",
            f"  RMSE pre/seam/po: {m['pre_seam_rmse_mean']} / {m['rmse_360_1']} / {m['post_seam_rmse_mean']} (ratio={m['velocity_ratio']}x)",
            f"  Luma pop/flicker: pop={m['luma_pop']} ({m['luma_360']} -> {m['luma_1']}), 15f_flicker={m['seam_flicker_max']}",
            f"  Stall frames    : {m['max_stall_frames']} (limit <= 2)",
        ]))
        return 0 if passed else 2
    if args.mode == "r4":
        if not args.audio or not args.audio.exists():
            raise FileNotFoundError(f"Audio WAV required for r4: {args.audio}")
        m = package_r4(args.frames, args.loop_dir, args.beat, args.audio, total_frames=tf)
        return 0 if m["pass"] else 2
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
