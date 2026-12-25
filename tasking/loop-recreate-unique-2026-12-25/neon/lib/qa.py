"""
lib/qa.py — Direct-Pipe 1080p60 <10MB Master Renderer + Strict NEON.md Gate Verifier

Outputs per style in neon/<NN-slug>/:
  master.mp4, preview540.mp4, thumbnail.png, contact-sheet.jpg, seam-strip.jpg, metrics.json, NOTES.md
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


def _font(sz: int = 14):
    for p in ("/System/Library/Fonts/Menlo.ttc", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, sz)
            except Exception:
                pass
    return ImageFont.load_default()


def _rmse(a: np.ndarray, b: np.ndarray) -> float:
    d = a.astype(np.float32) - b.astype(np.float32)
    return float(np.sqrt(np.mean(d * d)))


def _luma(a: np.ndarray) -> float:
    return float(0.2126 * a[:, :, 0].mean() + 0.7152 * a[:, :, 1].mean() + 0.0722 * a[:, :, 2].mean())


def probe_mp4(mp4: Path) -> dict[str, Any]:
    pr = subprocess.run(
        [
            "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_frames",
            "-show_entries", "stream=width,height,r_frame_rate,nb_read_frames,duration",
            "-of", "json", str(mp4),
        ],
        capture_output=True, text=True, check=True,
    )
    st = json.loads(pr.stdout)["streams"][0]
    nb = int(st.get("nb_read_frames") or 0)
    dur = float(st.get("duration") or 0.0)
    rn, rd = [int(x) for x in st.get("r_frame_rate", "60/1").split("/")]

    aud = subprocess.run(
        ["ffmpeg", "-nostdin", "-i", str(mp4), "-af", "ebur128=peak=true,volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m_lufs = re.findall(r"I:\s*([-\d.]+)\s*LUFS", aud.stderr)
    m_tp = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", aud.stderr)
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", aud.stderr)

    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "nb_frames": nb,
        "duration_s": round(dur, 3),
        "fps": round(rn / max(1, rd), 3),
        "effective_fps": round(nb / max(1e-6, dur), 3),
        "size_mb": round(mp4.stat().st_size / (1024.0 * 1024.0), 3),
        "mp4_lufs": round(float(m_lufs[-1]), 2) if m_lufs else -99.0,
        "mp4_true_peak_db": round(float(m_tp[-1]), 2) if m_tp else (float(m_max.group(1)) if m_max else -99.0),
    }


def render_verify_package(
    out_dir: Path,
    total_frames: int,
    audio_wav: Path,
    audio_meta: dict[str, Any],
    draw_frame_fn: Callable[[int, int], bytes],
    thumb_frame_idx: int,
    notes_dict: dict[str, Any],
    W: int = 1080,
    H: int = 1920,
    custom_thumb_fn: Callable[[], np.ndarray] | None = None,
) -> dict[str, Any]:
    t0 = time.perf_counter()
    out_dir.mkdir(parents=True, exist_ok=True)
    master = out_dir / "master.mp4"
    preview540 = out_dir / "preview540.mp4"
    thumb_path = out_dir / "thumbnail.png"

    ff = subprocess.Popen(
        [
            "ffmpeg", "-nostdin", "-y", "-v", "error",
            "-f", "rawvideo", "-pix_fmt", "bgr0", "-s", f"{W}x{H}", "-r", "60", "-i", "pipe:0",
            "-i", str(audio_wav),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
            "-maxrate", "5200k", "-bufsize", "10400k",
            "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
            "-frames:v", str(total_frames),
            "-movflags", "+faststart",
            str(master),
        ],
        stdin=subprocess.PIPE,
    )
    assert ff.stdin is not None

    cs_set = {int(round(1 + i * ((total_frames - 1) / 19.0))) for i in range(20)}
    seam_set = set(range(total_frames - 9, total_frames + 1)) | set(range(1, 11))
    saved_q: dict[int, np.ndarray] = {}
    thumb_full: np.ndarray | None = None
    step_rmses: list[float] = []
    min_luma = 255.0
    first_q = prev_q = None

    try:
        for fn in range(1, total_frames + 1):
            raw = draw_frame_fn(fn, total_frames)
            ff.stdin.write(raw)
            bgra = np.frombuffer(raw, dtype=np.uint8).reshape((H, W, 4))
            if fn == thumb_frame_idx and custom_thumb_fn is None:
                thumb_full = bgra[:, :, 2::-1].copy()
            rgb_q = bgra[::4, ::4, 2::-1].copy()
            lum = _luma(rgb_q)
            if lum < min_luma:
                min_luma = lum
            if first_q is None:
                first_q = rgb_q
            if prev_q is not None:
                step_rmses.append(_rmse(prev_q, rgb_q))
            prev_q = rgb_q
            if fn in cs_set or fn in seam_set:
                saved_q[fn] = rgb_q
    finally:
        ff.stdin.close()
        if ff.wait() != 0:
            raise RuntimeError("FFmpeg encode failed")

    assert first_q is not None and prev_q is not None
    seam_rmse = _rmse(prev_q, first_q)
    step_rmses.append(seam_rmse)

    subprocess.run(
        [
            "ffmpeg", "-nostdin", "-y", "-v", "error", "-i", str(master),
            "-vf", "scale=540:960:flags=lanczos",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(preview540),
        ],
        check=True,
    )

    if custom_thumb_fn is not None:
        thumb_full = custom_thumb_fn()
    assert thumb_full is not None
    Image.fromarray(thumb_full, mode="RGB").save(thumb_path, compress_level=6)

    # Contact sheet & seam strip (pure numeric # labels, zero English words)
    fnt = _font(14)
    cw, ch, pad = 180, 320, 8
    cs = Image.new("RGB", (5 * cw + 6 * pad, 4 * ch + 5 * pad), (14, 15, 20))
    csd = ImageDraw.Draw(cs)
    for idx, fn in enumerate(sorted(cs_set)):
        im = Image.fromarray(saved_q[fn]).resize((cw, ch), Image.Resampling.LANCZOS)
        r_i, c_i = divmod(idx, 5)
        x, y = pad + c_i * (cw + pad), pad + r_i * (ch + pad)
        cs.paste(im, (x, y))
        csd.rectangle([x, y + ch - 20, x + 56, y + ch], fill=(14, 15, 20))
        csd.text((x + 5, y + ch - 18), f"#{fn:04d}", fill=(255, 224, 120), font=fnt)
    cs.save(out_dir / "contact-sheet.jpg", quality=91)

    sw, sh = 144, 256
    ss = Image.new("RGB", (10 * sw + 11 * pad, 2 * sh + 3 * pad), (14, 15, 20))
    ssd = ImageDraw.Draw(ss)
    for idx, fn in enumerate(list(range(total_frames - 9, total_frames + 1)) + list(range(1, 11))):
        im = Image.fromarray(saved_q[fn]).resize((sw, sh), Image.Resampling.LANCZOS)
        r_i, c_i = divmod(idx, 10)
        x, y = pad + c_i * (sw + pad), pad + r_i * (sh + pad)
        ss.paste(im, (x, y))
        col = (255, 105, 115) if fn in (total_frames, 1) else (255, 224, 120)
        ssd.rectangle([x, y + sh - 20, x + 56, y + sh], fill=(14, 15, 20))
        ssd.text((x + 5, y + sh - 18), f"#{fn:04d}", fill=col, font=fnt)
    ss.save(out_dir / "seam-strip.jpg", quality=92)

    pre = [_rmse(saved_q[f], saved_q[f + 1]) for f in range(total_frames - 7, total_frames)]
    post = [_rmse(saved_q[f], saved_q[f + 1]) for f in range(1, 7)]
    med_nb = float(np.median(pre + post))
    vr = seam_rmse / max(0.05, med_nb)
    luma_last, luma_first = _luma(saved_q[total_frames]), _luma(saved_q[1])
    luma_pop = abs(luma_last - luma_first)

    max_stall = cur_stall = 0
    for s in step_rmses:
        if s < 0.06:
            cur_stall += 1
            max_stall = max(max_stall, cur_stall)
        else:
            cur_stall = 0

    probe = probe_mp4(master)
    elapsed = round(time.perf_counter() - t0, 2)

    fails = []
    if probe["size_mb"] >= 10.0:
        fails.append(f"size_mb {probe['size_mb']} >= 10.0")
    if probe["nb_frames"] != total_frames or probe["width"] != W or probe["height"] != H:
        fails.append(f"spec mismatch: {probe['width']}x{probe['height']} {probe['nb_frames']}f")
    if seam_rmse <= 0.25:
        fails.append(f"frozen seam: {seam_rmse:.3f}")
    if med_nb > 10.0 and not (0.42 <= vr <= 2.35):
        fails.append(f"velocity_ratio {vr:.3f} out of [0.42, 2.35]")
    if luma_pop >= 6.0:
        fails.append(f"luma_pop {luma_pop:.2f} >= 6.0")
    if max_stall > 2:
        fails.append(f"max_stall_frames {max_stall} > 2")
    if not (-16.2 <= probe["mp4_lufs"] <= -13.8):
        fails.append(f"mp4_lufs {probe['mp4_lufs']} outside [-16.2, -13.8]")
    if probe["mp4_true_peak_db"] > -0.8:
        fails.append(f"mp4_true_peak_db {probe['mp4_true_peak_db']} > -0.8")
    if not audio_meta.get("final_equals_first") or not audio_meta.get("pitch_groups_monotonic"):
        fails.append("audio note contract failed")

    metrics = {
        "pass": len(fails) == 0,
        "failures": fails,
        "render_seconds": elapsed,
        "seam_rmse": round(seam_rmse, 3),
        "pre_seam_rmse": round(float(np.mean(pre)), 3),
        "post_seam_rmse": round(float(np.mean(post)), 3),
        "velocity_ratio": round(vr, 3),
        "luma_pop": round(luma_pop, 3),
        "max_stall_frames": max_stall,
        "min_frame_luma": round(min_luma, 2),
        **probe,
        "audio": audio_meta,
        "style": notes_dict.get("style_num"),
        "slug": out_dir.name,
        "source_url": notes_dict.get("source_url"),
        "character_pack": notes_dict.get("character_pack"),
        "character_id": notes_dict.get("character_id"),
    }
    (out_dir / "metrics.json").write_text(json.dumps(metrics, indent=2), encoding="utf-8")

    notes_md = "\n".join([
        f"# Style #{notes_dict['style_num']:02d} — {notes_dict['title']}",
        "",
        f"- **Paired Source URL:** {notes_dict['source_url']}",
        f"- **Verdict:** **{'PASS' if metrics['pass'] else 'FAIL'}**",
        f"- **Character Choice & Fit:** `{notes_dict['character_pack']}` / `{notes_dict['character_id']}` — {notes_dict['character_justification']}",
        f"- **One Clear Improvement:** {notes_dict['improvement']}",
        f"- **Visual Similarity Self-Score vs Source:** **{notes_dict['similarity_pct']}%** ({notes_dict['similarity_notes']})",
        f"- **Seam & Motion:** `RMSE={metrics['seam_rmse']}`, `velocity_ratio={metrics['velocity_ratio']}x`, `luma_pop={metrics['luma_pop']}`, `max_stall={max_stall}f`",
        f"- **Sound Proof:** `{audio_meta['note_count']}/{audio_meta['event_count']}` discrete plinks, groups `{audio_meta['unique_pitch_groups']}`, `first=MIDI {audio_meta['first_midi']}` == `final=MIDI {audio_meta['final_midi']}`, **`{probe['mp4_lufs']} LUFS`**, true peak **`{probe['mp4_true_peak_db']} dB`**",
        f"- **Master:** `master.mp4` (`{probe['width']}x{probe['height']} @ {probe['effective_fps']}fps`, `{probe['duration_s']}s`, **`{probe['size_mb']} MB`**, CPU `{elapsed}s`)",
        f"- **Honest Gaps / Defects:** {notes_dict['defects']}",
    ])
    (out_dir / "NOTES.md").write_text(notes_md + "\n", encoding="utf-8")

    if audio_wav.exists():
        audio_wav.unlink()
    if fails:
        raise RuntimeError(f"QA FAIL on {out_dir.name}: {'; '.join(fails)}")
    return metrics
