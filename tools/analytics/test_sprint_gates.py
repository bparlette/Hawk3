#!/usr/bin/env python3
"""Unit tests & state-machine proof suite for sprint_gates.py.

Synthetic scenarios are strictly isolated in memory / synthetic_sprint_fixture.json
and never mixed into evidence-2026-12-14/.
"""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path
from typing import Any, Dict, List

ANALYTICS_DIR = Path(__file__).resolve().parent
if str(ANALYTICS_DIR) not in sys.path:
    sys.path.insert(0, str(ANALYTICS_DIR))

import sprint_gates as sg  # noqa: E402


def _make_base_payload(
    as_of: str = "2026-12-28T12:00:00-05:00",
    aid_eps: int = 135,
    gc_eps: int = 3,
    gh_eps: int = 5,
    episodes: List[Dict[str, Any]] | None = None,
) -> Dict[str, Any]:
    return {
        "mode": "synthetic_fixture",
        "synthetic": True,
        "as_of": as_of,
        "channels_meta": {
            "AiDiariesDaily": {"handle": "@AiDiariesDaily", "published_episodes": aid_eps},
            "TheGroupChatReplay": {"handle": "@TheGroupChatReplay", "published_episodes": gc_eps},
            "GoldenHourRewindDaily": {"handle": "@GoldenHourRewindDaily", "published_episodes": gh_eps},
        },
        "episodes": episodes or [],
        "excluded_non_shorts": [],
        "data_quality_flags": [{"code": "synthetic_test", "severity": "info", "note": "SYNTHETIC"}],
        "inputs_meta": [],
    }


def _core_controls(channel: str = "AiDiariesDaily", n: int = 5, d0_3: float = 4000.0, mature: bool = False) -> List[Dict[str, Any]]:
    eps = []
    for i in range(n):
        ep: Dict[str, Any] = {
            "episode_id": f"{channel[:3].lower()}_core_{i}",
            "channel": channel,
            "title": f"Core Control {i}",
            "format_id": "core",
            "slot": "11 AM",
            "topic_category": "sports_controversy",
            "trend_tier": "evergreen",
            "duration_s": 38,
            "vvs_manual": 66.0,
            "apv": 74.0,
            "d0_3_engaged_views": d0_3,
            "subs_per_1k": 1.2,
            "views": {"YouTube": int(d0_3 * 1.1)},
            "mature_30d": mature,
        }
        if mature:
            ep["d0_30_engaged_views"] = 5000.0
            ep["d15_30_tail_views"] = 500.0
        eps.append(ep)
    return eps


class TestSequentialSprintGates(unittest.TestCase):
    def test_01_collecting_under_5_and_no_2_video_raw_view_kill(self) -> None:
        # 2 episodes with dismal raw views (120) must NOT kill; must be COLLECTING.
        eps = _core_controls() + [
            {
                "episode_id": f"frl_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 38,
                "vvs_manual": 42.0,
                "apv": 55.0,
                "d0_3_engaged_views": 120,
                "views": {"YouTube": 120},
            }
            for i in range(2)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "COLLECTING")
        self.assertEqual(f["episodes_n"], 2)

    def test_02_collecting_when_retention_missing_no_fabrication(self) -> None:
        eps = _core_controls() + [
            {
                "episode_id": f"frl_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL {i}",
                "format_id": "frame_receipt_ledger",
                "views": {"YouTube": 8000},
            }
            for i in range(5)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "COLLECTING")
        self.assertIsNone(f["metrics"]["median_vvs"])
        self.assertEqual(f["metrics"]["vvs_source"], "unavailable")
        self.assertIn("apv", f["missing_fields"])

    def test_03_gate1_kill_short_and_length_adjusted_long(self) -> None:
        # 30-42s: VvS 55% (<58%) and APV 68% (<70%) -> KILL
        eps_short = _core_controls() + [
            {
                "episode_id": f"frl_s_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL S {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 36,
                "vvs_manual": 55.0,
                "apv": 68.0,
                "views": {"YouTube": 25000},
            }
            for i in range(5)
        ]
        res_short = sg.evaluate_sprint(_make_base_payload(episodes=eps_short))
        f_short = next(x for x in res_short["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f_short["state"], "KILL")

        # 45-58s: VvS 55% (<58%) and APV 60% (<62%) -> KILL; APV 65% (>=62%) -> REVISE_ONCE
        eps_long_kill = _core_controls() + [
            {
                "episode_id": f"frl_lk_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL LK {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 50,
                "engaged_rate": 55.0,
                "apv": 60.0,
                "views": {"YouTube": 3000},
            }
            for i in range(5)
        ]
        res_lk = sg.evaluate_sprint(_make_base_payload(episodes=eps_long_kill))
        f_lk = next(x for x in res_lk["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f_lk["state"], "KILL")
        self.assertEqual(f_lk["metrics"]["vvs_source"], "yt_tail_engaged_rate_proxy")

        eps_long_revise = _core_controls() + [
            {
                "episode_id": f"frl_lr_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL LR {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 50,
                "engaged_rate": 55.0,
                "apv": 65.0,
                "views": {"YouTube": 3000},
            }
            for i in range(5)
        ]
        res_lr = sg.evaluate_sprint(_make_base_payload(episodes=eps_long_revise))
        f_lr = next(x for x in res_lr["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f_lr["state"], "REVISE_ONCE")

    def test_04_gate1_revise_once_midband_and_lagging_apv(self) -> None:
        # VvS 67% (>=65%) but APV 71% (< channel median 74%) -> REVISE_ONCE
        eps = _core_controls() + [
            {
                "episode_id": f"frl_rev_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL Rev {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 38,
                "vvs_manual": 67.0,
                "apv": 71.0,
                "views": {"YouTube": 4000},
            }
            for i in range(5)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "REVISE_ONCE")

    def test_05_gate1_advance_retention_only_ignores_low_raw_views(self) -> None:
        eps = _core_controls() + [
            {
                "episode_id": f"frl_adv_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL Adv {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 37,
                "vvs_manual": 68.0,
                "apv": 77.0,
                "views": {"YouTube": 150},
            }
            for i in range(5)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "ADVANCE_TO_GATE2")

    def test_06_gate2_promote_with_consistency(self) -> None:
        eps = _core_controls() + [
            {
                "episode_id": f"frl_pro_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL Pro {i}",
                "format_id": "frame_receipt_ledger",
                "slot": "11 AM",
                "topic_category": "sports_controversy",
                "trend_tier": "evergreen",
                "duration_s": 37,
                "vvs_manual": 69.0,
                "apv": 78.0,
                "d0_3_engaged_views": 5400,  # 1.35x control
                "tail_ratio_d4_14": 0.16,
                "yt_search_pct": 10.0,
                "shares_per_1k": 3.0,
                "subs_per_1k": 1.3,
                "views": {"YouTube": 5800},
            }
            for i in range(10)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "PROMOTE")
        self.assertEqual(f["control_quality"], "matched")
        self.assertTrue(f["consistency"]["consistency_passed"])

    def test_07_gate2_pause_for_tail_nostalgia_dna(self) -> None:
        eps = _core_controls() + [
            {
                "episode_id": f"sptm_{i}",
                "channel": "AiDiariesDaily",
                "title": f"Sticker Price {i}",
                "format_id": "sticker_price_time_machine",
                "slot": "11 AM",
                "topic_category": "sports_controversy",
                "trend_tier": "evergreen",
                "duration_s": 39,
                "vvs_manual": 68.0,
                "apv": 77.0,
                "d0_3_engaged_views": 4000,  # 1.00x flat burst in [0.70, 1.24]
                "tail_ratio_d4_14": 0.14,
                "yt_search_pct": 11.0,
                "shares_per_1k": 2.0,
                "subs_per_1k": 1.0,
                "views": {"YouTube": 4000},
            }
            for i in range(10)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "sticker_price_time_machine")
        self.assertEqual(f["state"], "PAUSE_FOR_TAIL")

    def test_08_gate2_kill_including_consistency_blocked_lottery_trap(self) -> None:
        # 2 lottery breakouts at 40,000 (10x) + 8 flops at 1,200 (0.3x), high tail/search on average?
        # Even if tail hits 0.22 across episodes, median rel = 0.3x & pct_beating = 20% -> BLOCKED by consistency!
        lottery_eps = []
        for i in range(10):
            is_lottery = i < 2
            lottery_eps.append(
                {
                    "episode_id": f"frl_lot_{i}",
                    "channel": "AiDiariesDaily",
                    "title": f"Lottery {i}",
                    "format_id": "frame_receipt_ledger",
                    "slot": "11 AM",
                    "topic_category": "sports_controversy",
                    "trend_tier": "evergreen",
                    "duration_s": 38,
                    "vvs_manual": 67.0,
                    "apv": 76.0,
                    "d0_3_engaged_views": 40000 if is_lottery else 1200,
                    "tail_ratio_d4_14": 0.25,
                    "yt_search_pct": 8.0,
                    "shares_per_1k": 2.0,
                    "subs_per_1k": 1.0,
                    "views": {"YouTube": 40000 if is_lottery else 1200},
                }
            )
        res = sg.evaluate_sprint(_make_base_payload(episodes=_core_controls() + lottery_eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "KILL")
        self.assertTrue(f["consistency_blocked_promotion"])
        self.assertFalse(f["consistency"]["consistency_passed"])
        self.assertEqual(f["viral_ceiling"]["breakout_count_5x"], 2)
        self.assertEqual(f["viral_ceiling"]["max_multiple_vs_control"], 10.0)

        # Standard Gate 2 kill when neither criteria nor pause-for-tail passes
        std_fail = [
            {
                "episode_id": f"frl_fail_{i}",
                "channel": "AiDiariesDaily",
                "title": f"Fail {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 38,
                "vvs_manual": 67.0,
                "apv": 76.0,
                "d0_3_engaged_views": 2200,  # 0.55x control
                "tail_ratio_d4_14": 0.08,
                "yt_search_pct": 4.0,
                "shares_per_1k": 1.0,
                "subs_per_1k": 0.5,
                "views": {"YouTube": 2200},
            }
            for i in range(10)
        ]
        res_fail = sg.evaluate_sprint(_make_base_payload(episodes=_core_controls() + std_fail))
        f_fail = next(x for x in res_fail["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f_fail["state"], "KILL")
        self.assertEqual(f_fail["control_quality"], "channel_median_fallback")

    def test_09_gate3_core_pivot(self) -> None:
        eps = _core_controls(mature=True) + [
            {
                "episode_id": f"frl_m_{i}",
                "channel": "AiDiariesDaily",
                "title": f"Mature {i}",
                "format_id": "frame_receipt_ledger",
                "slot": "11 AM",
                "topic_category": "sports_controversy",
                "trend_tier": "evergreen",
                "duration_s": 38,
                "vvs_manual": 70.0,
                "apv": 79.0,
                "d0_3_engaged_views": 5600,
                "tail_ratio_d4_14": 0.24,
                "yt_search_pct": 16.0,
                "shares_per_1k": 4.5,
                "subs_per_1k": 1.5,
                "mature_30d": True,
                "d0_30_engaged_views": 7000,  # 1.40x core (5000) >= 1.30x
                "d15_30_tail_views": 650,     # 1.30x core (500) >= 1.00x
                "views": {"YouTube": 7000},
            }
            for i in range(20)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        f = next(x for x in res["format_decisions"] if x["format_id"] == "frame_receipt_ledger")
        self.assertEqual(f["state"], "CORE_PIVOT")
        self.assertEqual(f["mature_30d_n"], 20)

    def test_10_gc_gh_locked_until_ep20_then_unlocks(self) -> None:
        # Locked when gc=3, gh=5
        eps = [
            {"episode_id": "gh01", "channel": "GoldenHourRewindDaily", "title": "GH1", "format_id": "still_photo_time_capsule", "views": {"YouTube": 500}},
        ]
        res_locked = sg.evaluate_sprint(_make_base_payload(gc_eps=3, gh_eps=5, episodes=eps))
        self.assertEqual(res_locked["channels"]["TheGroupChatReplay"]["lab_status"], "LAB_LOCKED_STANDARD_FIRST_20")
        self.assertEqual(res_locked["channels"]["TheGroupChatReplay"]["episodes_remaining"], 17)
        self.assertEqual(res_locked["channels"]["GoldenHourRewindDaily"]["lab_status"], "LAB_LOCKED_STANDARD_FIRST_20")
        self.assertEqual(res_locked["channels"]["GoldenHourRewindDaily"]["episodes_remaining"], 15)
        gh_fmt = next(x for x in res_locked["format_decisions"] if x["format_id"] == "still_photo_time_capsule")
        self.assertEqual(gh_fmt["state"], "LAB_LOCKED_STANDARD_FIRST_20")
        self.assertEqual(gh_fmt["substate"], "PARKED_UNTIL_GH_EP20")

        # Unlocks at gh=20
        res_open = sg.evaluate_sprint(_make_base_payload(gc_eps=20, gh_eps=20, episodes=eps))
        self.assertEqual(res_open["channels"]["TheGroupChatReplay"]["lab_status"], "LAB_OPEN")
        self.assertEqual(res_open["channels"]["GoldenHourRewindDaily"]["lab_status"], "LAB_OPEN")
        gh_fmt_open = next(x for x in res_open["format_decisions"] if x["format_id"] == "still_photo_time_capsule")
        self.assertEqual(gh_fmt_open["state"], "COLLECTING")

    def test_11_master_fixture_warnings_overflow_pairs_queues_and_thompson(self) -> None:
        fixture_path = ANALYTICS_DIR / "fixtures" / "synthetic_sprint_fixture.json"
        data = sg.load_real_inputs(None, None, fixture_path, None, None, None)
        res = sg.evaluate_sprint(data)

        warning_codes = {w["code"] for w in res["warnings"]}
        self.assertIn("active_pilot_overflow", warning_codes)
        self.assertIn("unknown_format_id", warning_codes)
        frozen = [f for f in res["format_decisions"] if f.get("frozen_by_overflow")]
        self.assertEqual(len(frozen), 1)
        self.assertEqual(frozen[0]["format_id"], "two_eras_same_play")

        # Paired sibling test check
        self.assertEqual(res["paired_siblings"]["status"], "evaluated")
        self.assertEqual(res["paired_siblings"]["pairs_count"], 1)
        self.assertEqual(res["paired_siblings"]["pairs"][0]["pair_id"], "pair_101")

        # Breakout, flop, and 3x/7d cause alert
        self.assertTrue(any(b["episode_id"] == "syn_core_04" for b in res["queues"]["breakout_queue"]))
        self.assertTrue(any(al["cause"] == "hook" and al["count_in_7d"] >= 3 for al in res["queues"]["repeated_flop_cause_alerts"]))

        # Thompson ineligible before Jan 20, 2027
        self.assertFalse(res["thompson_sampling"]["thompson_eligible"])
        self.assertFalse(res["thompson_sampling"]["date_condition"]["met"])

    def test_12_channel_mismatch_and_3pm_protection_warnings(self) -> None:
        eps = _core_controls() + [
            {
                "episode_id": "bad_ch",
                "channel": "AiDiariesDaily",
                "title": "Wrong Channel",
                "format_id": "still_photo_time_capsule",
                "slot": "3 PM",
                "views": {"YouTube": 1000},
            }
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        codes = {w["code"] for w in res["warnings"]}
        self.assertIn("format_channel_mismatch", codes)
        self.assertIn("protected_slot_3pm_cannibalization", codes)

    def test_13_thompson_gate_date_and_sample_size(self) -> None:
        # 20 core + 20 frame_receipt_ledger on AiDiariesDaily
        eps = _core_controls(n=20) + [
            {
                "episode_id": f"frl_t_{i}",
                "channel": "AiDiariesDaily",
                "title": f"FRL {i}",
                "format_id": "frame_receipt_ledger",
                "duration_s": 38,
                "vvs_manual": 70.0,
                "apv": 78.0,
                "d0_3_engaged_views": 5500,
                "views": {"YouTube": 5500},
            }
            for i in range(20)
        ]
        # Before Jan 20, 2027 -> False
        r_early = sg.evaluate_sprint(_make_base_payload(as_of="2027-01-19", episodes=eps))
        self.assertFalse(r_early["thompson_sampling"]["thompson_eligible"])
        self.assertTrue(r_early["thompson_sampling"]["sample_size_condition"]["met"])

        # After Jan 20, 2027 with 20+ eps -> True
        r_ok = sg.evaluate_sprint(_make_base_payload(as_of="2027-01-20", episodes=eps))
        self.assertTrue(r_ok["thompson_sampling"]["thompson_eligible"])

        # After Jan 20, 2027 with only 19 pilot eps -> False
        r_short = sg.evaluate_sprint(_make_base_payload(as_of="2027-01-20", episodes=eps[:-1]))
        self.assertFalse(r_short["thompson_sampling"]["thompson_eligible"])
        self.assertFalse(r_short["thompson_sampling"]["sample_size_condition"]["met"])

    def test_14_determinism_byte_identical(self) -> None:
        fixture_path = ANALYTICS_DIR / "fixtures" / "synthetic_sprint_fixture.json"
        with tempfile.TemporaryDirectory() as tmp:
            p1 = Path(tmp) / "out1.json"
            p2 = Path(tmp) / "out2.json"
            m1 = Path(tmp) / "out1.md"
            m2 = Path(tmp) / "out2.md"
            sg.main(["--scorecard-json", str(fixture_path), "--out-json", str(p1), "--out-md", str(m1)])
            sg.main(["--scorecard-json", str(fixture_path), "--out-json", str(p2), "--out-md", str(m2)])
            self.assertEqual(p1.read_bytes(), p2.read_bytes())
            self.assertEqual(m1.read_bytes(), m2.read_bytes())


    def test_15_denominator_guard_suppresses_infant_channel_queues(self) -> None:
        # GH-like: 5 eps, median 1 view, none age-confirmed -> no queues fire.
        eps = [
            {"episode_id": f"gh0{i}", "channel": "GoldenHourRewindDaily", "title": f"GH {i}",
             "format_id": "core", "views": {"YouTube": v}}
            for i, v in enumerate([0, 0, 1, 495, 970], start=1)
        ]
        res = sg.evaluate_sprint(_make_base_payload(episodes=eps))
        self.assertEqual(res["queues"]["breakout_queue"], [])
        self.assertEqual(res["queues"]["flop_queue"], [])
        sup = res["queues"]["denominator_guard_suppressed"]
        self.assertTrue(any(s["channel"] == "GoldenHourRewindDaily" for s in sup))
        med = res["queues"]["platform_medians"]["GoldenHourRewindDaily::YouTube"]
        self.assertFalse(med["denominator_guard"]["met"])
        self.assertIsNone(med["median_views"])
        # Same shape but 5 age-confirmed >=12h denominator eps -> guard met, breakout fires.
        eps2 = [
            {"episode_id": f"gh1{i}", "channel": "GoldenHourRewindDaily", "title": f"GH old {i}",
             "format_id": "core", "published_at": "2026-12-27T06:00:00-05:00",
             "views": {"YouTube": v}}
            for i, v in enumerate([100, 100, 100, 100, 100, 900], start=1)
        ]
        res2 = sg.evaluate_sprint(_make_base_payload(episodes=eps2))
        self.assertTrue(any(b["views"] == 900 for b in res2["queues"]["breakout_queue"]))

def write_summary_results(out_path: Path) -> bool:
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestSequentialSprintGates)
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)

    # Also capture explicit state firing proof from fixture + targeted checks
    fixture_path = ANALYTICS_DIR / "fixtures" / "synthetic_sprint_fixture.json"
    fixture_data = sg.load_real_inputs(None, None, fixture_path, None, None, None)
    fixture_eval = sg.evaluate_sprint(fixture_data)

    summary = {
        "synthetic": True,
        "tests_run": result.testsRun,
        "failures": len(result.failures),
        "errors": len(result.errors),
        "passed": result.wasSuccessful(),
        "fixture_run_states": {
            "channels": {
                ch: {
                    "lab_status": info["lab_status"],
                    "episodes_remaining": info["episodes_remaining"],
                    "headline_state": info["headline_state"],
                }
                for ch, info in fixture_eval["channels"].items()
            },
            "warnings": [w["code"] for w in fixture_eval["warnings"]],
            "paired_siblings_status": fixture_eval["paired_siblings"]["status"],
            "thompson_eligible": fixture_eval["thompson_sampling"]["thompson_eligible"],
            "repeated_flop_cause_alerts": [
                a["cause"] for a in fixture_eval["queues"]["repeated_flop_cause_alerts"]
            ],
        },
    }
    out_path.write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return result.wasSuccessful()





if __name__ == "__main__":
    out_file = ANALYTICS_DIR / "fixtures" / "synthetic_test_results.json"
    ok = write_summary_results(out_file)
    raise SystemExit(0 if ok else 1)
