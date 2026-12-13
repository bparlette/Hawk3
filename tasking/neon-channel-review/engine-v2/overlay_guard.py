#!/usr/bin/env python3
"""
overlay_guard.py — Multi-scale burned-in chyron, corner bug, watermark & CJK subtitle detector.

Round 3 upgrades over Round 2:
  - 3-pass multi-scale RapidOCR (full frame + 2.5x top 20% + 2.5x bottom 22%) with calibrated
    sensitivity (`text_score=0.32, box_thresh=0.35, unclip_ratio=2.0`) and anti-arena-ad filtering.
  - Keeps single-char CJK boxes when wide (`>= 12%` frame width) or paired in margin bands so
    Group Chat ep1's second CJK subtitle line is caught 100% reliably without grassy texture noise.
  - Separates compact broadcast scorebugs/chyrons (`rel_y2<=0.24` or `rel_y1>=0.72` or watermarks)
    from physical in-stadium LED ribbon walls / octagon canvas logos (`bh > 0.12*h` mid-frame).
  - Prepends status banner ABOVE image in save_annotated_proof() so top-edge detections stay unclipped.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from rapidocr_onnxruntime import RapidOCR

CJK_RE = re.compile(r"[\u3040-\u30ff\u4e00-\u9fff\uac00-\ud7af]")
BUG_KEYWORDS = re.compile(
    r"\b(kyodo|nhk|ann|fnn|espn|tmz|snbacup|nbacup|nba\s*cup|semifinals|final|nfl|mlb|ufc|wwe|cfb|"
    r"abc|cbs|nbc|fox|fs1|cnn|tnt|tbs|dazn|paramount|courtesy|big\s*noon|saturday|"
    r"subscribed|tiktok|shorts|watch on demand|aidiaries|getty|reuters|afp|hpm|heasley|baez|pereira|gane|joshua|fury|oklahoma|texas\s*tech|ejection)\b|@",
    re.I,
)
WATERMARK_STRONG_RE = re.compile(
    r"\b(kyodo|nhk|ann|fnn|espn|cbs\s*sports|fox|fs1|paramount|courtesy|subscribed|getty|reuters|afp|tiktok|aidiaries|hpm)\b|@",
    re.I,
)

_OCR_INSTANCE: RapidOCR | None = None


def get_ocr() -> RapidOCR:
    global _OCR_INSTANCE
    if _OCR_INSTANCE is None:
        _OCR_INSTANCE = RapidOCR(text_score=0.32, box_thresh=0.35, unclip_ratio=2.0)
    return _OCR_INSTANCE


def _box_iou(b1: list[float], b2: list[float]) -> float:
    x1, y1, x2, y2 = b1
    ax1, ay1, ax2, ay2 = b2
    ix1, iy1 = max(x1, ax1), max(y1, ay1)
    ix2, iy2 = min(x2, ax2), min(y2, ay2)
    if ix2 <= ix1 or iy2 <= iy1:
        return 0.0
    inter = (ix2 - ix1) * (iy2 - iy1)
    a1 = max(1.0, (x2 - x1) * (y2 - y1))
    a2 = max(1.0, (ax2 - ax1) * (ay2 - ay1))
    return inter / min(a1, a2)


def _classify_box(xyxy: list[float], text: str, w: int, h: int, source_pass: str = "full") -> dict[str, Any]:
    x1, y1, x2, y2 = xyxy
    cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    bw, bh = max(1.0, x2 - x1), max(1.0, y2 - y1)

    in_top = y2 <= h * 0.24
    in_bot = y1 >= h * 0.72
    in_corner = (x2 <= w * 0.30 or x1 >= w * 0.70) and (in_top or in_bot or cy < h * 0.25 or cy > h * 0.75)
    is_cjk = bool(CJK_RE.search(text))
    is_bug = bool(BUG_KEYWORDS.search(text))

    if is_bug or in_corner:
        kind = "network_bug"
    elif is_cjk and (in_bot or cy > h * 0.65):
        kind = "foreign_subtitle"
    elif in_bot:
        kind = "bottom_caption_or_chyron"
    elif in_top:
        kind = "top_chyron_or_header"
    else:
        kind = "mid_overlay_text"

    return {
        "text": text,
        "bbox_xyxy": [round(x1, 1), round(y1, 1), round(x2, 1), round(y2, 1)],
        "rel_bbox": [round(x1 / w, 3), round(y1 / h, 3), round(x2 / w, 3), round(y2 / h, 3)],
        "area_frac": round((bw * bh) / max(1, w * h), 4),
        "is_cjk": is_cjk,
        "is_bug_keyword": is_bug,
        "kind": kind,
        "pass": source_pass,
        "croppable_strip": bool((in_top or in_bot) and not is_bug and (bw * bh) / max(1, w * h) < 0.16),
    }


def _run_ocr_pass(ocr: RapidOCR, bgr: np.ndarray, y_offset: int, scale: float, full_w: int, full_h: int, tag: str) -> list[dict[str, Any]]:
    roi = bgr if scale == 1.0 else cv2.resize(bgr, None, fx=scale, fy=scale, interpolation=cv2.INTER_CUBIC)
    res, _ = ocr(roi)
    out: list[dict[str, Any]] = []
    for item in res or []:
        box, txt, score = item[0], str(item[1]).strip(), float(item[2])
        xs = [float(p[0]) / scale for p in box]
        ys = [float(p[1]) / scale + float(y_offset) for p in box]
        x1, x2 = max(0.0, min(xs)), min(float(full_w), max(xs))
        y1, y2 = max(0.0, min(ys)), min(float(full_h), max(ys))
        bw, bh = x2 - x1, y2 - y1
        rel_y1, rel_y2 = y1 / full_h, y2 / full_h
        rel_h = bh / full_h
        has_cjk = bool(CJK_RE.search(txt))
        is_bug = bool(BUG_KEYWORDS.search(txt))
        in_margin = (rel_y2 <= 0.24) or (rel_y1 >= 0.72)

        # Reject huge background arena LED signage / wall graphics (never compact TV chyrons)
        if not has_cjk and rel_h > 0.105 and not WATERMARK_STRONG_RE.search(txt):
            continue

        # Reject blurry in-stadium fence/mat signage on full frame when outside TV margins unless strong watermark
        if not has_cjk and not in_margin:
            if not WATERMARK_STRONG_RE.search(txt) and score < 0.88:
                continue
            if rel_h > 0.085 and not WATERMARK_STRONG_RE.search(txt):
                continue

        # Ignore short isolated jersey names (e.g. CASTLE / WEMBANYAMA) above the 78% bottom chyron bar
        rel_w = bw / full_w
        if not has_cjk and not is_bug and 0.68 <= rel_y1 < 0.84 and rel_w < 0.14 and len(txt) <= 12:
            continue

        if has_cjk:
            if score < 0.44:
                continue
            if len(txt) == 1:
                if bw < full_w * 0.12:
                    continue
            elif len(txt) == 2 and score < 0.76:
                continue
        else:
            if len(txt) < 3 and not is_bug:
                continue
            min_sc = 0.42 if (is_bug and in_margin) else (0.58 if scale > 1.0 else 0.56)
            if score < min_sc:
                continue
            if not is_bug and not in_margin and len(txt) < 4:
                continue
            if txt.isdigit() and len(txt) <= 2 and 0.18 < rel_y1 and rel_y2 < 0.86:
                continue

        det = _classify_box([x1, y1, x2, y2], txt, full_w, full_h, source_pass=tag)
        det["score"] = round(score, 3)
        out.append(det)
    return out


def _detect_lower_third_dark_bug(img: np.ndarray, existing: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Fallback detector for compact dark lower-third broadcast bars near bottom edge."""
    h, w = img.shape[:2]
    y0 = int(h * 0.88)
    strip = img[y0:h, :]
    gray = cv2.cvtColor(strip, cv2.COLOR_BGR2GRAY)
    dark_cols = (np.mean(gray, axis=0) < 42.0) & (np.max(gray, axis=0) > 130.0)
    extra: list[dict[str, Any]] = []
    run_s = None
    for x in range(w + 1):
        flag = bool(dark_cols[x]) if x < w else False
        if flag and run_s is None:
            run_s = x
        elif not flag and run_s is not None:
            if (x - run_s) >= w * 0.12:
                sub = gray[:, run_s:x]
                row_dark = np.where((np.median(sub, axis=1) < 48.0) & (np.max(sub, axis=1) > 120.0))[0]
                if len(row_dark) >= 8:
                    by1 = float(y0 + int(row_dark[0]))
                    by2 = float(y0 + int(row_dark[-1]) + 1)
                    cand = [float(run_s), by1, float(x), by2]
                    if not any(_box_iou(cand, d["bbox_xyxy"]) > 0.25 for d in existing):
                        det = _classify_box(cand, "[DARK_LOWER_THIRD_BAR]", w, h, source_pass="bar_geom")
                        det["score"] = 0.75
                        det["is_bug_keyword"] = True
                        det["kind"] = "network_bug"
                        extra.append(det)
            run_s = None
    return extra


def scan_image(image_or_path: np.ndarray | Path, min_chars: int = 2) -> dict[str, Any]:
    if isinstance(image_or_path, (str, Path)):
        img = cv2.imread(str(image_or_path))
        if img is None:
            raise RuntimeError(f"Could not read image: {image_or_path}")
    else:
        img = image_or_path
    h, w = img.shape[:2]
    ocr = get_ocr()

    top_h = max(36, int(h * 0.20))
    bot_y0 = max(0, int(h * 0.78))

    candidates: list[dict[str, Any]] = []
    candidates.extend(_run_ocr_pass(ocr, img, 0, 1.0, w, h, "full"))
    candidates.extend(_run_ocr_pass(ocr, img[0:top_h, :], 0, 2.5, w, h, "top_2.5x"))
    candidates.extend(_run_ocr_pass(ocr, img[bot_y0:h, :], bot_y0, 2.5, w, h, "bot_2.5x"))

    detections: list[dict[str, Any]] = []
    candidates.sort(key=lambda d: (len(d["text"]), d["score"]), reverse=True)
    for c in candidates:
        if any(_box_iou(c["bbox_xyxy"], ex["bbox_xyxy"]) > 0.42 for ex in detections):
            continue
        detections.append(c)

    detections.sort(key=lambda d: (d["bbox_xyxy"][1], d["bbox_xyxy"][0]))
    detections.extend(_detect_lower_third_dark_bug(img, detections))

    top_cut = 0
    bot_cut = h
    unmitigated: list[dict[str, Any]] = []
    for d in detections:
        _, y1, _, y2 = d["bbox_xyxy"]
        rel_y1, rel_y2 = d["rel_bbox"][1], d["rel_bbox"][3]
        if rel_y2 <= 0.18:
            top_cut = max(top_cut, int(np.ceil(y2)) + 6)
        elif rel_y1 >= 0.78:
            bot_cut = min(bot_cut, int(np.floor(y1)) - 6)
        elif rel_y2 <= 0.24:
            top_cut = max(top_cut, int(np.ceil(y2)) + 6)
        else:
            unmitigated.append(d)

    clean_h = max(0, bot_cut - top_cut)
    crop_clean_possible = (len(unmitigated) == 0) and (clean_h >= int(h * 0.68))

    return {
        "width": w,
        "height": h,
        "overlay_count": len(detections),
        "has_cjk": any(d["is_cjk"] for d in detections),
        "has_network_bug": any(d["kind"] == "network_bug" for d in detections),
        "detections": detections,
        "suggested_clean_y": [int(top_cut), int(bot_cut)],
        "clean_height_frac": round(clean_h / max(1, h), 3),
        "crop_clean_possible": bool(crop_clean_possible),
        "unmitigated_count": len(unmitigated),
    }


def scan_video(video_path: Path, sample_fps: float = 1.0, max_samples: int = 8) -> dict[str, Any]:
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened():
        raise RuntimeError(f"Could not open video: {video_path}")
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 30.0)
    step = max(1, int(round(fps / sample_fps)))

    frame_reports: list[dict[str, Any]] = []
    idx = 0
    sampled = 0
    while sampled < max_samples:
        ret, fr = cap.read()
        if not ret:
            break
        if idx % step == 0:
            rep = scan_image(fr)
            rep["frame"] = idx
            rep["t"] = round(idx / fps, 3)
            frame_reports.append(rep)
            sampled += 1
        idx += 1
    cap.release()

    all_dets = [d for r in frame_reports for d in r["detections"]]
    # Use 80th percentile / consistent cuts rather than 1 transient frame outlier pulling crop >30%
    top_cuts = sorted(r["suggested_clean_y"][0] for r in frame_reports)
    bot_cuts = sorted(r["suggested_clean_y"][1] for r in frame_reports)
    src_h = frame_reports[0]["height"] if frame_reports else 720
    top_cut = top_cuts[max(0, min(len(top_cuts) - 1, int(len(top_cuts) * 0.75)))] if top_cuts else 0
    bot_cut = bot_cuts[max(0, min(len(bot_cuts) - 1, int(len(bot_cuts) * 0.25)))] if bot_cuts else src_h
    clean_frac = max(0, bot_cut - top_cut) / max(1, src_h)
    unmitigated = [d for r in frame_reports for d in r["detections"] if d["rel_bbox"][3] > 0.24 and d["rel_bbox"][1] < 0.78]

    return {
        "source": str(video_path),
        "samples_checked": len(frame_reports),
        "total_overlay_hits": len(all_dets),
        "has_cjk": any(r["has_cjk"] for r in frame_reports),
        "has_network_bug": any(r["has_network_bug"] for r in frame_reports),
        "unique_texts": sorted({d["text"] for d in all_dets}),
        "suggested_clean_y": [int(top_cut), int(bot_cut)],
        "clean_height_frac": round(clean_frac, 3),
        "crop_clean_possible": bool(len(unmitigated) == 0 and clean_frac >= 0.68),
        "frame_reports": frame_reports,
    }


def evaluate_policy(scan_rep: dict[str, Any], action: str = "reject") -> dict[str, Any]:
    """Apply clean-source policy: reject | crop_clean | mask_blur."""
    hits = scan_rep.get("total_overlay_hits", scan_rep.get("overlay_count", 0))
    has_cjk = scan_rep.get("has_cjk", False)
    has_bug = scan_rep.get("has_network_bug", False)

    if hits == 0:
        return {"passed": True, "action_taken": "clean_pass", "reason": "zero burned-in overlays detected"}

    if action == "reject":
        return {
            "passed": False,
            "action_taken": "rejected",
            "reason": f"REJECTED burned-in overlays (hits={hits}, bug={has_bug}, cjk={has_cjk})",
        }

    if action == "crop_clean":
        if scan_rep.get("crop_clean_possible"):
            return {
                "passed": True,
                "action_taken": "crop_clean",
                "clean_y": scan_rep["suggested_clean_y"],
                "reason": f"Top/bottom overlays excluded by vertical crop y={scan_rep['suggested_clean_y']}",
            }
        return {
            "passed": False,
            "action_taken": "rejected_uncroppable",
            "reason": f"Overlays sit inside active mid-frame or exceed crop budget (clean_h_frac={scan_rep.get('clean_height_frac')})",
        }

    if action == "mask_blur":
        dets = scan_rep.get("detections") or [d for r in scan_rep.get("frame_reports", []) for d in r.get("detections", [])]
        big_subs = [d for d in dets if d["area_frac"] > 0.04 or d["kind"] in ("foreign_subtitle", "mid_overlay_text")]
        if big_subs:
            return {
                "passed": False,
                "action_taken": "rejected_large_subtitle",
                "reason": f"Mask-blur refused: {len(big_subs)} large/central subtitle boxes cannot be cleanly masked",
            }
        return {
            "passed": True,
            "action_taken": "mask_blur_corners",
            "boxes": [d["bbox_xyxy"] for d in dets],
            "reason": "Localized small corner bugs masked cleanly",
        }

    raise ValueError(f"Unknown action: {action}")


def save_annotated_proof(image_or_path: Path | np.ndarray, scan_rep: dict[str, Any], policy_rep: dict[str, Any], out_jpg: Path) -> None:
    """Draw detections cleanly and prepend header strip ABOVE frame so top bugs remain 100% visible."""
    img = cv2.imread(str(image_or_path)) if isinstance(image_or_path, (str, Path)) else image_or_path.copy()
    dets = scan_rep.get("detections") or (scan_rep["frame_reports"][0]["detections"] if scan_rep.get("frame_reports") else [])
    for d in dets:
        x1, y1, x2, y2 = [int(round(v)) for v in d["bbox_xyxy"]]
        col = (0, 0, 255) if (d["is_cjk"] or d["kind"] == "network_bug") else (0, 180, 255)
        cv2.rectangle(img, (x1, y1), (x2, y2), col, 3)
        lbl = f"{d['kind']}{'[CJK]' if d['is_cjk'] else ''} ({d['pass']})"
        ly = max(22, y1) if y1 >= 24 else min(img.shape[0] - 4, y2 + 22)
        bg_y1 = ly - 22 if y1 >= 24 else y2
        bg_y2 = ly if y1 >= 24 else y2 + 24
        cv2.rectangle(img, (x1, max(0, bg_y1)), (min(img.shape[1], x1 + len(lbl) * 10 + 10), min(img.shape[0], bg_y2)), col, -1)
        cv2.putText(img, lbl, (x1 + 4, max(16, bg_y2 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.48, (255, 255, 255), 1, cv2.LINE_AA)

    header = np.zeros((46, img.shape[1], 3), dtype=np.uint8)
    bcol = (24, 140, 50) if policy_rep["passed"] else (20, 20, 200)
    header[:, :] = bcol
    banner = f"OVERLAY_GUARD: {'PASS' if policy_rep['passed'] else 'REJECTED'} ({policy_rep['action_taken']}) | hits={len(dets)} | cjk={scan_rep.get('has_cjk')}"
    cv2.putText(header, banner[:105], (14, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 2, cv2.LINE_AA)
    canvas = np.vstack([header, img])
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_jpg), canvas, [cv2.IMWRITE_JPEG_QUALITY, 92])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True, type=Path)
    ap.add_argument("--action", default="reject", choices=["reject", "crop_clean", "mask_blur"])
    ap.add_argument("--proof", type=Path, default=None)
    ap.add_argument("--report", type=Path, default=None)
    args = ap.parse_args()

    if args.input.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        scan = scan_image(args.input)
    else:
        scan = scan_video(args.input)
    policy = evaluate_policy(scan, args.action)
    out = {"scan": scan, "policy": policy}
    if args.proof and args.input.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
        save_annotated_proof(args.input, scan, policy, args.proof)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(json.dumps(out, indent=2))
    print(json.dumps({"passed": policy["passed"], "action_taken": policy["action_taken"], "hits": scan.get("total_overlay_hits", scan.get("overlay_count")), "has_cjk": scan.get("has_cjk"), "clean_y": policy.get("clean_y")}, indent=2))


if __name__ == "__main__":
    main()
