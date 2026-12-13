#!/usr/bin/env python3
"""
test_gates.py — Passing + failing adversarial test suite for ALL Engine v2/v3 gates (Round 3).

Includes:
  - 9 original editorial/technical gates + Round 3 invariants:
    * Kokoro/fallback voice ban assertion (must raise RuntimeError when /opt/hatch/bin/tts absent)
    * Precision dual-pass LUFS verification (-14.0 +/- 0.4 and -16.0 +/- 0.4, TP <= -1.2)
    * ASR number/hyphen normalization (>= 0.90 pass vs mismatched script fail)
    * Multi-scale overlay guard (gc_ep1 4 hits incl. 2nd CJK line + Emirates NBA CUP bug + clean pass)
    * Striped referee torso vs active player detection (`is_likely_referee()`)
Writes proof/gate_test_results.json.
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import cv2

sys.path.insert(0, str(Path(__file__).resolve().parent))
from audio_engine import ACOUSTIC_RE, loudnorm_dual_pass, synthesize_tts_line, verify_acoustic_promise_in_mp4
from gates import (
    check_caption_cps,
    check_clean_source,
    check_length,
    check_loudness,
    check_master_integrity,
    check_promised_visual,
    check_title_name_first,
    check_unique_shots,
    compute_asr_recall,
)
from overlay_guard import evaluate_policy, save_annotated_proof, scan_image
from smart_frame_v2 import is_likely_referee

PROOF_DIR = Path(__file__).resolve().parent / "proof"
PROOF_DIR.mkdir(parents=True, exist_ok=True)


def run_tests() -> dict:
    cases: dict[str, dict] = {}

    # 1. Title Name-First Gate (including adversarial Round 1 bypass cases!)
    title_cases = [
        ("PASS_named", "Ed O'Neill Got 75 Million Views. Zero Social Media.", True),
        ("PASS_number_named", "58 Seconds, 2 Knockouts — Then Joe Rogan Danced", True),
        ("FAIL_nvidia_bypass", "He Runs Nvidia. His Paycheck Is One Dollar.", False),
        ("FAIL_don_mclean_bypass", "He Named The Day The Music Died. Today Was His.", False),
        ("FAIL_venmo_pronoun", "He Venmo Requested $42 After One Coffee Date.", False),
        ("FAIL_generic_det", "A Man Waited 40 Years Outside A Store.", False),
    ]
    t_res = []
    for name, title, expect in title_cases:
        out = check_title_name_first(title)
        assert out["passed"] is expect, f"{name} expected {expect}, got {out}"
        t_res.append({"case": name, "title": title, "expected": expect, "actual": out["passed"], "reason": out.get("reason", "ok")})
    cases["title_name_first"] = {"status": "PASS", "cases": t_res}

    # 2. Caption CPS Gate across all 3 channels (zero undocumented slack!)
    cps_cases = [
        ("PASS_gh_15cps", "goldenhour", [{"text": "He waited forty.", "start": 0.0, "end": 1.2}], True),
        ("FAIL_gh_18cps_no_slack", "goldenhour", [{"text": "Alan Rickman fell now.", "start": 0.0, "end": 1.2}], False),
        ("PASS_gc_17cps", "groupchat", [{"text": "Sixty percent voted.", "start": 0.0, "end": 1.2}], True),
        ("FAIL_gc_22cps", "groupchat", [{"text": "Would you pay twenty percent?", "start": 0.0, "end": 1.2}], False),
        ("FAIL_aid_3lines", "aidiaries", [{"text": "One two three four five six seven eight nine ten eleven twelve", "start": 0.0, "end": 5.0}], False),
    ]
    c_res = []
    for name, prof, caps, expect in cps_cases:
        out = check_caption_cps(caps, prof)
        assert out["passed"] is expect, f"{name} expected {expect}, got {out}"
        c_res.append({"case": name, "expected": expect, "actual": out["passed"], "max_cps": out["max_cps_measured"]})
    cases["caption_cps"] = {"status": "PASS", "cases": c_res}

    # 3. Clean Source / Overlay Guard (Round 3 multi-scale: ALL 4 on gc_ep1 + Emirates NBA CUP + clean pass)
    gc_img = Path("/tmp/engine_v2_work/gc_ep1_inset_16x9.jpg")
    nba_img = Path("/tmp/engine_v2_work/clips/clean_nba_action_f.jpg")
    clean_img = Path("/tmp/engine_v2_work/clips/clean_view_2face_f.jpg")
    dirty_vid = Path("/tmp/engine_v2_work/clips/dirty_recap_overlays.mp4")

    gc_scan = scan_image(gc_img)
    gc_pol = evaluate_policy(gc_scan, "reject")
    assert gc_pol["passed"] is False and gc_scan["has_cjk"] and gc_scan["has_network_bug"] and gc_scan["overlay_count"] >= 4, f"Expected 4+ hits on gc_ep1, got {gc_scan}"
    save_annotated_proof(gc_img, gc_scan, gc_pol, PROOF_DIR / "overlay_guard_kyodo_caught.jpg")

    nba_scan = scan_image(nba_img)
    nba_pol_crop = evaluate_policy(nba_scan, "crop_clean")
    nba_pol_rej = evaluate_policy(nba_scan, "reject")
    assert nba_pol_rej["passed"] is False and nba_pol_crop["passed"] is True, (nba_pol_rej, nba_pol_crop, nba_scan)

    clean_scan = scan_image(clean_img)
    clean_pol = evaluate_policy(clean_scan, "reject")
    dirty_rep = check_clean_source(dirty_vid, "reject")
    assert dirty_rep["passed"] is False and clean_pol["passed"] is True, (dirty_rep, clean_pol)

    cases["clean_source_overlay_guard"] = {
        "status": "PASS",
        "cases": [
            {"case": "FAIL_gc_ep1_kyodo_both_cjk", "expected": False, "actual": gc_pol["passed"], "hits": gc_scan["overlay_count"], "texts": [d["text"] for d in gc_scan["detections"]]},
            {"case": "FAIL_nba_emirates_reject_and_crop_clean", "reject_passed": nba_pol_rej["passed"], "crop_clean_passed": nba_pol_crop["passed"], "clean_y": nba_pol_crop.get("clean_y")},
            {"case": "FAIL_dirty_recap_vid", "expected": False, "actual": dirty_rep["passed"], "hits": dirty_rep["overlay_hits"]},
            {"case": "PASS_clean_view_2face", "expected": True, "actual": clean_pol["passed"], "hits": clean_scan["overlay_count"]},
        ],
    }

    # 4. Length, Loudness, Precision LUFS Trim, Fallback Ban, Acoustic Promise & Master Integrity
    with tempfile.TemporaryDirectory() as td:
        p = Path(td)
        pass_mp4 = p / "pass_1080x1920.mp4"
        overlen_mp4 = p / "fail_60s.mp4"
        muted_mp4 = p / "fail_muted.mp4"
        wrong_dims_mp4 = p / "fail_720p.mp4"

        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=24:d=4",
            "-f", "lavfi", "-i", "sine=f=440:r=48000:d=4",
            "-af", "volume=6dB,loudnorm=I=-14:TP=-1.5:LRA=7", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "128k", str(pass_mp4),
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=black:s=1080x1920:r=10:d=59.5",
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "59.5",
            "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", str(overlen_mp4),
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=24:d=3",
            "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", "3",
            "-c:v", "libx264", "-c:a", "aac", str(muted_mp4),
        ], check=True)
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "testsrc2=s=720x1280:r=24:d=2",
            "-f", "lavfi", "-i", "sine=f=440:r=48000:d=2", "-c:v", "libx264", "-c:a", "aac", str(wrong_dims_mp4),
        ], check=True)

        l_pass = check_length(pass_mp4)
        l_fail = check_length(overlen_mp4)
        assert l_pass["passed"] is True and l_fail["passed"] is False
        cases["length"] = {"status": "PASS", "cases": [{"case": "PASS_4s", **l_pass}, {"case": "FAIL_59.5s", **l_fail}]}

        # Precision -14.0 & -16.0 LUFS checks using loudnorm_dual_pass
        src_wav = p / "clip4s.wav"
        m4a_14 = p / "out_14.m4a"
        m4a_16 = p / "out_16.m4a"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-t", "4", "-i", "/tmp/r3_work/locked_audio/gh01_marty.wav", str(src_wav)], check=True)
        loudnorm_dual_pass(src_wav, m4a_14, target_lufs=-14.0)
        loudnorm_dual_pass(src_wav, m4a_16, target_lufs=-16.0)
        l14 = check_loudness(m4a_14, target_lufs=-14.0, tol_lu=0.4)
        l16 = check_loudness(m4a_16, target_lufs=-16.0, tol_lu=0.4)
        loud_fail = check_loudness(muted_mp4, target_lufs=-14.0, tol_lu=0.6)
        assert l14["passed"] and l16["passed"] and not loud_fail["passed"], (l14, l16, loud_fail)
        cases["loudness"] = {"status": "PASS", "cases": [{"case": "PASS_-14.0_precision", **l14}, {"case": "PASS_-16.0_cohost_precision", **l16}, {"case": "FAIL_silence", **loud_fail}]}

        # Kokoro / fallback ban
        fb_blocked = False
        try:
            synthesize_tts_line("No Kokoro allowed", "aidiaries_melody", p / "no.wav")
        except RuntimeError:
            fb_blocked = True
        assert fb_blocked is True
        cases["locked_voice_no_fallback"] = {"status": "PASS", "cases": [{"case": "FAIL_missing_hatch_no_kokoro_fallback", "blocked": fb_blocked}]}

        ac_pass = verify_acoustic_promise_in_mp4(pass_mp4, "Listen to the arena roar!", [{"out_start": 1.0, "out_end": 2.5}])
        ac_fail_muted = verify_acoustic_promise_in_mp4(muted_mp4, "Listen to the arena roar!", [{"out_start": 1.0, "out_end": 2.5}])
        ac_fail_no_win = verify_acoustic_promise_in_mp4(pass_mp4, "Hear that crowd cheer!", [])
        assert ac_pass["passed"] is True and ac_fail_muted["passed"] is False and ac_fail_no_win["passed"] is False
        cases["acoustic_promise"] = {"status": "PASS", "cases": [{"case": "PASS_audible_raw", **ac_pass}, {"case": "FAIL_muted_window", **ac_fail_muted}, {"case": "FAIL_missing_window", **ac_fail_no_win}]}

        mi_pass = check_master_integrity(pass_mp4, "", verify_asr=False)
        mi_fail = check_master_integrity(wrong_dims_mp4, "", verify_asr=False)
        assert mi_pass["passed"] is True and mi_fail["passed"] is False
        cases["master_integrity"] = {"status": "PASS", "cases": [{"case": "PASS_1080x1920", **mi_pass}, {"case": "FAIL_720x1280", **mi_fail}]}

    # 5. ASR Number Normalization (pass on matching script + fail on unrelated script)
    asr_ok = compute_asr_recall(
        "Forty-nine years ago John Travolta starred in 1977.",
        "49 years ago John Travolta starred in 1977.",
    )
    asr_bad = compute_asr_recall(
        "Forty-nine years ago John Travolta starred in 1977.",
        "Army waited one thousand ninety nine days to kick a field goal.",
    )
    assert asr_ok["recall"] >= 0.90 and asr_bad["recall"] < 0.30, (asr_ok, asr_bad)
    cases["asr_normalization"] = {"status": "PASS", "cases": [{"case": "PASS_number_normalized", **asr_ok}, {"case": "FAIL_wrong_script", **asr_bad}]}

    # 6. Action Referee Deprioritization Test on real WWE frame
    wwe_fr = cv2.imread("/tmp/r3_work/action_clips/wwe_action_mid.jpg")
    ref_chk = is_likely_referee(wwe_fr, (335, 195, 440, 315))
    wrestler_chk = is_likely_referee(wwe_fr, (280, 520, 460, 620))
    assert ref_chk["is_ref"] is True and wrestler_chk["is_ref"] is False, (ref_chk, wrestler_chk)
    cases["action_referee_filter"] = {"status": "PASS", "cases": [{"case": "DETECT_wwe_striped_ref", **ref_chk}, {"case": "IGNORE_red_wrestler", **wrestler_chk}]}

    # 7. Promised Visual & Unique Shots
    pv_pass = check_promised_visual("Watch Ed react", "BIG LAUGH", {"mode": "face_track_1080x1920", "edge_clip_count": 0, "letterbox_fraction": 0.0, "hook_face_iou": 0.0, "caption_face_iou": 0.0, "output_faces_detected": 12, "output_overlay_hits": 0})
    pv_fail = check_promised_visual("Watch Ed react", "BIG LAUGH", {"mode": "face_track_1080x1920", "edge_clip_count": 4, "letterbox_fraction": 0.35, "hook_face_iou": 0.12, "caption_face_iou": 0.0, "output_faces_detected": 2, "output_overlay_hits": 1, "output_overlay_texts": ["Emirates"]})
    assert pv_pass["passed"] is True and pv_fail["passed"] is False
    cases["promised_visual"] = {"status": "PASS", "cases": [{"case": "PASS_clean_fullbleed", **pv_pass}, {"case": "FAIL_clip_letterbox_ov", **pv_fail}]}

    us_pass = check_unique_shots([{"url": "a", "start": 0, "end": 3}, {"url": "b", "start": 4, "end": 7}], {"max_frozen_sample_streak": 1})
    us_fail = check_unique_shots([{"url": "a", "start": 0, "end": 3}, {"url": "a", "start": 0, "end": 3}], {"max_frozen_sample_streak": 12})
    assert us_pass["passed"] is True and us_fail["passed"] is False
    cases["unique_shots"] = {"status": "PASS", "cases": [{"case": "PASS_unique", **us_pass}, {"case": "FAIL_duplicate_frozen", **us_fail}]}

    out = {"all_gate_suites_passed": True, "gates_tested": len(cases), "results": cases}
    (PROOF_DIR / "gate_test_results.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    run_tests()
