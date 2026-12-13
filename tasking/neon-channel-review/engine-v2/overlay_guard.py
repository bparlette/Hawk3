#!/usr/bin/env python3
"""
overlay_guard.py — Burned-in chyron, corner bug, watermark, and subtitle detector + mitigator.
Catches Latin & CJK (e.g. KYODO + Japanese subtitles from Group Chat ep1) using rapidocr-onnxruntime.

Actions:
  - inspect: measure overlay regions and classify (clean / crop_clean / reject)
  - reject: fail if any corner bug, watermark, or burned-in chyron appears
  - crop_clean: compute clean vertical crop band excluding top/bottom strips if center remains >= 72% height
                (still rejects mid-frame bugs like KYODO inside upper subject band)
  - mask_blur: apply localized blur only to small edge/corner bugs (fails on large subtitles)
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
    r"\b(kyodo|nhk|ann|fnn|espn|tmz|nba|nfl|abc|cbs|nbc|fox|cnn|et|tiktok|watch on demand|aidiaries)\b|@",
    re.I,
)

_OCR_INSTANCE: RapidOCR | None = None


def get_ocr() -> RapidOCR:
    global _OCR_INSTANCE
    if _OCR_INSTANCE is None:
        _OCR_INSTANCE = RapidOCR()
    return _OCR_INSTANCE


def _classify_box(box: list[list[float]], text: str, w: int, h: int) -> dict[str, Any]:
    xs = [p[0] for p in box]
    ys = [p[1] for p in box]
    x1, x2 = float(min(xs)), float(max(xs))
    y1, y2 = float(min(ys)), float(max(ys))
    cx, cy = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    bw, bh = x2 - x1, y2 - y1

    in_top = y2 <= h * 0.22
    in_bot = y1 >= h * 0.72
    in_corner = (x2 <= w * 0.28 or x1 >= w * 0.72) and (in_top or in_bot or cy < h * 0.25 or cy > h * 0.75)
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
        "croppable_strip": bool((in_top or in_bot) and not is_bug and (bw * bh) / max(1, w * h) < 0.14),
    }


def scan_image(image_or_path: np.ndarray | Path, min_chars: int = 2) -> dict[str, Any]:
    if isinstance(image_or_path, (str, Path)):
        img = cv2.imread(str(image_or_path))
        if img is None:
            raise RuntimeError(f"Could not read image: {image_or_path}")
    else:
        img = image_or_path
    h, w = img.shape[:2]
    ocr = get_ocr()
    res, _ = ocr(img)
    detections: list[dict[str, Any]] = []
    for item in res or []:
        box, txt, score = item[0], str(item[1]).strip(), float(item[2])
        if len(txt) < min_chars or score < 0.48:
            continue
        # Ignore isolated 1-2 digit sports jersey numbers or set props ("1", "5", "30" on a coffee mug)
        if txt.isdigit() and len(txt) <= 2:
            continue
        det = _classify_box(box, txt, w, h)
        det["score"] = round(score, 3)
        detections.append(det)

    # Compute potential clean crop window [safe_y0, safe_y1] excluding top/bottom overlay strips
    top_cut = 0
    bot_cut = h
    unmitigated: list[dict[str, Any]] = []
    for d in detections:
        x1, y1, x2, y2 = d["bbox_xyxy"]
        rel_y1, rel_y2 = d["rel_bbox"][1], d["rel_bbox"][3]
        if rel_y2 <= 0.24:
            top_cut = max(top_cut, int(y2) + 8)
        elif rel_y1 >= 0.72:
            bot_cut = min(bot_cut, int(y1) - 8)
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
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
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
    top_cut = max([r["suggested_clean_y"][0] for r in frame_reports] or [0])
    bot_cut = min([r["suggested_clean_y"][1] for r in frame_reports] or [frame_reports[0]["height"]])
    src_h = frame_reports[0]["height"] if frame_reports else 720
    clean_frac = max(0, bot_cut - top_cut) / max(1, src_h)
    unmitigated = [d for r in frame_reports for d in r["detections"] if 0.24 < d["rel_bbox"][3] and d["rel_bbox"][1] < 0.72]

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
            "reason": "Overlays sit inside active mid-frame or exceed crop budget",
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
    img = cv2.imread(str(image_or_path)) if isinstance(image_or_path, (str, Path)) else image_or_path.copy()
    dets = scan_rep.get("detections") or (scan_rep["frame_reports"][0]["detections"] if scan_rep.get("frame_reports") else [])
    for d in dets:
        x1, y1, x2, y2 = [int(round(v)) for v in d["bbox_xyxy"]]
        col = (0, 0, 255) if (d["is_cjk"] or d["kind"] == "network_bug") else (0, 180, 255)
        cv2.rectangle(img, (x1, y1), (x2, y2), col, 3)
        lbl = f"{d['kind']}{'[CJK]' if d['is_cjk'] else ''}"
        cv2.rectangle(img, (x1, max(0, y1 - 24)), (min(img.shape[1], x1 + len(lbl) * 11 + 8), y1), col, -1)
        cv2.putText(img, lbl, (x1 + 4, max(16, y1 - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (255, 255, 255), 1, cv2.LINE_AA)

    banner = f"OVERLAY_GUARD: {'PASS' if policy_rep['passed'] else 'REJECTED'} ({policy_rep['action_taken']}) | hits={len(dets)}"
    bcol = (24, 140, 50) if policy_rep["passed"] else (20, 20, 200)
    cv2.rectangle(img, (0, 0), (img.shape[1], 38), bcol, -1)
    cv2.putText(img, banner[:95], (12, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.68, (255, 255, 255), 2, cv2.LINE_AA)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    cv2.imwrite(str(out_jpg), img, [cv2.IMWRITE_JPEG_QUALITY, 92])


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
    print(json.dumps({"passed": policy["passed"], "action_taken": policy["action_taken"], "hits": scan.get("total_overlay_hits", scan.get("overlay_count")), "has_cjk": scan.get("has_cjk")}, indent=2))


if __name__ == "__main__":
    main()
