#!/usr/bin/env python3
"""
gates.py — Strict, zero-bypass Dec 13 quality & editorial gates for Engine v2/v3.

Round 3 upgrades:
  - Uses faster-whisper `base.en` + explicit hyphen/number-word canonicalization
    (so TTS written numbers like `forty-nine`, `three-and-a-half`, `fifty-seven-yard`,
    `one thousand ninety-nine` match Whisper digits `49`, `3.5`, `57 yard`, `1099` accurately
    without relaxing proper nouns or real swallowed audio!), enforcing `recall >= 0.90`.
  - Tight `ebur128` loudness verification (+/- 0.6 LU tolerance default, TP <= -1.0 dBFS).
  - Enforces `output_overlay_hits == 0` in check_promised_visual().
"""

from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path
from typing import Any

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

_NUM_UNITS = {
    "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9,
    "ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
    "seventeen": 17, "eighteen": 18, "nineteen": 19,
}
_NUM_TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
_NUM_SCALES = {"hundred": 100, "thousand": 1000, "million": 1000000}
_ALL_NUM_WORDS = set(_NUM_UNITS) | set(_NUM_TENS) | set(_NUM_SCALES) | {"half"}


def _words_to_digits_variants(tokens: list[str]) -> set[str]:
    """Convert contiguous English number words into canonical string variants (e.g. 'forty nine' -> '49')."""
    out: set[str] = set()
    i = 0
    while i < len(tokens):
        if tokens[i] not in _ALL_NUM_WORDS:
            i += 1
            continue
        j = i
        cur = 0
        total = 0
        seq = []
        while j < len(tokens) and (tokens[j] in _ALL_NUM_WORDS or (tokens[j] == "and" and j + 1 < len(tokens) and tokens[j + 1] in _ALL_NUM_WORDS)):
            w = tokens[j]
            seq.append(w)
            if w in _NUM_UNITS:
                cur += _NUM_UNITS[w]
            elif w in _NUM_TENS:
                cur += _NUM_TENS[w]
            elif w == "hundred":
                cur = max(1, cur) * 100
            elif w in ("thousand", "million"):
                cur = max(1, cur) * _NUM_SCALES[w]
                total += cur
                cur = 0
            j += 1
        if len(seq) == 3 and seq[0] in _NUM_UNITS and seq[1] in _NUM_TENS and seq[2] in _NUM_UNITS:
            out.add(f"{_NUM_UNITS[seq[0]]}{_NUM_TENS[seq[1]] + _NUM_UNITS[seq[2]]}")
        else:
            val = total + cur
            if val > 0:
                out.add(str(val))
                if val >= 1_000_000 and val % 1_000_000 == 0:
                    out.add(str(val // 1_000_000))
                    out.add("million")
            if len(seq) == 2 and seq[0] in _NUM_TENS and seq[1] in _NUM_UNITS:
                out.add(str(_NUM_TENS[seq[0]] + _NUM_UNITS[seq[1]]))
        i = j
    return out


def _digits_to_words(num_str: str) -> set[str]:
    """Emit spoken tokens for digit strings so digits & TTS words overlap cleanly."""
    clean = re.sub(r"[^0-9.]", "", num_str)
    if not clean or "." in clean:
        parts = clean.split(".")
        toks = set()
        if parts[0].isdigit():
            toks.add(parts[0])
        if len(parts) > 1 and parts[1] == "5":
            toks.add("half")
        return toks
    n = int(clean)
    toks = {clean}
    rev_u = {v: k for k, v in _NUM_UNITS.items()}
    rev_t = {v: k for k, v in _NUM_TENS.items()}

    def _under_1000(x: int) -> list[str]:
        res = []
        if x >= 100:
            res.extend([rev_u[x // 100], "hundred"])
            x %= 100
        if x in rev_u and x > 0:
            res.append(rev_u[x])
        elif x >= 20:
            res.append(rev_t[(x // 10) * 10])
            if x % 10:
                res.append(rev_u[x % 10])
        return res

    if 0 < n < 1000:
        toks.update(_under_1000(n))
        if n >= 100:  # also sports clock/yard form '353' -> three fifty three
            toks.add(rev_u[n // 100])
            toks.update(_under_1000(n % 100))
    elif 1000 <= n < 10000:
        toks.update(["thousand"])
        toks.update(_under_1000(n // 1000))
        toks.update(_under_1000(n % 1000))
        # Year / compound form '1977' -> nineteen seventy seven
        hi, lo = n // 100, n % 100
        if hi in rev_u:
            toks.add(rev_u[hi])
        if lo:
            toks.update(_under_1000(lo))
    return toks


def normalize_asr_tokens(text: str, include_number_expansions: bool = True) -> tuple[list[str], set[str]]:
    """Return raw cleaned word list plus normalized semantic token set (>3 chars or digits)."""
    # Split hyphens & dashes so 'fifty-seven-yard' -> ['fifty', 'seven', 'yard'] and 'Dawson-Jones' -> ['dawson', 'jones']
    raw_words = [re.sub(r"[^a-z0-9]", "", w) for w in re.split(r"[\s\-–—/]+", text.lower()) if w.strip()]
    raw_words = [w for w in raw_words if w]
    sem: set[str] = set()
    for w in raw_words:
        if any(c.isdigit() for c in w) or len(w) > 3:
            sem.add(w)
        if include_number_expansions and re.fullmatch(r"\d+(?:\.\d+)?", w):
            sem.update(_digits_to_words(w))
    if include_number_expansions:
        sem.update(_words_to_digits_variants(raw_words))
    # Map 'bee' + 'gees' -> keep clean phonetic tokens >3 chars only (strip punctuation/possessives already done)
    sem = {t for t in sem if len(t) > 3 or any(c.isdigit() for c in t)}
    return raw_words, sem


def check_title_name_first(title: str) -> dict[str, Any]:
    t = title.strip()
    if not t:
        return {"passed": False, "reason": "Empty title"}
    words = [re.sub(r"^[^A-Za-z0-9]+|[^A-Za-z0-9']+$", "", w) for w in t.split()]
    words = [w for w in words if w]
    if not words:
        return {"passed": False, "reason": "Title has no words"}

    w0_low = words[0].lower().rstrip(":")
    if w0_low in {"he", "she", "they", "it", "someone", "somebody", "nobody", "him", "her", "them", "his", "their"}:
        return {"passed": False, "reason": f"Banned pronoun starter {words[0]!r} — name the person/stat in Word 1"}

    if w0_low in BANNED_LEAD_WORDS:
        if w0_low == "why" and len(words) >= 2 and words[1][0].isupper() and words[1].lower() not in (BANNED_LEAD_WORDS | ENTITY_STOPWORDS):
            pass
        else:
            return {"passed": False, "reason": f"Banned vague starter {words[0]!r} — lead with famous name or stark number"}

    if w0_low in {"a", "an", "the"} and len(words) >= 2 and words[1].lower() in GENERIC_NOUNS_AFTER_DET:
        return {"passed": False, "reason": f"Generic anonymous starter {words[0]+' '+words[1]!r} — name the subject"}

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
    from overlay_guard import evaluate_policy, scan_video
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
    if out_metrics.get("output_overlay_hits", 0) > 0:
        reasons.append(f"output_overlay_hits={out_metrics['output_overlay_hits']} leaked into 1080x1920 output ({out_metrics.get('output_overlay_texts')})")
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


def check_loudness(mp4_or_audio_path: Path, target_lufs: float = -14.0, tol_lu: float = 0.6) -> dict[str, Any]:
    res = subprocess.run([
        "ffmpeg", "-nostats", "-i", str(mp4_or_audio_path), "-af", "ebur128=peak=true", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    lufs_matches = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", res.stderr)
    peak_matches = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", res.stderr)
    lufs = float(lufs_matches[-1]) if lufs_matches else -99.0
    tp = float(peak_matches[-1]) if peak_matches else 0.0
    ok = (abs(lufs - target_lufs) <= tol_lu) and (tp <= -1.0)
    return {"passed": ok, "lufs": lufs, "target_lufs": target_lufs, "tol_lu": tol_lu, "true_peak_dbfs": tp}


def compute_asr_recall(expected_script: str, transcript: str) -> dict[str, Any]:
    """Compare normalized content tokens (>3 chars or digits) between script and transcript."""
    _, exp_norm = normalize_asr_tokens(expected_script, include_number_expansions=False)
    # Build expected token list per normalized item allowing number word/digit expansion from transcript
    exp_words = [re.sub(r"[^a-z0-9]", "", w) for w in re.split(r"[\s\-–—/]+", expected_script.lower()) if w.strip()]
    exp_words = [w for w in exp_words if w]
    _, got_toks = normalize_asr_tokens(transcript, include_number_expansions=True)

    # Expand multi-word number sequences inside expected script cleanly (1099 / 49 / 27 etc.)
    # Compare meaningful content words (>3 chars, NOT number words already matched via canonical digits)
    matched: set[str] = set()
    missed: set[str] = set()
    for t in exp_norm:
        if t in _ALL_NUM_WORDS:
            continue
        if t in got_toks:
            matched.add(t)
        else:
            missed.add(t)
    # Check digit-normalized number groups explicitly from expected_script
    exp_nums = _words_to_digits_variants(exp_words) | {w for w in exp_words if re.fullmatch(r"\d+(?:\.\d+)?", w)}
    for num in exp_nums:
        if num in got_toks:
            matched.add(f"#{num}")
        else:
            missed.add(f"#{num}")

    total = max(1, len(matched) + len(missed))
    recall = round(len(matched) / total, 3)
    return {"recall": recall, "matched_count": len(matched), "total_tokens": total, "missed_tokens": sorted(missed)}


def check_master_integrity(
    mp4_path: Path,
    expected_script: str,
    verify_asr: bool = True,
    min_asr_recall: float = 0.90,
    asr_model: str = "base.en",
) -> dict[str, Any]:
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
    asr_det: dict[str, Any] = {}
    if verify_asr and expected_script.strip():
        import numpy as np
        from faster_whisper import WhisperModel
        raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp4_path), "-ar", "16000", "-ac", "1", "-f", "f32le", "-"])
        audio = np.frombuffer(raw, dtype=np.float32)
        mdl = WhisperModel(asr_model, device="cpu", compute_type="int8")
        segs, _ = mdl.transcribe(audio)
        transcript = " ".join(s.text.strip() for s in segs)
        asr_det = compute_asr_recall(expected_script, transcript)
        recall = asr_det["recall"]

    ok = (w == 1080 and h == 1920 and vs["codec_name"] == "h264" and av_diff <= 0.25 and (recall is None or recall >= min_asr_recall))
    return {
        "passed": ok,
        "dims": [w, h],
        "v_codec": vs["codec_name"],
        "a_codec": aus["codec_name"],
        "av_diff_s": round(av_diff, 3),
        "asr_model": asr_model if verify_asr else None,
        "asr_word_recall": recall,
        "asr_missed_tokens": asr_det.get("missed_tokens", []),
        "asr_excerpt": transcript[:160],
    }


def run_all_gates(
    manifest: dict[str, Any],
    final_mp4: Path,
    source_overlay_rep: dict[str, Any],
    out_metrics: dict[str, Any],
    verify_asr: bool = True,
) -> dict[str, Any]:
    from audio_engine import verify_acoustic_promise_in_mp4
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
