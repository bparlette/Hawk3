#!/usr/bin/env python3
"""
smart_frame.py — Safe-zone face-tracked & Context-Box vertical framer (1080x1920).
Replaces blind center-crop (clip_vertical.sh line 16) and kills the black-bar-over-blur stack.

Usage:
  uv run --with opencv-python-headless --with numpy python3 smart_frame.py \
      --input raw.mp4 --output framed.mp4 --profile groupchat --report report.json
"""

from __future__ import annotations

import argparse
import json
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import cv2
import numpy as np

OUT_W, OUT_H = 1080, 1920

# YouTube Shorts 1080x1920 Safe-Zone Coordinates (verified CRITIQUE.md)
SAFE_TOP_Y = 250       # Top UI chrome ends here
SAFE_BOT_Y = 1360      # Bottom title/handle UI begins here
ACTION_RAIL_X = 910    # Right-side icons occupy x=910..1080 below y=850
CAPTION_TOP_Y = 1140   # Fixed caption safe band y=1140..1320
CAPTION_BOT_Y = 1320

PROFILES: dict[str, dict[str, Any]] = {
    "aidiaries": {
        "min_margin_px": 86,       # >= 8% horizontal margin from frame edges
        "max_upscale": 1.55,       # Allows 720p/1080p face pan when clean
        "bg_bgr": (43, 19, 11),    # Deep Navy #0B132B
        "accent_bgr": (0, 214, 255),
        "max_pan_px_s": 70.0,
        "context_y_center": 740,   # Safely between top hook (y255..365) & captions (y1140..1320)
    },
    "groupchat": {
        "min_margin_px": 120,      # >= 11.1% editorial breathing room (Women 25-44 bar)
        "max_upscale": 1.15,       # Strict anti-blur guard (favors Context-Box on <960p sources)
        "bg_bgr": (29, 20, 36),    # Deep Espresso Plum #24141D
        "accent_bgr": (99, 82, 224),
        "max_pan_px_s": 45.0,
        "context_y_center": 740,
    },
    "goldenhour": {
        "min_margin_px": 108,      # >= 10% calm clear margin
        "max_upscale": 1.25,
        "bg_bgr": (20, 23, 31),    # Warm Walnut Espresso #1F1714
        "accent_bgr": (59, 169, 229),
        "max_pan_px_s": 30.0,
        "context_y_center": 730,
    },
}


def _dedupe_boxes(boxes: list[tuple[int, int, int, int]], min_h: int) -> list[tuple[int, int, int, int]]:
    filtered = [(int(x), int(y), int(w), int(h)) for (x, y, w, h) in boxes if h >= min_h]
    filtered.sort(key=lambda b: b[2] * b[3], reverse=True)
    kept: list[tuple[int, int, int, int]] = []
    for bx, by, bw, bh in filtered:
        overlap = False
        for kx, ky, kw, kh in kept:
            ix1, iy1 = max(bx, kx), max(by, ky)
            ix2, iy2 = min(bx + bw, kx + kw), min(by + bh, ky + kh)
            if ix2 > ix1 and iy2 > iy1:
                inter = (ix2 - ix1) * (iy2 - iy1)
                if inter / min(bw * bh, kw * kh) > 0.35:
                    overlap = True
                    break
        if not overlap:
            kept.append((bx, by, bw, bh))
    return kept


def detect_faces_in_frame(gray: np.ndarray, frontal: cv2.CascadeClassifier, profile: cv2.CascadeClassifier) -> list[tuple[int, int, int, int]]:
    h, w = gray.shape[:2]
    min_h = max(36, int(h * 0.08))
    f1 = frontal.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=5, minSize=(min_h, min_h))
    boxes = list(f1) if len(f1) else []
    if not boxes:
        f2 = profile.detectMultiScale(gray, scaleFactor=1.12, minNeighbors=5, minSize=(min_h, min_h))
        if len(f2):
            boxes.extend(list(f2))
        flipped = cv2.flip(gray, 1)
        f3 = profile.detectMultiScale(flipped, scaleFactor=1.12, minNeighbors=5, minSize=(min_h, min_h))
        for (fx, fy, fw, fh) in f3:
            boxes.append((w - fx - fw, fy, fw, fh))
    return _dedupe_boxes(boxes, min_h)


def analyze_video(input_path: Path, sample_fps: float = 2.0) -> dict[str, Any]:
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {input_path}")
    src_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    src_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)

    frontal = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
    prof_cls = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")

    step = max(1, int(round(fps / sample_fps)))
    samples: list[dict[str, Any]] = []
    idx = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if idx % step == 0:
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = detect_faces_in_frame(gray, frontal, prof_cls)
            samples.append({"frame": idx, "t": round(idx / fps, 3), "faces": faces})
        idx += 1
    cap.release()
    return {
        "src_w": src_w,
        "src_h": src_h,
        "fps": fps,
        "total_frames": idx or total_frames,
        "samples": samples,
    }


def choose_strategy(analysis: dict[str, Any], profile_name: str, two_shot: str) -> dict[str, Any]:
    cfg = PROFILES[profile_name]
    w, h = analysis["src_w"], analysis["src_h"]
    samples = analysis["samples"]
    crop_w = min(w, int(round(h * 9 / 16)))
    scale = OUT_W / max(1, crop_w)
    margin_src = cfg["min_margin_px"] / scale

    multi_face_samples = sum(1 for s in samples if len(s["faces"]) >= 2)
    single_face_samples = [s for s in samples if len(s["faces"]) == 1]

    # Compute wide face span if >= 2 faces ever appear together
    wide_spans = []
    for s in samples:
        if len(s["faces"]) >= 2:
            xs1 = [x for (x, _, _, _) in s["faces"]]
            xs2 = [x + fw for (x, _, fw, _) in s["faces"]]
            wide_spans.append((max(xs2) - min(xs1)) / w)

    max_span = max(wide_spans) if wide_spans else 0.0
    if w / max(1, h) <= 0.65:
        return {"mode": "portrait_fit", "reason": "source already 9:16 or taller"}

    # Check if dynamic single-face crop fits cleanly within safe margins & upscale ceiling
    if (
        len(single_face_samples) >= max(2, len(samples) * 0.45)
        and multi_face_samples <= max(1, int(len(samples) * 0.15))
        and scale <= cfg["max_upscale"]
        and max_span <= 0.42
    ):
        # Verify largest single face isn't wider than (crop_w - 2*margin_src)
        max_fw = max(fw for s in single_face_samples for (_, _, fw, _) in s["faces"])
        if max_fw <= (crop_w - 2 * margin_src):
            return {"mode": "face_track", "crop_w": crop_w, "crop_h": h, "upscale": round(scale, 3),
                    "reason": "clean single dominant subject within upscale & safe-margin limits"}

    if two_shot == "split" and multi_face_samples >= max(2, int(len(samples) * 0.25)) and max_span > 0.36:
        return {"mode": "split_2face", "max_span": round(max_span, 3),
                "reason": "wide two-shot detected -> top/bottom stacked split preserves both faces"}

    return {
        "mode": "context_box",
        "upscale_if_cropped": round(scale, 3),
        "max_face_span": round(max_span, 3),
        "reason": "preserves 100% horizontal context & both speakers with matte branded framing",
    }


def _smooth_centers(samples: list[dict[str, Any]], total_frames: int, fps: float, src_w: int, crop_w: int, max_pan_px_s: float) -> list[int]:
    """Interpolate and EMA-smooth left-x crop origins across all frames."""
    anchors: list[tuple[int, float]] = []
    for s in samples:
        if s["faces"]:
            # Track largest face centroid
            fx, _, fw, _ = max(s["faces"], key=lambda b: b[2] * b[3])
            cx = fx + fw / 2.0
            x0 = max(0.0, min(float(src_w - crop_w), cx - crop_w / 2.0))
            anchors.append((s["frame"], x0))
    if not anchors:
        mid = max(0, (src_w - crop_w) // 2)
        return [mid] * max(1, total_frames)

    max_step = max_pan_px_s / max(1.0, fps)
    out: list[int] = []
    cur = anchors[0][1]
    a_idx = 0
    for f in range(max(1, total_frames)):
        while a_idx + 1 < len(anchors) and anchors[a_idx + 1][0] <= f:
            a_idx += 1
        if a_idx + 1 < len(anchors):
            f0, v0 = anchors[a_idx]
            f1, v1 = anchors[a_idx + 1]
            alpha = (f - f0) / max(1, f1 - f0)
            target = v0 + (v1 - v0) * alpha
        else:
            target = anchors[-1][1]
        delta = np.clip(target - cur, -max_step, max_step)
        cur = float(np.clip(cur + delta, 0.0, float(src_w - crop_w)))
        out.append(int(round(cur)))
    return out


def render_smart_video(
    input_path: Path,
    output_path: Path,
    profile_name: str,
    strategy: dict[str, Any],
    analysis: dict[str, Any],
) -> dict[str, Any]:
    cfg = PROFILES[profile_name]
    mode = strategy["mode"]
    src_w, src_h = analysis["src_w"], analysis["src_h"]
    fps = analysis["fps"]

    cap = cv2.VideoCapture(str(input_path))
    with tempfile.TemporaryDirectory() as tmpd:
        raw_silent = Path(tmpd) / "silent.mp4"
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        vw = cv2.VideoWriter(str(raw_silent), fourcc, fps, (OUT_W, OUT_H))

        crop_xs = (
            _smooth_centers(
                analysis["samples"], analysis["total_frames"], fps, src_w,
                strategy.get("crop_w", int(round(src_h * 9 / 16))), cfg["max_pan_px_s"]
            )
            if mode == "face_track" else []
        )

        # Compute fixed 2-face anchor boxes if split_2face
        left_cx = int(src_w * 0.25)
        right_cx = int(src_w * 0.75)
        if mode == "split_2face":
            lefts, rights = [], []
            for s in analysis["samples"]:
                if len(s["faces"]) >= 2:
                    s_sorted = sorted(s["faces"], key=lambda b: b[0])
                    lx, _, lw, _ = s_sorted[0]
                    rx, _, rw, _ = s_sorted[-1]
                    lefts.append(lx + lw / 2.0)
                    rights.append(rx + rw / 2.0)
            if lefts:
                left_cx = int(np.median(lefts))
            if rights:
                right_cx = int(np.median(rights))

        sample_map = {s["frame"]: s["faces"] for s in analysis["samples"]}
        out_face_boxes: list[dict[str, Any]] = []
        edge_violations = 0

        f_idx = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            canvas = np.full((OUT_H, OUT_W, 3), cfg["bg_bgr"], dtype=np.uint8)
            in_faces = sample_map.get(f_idx)
            mapped_faces: list[list[int]] = []

            if mode == "face_track":
                cw = strategy["crop_w"]
                x0 = crop_xs[min(f_idx, len(crop_xs) - 1)]
                crop = frame[:, x0:x0 + cw]
                # Full-bleed vertical or bounded safe vertical if aspect allows;
                # center inside safe box y=240..1360 if head sits high, or full 1080x1920
                scaled = cv2.resize(crop, (OUT_W, OUT_H), interpolation=cv2.INTER_LANCZOS4)
                canvas = scaled
                if in_faces:
                    sc = OUT_W / cw
                    for fx, fy, fw, fh in in_faces:
                        ox = int(round((fx - x0) * sc))
                        oy = int(round(fy * sc))
                        ow = int(round(fw * sc))
                        oh = int(round(fh * sc))
                        mapped_faces.append([ox, oy, ow, oh])
                        if ox < cfg["min_margin_px"] or (ox + ow) > (OUT_W - cfg["min_margin_px"]) or oy < SAFE_TOP_Y or (oy + oh) > SAFE_BOT_Y:
                            edge_violations += 1

            elif mode == "split_2face":
                # Top card: y=265..765 (1080x500), Bottom card: y=775..1275 (1080x500)
                sub_w = min(src_w, int(round(src_h * 0.72)))  # wide enough per speaker
                for slot_idx, cx in enumerate((left_cx, right_cx)):
                    x0 = max(0, min(src_w - sub_w, int(cx - sub_w // 2)))
                    sub = frame[:, x0:x0 + sub_w]
                    card_h = 500
                    resized = cv2.resize(sub, (OUT_W, int(round(OUT_W * src_h / sub_w))), interpolation=cv2.INTER_LANCZOS4)
                    # Center vertically inside card_h
                    rh = resized.shape[0]
                    y_cut = max(0, (rh - card_h) // 2)
                    y_dst = 265 if slot_idx == 0 else 775
                    canvas[y_dst:y_dst + card_h, :] = resized[y_cut:y_cut + card_h, :]
                cv2.rectangle(canvas, (0, 765), (OUT_W, 775), cfg["accent_bgr"], -1)
                if in_faces:
                    s_sorted = sorted(in_faces, key=lambda b: b[0])
                    for slot_idx, (fx, fy, fw, fh) in enumerate((s_sorted[0], s_sorted[-1])):
                        cx = left_cx if slot_idx == 0 else right_cx
                        x0 = max(0, min(src_w - sub_w, int(cx - sub_w // 2)))
                        sc = OUT_W / sub_w
                        y_cut = max(0, (int(round(src_h * sc)) - 500) // 2)
                        y_dst = 265 if slot_idx == 0 else 775
                        ox = int(round((fx - x0) * sc))
                        oy = int(round(fy * sc)) - y_cut + y_dst
                        ow, oh = int(round(fw * sc)), int(round(fh * sc))
                        mapped_faces.append([ox, oy, ow, oh])
                        if ox < 40 or (ox + ow) > (OUT_W - 40):
                            edge_violations += 1

            elif mode == "portrait_fit":
                sc = min(OUT_W / src_w, OUT_H / src_h)
                nw, nh = int(round(src_w * sc)), int(round(src_h * sc))
                resized = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LANCZOS4)
                xo, yo = (OUT_W - nw) // 2, (OUT_H - nh) // 2
                canvas[yo:yo + nh, xo:xo + nw] = resized

            else:  # context_box — preserves 100% horizontal source frame cleanly!
                sc = OUT_W / src_w
                nh = int(round(src_h * sc))
                resized = cv2.resize(frame, (OUT_W, nh), interpolation=cv2.INTER_LANCZOS4)
                y0 = max(SAFE_TOP_Y + 120, cfg["context_y_center"] - nh // 2)
                if y0 + nh > CAPTION_TOP_Y - 20:
                    y0 = CAPTION_TOP_Y - 20 - nh
                canvas[y0:y0 + nh, 0:OUT_W] = resized
                # Subtle 3px matte border separating source cleanly from canvas
                cv2.line(canvas, (0, y0), (OUT_W, y0), cfg["accent_bgr"], 3)
                cv2.line(canvas, (0, y0 + nh), (OUT_W, y0 + nh), cfg["accent_bgr"], 3)
                if in_faces:
                    for fx, fy, fw, fh in in_faces:
                        ox = int(round(fx * sc))
                        oy = y0 + int(round(fy * sc))
                        ow, oh = int(round(fw * sc)), int(round(fh * sc))
                        mapped_faces.append([ox, oy, ow, oh])
                        if oy < SAFE_TOP_Y or (oy + oh) > CAPTION_TOP_Y:
                            edge_violations += 1

            if mapped_faces:
                out_face_boxes.append({"frame": f_idx, "t": round(f_idx / fps, 3), "boxes": mapped_faces})
            vw.write(canvas)
            f_idx += 1

        cap.release()
        vw.release()

        # Re-mux H.264 + copy original audio (muted if none) with faststart
        output_path.parent.mkdir(parents=True, exist_ok=True)
        cmd = [
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_silent), "-i", str(input_path),
            "-map", "0:v:0", "-map", "1:a:0?",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
            str(output_path),
        ]
        subprocess.run(cmd, check=True)

    # Aggregate global safe Union face box for Frame-1 hook collision checks
    f1_boxes = out_face_boxes[0]["boxes"] if out_face_boxes else []
    return {
        "profile": profile_name,
        "strategy": strategy,
        "frames_written": f_idx,
        "edge_clip_violations": edge_violations,
        "frame1_face_boxes": f1_boxes,
        "sampled_face_boxes": out_face_boxes[:10],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--profile", required=True, choices=list(PROFILES.keys()))
    ap.add_argument("--two-shot", default="context", choices=["context", "split"])
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    analysis = analyze_video(args.input)
    strategy = choose_strategy(analysis, args.profile, args.two_shot)
    report = render_smart_video(args.input, args.output, args.profile, strategy, analysis)
    report["source"] = str(args.input)
    report["output"] = str(args.output)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(report, indent=2))
    print(json.dumps({
        "profile": args.profile,
        "mode": strategy["mode"],
        "edge_clip_violations": report["edge_clip_violations"],
        "frame1_faces": len(report["frame1_face_boxes"]),
    }))


if __name__ == "__main__":
    main()
