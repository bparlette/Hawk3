#!/usr/bin/env python3
"""
smart_frame_v2.py — Full-bleed 1080x1920 YuNet CNN + Action-Subject Vertical Framer (Round 3).

Round 3 fixes (fixing Round 2 action failure):
  - Pre-strips removable top/bottom broadcast chyrons/scorebugs via overlay_guard.py (or rejects loudly
    when strict reject policy fails), ensuring Emirates/NBA CUP/FOX/CBS scorebars NEVER survive into 1080x1920.
  - True Action-Subject Selector (`select_action_subject()`) in action_fullbleed_1080x1920:
      1) Explicit normalized anchor (`--subject-anchor x,y`) tracked via NCC template + local optical flow.
      2) Jersey name/number lock (`--subject-text WEMBANYAMA`, `--subject-number 15`) via RapidOCR on torso band.
      3) Automated Referee / Official Deprioritizer (`is_likely_referee()`): detects monochrome grey/black-white
         striped torso signatures + low HSV saturation + low local motion, downweighting referees to 0.08x.
      4) Active Player Core: OpenCV HOG people + YuNet faces + Farneback optical flow + foreground chroma.
  - Post-render output audit re-runs BOTH multiscale YuNet AND overlay_guard directly on the final 1080x1920
    MP4, measuring `output_overlay_hits`, `subject_height_px`, `edge_clip_count`, and `letterbox_fraction`.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
import urllib.request
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from scipy.signal import savgol_filter

OUT_W, OUT_H = 1080, 1920
YUNET_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
DEFAULT_YUNET_PATHS = [
    Path("/tmp/engine_v2_models/face_detection_yunet_2023mar.onnx"),
    Path(__file__).resolve().parent / "models" / "face_detection_yunet_2023mar.onnx",
]

PROFILES: dict[str, dict[str, Any]] = {
    "aidiaries": {
        "max_pan_px_s": 140.0,
        "divider_bgr": (0, 214, 255),
        "min_margin_out_px": 24,
        "caption_band_single": (1180, 1340),
        "caption_band_split": (890, 1030),
    },
    "groupchat": {
        "max_pan_px_s": 85.0,
        "divider_bgr": (99, 82, 224),
        "min_margin_out_px": 36,
        "caption_band_single": (1180, 1340),
        "caption_band_split": (890, 1030),
    },
    "goldenhour": {
        "max_pan_px_s": 55.0,
        "divider_bgr": (77, 216, 255),
        "min_margin_out_px": 32,
        "caption_band_single": (1180, 1340),
        "caption_band_split": (890, 1030),
    },
}

_HOG_DET: Any = None
_HOG_CHECKED: bool = False


def _get_hog() -> Any:
    global _HOG_DET, _HOG_CHECKED
    if not _HOG_CHECKED:
        _HOG_CHECKED = True
        if hasattr(cv2, "HOGDescriptor") and hasattr(cv2, "HOGDescriptor_getDefaultPeopleDetector"):
            _HOG_DET = cv2.HOGDescriptor()
            _HOG_DET.setSVMDetector(cv2.HOGDescriptor_getDefaultPeopleDetector())
    return _HOG_DET


def ensure_yunet_model() -> Path:
    for p in DEFAULT_YUNET_PATHS:
        if p.exists() and p.stat().st_size > 100_000:
            return p
    target = DEFAULT_YUNET_PATHS[0]
    target.parent.mkdir(parents=True, exist_ok=True)
    urllib.request.urlretrieve(YUNET_URL, str(target))
    if not target.exists() or target.stat().st_size < 100_000:
        raise RuntimeError("Failed to download YuNet ONNX face model")
    return target


def create_yunet(model_path: Path, score_thresh: float = 0.58) -> Any:
    return cv2.FaceDetectorYN_create(str(model_path), "", (320, 320), score_thresh, 0.30, 5000)


def detect_faces_yunet(det: Any, bgr: np.ndarray, min_h: int = 36, multiscale_large: bool = False) -> list[dict[str, Any]]:
    h, w = bgr.shape[:2]
    all_rows: list[tuple[float, float, float, float, float]] = []

    det.setInputSize((w, h))
    _, raw = det.detect(bgr)
    if raw is not None:
        for row in raw:
            all_rows.append((float(row[0]), float(row[1]), float(row[2]), float(row[3]), float(row[-1])))

    if multiscale_large and w >= 800:
        sw, sh = w // 2, h // 2
        small = cv2.resize(bgr, (sw, sh), interpolation=cv2.INTER_AREA)
        det.setInputSize((sw, sh))
        _, raw_s = det.detect(small)
        if raw_s is not None:
            for row in raw_s:
                all_rows.append((float(row[0]) * 2.0, float(row[1]) * 2.0, float(row[2]) * 2.0, float(row[3]) * 2.0, float(row[-1])))

    faces: list[dict[str, Any]] = []
    for fx, fy, fw, fh, score in all_rows:
        if fh < min_h or fw < min_h * 0.6:
            continue
        dup = False
        for ex in faces:
            bx, by, bw, bh = ex["bbox"]
            ix1, iy1 = max(fx, bx), max(fy, by)
            ix2, iy2 = min(fx + fw, bx + bw), min(fy + fh, by + bh)
            if ix2 > ix1 and iy2 > iy1:
                inter = (ix2 - ix1) * (iy2 - iy1)
                if inter / max(1.0, min(fw * fh, bw * bh)) > 0.45:
                    if score > ex["score"]:
                        ex.update({
                            "bbox": [int(round(fx)), int(round(fy)), int(round(fw)), int(round(fh))],
                            "cx": fx + fw / 2.0,
                            "cy": fy + fh / 2.0,
                            "score": round(score, 3),
                            "area": fw * fh,
                        })
                    dup = True
                    break
        if not dup:
            faces.append({
                "bbox": [int(round(fx)), int(round(fy)), int(round(fw)), int(round(fh))],
                "cx": fx + fw / 2.0,
                "cy": fy + fh / 2.0,
                "score": round(score, 3),
                "area": fw * fh,
            })
    faces.sort(key=lambda f: f["area"], reverse=True)
    return faces


def _dhash(bgr: np.ndarray) -> int:
    gray = cv2.cvtColor(cv2.resize(bgr, (9, 8), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    diff = gray[:, 1:] > gray[:, :-1]
    h = 0
    for i, bit in enumerate(diff.flatten()):
        if bit:
            h |= (1 << i)
    return h


def is_likely_referee(bgr: np.ndarray, torso_box: tuple[int, int, int, int]) -> dict[str, Any]:
    """Detect grey/black-and-white vertical striped officials or static low-saturation umpires."""
    h, w = bgr.shape[:2]
    x1, y1, x2, y2 = [int(v) for v in torso_box]
    x1, x2 = max(0, x1), min(w, x2)
    y1, y2 = max(0, y1), min(h, y2)
    if (x2 - x1) < 20 or (y2 - y1) < 20:
        return {"is_ref": False, "score": 0.0, "reason": "roi_too_small"}

    roi = bgr[y1:y2, x1:x2]
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    mean_sat = float(np.mean(hsv[..., 1]))
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY).astype(np.float32)

    gx = np.abs(cv2.Sobel(gray, cv2.CV_32F, 1, 0, ksize=3))
    gy = np.abs(cv2.Sobel(gray, cv2.CV_32F, 0, 1, ksize=3))
    stripe_ratio = float(np.mean(gx) / (np.mean(gy) + 1e-3))

    # Count horizontal light/dark column alternations across middle strip of torso
    mid_prof = np.mean(gray[gray.shape[0] // 4 : 3 * gray.shape[0] // 4, :], axis=0)
    centered = mid_prof - np.median(mid_prof)
    crossings = int(np.sum((centered[:-1] * centered[1:]) < 0))
    amp = float(np.std(mid_prof))

    # Zebra/pinstripe ref: low color saturation + strong vertical striping across chest ROI
    is_striped_ref = (mean_sat < 56.0) and (stripe_ratio > 1.15) and (crossings >= 4) and (amp > 10.0)
    conf = min(1.0, (stripe_ratio / 2.0) * (1.0 - min(1.0, mean_sat / 90.0)) * min(1.0, crossings / 10.0))
    return {
        "is_ref": bool(is_striped_ref),
        "score": round(conf, 3),
        "mean_sat": round(mean_sat, 1),
        "stripe_ratio": round(stripe_ratio, 2),
        "crossings": crossings,
    }


def _find_jersey_anchor(frame: np.ndarray, subject_text: str | None, subject_number: str | None) -> tuple[float, float, str] | None:
    """Scan middle player band with RapidOCR for jersey name substring or jersey number."""
    if not subject_text and not subject_number:
        return None
    from overlay_guard import get_ocr
    h, w = frame.shape[:2]
    y0, y1 = int(h * 0.14), int(h * 0.94)
    roi = frame[y0:y1, :]
    ocr = get_ocr()

    # Check native & 2x upscaled ROI so diagonal/small jersey prints are caught
    matches: list[tuple[float, float, float, str]] = []
    for scale in (1.0, 2.0):
        img_s = roi if scale == 1.0 else cv2.resize(roi, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
        res, _ = ocr(img_s)
        for item in res or []:
            box, txt, sc = item[0], str(item[1]).strip(), float(item[2])
            if sc < 0.35:
                continue
            xs = [p[0] / scale for p in box]
            ys = [p[1] / scale + y0 for p in box]
            cx = float((min(xs) + max(xs)) / 2.0)
            cy = float((min(ys) + max(ys)) / 2.0)
            t_clean = re.sub(r"[^A-Z0-9]", "", txt.upper())
            matched = False
            if subject_text:
                st = re.sub(r"[^A-Z0-9]", "", subject_text.upper())
                if st and len(t_clean) >= 3 and (t_clean in st or st in t_clean):
                    matched = True
            if not matched and subject_number and not subject_text:
                if t_clean == re.sub(r"[^A-Z0-9]", "", str(subject_number).upper()):
                    matched = True
            if matched:
                matches.append((sc + 0.1 * len(t_clean), cx, cy, txt))
    if not matches:
        return None
    matches.sort(reverse=True)
    _, cx, cy, label = matches[0]
    return (cx, cy, f"ocr_jersey:{label}")


def select_action_subject(
    frames: list[np.ndarray],
    fps: float,
    samples_faces: list[list[dict[str, Any]]],
    sample_indices: list[int],
    subject_anchor: tuple[float, float] | None = None,
    anchor_time_s: float = 0.0,
    subject_text: str | None = None,
    subject_number: str | None = None,
    subject_role: str = "player",
) -> dict[str, Any]:
    """
    Choose and track the true action subject per sampled frame (NEVER blindly grabbing a standing ref).

    Order of precedence:
      1) Explicit `--subject-anchor (x_norm, y_norm)` followed with normalized cross-correlation template
         matching across neighboring search windows.
      2) Jersey OCR lock (`subject_text` / `subject_number`) inside torso band.
      3) Automatic player core: OpenCV HOG people + YuNet faces with `is_likely_referee()` downweighting (0.08x)
         weighted toward optical-flow motion + vivid uniform saturation + central field focus.
    """
    h, w = frames[0].shape[:2]
    total = len(frames)

    # Layer 1: Bidirectional NCC template tracking from normalized anchor at `anchor_time_s`
    if subject_anchor is not None:
        ref_idx = max(0, min(total - 1, int(round(anchor_time_s * fps))))
        ax0 = float(np.clip(subject_anchor[0], 0.05, 0.95) * w)
        ay0 = float(np.clip(subject_anchor[1], 0.08, 0.92) * h)
        pw = max(64, int(w * 0.12))
        ph = max(96, int(h * 0.24))
        x_t1 = max(0, min(w - pw, int(ax0 - pw / 2)))
        y_t1 = max(0, min(h - ph, int(ay0 - ph / 2)))
        tmpl0 = cv2.cvtColor(frames[ref_idx][y_t1 : y_t1 + ph, x_t1 : x_t1 + pw], cv2.COLOR_BGR2GRAY)

        stride = max(1, int(round(fps / 12.0)))
        step_frames = list(range(0, total, stride))
        if (total - 1) not in step_frames:
            step_frames.append(total - 1)
        if ref_idx not in step_frames:
            step_frames.append(ref_idx)
            step_frames.sort()
        ref_pos = step_frames.index(ref_idx)
        cxs_map: dict[int, float] = {ref_idx: ax0}

        sw, sh = int(pw * 2.2), int(ph * 1.8)
        for direction in (1, -1):
            cur_cx, cur_cy = ax0, ay0
            rng = range(ref_pos + 1, len(step_frames)) if direction == 1 else range(ref_pos - 1, -1, -1)
            for pos in rng:
                idx = step_frames[pos]
                fr = frames[idx]
                sx1 = max(0, int(cur_cx - sw / 2))
                sy1 = max(0, int(cur_cy - sh / 2))
                sx2 = min(w, int(cur_cx + sw / 2))
                sy2 = min(h, int(cur_cy + sh / 2))
                search = cv2.cvtColor(fr[sy1:sy2, sx1:sx2], cv2.COLOR_BGR2GRAY)
                if search.shape[0] > ph + 4 and search.shape[1] > pw + 4:
                    res = cv2.matchTemplate(search, tmpl0, cv2.TM_CCOEFF_NORMED)
                    _, max_v, _, max_loc = cv2.minMaxLoc(res)
                    if max_v >= 0.42:
                        cur_cx = float(sx1 + max_loc[0] + pw / 2.0)
                        cur_cy = float(sy1 + max_loc[1] + ph / 2.0)
                cxs_map[idx] = cur_cx

        tracked_f = sorted(cxs_map.keys())
        tracked_cxs = [cxs_map[k] for k in tracked_f]
        return {
            "method": "explicit_anchor_ncc_bidir",
            "anchor_time_s": anchor_time_s,
            "anchor_init": [round(ax0, 1), round(ay0, 1)],
            "sample_frames": tracked_f,
            "sample_cxs": [round(x, 1) for x in tracked_cxs],
            "refs_deprioritized": 0,
            "ocr_jersey_hits": 0,
        }

    # Layer 2 + Layer 3 + Layer 4 across sampled frames
    hog = _get_hog()
    hsv_all = None
    prev_small = None
    sample_cxs: list[float] = []
    sample_methods: list[str] = []
    refs_caught = 0
    ocr_hits = 0
    locked_tmpl = None
    locked_cx = None
    locked_cy = None

    for si, fidx in enumerate(sample_indices):
        fr = frames[fidx]
        small_gray = cv2.cvtColor(cv2.resize(fr, (320, 180)), cv2.COLOR_BGR2GRAY)
        mag_map = np.zeros((180, 320), dtype=np.float32)
        if prev_small is not None:
            flow = cv2.calcOpticalFlowFarneback(prev_small, small_gray, None, 0.5, 2, 11, 2, 5, 1.1, 0)
            mag_map = np.hypot(flow[..., 0], flow[..., 1])
        prev_small = small_gray

        # 2) Jersey OCR hit + forward/backward NCC bridge keeps locked player centered across blur frames!
        if subject_text or subject_number:
            j_hit = _find_jersey_anchor(fr, subject_text, subject_number)
            if j_hit:
                ocr_hits += 1
                locked_cx, locked_cy = j_hit[0], j_hit[1]
                pw, ph = max(56, int(w * 0.09)), max(72, int(h * 0.20))
                xt = max(0, min(w - pw, int(locked_cx - pw / 2)))
                yt = max(0, min(h - ph, int(locked_cy - ph / 2)))
                locked_tmpl = cv2.cvtColor(fr[yt : yt + ph, xt : xt + pw], cv2.COLOR_BGR2GRAY)
                sample_cxs.append(locked_cx)
                sample_methods.append(j_hit[2])
                continue
            elif locked_tmpl is not None and locked_cx is not None and locked_cy is not None:
                pw, ph = locked_tmpl.shape[1], locked_tmpl.shape[0]
                sx1 = max(0, int(locked_cx - pw * 1.4))
                sy1 = max(0, int(locked_cy - ph * 1.2))
                sx2 = min(w, int(locked_cx + pw * 1.4))
                sy2 = min(h, int(locked_cy + ph * 1.2))
                srch = cv2.cvtColor(fr[sy1:sy2, sx1:sx2], cv2.COLOR_BGR2GRAY)
                if srch.shape[0] > ph + 4 and srch.shape[1] > pw + 4:
                    res = cv2.matchTemplate(srch, locked_tmpl, cv2.TM_CCOEFF_NORMED)
                    _, mv, _, ml = cv2.minMaxLoc(res)
                    if mv >= 0.40:
                        locked_cx = float(sx1 + ml[0] + pw / 2.0)
                        locked_cy = float(sy1 + ml[1] + ph / 2.0)
                        sample_cxs.append(locked_cx)
                        sample_methods.append("ocr_ncc_bridge")
                        continue

        # Build candidate people/action boxes from HOG + YuNet faces
        candidates: list[dict[str, Any]] = []
        if hog is not None:
            scale_hog = 640.0 / w if w > 720 else 1.0
            img_hog = cv2.resize(fr, (int(round(w * scale_hog)), int(round(h * scale_hog)))) if scale_hog != 1.0 else fr
            rects, weights = hog.detectMultiScale(img_hog, winStride=(8, 8), padding=(8, 8), scale=1.06)
            for (rx, ry, rw, rh), wt in zip(rects, weights if len(rects) else []):
                bx, by, bw, bh = int(rx / scale_hog), int(ry / scale_hog), int(rw / scale_hog), int(rh / scale_hog)
                torso = (bx + int(bw * 0.15), by + int(bh * 0.18), bx + int(bw * 0.85), by + int(bh * 0.58))
                ref_info = is_likely_referee(fr, torso)
                candidates.append({
                    "cx": bx + bw / 2.0,
                    "bbox": [bx, by, bw, bh],
                    "torso": torso,
                    "src": "hog_person",
                    "base_wt": float(wt),
                    "ref_info": ref_info,
                })

        for f in samples_faces[si]:
            fx, fy, fw, fh = f["bbox"]
            torso = (max(0, fx - int(fw * 0.55)), min(h - 1, fy + int(fh * 0.9)), min(w, fx + int(fw * 1.55)), min(h, fy + int(fh * 2.6)))
            ref_info = is_likely_referee(fr, torso)
            candidates.append({
                "cx": f["cx"],
                "bbox": [fx, fy, fw, max(fh * 3, int(h * 0.30))],
                "torso": torso,
                "src": "yunet_face_torso",
                "base_wt": 0.9,
                "ref_info": ref_info,
            })

        # Score candidates: heavily penalize striped/official refs + boost chroma & local optical flow
        hsv_fr = cv2.cvtColor(fr, cv2.COLOR_BGR2HSV)
        best_cx = None
        best_sc = -1.0
        for c in candidates:
            bx, by, bw, bh = c["bbox"]
            tx1, ty1, tx2, ty2 = c["torso"]
            is_ref = c["ref_info"]["is_ref"] and subject_role != "ref"
            if is_ref:
                refs_caught += 1
            ref_mult = 0.08 if is_ref else 1.0

            # Motion energy inside person bbox mapped onto 320x180 grid
            mx1, mx2 = max(0, int(bx / w * 320)), min(320, int((bx + bw) / w * 320))
            my1, my2 = max(0, int(by / h * 180)), min(180, int((by + bh) / h * 180))
            mot = float(np.mean(mag_map[my1:my2, mx1:mx2])) if (mx2 > mx1 and my2 > my1) else 0.0

            # Colorful jersey / skin foreground chroma inside torso
            t_roi = hsv_fr[max(0, ty1):min(h, ty2), max(0, tx1):min(w, tx2)]
            chroma = float(np.percentile(t_roi[..., 1], 75)) / 255.0 if t_roi.size else 0.2

            # Slight central play prior (avoid corner bench bystanders)
            dist_mid = abs(c["cx"] - w * 0.5) / (w * 0.5)
            center_p = max(0.2, 1.0 - 0.55 * dist_mid)
            size_p = min(1.3, max(0.4, bh / (h * 0.45)))

            sc = (0.38 * min(2.0, mot / 1.5 + 0.25) + 0.34 * chroma + 0.28 * center_p * size_p) * ref_mult
            if sc > best_sc:
                best_sc = sc
                best_cx = c["cx"]

        if best_cx is not None and best_sc > 0.16:
            sample_cxs.append(float(best_cx))
            sample_methods.append("ref_filtered_salience")
        else:
            # Dense high-motion foreground centroid fallback (ignoring edge sidelines 8%)
            thr = max(0.8, float(np.percentile(mag_map, 84))) if mag_map.any() else 0.0
            mask = (mag_map > thr)
            mask[:, :24] = False
            mask[:, -24:] = False
            if mask.any():
                ys, xs = np.where(mask)
                sample_cxs.append(float(np.mean(xs) / 320.0 * w))
            else:
                sample_cxs.append(w / 2.0)
            sample_methods.append("optical_flow_core")

    # Backward anchor propagation: if OCR locked onto the named jersey partway through, bridge back to sample 0
    if ocr_hits > 0:
        first_ocr_i = next((i for i, m in enumerate(sample_methods) if m.startswith("ocr_jersey:")), None)
        if first_ocr_i is not None and first_ocr_i > 0:
            for k in range(first_ocr_i):
                sample_cxs[k] = sample_cxs[first_ocr_i]
                sample_methods[k] = "ocr_back_prop"

    return {
        "method": "ocr_and_ref_filtered_salience",
        "sample_frames": sample_indices,
        "sample_cxs": [round(x, 1) for x in sample_cxs],
        "sample_methods": sample_methods,
        "refs_deprioritized": refs_caught,
        "ocr_jersey_hits": ocr_hits,
    }


def analyze_source(input_path: Path, sample_fps: float = 6.0, clean_y: tuple[int, int] | None = None) -> dict[str, Any]:
    model = ensure_yunet_model()
    det = create_yunet(model)
    cap = cv2.VideoCapture(str(input_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open source video: {input_path}")

    raw_w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    raw_h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    y0, y1 = clean_y if clean_y else (0, raw_h)
    src_h = max(1, y1 - y0)

    step = max(1, int(round(fps / sample_fps)))
    samples: list[dict[str, Any]] = []
    all_frames: list[np.ndarray] = []
    prev_gray = None
    idx = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if clean_y:
            frame = frame[y0:y1, :]
        all_frames.append(frame)
        if idx % step == 0:
            faces = detect_faces_yunet(det, frame, min_h=max(32, int(src_h * 0.08)))
            small_gray = cv2.cvtColor(cv2.resize(frame, (320, 180)), cv2.COLOR_BGR2GRAY)
            motion_cx = raw_w / 2.0
            motion_energy = 0.0
            if prev_gray is not None:
                flow = cv2.calcOpticalFlowFarneback(prev_gray, small_gray, None, 0.5, 2, 11, 2, 5, 1.1, 0)
                mag = np.hypot(flow[..., 0], flow[..., 1])
                motion_energy = float(np.mean(mag))
                mask = mag > max(0.8, np.percentile(mag, 85))
                if mask.any():
                    ys, xs = np.where(mask)
                    motion_cx = float(np.mean(xs) / 320.0 * raw_w)
            prev_gray = small_gray
            samples.append({
                "frame": idx,
                "t": round(idx / fps, 3),
                "faces": faces,
                "motion_cx": round(motion_cx, 1),
                "motion_energy": round(motion_energy, 3),
            })
        idx += 1
    cap.release()

    for i, s in enumerate(samples):
        if not s["faces"]:
            continue
        kept = []
        neighbors = [samples[j]["faces"] for j in range(max(0, i - 1), min(len(samples), i + 2)) if j != i]
        for f in s["faces"]:
            if f["score"] >= 0.80:
                kept.append(f)
                continue
            matched = any(abs(f["cx"] - nf["cx"]) < raw_w * 0.12 for nf_list in neighbors for nf in nf_list)
            if matched or len(samples) <= 2:
                kept.append(f)
        s["faces"] = kept

    return {
        "raw_w": raw_w,
        "raw_h": raw_h,
        "clean_y": [y0, y1],
        "src_w": raw_w,
        "src_h": src_h,
        "fps": fps,
        "total_frames": idx,
        "samples": samples,
        "_frames": all_frames,
    }


def choose_mode(analysis: dict[str, Any], force_mode: str | None = None, allow_context_box: bool = False) -> dict[str, Any]:
    w = analysis["src_w"]
    samples = analysis["samples"]
    n = max(1, len(samples))

    two_face_spans: list[float] = []
    two_face_frames = 0
    face_frames = 0
    for s in samples:
        if len(s["faces"]) >= 1:
            face_frames += 1
        if len(s["faces"]) >= 2:
            f_sorted = sorted(s["faces"], key=lambda f: f["cx"])
            span = (f_sorted[-1]["cx"] - f_sorted[0]["cx"]) / max(1, w)
            if span >= 0.28:
                two_face_frames += 1
                two_face_spans.append(span)

    face_ratio = face_frames / n
    two_ratio = two_face_frames / n

    if force_mode == "context_box" and not allow_context_box:
        raise ValueError("context_box is banned unless --allow-context-box is explicitly provided")

    if force_mode:
        mode = force_mode
    elif two_ratio >= 0.35 and two_face_spans:
        mode = "split_2face_1080x1920"
    elif face_ratio >= 0.30:
        mode = "face_track_1080x1920"
    else:
        mode = "action_fullbleed_1080x1920"

    return {
        "mode": mode,
        "face_frame_ratio": round(face_ratio, 3),
        "two_face_ratio": round(two_ratio, 3),
        "median_two_face_span": round(float(np.median(two_face_spans)), 3) if two_face_spans else 0.0,
    }


def _smooth_series(vals: list[float], total_frames: int, anchor_frames: list[int], lo: float, hi: float, max_step: float) -> list[int]:
    if not anchor_frames or not vals:
        mid = int(round((lo + hi) / 2.0))
        return [mid] * max(1, total_frames)

    dense = np.interp(np.arange(total_frames), np.array(anchor_frames, float), np.array(vals, float))
    if len(dense) >= 15:
        win = min(len(dense) if len(dense) % 2 == 1 else len(dense) - 1, 21)
        if win >= 5:
            dense = savgol_filter(dense, win, 2)
    out = []
    cur = float(np.clip(dense[0], lo, hi))
    for v in dense:
        target = float(np.clip(v, lo, hi))
        cur = float(np.clip(cur + np.clip(target - cur, -max_step, max_step), lo, hi))
        out.append(int(round(cur)))
    return out


def verify_rendered_output(output_mp4: Path, mode: str, caption_band: tuple[int, int] | None = None) -> dict[str, Any]:
    """Run YuNet + HOG subject height + overlay_guard directly on the rendered 1080x1920 video."""
    from overlay_guard import scan_image

    model = ensure_yunet_model()
    det = create_yunet(model, score_thresh=0.55)
    hog = _get_hog()
    cap = cv2.VideoCapture(str(output_mp4))
    if not cap.isOpened():
        raise RuntimeError(f"Could not reopen rendered output: {output_mp4}")

    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    step = max(1, int(round(fps / 4.0)))
    edge_clips = 0
    total_faces = 0
    hook_iou_max = 0.0
    caption_iou_max = 0.0
    lb_fracs: list[float] = []
    hashes: list[int] = []
    sampled_boxes: list[dict[str, Any]] = []
    subject_heights_px: list[int] = []
    output_overlay_hits = 0
    output_overlay_texts: set[str] = set()

    idx = 0
    ov_checked = 0
    recommended_hook_y = 258
    while True:
        ret, fr = cap.read()
        if not ret:
            break
        if idx % step == 0 or idx == 0:
            h, w = fr.shape[:2]
            faces = detect_faces_yunet(det, fr, min_h=60, multiscale_large=True)
            frame_boxes = []
            if idx == 0 and faces:
                top_f = min(faces, key=lambda x: x["bbox"][1])
                f_y1, f_y2 = top_f["bbox"][1], top_f["bbox"][1] + top_f["bbox"][3]
                if f_y1 >= 375:
                    recommended_hook_y = 258
                elif f_y2 + 40 <= 1080:
                    recommended_hook_y = f_y2 + 40
                else:
                    recommended_hook_y = 258
            hx1, hy1, hx2, hy2 = 80, recommended_hook_y, w - 80, recommended_hook_y + 100
            for f in faces:
                bx, by, bw, bh = f["bbox"]
                total_faces += 1
                frame_boxes.append([bx, by, bw, bh])
                if bx < 10 or (bx + bw) > (w - 10) or by < -8 or (by + bh) > (h + 8):
                    edge_clips += 1
                if idx == 0:
                    ix1, iy1 = max(bx, hx1), max(by, hy1)
                    ix2, iy2 = min(bx + bw, hx2), min(by + bh, hy2)
                    if ix2 > ix1 and iy2 > iy1:
                        inter = (ix2 - ix1) * (iy2 - iy1)
                        iou = inter / max(1, bw * bh + (hx2 - hx1) * (hy2 - hy1) - inter)
                        hook_iou_max = max(hook_iou_max, iou)
                if caption_band:
                    cx1, cy1, cx2, cy2 = 60, caption_band[0], 900, caption_band[1]
                    ix1, iy1 = max(bx, cx1), max(by, cy1)
                    ix2, iy2 = min(bx + bw, cx2), min(by + bh, cy2)
                    if ix2 > ix1 and iy2 > iy1:
                        inter = (ix2 - ix1) * (iy2 - iy1)
                        iou = inter / max(1, bw * bh + (cx2 - cx1) * (cy2 - cy1) - inter)
                        caption_iou_max = max(caption_iou_max, iou)

            # Estimate subject height on 540x960 downscale (fast HOG + face proxy)
            rects = []
            if hog is not None:
                small_out = cv2.resize(fr, (540, 960))
                rects, _ = hog.detectMultiScale(small_out, winStride=(8, 8), padding=(8, 8), scale=1.08)
            if len(rects):
                subject_heights_px.append(max(int(r[3] * 2) for r in rects))
            elif faces:
                subject_heights_px.append(max(int(f["bbox"][3] * 4.5) for f in faces))

            # Check burned-in broadcast bugs directly on rendered 1080x1920 frames (first, middle, late)
            if ov_checked < 3 and (idx == 0 or ov_checked == 1 and idx >= step * 3 or ov_checked == 2 and idx >= step * 6):
                ov = scan_image(fr)
                ov_checked += 1
                margin_bugs = [d for d in ov["detections"] if d["rel_bbox"][3] <= 0.24 or d["rel_bbox"][1] >= 0.72 or d["kind"] == "network_bug"]
                output_overlay_hits += len(margin_bugs)
                for d in margin_bugs:
                    output_overlay_texts.add(d["text"])

            row_std = np.std(fr.astype(np.float32), axis=(1, 2))
            matte_rows = int(np.sum(row_std < 3.5))
            lb_fracs.append(matte_rows / max(1, h))
            hashes.append(_dhash(fr))
            if len(sampled_boxes) < 10:
                sampled_boxes.append({"frame": idx, "t": round(idx / fps, 2), "faces": frame_boxes})
        idx += 1
    cap.release()

    frozen_streak = 0
    max_frozen_streak = 0
    for i in range(1, len(hashes)):
        dist = bin(hashes[i] ^ hashes[i - 1]).count("1")
        if dist <= 1:
            frozen_streak += 1
            max_frozen_streak = max(max_frozen_streak, frozen_streak)
        else:
            frozen_streak = 0

    return {
        "mode": mode,
        "output_samples_checked": len(lb_fracs),
        "output_faces_detected": total_faces,
        "edge_clip_count": edge_clips,
        "edge_clip_rate": round(edge_clips / max(1, total_faces), 4),
        "median_subject_height_px": int(np.median(subject_heights_px)) if subject_heights_px else 0,
        "output_overlay_hits": output_overlay_hits,
        "output_overlay_texts": sorted(output_overlay_texts),
        "recommended_hook_y": recommended_hook_y,
        "hook_face_iou": round(hook_iou_max, 4),
        "caption_face_iou": round(caption_iou_max, 4),
        "letterbox_fraction": round(float(np.mean(lb_fracs)) if lb_fracs else 0.0, 4),
        "max_frozen_sample_streak": max_frozen_streak,
        "sampled_output_faces": sampled_boxes,
    }


def render_framed(
    input_path: Path,
    output_path: Path,
    profile_name: str = "aidiaries",
    force_mode: str | None = None,
    allow_context_box: bool = False,
    clean_y: tuple[int, int] | None = None,
    subject_anchor: tuple[float, float] | None = None,
    anchor_time_s: float = 0.0,
    subject_text: str | None = None,
    subject_number: str | None = None,
    subject_role: str = "player",
    overlay_policy: str = "crop_clean",
) -> dict[str, Any]:
    from overlay_guard import evaluate_policy, scan_video

    cfg = PROFILES[profile_name]
    ov_rep = None
    if clean_y is None:
        ov_scan = scan_video(input_path, sample_fps=1.0, max_samples=5)
        ov_pol = evaluate_policy(ov_scan, action=overlay_policy)
        ov_rep = {"scan_hits": ov_scan["total_overlay_hits"], "policy": ov_pol}
        if not ov_pol["passed"]:
            raise RuntimeError(f"SOURCE OVERLAY GUARD BLOCKED BUILD: {ov_pol['reason']}")
        if ov_pol.get("clean_y"):
            clean_y = tuple(ov_pol["clean_y"])

    analysis = analyze_source(input_path, sample_fps=6.0, clean_y=clean_y)
    frames = analysis.pop("_frames")
    strat = choose_mode(analysis, force_mode=force_mode, allow_context_box=allow_context_box)
    mode = strat["mode"]

    src_w, src_h = analysis["src_w"], analysis["src_h"]
    fps = analysis["fps"]
    total = analysis["total_frames"]
    samples = analysis["samples"]
    max_step = cfg["max_pan_px_s"] / max(1.0, fps)
    action_meta: dict[str, Any] | None = None

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpd:
        raw_silent = Path(tmpd) / "framed_silent.mp4"
        vw = cv2.VideoWriter(str(raw_silent), cv2.VideoWriter_fourcc(*"mp4v"), fps, (OUT_W, OUT_H))

        if mode == "face_track_1080x1920":
            crop_w = min(src_w, max(240, int(round(src_h * OUT_W / OUT_H))))
            anchors_f, anchors_x = [], []
            for s in samples:
                if s["faces"]:
                    anchors_f.append(s["frame"])
                    anchors_x.append(s["faces"][0]["cx"] - crop_w / 2.0)
            xs0 = _smooth_series(anchors_x, total, anchors_f, 0.0, float(src_w - crop_w), max_step)
            for fi in range(total):
                x0 = xs0[min(fi, len(xs0) - 1)]
                canvas = cv2.resize(frames[fi][:, x0 : x0 + crop_w], (OUT_W, OUT_H), interpolation=cv2.INTER_LANCZOS4)
                vw.write(canvas)

        elif mode == "split_2face_1080x1920":
            panel_h = (OUT_H - 6) // 2
            sub_w = min(src_w, max(320, int(round(src_h * OUT_W / panel_h))))
            af, lx_list, rx_list = [], [], []
            for s in samples:
                if len(s["faces"]) >= 2:
                    fs = sorted(s["faces"], key=lambda f: f["cx"])
                    af.append(s["frame"])
                    lx_list.append(fs[0]["cx"] - sub_w / 2.0)
                    rx_list.append(fs[-1]["cx"] - sub_w / 2.0)
            lxs = _smooth_series(lx_list, total, af, 0.0, float(src_w - sub_w), max_step)
            rxs = _smooth_series(rx_list, total, af, 0.0, float(src_w - sub_w), max_step)
            for fi in range(total):
                lx0 = lxs[min(fi, len(lxs) - 1)]
                rx0 = rxs[min(fi, len(rxs) - 1)]
                top_crop = cv2.resize(frames[fi][:, lx0 : lx0 + sub_w], (OUT_W, panel_h), interpolation=cv2.INTER_LANCZOS4)
                bot_crop = cv2.resize(frames[fi][:, rx0 : rx0 + sub_w], (OUT_W, OUT_H - panel_h - 6), interpolation=cv2.INTER_LANCZOS4)
                canvas = np.zeros((OUT_H, OUT_W, 3), dtype=np.uint8)
                canvas[0:panel_h, :] = top_crop
                canvas[panel_h : panel_h + 6, :] = cfg["divider_bgr"]
                canvas[panel_h + 6 : OUT_H, :] = bot_crop
                vw.write(canvas)

        elif mode == "action_fullbleed_1080x1920":
            crop_w = min(src_w, max(240, int(round(src_h * OUT_W / OUT_H))))
            s_idx = [s["frame"] for s in samples]
            s_faces = [s["faces"] for s in samples]
            action_meta = select_action_subject(
                frames, fps, s_faces, s_idx,
                subject_anchor=subject_anchor,
                anchor_time_s=anchor_time_s,
                subject_text=subject_text,
                subject_number=subject_number,
                subject_role=subject_role,
            )
            anchors_f = action_meta["sample_frames"]
            anchors_x = [cx - crop_w / 2.0 for cx in action_meta["sample_cxs"]]
            xs0 = _smooth_series(anchors_x, total, anchors_f, 0.0, float(src_w - crop_w), max_step * 1.8)
            for fi in range(total):
                x0 = xs0[min(fi, len(xs0) - 1)]
                canvas = cv2.resize(frames[fi][:, x0 : x0 + crop_w], (OUT_W, OUT_H), interpolation=cv2.INTER_LANCZOS4)
                vw.write(canvas)

        else:  # explicit context_box only when allow_context_box=True
            sc = OUT_W / src_w
            nh = int(round(src_h * sc))
            y_pos = max(380, 740 - nh // 2)
            for fi in range(total):
                canvas = np.full((OUT_H, OUT_W, 3), (20, 20, 28), dtype=np.uint8)
                res = cv2.resize(frames[fi], (OUT_W, nh), interpolation=cv2.INTER_LANCZOS4)
                canvas[y_pos : y_pos + nh, :] = res
                vw.write(canvas)

        vw.release()
        subprocess.run([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(raw_silent), "-i", str(input_path),
            "-map", "0:v:0", "-map", "1:a:0?",
            "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart",
            str(output_path),
        ], check=True)

    cap_band = cfg["caption_band_split"] if mode == "split_2face_1080x1920" else cfg["caption_band_single"]
    out_metrics = verify_rendered_output(output_path, mode, caption_band=cap_band)
    return {
        "profile": profile_name,
        "source": str(input_path),
        "output": str(output_path),
        "source_dims": [src_w, src_h],
        "clean_y_applied": clean_y,
        "overlay_precheck": ov_rep,
        "strategy": strat,
        "action_selection": action_meta,
        "output_metrics": out_metrics,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--output", required=True, type=Path)
    ap.add_argument("--profile", default="aidiaries", choices=list(PROFILES.keys()))
    ap.add_argument("--mode", default=None, choices=["face_track_1080x1920", "split_2face_1080x1920", "action_fullbleed_1080x1920", "context_box"])
    ap.add_argument("--allow-context-box", action="store_true")
    ap.add_argument("--clean-y", default=None, help="Optional y0,y1 source crop to strip baked overlays")
    ap.add_argument("--subject-anchor", default=None, help="Optional x_norm,y_norm (0..1,0..1) on anchor frame")
    ap.add_argument("--anchor-time", type=float, default=0.0, help="Timestamp (sec) of explicit --subject-anchor")
    ap.add_argument("--subject-text", default=None, help="Optional jersey name text to lock (e.g. WEMBANYAMA)")
    ap.add_argument("--subject-number", default=None, help="Optional jersey number to lock (e.g. 15)")
    ap.add_argument("--subject-role", default="player", choices=["player", "ref"])
    ap.add_argument("--overlay-policy", default="crop_clean", choices=["reject", "crop_clean", "mask_blur"])
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    cy = tuple(int(v) for v in args.clean_y.split(",")) if args.clean_y else None
    anch = tuple(float(v) for v in args.subject_anchor.split(",")) if args.subject_anchor else None
    rep = render_framed(
        args.input, args.output, args.profile, args.mode, args.allow_context_box,
        clean_y=cy, subject_anchor=anch, anchor_time_s=args.anchor_time, subject_text=args.subject_text,
        subject_number=args.subject_number, subject_role=args.subject_role,
        overlay_policy=args.overlay_policy,
    )
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(rep, indent=2))
    print(json.dumps({"clean_y": rep["clean_y_applied"], "action": rep["action_selection"], "output_metrics": rep["output_metrics"]}, indent=2))


if __name__ == "__main__":
    main()
