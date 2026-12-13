#!/usr/bin/env python3
"""
gates.py — Strict, zero-bypass Dec 13 quality & editorial gates for Engine v2.

Every gate here rejects known Round 1 bypasses:
  - check_title_name_first rejects "He Runs Nvidia..." AND "He Named The Day..."
  - check_caption_cps enforces exact per-channel CPS (GH<=17, GC<=19, AiD<=21) with zero slack
  - check_length enforces <=58.5s YT ceiling (or >=61s if TikTok over 8K mode)
  - check_clean_source calls overlay_guard.py on real video frames
  - check_promised_visual inspects real output-frame YuNet & letterbox metrics
  - check_unique_shots detects duplicated source clip windows AND frozen stretches
  - check_loudness measures true integrated LUFS / true peak via ebur128
  - check_acoustic_promise measures final MP4 PCM RMS inside raw_audio_windows
  - check_master_integrity runs ffprobe + faster-whisper transcript overlap verification
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

import numpy as np

from audio_engine import verify_acoustic_promise_in_mp4
from overlay_guard import evaluate_policy, scan_video
from smart_frame_v2 import verify_rendered_output

BANNED_LEAD_WORDS = {
    "he", "she", "they", "this", "that", "it", "these", "those",
    "someone", "somebody", "anyone", "anybody", "nobody", "everyone",
    "him", "her", "them", "his", "their", "its",
    "watch", "look", "see", "pov", "when", "why",
}
GENERIC_NOUNS_AFTER_DET = {"man", "woman", "guy", "girl", "boy", "person", "kid", "player", "driver", "stranger", "moment", "video", "clip", "one", "thing"}
ENTITY_STOPWORDS = {"the", "a", "an", "and", "or", "for", "to", "in", "on", "of", "at", "by", "from", "with", "into", "over", "was", "is", "are", "were", "got", "made", "did", "had", "has", "just", "then", "now", "when", "why", "how", "after", "before"}

CHANNEL_CAPTION_RULES = {
    "goldenhour": {"max_cps": 17.0, "max_chars": 20, "max_lines": 2},
    "groupchat": {"max_cps": 19.0, "max_chars": 24, "max_lines": 2},
    "aidiaries": {"max_cps": 21.0, "max_chars": 26, "max_lines": 2},
}


def check_title_name_first(title: str) -> dict[str, Any]:
    t = title.strip()
    if not t:
        return {"passed": False, "reason": "Empty title"}
    words = [re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9']+$", "", w) for w in t.split()]
    words = [w for w in words if w]
    if not words:
        return {"passed": False, "reason": "Title has no words"}

    w0_low = words[0].lower().rstrip(":")
    # Zero bypass: banned pronoun openers NEVER pass even if Nvidia/Day follow in words 2..4!
    if w0_low in {"he", "she", "they", "it", "someone", "somebody", "nobody", "him", "her", "them", "his", "their"}:
        return {"passed": False, "reason": f"Banned pronoun starter {words[0]!r} — name the person/stat in Word 1"}

    # Ban vague demonstratives / filler openers ("This Guy...", "Watch How...", "A Man...")
    if w0_low in BANNED_LEAD_WORDS:
        # Allow "Why <NamedEntity>..." ONLY if word 1+2 clearly names an entity ("Why Jerry Seinfeld...", "Why Costco's Founder...")
        if w0_low == "why" and len(words) >= 2 and words[1][0].isupper() and words[1].lower() not in (BANNED_LEAD_WORDS | ENTITY_STOPWORDS):
            pass
        else:
            return {"passed": False, "reason": f"Banned vague starter {words[0]!r} — lead with famous name or stark number"}

    if w0_low in {"a", "an", "the"} and len(words) >= 2 and words[1].lower() in GENERIC_NOUNS_AFTER_DET:
        return {"passed": False, "reason": f"Generic anonymous starter {words[0]+' '+words[1]!r} — name the subject"}

    # Require recognizable anchor (leading digit/number OR capitalized non-stopword entity inside first 4 words)
    first4 = words[:4]
    has_num = any(any(c.isdigit() for c in w) for w in first4)
    has_named = any(w[0].isupper() and w.lower() not in (BANNED_LEAD_WORDS | ENTITY_STOPWORDS) for w in first4)
    if not (has_num or has_named):
        return {"passed": False, "reason": f"No recognizable number or named entity in first 4 words: {first4}"}

    return {"passed": True, "first4": first4, "has_number": has_num, "has_named_entity": has_named}


def check_length(video_path: Path, tiktok_over_8k: bool = False) -> dict[str, Any]:
    out = subprocess.check_output([
        "ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(video_path)
    ], text=True).strip()
    dur = float(out)
    if tiktok_over_8k:
        ok = dur >= 61.0
        return {"passed": ok, "duration_s": round(dur, 3), "limit": ">=61.0s (TikTok 8K+)"}
    ok = dur <= 58.5
    return {"passed": ok, "duration_s": round(dur, 3), "limit": "<=58.5s (YT Shorts)"}


def check_caption_cps(captions: list[dict[str, Any]], profile: str) -> dict[str, Any]:
    rule = CHANNEL_CAPTION_RULES[profile]
    violations = []
    max_seen_cps = 0.0
    for idx, c in enumerate(captions):
        txt = c["text"].strip()
        span = max(0.25, float(c["end"]) - float(c["start"]))
        cps = len(txt) / span
        max_seen_cps = max(max_seen_cps, cps)
        # Word wrap check
        lines, cur = [], ""
        for w in txt.split():
            if not cur:
                cur = w
            elif len(cur) + 1 + len(w) <= rule["max_chars"]:
                cur += " " + w
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        if len(lines) > rule["max_lines"]:
            violations.append({"idx": idx, "type": "max_lines", "lines": len(lines), "text": txt})
        if cps > rule["max_cps"]:
            violations.append({"idx": idx, "type": "cps", "cps": round(cps, 2), "cap": rule["max_cps"], "text": txt})

    return {
        "passed": len(violations) == 0,
        "profile": profile,
        "max_cps_cap": rule["max_cps"],
        "max_cps_measured": round(max_seen_cps, 2),
        "violations": violations,
    }


def check_clean_source(source_path: Path, policy_action: str = "reject") -> dict[str, Any]:
    scan = scan_video(source_path)
    pol = evaluate_policy(scan, action=policy_action)
    return {
        "passed": pol["passed"],
        "action_taken": pol["action_taken"],
        "reason": pol["reason"],
        "has_cjk": scan["has_cjk"],
        "has_network_bug": scan["has_network_bug"],
        "overlay_hits": scan["total_overlay_hits"],
        "clean_y": pol.get("clean_y"),
    }


def check_promised_visual(script_text: str, hook_text: str, out_metrics: dict[str, Any]) -> dict[str, Any]:
    blob = f"{hook_text} {script_text}".lower()
    reasons = []
    if out_metrics["edge_clip_count"] > 0:
        reasons.append(f"edge_clip_count={out_metrics['edge_clip_count']} > 0")
    if out_metrics["letterbox_fraction"] > 0.02 and out_metrics["mode"] != "context_box":
        reasons.append(f"letterbox_fraction={out_metrics['letterbox_fraction']} > 0.02 in full-bleed mode")
    if out_metrics["hook_face_iou"] > 0.0:
        reasons.append(f"hook_face_iou={out_metrics['hook_face_iou']} > 0.0")
    if out_metrics["caption_face_iou"] > 0.05:
        reasons.append(f"caption_face_iou={out_metrics['caption_face_iou']} > 0.05")
    if re.search(r"\b(face|look at his|watch her|reaction|smirk|laugh|both)\b", blob) and out_metrics["output_faces_detected"] == 0:
        reasons.append("Script promises reaction/face visual but 0 faces detected in rendered output")

    return {
        "passed": len(reasons) == 0,
        "reasons": reasons,
        "human_check_required": "Semantic subject identity (confirm framed person matches named entity) + graphic legibility",
    }


def check_unique_shots(source_windows: list[dict[str, Any]], out_metrics: dict[str, Any]) -> dict[str, Any]:
    seen = set()
    dup_windows = []
    for sw in source_windows:
        key = (sw.get("url") or sw.get("path", ""), round(float(sw.get("start", 0.0)), 1), round(float(sw.get("end", 0.0)), 1))
        if key in seen:
            dup_windows.append(key)
        seen.add(key)

    frozen = out_metrics.get("max_frozen_sample_streak", 0)
    passed = (len(dup_windows) == 0) and (frozen < 8)
    return {
        "passed": passed,
        "duplicate_source_windows": dup_windows,
        "max_frozen_sample_streak": frozen,
    }


def check_loudness(mp4_path: Path, target_lufs: float = -14.0, tol_lu: float = 1.2) -> dict[str, Any]:
    res = subprocess.run([
        "ffmpeg", "-nostats", "-i", str(mp4_path), "-af", "ebur128=peak=true", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    lufs_matches = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", res.stderr)
    peak_matches = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", res.stderr)
    lufs = float(lufs_matches[-1]) if lufs_matches else -99.0
    tp = float(peak_matches[-1]) if peak_matches else 0.0
    ok = (abs(lufs - target_lufs) <= tol_lu) and (tp <= -1.0)
    return {"passed": ok, "lufs": lufs, "target_lufs": target_lufs, "true_peak_dbfs": tp}


def check_master_integrity(mp4_path: Path, expected_script: str, verify_asr: bool = True) -> dict[str, Any]:
    info = json.loads(subprocess.check_output([
        "ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(mp4_path),
    ], text=True))
    v_streams = [s for s in info["streams"] if s["codec_type"] == "video"]
    a_streams = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if not v_streams or not a_streams:
        return {"passed": False, "reason": "Missing video or audio stream"}
    vs, aus = v_streams[0], a_streams[0]
    w, h = int(vs["width"]), int(vs["height"])
    vd = float(vs.get("duration") or info["format"]["duration"])
    ad = float(aus.get("duration") or info["format"]["duration"])
    av_diff = abs(vd - ad)

    transcript = ""
    recall = None
    if verify_asr and expected_script.strip():
        from faster_whisper import WhisperModel
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp4_path), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"])
        audio = np.frombuffer(raw, dtype=np.float32)
        mdl = WhisperModel("tiny.en", device="cpu", compute_type="int8")
        segs, _ = mdl.transcribe(audio)
        transcript = " ".join(s.text.strip() for s in segs)
        exp_toks = {re.sub(r"[^a-z0-9]", "", w.lower()) for w in expected_script.split() if len(w) > 3}
        got_toks = {re.sub(r"[^a-z0-9]", "", w.lower()) for w in transcript.split() if len(w) > 3}
        recall = round(len(exp_toks & got_toks) / max(1, len(exp_toks)), 3)

    ok = (w == 1080 and h == 1920 and vs["codec_name"] == "h264" and av_diff <= 0.25 and (recall is None or recall >= 0.50))
    return {
        "passed": ok,
        "dims": [w, h],
        "v_codec": vs["codec_name"],
        "a_codec": aus["codec_name"],
        "av_diff_s": round(av_diff, 3),
        "asr_word_recall": recall,
        "asr_excerpt": transcript[:140],
    }


def run_all_gates(
    manifest: dict[str, Any],
    final_mp4: Path,
    source_overlay_rep: dict[str, Any],
    out_metrics: dict[str, Any],
    verify_asr: bool = True,
) -> dict[str, Any]:
    profile = manifest["profile"]
    cohost = bool(manifest.get("cohost", False))
    target_lufs = -16.0 if cohost else -14.0
    script_text = " ".join(line["text"] for line in manifest.get("dialogue", [])) or manifest.get("script_text", "")

    results = {
        "title_name_first": check_title_name_first(manifest["title"]),
        "length": check_length(final_mp4, tiktok_over_8k=bool(manifest.get("tiktok_over_8k", False))),
        "caption_cps": check_caption_cps(manifest.get("captions", []), profile),
        "clean_source": source_overlay_rep,
        "promised_visual": check_promised_visual(script_text, manifest.get("hook_card", ""), out_metrics),
        "unique_shots": check_unique_shots(manifest.get("source_windows", []), out_metrics),
        "loudness": check_loudness(final_mp4, target_lufs=target_lufs),
        "acoustic_promise": verify_acoustic_promise_in_mp4(final_mp4, script_text, manifest.get("raw_audio_windows", [])),
        "master_integrity": check_master_integrity(final_mp4, script_text, verify_asr=verify_asr),
    }
    results["all_passed"] = all(bool(v.get("passed")) for v in results.values())
    return results
