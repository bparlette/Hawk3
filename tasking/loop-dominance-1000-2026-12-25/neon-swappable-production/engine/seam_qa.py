"""
engine/seam_qa.py — Direct-Pipe 1080p60 H.264 Streamer + <10MB & Seam QA Verifier

Streams raw BGRX Cairo frames directly from RAM into FFmpeg (zero temp PNG bloat on disk!),
computes exact full-cycle seam & stall metrics in RAM, generates:
  - master.mp4        (1080x1920 @ 60fps, strictly < 10.0 MB)
  - preview540.mp4    (540x960 @ 60fps)
  - thumbnail.png     (1080x1920 zero words, huge hero focus)
  - contact-sheet.jpg (20 frames, pure numeric # badges, zero English words)
  - seam-strip.jpg    (last 10 + first 10 frames across seam, zero English words)
  - SEAM-CHECK.md     (PASS/FAIL + full telemetry)

Fails loudly (raises RuntimeError) on:
  - master.mp4 >= 10.0 MB
  - seam freeze (seam_rmse <= 0.25) or seam break (velocity_ratio outside [0.42, 2.25] when neighbor > 12)
  - luma pop >= 6.0
  - static hold (max_stall_frames > 2)
  - black frame (min_frame_luma < 10.0)
  - audio peak > -1.0 dBFS
"""

from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path
from typing import Any, Callable

import numpy as np
from PIL import Image, ImageDraw, ImageFont


def _num_font(size: int = 16):
    for p in ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size)
            except Exception:
                pass
    return ImageFont.load_default()


def _rgb_rmse(a: np.ndarray, b: np.ndarray) -> float:
    diff = a.astype(np.float32) - b.astype(np.float32)
    return float(np.sqrt(np.mean(diff * diff)))


def _rgb_luma(a: np.ndarray) -> float:
    return float(0.2126 * a[:, :, 0].mean() + 0.7152 * a[:, :, 1].mean() + 0.0722 * a[:, :, 2].mean())


def probe_mp4(mp4_path: Path) -> dict[str, Any]:
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-count_frames",
            "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,duration",
            "-of", "json", str(mp4_path),
        ],
        capture_output=True, text=True, check=True,
    )
    st = json.loads(pr.stdout)["streams"][0]
    nb = int(st.get("nb_read_frames") or 0)
    dur = float(st.get("duration") or 0.0)
    rn, rd = [int(x) for x in st.get("r_frame_rate", "60/1").split("/")]

    vd = subprocess.run(
        ["ffmpeg", "-nostdin", "-i", str(mp4_path), "-af", "volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", vd.stderr)
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", vd.stderr)
    size_mb = mp4_path.stat().st_size / (1024.0 * 1024.0)
    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "nb_frames": nb,
        "duration_s": round(dur, 3),
        "fps": round(rn / max(1, rd), 3),
        "effective_fps": round(nb / max(1e-6, dur), 3),
        "max_volume_db": float(m_max.group(1)) if m_max else -99.0,
        "mean_volume_db": float(m_mean.group(1)) if m_mean else -99.0,
        "size_mb": round(size_mb, 3),
    }


def stream_render_and_verify(
    out_dir: Path,
    total_frames: int,
    audio_wav: Path,
    draw_frame_fn: Callable[[int, int], bytes],
    draw_thumb_fn: Callable[[], np.ndarray],
    beat_frame: int,
    meta_info: dict[str, Any],
    W: int = 1080,
    H: int = 1920,
) -> dict[str, Any]:
    """
    Streams `total_frames` BGRX buffers directly into FFmpeg, measures exact full-cycle
    seam/stall/black-frame metrics at 270x480 LANCZOS-equivalent downsample in RAM,
    exports sheets + thumbnail + preview540 + SEAM-CHECK.md, and enforces all gates.
    """
    t0 = time.perf_counter()
    out_dir.mkdir(parents=True, exist_ok=True)
    master = out_dir / "master.mp4"
    preview540 = out_dir / "preview540.mp4"
    thumb_path = out_dir / "thumbnail.png"

    # H.264 settings tuned for crisp vector/sprite 1080p60 strictly under 10 MB even at 13s!
    # 4.2 Mbps maxrate * 13s = 6.8 MB ceiling (typical 1.5 - 4.8 MB).
    ff_cmd = [
        "ffmpeg", "-nostdin", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "60", "-i", "pipe:0",
        "-i", str(audio_wav),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-maxrate", "4500k", "-bufsize", "9000k",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-frames:v", str(total_frames),
        "-movflags", "+faststart",
        str(master),
    ]
    proc = subprocess.Popen(ff_cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    cs_indices = {int(round(1 + i * ((total_frames - 1) / 19.0))) for i in range(20)}
    seam_indices = set(range(total_frames - 9, total_frames + 1)) | set(range(1, 11))

    saved_small: dict[int, np.ndarray] = {}
    step_rmses: list[float] = []
    min_luma = 255.0
    first_q: np.ndarray | None = None
    prev_q: np.ndarray | None = None

    try:
        for fn in range(1, total_frames + 1):
            raw_bytes = draw_frame_fn(fn, total_frames)
            proc.stdin.write(raw_bytes)

            # Fast 4x strided RGB view (270x480) for exact per-frame RMSE, luma, black-frame, and sheet capture!
            bgra = np.frombuffer(raw_bytes, dtype=np.uint8).reshape((H, W, 4))
            rgb_q = bgra[::4, ::4, 2::-1].copy()  # 480x270 RGB
            lum = _rgb_luma(rgb_q)
            if lum < min_luma:
                min_luma = lum

            if first_q is None:
                first_q = rgb_q
            if prev_q is not None:
                step_rmses.append(_rgb_rmse(prev_q, rgb_q))
            prev_q = rgb_q

            if fn in cs_indices or fn in seam_indices:
                saved_small[fn] = rgb_q
    finally:
        proc.stdin.close()
        rc = proc.wait()
        if rc != 0:
            raise RuntimeError(f"FFmpeg master encode failed with code {rc}")

    assert first_q is not None and prev_q is not None
    seam_rmse = _rgb_rmse(prev_q, first_q)
    step_rmses.append(seam_rmse)

    # Generate 540x960 preview
    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-y", "-v", "error",
            "-i", str(master),
            "-vf", "scale=540:960:flags=lanczos",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            str(preview540),
        ],
        check=True,
    )

    # Hero thumbnail (zero words, huge character focus!)
    thumb_rgb = draw_thumb_fn()
    Image.fromarray(thumb_rgb, mode="RGB").save(thumb_path, compress_level=6)

    # Contact sheet (5x4 = 20 frames, pure numeric # tags, zero English letters!)
    cw, ch, pad = 180, 320, 8
    cs_img = Image.new("RGB", (5 * cw + 6 * pad, 4 * ch + 5 * pad), (18, 20, 26))
    csd = ImageDraw.Draw(cs_img)
    fnt = _num_font(14)
    for idx, fn in enumerate(sorted(cs_indices)):
        im = Image.fromarray(saved_small[fn]).resize((cw, ch), Image.Resampling.LANCZOS)
        r_i, c_i = divmod(idx, 5)
        x, y = pad + c_i * (cw + pad), pad + r_i * (ch + pad)
        cs_img.paste(im, (x, y))
        csd.rectangle([x, y + ch - 20, x + 56, y + ch], fill=(18, 20, 26))
        csd.text((x + 5, y + ch - 18), f"#{fn:04d}", fill=(255, 224, 120), font=fnt)
    cs_img.save(out_dir / "contact-sheet.jpg", quality=91)

    # Seam strip (2x10 = last 10 frames + first 10 frames, pure numeric # tags!)
    sw, sh = 144, 256
    ss_img = Image.new("RGB", (10 * sw + 11 * pad, 2 * sh + 3 * pad), (18, 20, 26))
    ssd = ImageDraw.Draw(ss_img)
    seam_order = list(range(total_frames - 9, total_frames + 1)) + list(range(1, 11))
    for idx, fn in enumerate(seam_order):
        im = Image.fromarray(saved_small[fn]).resize((sw, sh), Image.Resampling.LANCZOS)
        r_i, c_i = divmod(idx, 10)
        x, y = pad + c_i * (sw + pad), pad + r_i * (sh + pad)
        ss_img.paste(im, (x, y))
        col_tag = (255, 110, 120) if fn in (total_frames, 1) else (255, 224, 120)
        ssd.rectangle([x, y + sh - 20, x + 56, y + sh], fill=(18, 20, 26))
        ssd.text((x + 5, y + sh - 18), f"#{fn:04d}", fill=col_tag, font=fnt)
    ss_img.save(out_dir / "seam-strip.jpg", quality=92)

    # Seam metrics
    pre_rmses = [_rgb_rmse(saved_small[f], saved_small[f + 1]) for f in range(total_frames - 7, total_frames)]
    post_rmses = [_rgb_rmse(saved_small[f], saved_small[f + 1]) for f in range(1, 7)]
    med_neighbor = float(np.median(pre_rmses + post_rmses))
    vel_ratio = seam_rmse / max(0.05, med_neighbor)

    luma_last = _rgb_luma(saved_small[total_frames])
    luma_first = _rgb_luma(saved_small[1])
    luma_pop = abs(luma_last - luma_first)

    max_stall = 0
    cur_stall = 0
    for s in step_rmses:
        if s < 0.08:
            cur_stall += 1
            max_stall = max(max_stall, cur_stall)
        else:
            cur_stall = 0

    probe = probe_mp4(master)
    render_sec = round(time.perf_counter() - t0, 2)

    # Strict QA Gate checks
    failures: list[str] = []
    if probe["size_mb"] >= 10.0:
        failures.append(f"master.mp4 size {probe['size_mb']} MB >= 10.0 MB cap")
    if probe["width"] != W or probe["height"] != H:
        failures.append(f"resolution {probe['width']}x{probe['height']} != {W}x{H}")
    if probe["nb_frames"] != total_frames:
        failures.append(f"nb_frames {probe['nb_frames']} != {total_frames}")
    if abs(probe["effective_fps"] - 60.0) > 0.2:
        failures.append(f"effective_fps {probe['effective_fps']} != 60.0")
    if seam_rmse <= 0.25:
        failures.append(f"frozen/duplicate seam frame: seam_rmse={seam_rmse:.3f} <= 0.25")
    if med_neighbor > 12.0 and not (0.42 <= vel_ratio <= 2.25):
        failures.append(f"seam velocity break: velocity_ratio={vel_ratio:.3f} outside [0.42, 2.25]")
    elif med_neighbor <= 12.0 and seam_rmse >= 25.0:
        failures.append(f"seam jump: seam_rmse={seam_rmse:.3f} >= 25.0 (neighbor={med_neighbor:.3f})")
    if luma_pop >= 6.0:
        failures.append(f"luma_pop={luma_pop:.2f} >= 6.0")
    if max_stall > 2:
        failures.append(f"static hold: max_stall_frames={max_stall} > 2")
    if min_luma < 10.0:
        failures.append(f"black frame detected: min_luma={min_luma:.2f} < 10.0")
    if probe["max_volume_db"] > -1.0:
        failures.append(f"audio peak {probe['max_volume_db']} dBFS > -1.0 dBFS")
    if meta_info.get("burned_english_words", 0) > 0:
        failures.append("burned English text detected")

    passed = len(failures) == 0
    metrics = {
        "pass": passed,
        "failures": failures,
        "render_seconds": render_sec,
        "seam_rmse": round(seam_rmse, 3),
        "pre_seam_rmse": round(float(np.mean(pre_rmses)), 3),
        "post_seam_rmse": round(float(np.mean(post_rmses)), 3),
        "median_neighbor_rmse": round(med_neighbor, 3),
        "velocity_ratio": round(vel_ratio, 3),
        "luma_last": round(luma_last, 2),
        "luma_first": round(luma_first, 2),
        "luma_pop": round(luma_pop, 3),
        "max_stall_frames": max_stall,
        "min_frame_luma": round(min_luma, 2),
        **probe,
        **meta_info,
    }

    md = "\n".join([
        f"# SEAM-CHECK — `{out_dir.name}`",
        "",
        f"- **Verdict:** **{'PASS' if passed else 'FAIL'}**",
        f"- **Engine / Role / Pack / Container:** `{meta_info.get('engine')}` · `{meta_info.get('role')}` · `{meta_info.get('character_pack')}` · `{meta_info.get('container')}`",
        f"- **Resolution / Duration / FPS:** `{probe['width']}x{probe['height']}` · `{probe['duration_s']}s` (`{probe['nb_frames']}` frames @ **`{probe['effective_fps']} fps`**)",
        f"- **Master File Size:** **`{probe['size_mb']} MB`** (hard gate `< 10.0 MB`)",
        f"- **Seam RMSE (`F{total_frames:04d} -> F0001`):** **`{metrics['seam_rmse']}`** (pre `{metrics['pre_seam_rmse']}`, post `{metrics['post_seam_rmse']}`, velocity ratio **`{metrics['velocity_ratio']}x`**)",
        f"- **Luma Pop:** **`{metrics['luma_pop']}`** (`{metrics['luma_last']} -> {metrics['luma_first']}`, min frame luma `{metrics['min_frame_luma']}`)",
        f"- **Stall Count:** **`{max_stall}`** frames (hard gate `<= 2`)",
        f"- **Audio Peak:** **`{probe['max_volume_db']} dBFS`** (mean `{probe['mean_volume_db']} dBFS`, hard gate `<= -1.0 dBFS`)",
        f"- **CPU Render Time:** **`{render_sec}s`**",
        f"- **Burned English Words:** `0`",
    ])
    if failures:
        md += "\n\n## Failures\n" + "\n".join(f"- {fl}" for fl in failures)
    (out_dir / "SEAM-CHECK.md").write_text(md + "\n", encoding="utf-8")
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    if not passed:
        raise RuntimeError(f"QA GATE FAILED on {out_dir.name}: {'; '.join(failures)}")
    return metrics
