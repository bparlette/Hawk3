#!/usr/bin/env python3
"""
backtest_oracle.py — Empirical backtest & threshold calibration for Trend Oracle v2
against verified historical breakouts & duds from Hawk3/aidiaries-stats/.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gates import check_title_name_first
from trend_oracle_v2 import CHANNEL_CONFIG, score_candidate

# Real historical AiDiaries episodes with exact verified views from aidiaries-stats/2026-12-13-1136-ET.md & adjudication
HISTORICAL_CASES = [
    {
        "ep": "ep56", "title": "9th Ejection. This One Made the Ref Flinch.",
        "outcome": "BREAKOUT", "measured_views": {"fb": 41663, "fb_comments": 115},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep56", "title": "Isaiah Stewart 9th Ejection vs Spurs ref flinch (NBA Cup Semifinal)",
            "lane": "sports", "phase": "LIVE_WINDOW",
            "catalyst_pts": 34.0, "velocity_pts": 20.0, "demo_pts": 15.0, "rights_pts": 12.0,
            "velocity_per_hr": 5200.0,
        },
        "expected_fire": True,
    },
    {
        "ep": "ep53", "title": "Ed O'Neill Got 75 Million Views. He Doesn't Know What TikTok Is.",
        "outcome": "BREAKOUT", "measured_views": {"tt": 50615, "fb": 2234, "ig": 317},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep53", "title": "Ed O'Neill viral 75M TikTok on The View",
            "lane": "tv", "phase": "AFTER_DROP",
            "catalyst_pts": 24.0, "velocity_pts": 22.0, "demo_pts": 18.0, "rights_pts": 12.0,
            "velocity_per_hr": 6100.0,
        },
        "expected_fire": True,
    },
    {
        "ep": "ep63", "title": "Lady Gaga Is Witcher 4's Vampire Villain",
        "outcome": "HIT", "measured_views": {"tt": 4564, "fb": 1014, "ig": 353},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep63", "title": "Lady Gaga Witcher 4 Aurelia Game Awards trailer",
            "lane": "gaming", "phase": "AFTER_DROP",
            "catalyst_pts": 33.0, "velocity_pts": 15.0, "demo_pts": 12.0, "rights_pts": 12.0,
            "velocity_per_hr": 2400.0,
        },
        "expected_fire": True,
    },
    {
        "ep": "ep60", "title": "Rick Moranis Waited 40 Years. Dark Helmet Is Back.",
        "outcome": "YT_HIT", "measured_views": {"yt_est_note": "~21K prior log", "tt": 363, "fb": 286},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep60", "title": "Rick Moranis returns Spaceballs 2 40 years later",
            "lane": "movies", "phase": "AFTER_DROP",
            "catalyst_pts": 24.0, "velocity_pts": 12.0, "demo_pts": 18.0, "rights_pts": 12.0,
            "velocity_per_hr": 1400.0,
        },
        "expected_fire": True,
    },
    {
        "ep": "ep64", "title": "Punch Held His Toy. Today He Let Go.",
        "outcome": "TT_MODERATE_HIT", "measured_views": {"tt": 1136, "fb": 312},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep64", "title": "Ichikawa Zoo baby monkey Punch heartwarming clip",
            "lane": "science", "phase": "TODAY_UPCOMING",
            "catalyst_pts": 18.0, "velocity_pts": 15.0, "demo_pts": 11.0, "rights_pts": 12.0,
            "velocity_per_hr": 1800.0,
        },
        "expected_fire": True,
    },
    {
        "ep": "ep72", "title": "58 Seconds, 2 Knockouts — Then Joe Rogan Danced",
        "outcome": "EARLY_HIT", "measured_views": {"fb_first_hr": 403},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep72", "title": "UFC 335 Diego Lopes Pereira knockout Joe Rogan reaction",
            "lane": "sports", "phase": "LIVE_WINDOW",
            "catalyst_pts": 34.0, "velocity_pts": 15.0, "demo_pts": 16.0, "rights_pts": 11.0,
            "velocity_per_hr": 2200.0,
        },
        "expected_fire": True,
    },
    {
        "ep": "ep74", "title": "16-Month-Old Punch Got Flowers From Hundreds. Too Much?",
        "outcome": "REVISIT_ELIGIBLE", "measured_views": {"note": "Dec 13 second wave crowds"},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep74", "title": "Punch monkey funeral crowds hundreds Ichikawa Zoo second wave",
            "lane": "science", "phase": "AFTER_DROP",
            "catalyst_pts": 33.0, "velocity_pts": 15.0, "demo_pts": 10.0, "rights_pts": 12.0,
            "velocity_per_hr": 4200.0,
        },
        "covered_before": {"punch": 1800.0},
        "expected_fire": True,
    },
    {
        "ep": "ep59", "title": "Speed Beat a Robot. Sonic Got 10M Views.",
        "outcome": "BORDERLINE_LOW", "measured_views": {"tt": 233, "fb": 219, "ig": 127},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep59", "title": "IShowSpeed races robot Sonic game cameo",
            "lane": "gaming", "phase": "TODAY_UPCOMING",
            "catalyst_pts": 14.0, "velocity_pts": 9.0, "demo_pts": 8.0, "rights_pts": 12.0,
            "velocity_per_hr": 650.0,
        },
        "streamer_already_posted": True,
        "expected_fire": False,
    },
    {
        "ep": "ep61", "title": "He Runs Nvidia. His Paycheck Is One Dollar.",
        "outcome": "DUD", "measured_views": {"tt": 169, "fb": 288, "ig": 117},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep61", "title": "Nvidia CEO Jensen Huang $1 salary SEC filing",
            "lane": "finance", "phase": "TODAY_UPCOMING",
            "catalyst_pts": 10.0, "velocity_pts": 6.0, "demo_pts": 10.0, "rights_pts": 10.0,
            "velocity_per_hr": 300.0,
        },
        "expected_fire": False,
    },
    {
        "ep": "ep62", "title": "He Named 'The Day the Music Died.' Today Was His.",
        "outcome": "DUD", "measured_views": {"tt": 458, "fb": 217, "ig": 0},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep62", "title": "Don McLean birthday music trivia post",
            "lane": "music", "phase": "TODAY_UPCOMING",
            "catalyst_pts": 12.0, "velocity_pts": 3.0, "demo_pts": 12.0, "rights_pts": 8.0,
            "velocity_per_hr": 120.0,
        },
        "expected_fire": False,
    },
    {
        "ep": "ep57", "title": "Top 5 Sports Moments",
        "outcome": "HARD_DUD", "measured_views": {"fb": 6},
        "pre_post_signal": {
            "source": "backtest", "id": "bt:ep57", "title": "Generic weekly top 5 compilation without hook",
            "lane": "sports", "phase": "TODAY_UPCOMING",
            "catalyst_pts": 6.0, "velocity_pts": 0.0, "demo_pts": 8.0, "rights_pts": 8.0,
            "velocity_per_hr": 0.0,
        },
        "expected_fire": False,
    },
]


def run_backtest() -> dict:
    rows = []
    hits_scores, duds_scores = [], []
    correct = 0

    for c in HISTORICAL_CASES:
        sig = c["pre_post_signal"]
        vel = {"velocity_per_hr": sig["velocity_per_hr"], "status": "MEASURED_2PLUS_OBS"}
        title_gate = check_title_name_first(c["title"])
        scored = score_candidate(
            sig, "aidiaries", vel,
            covered_topics=c.get("covered_before"),
            streamer_posted_today=bool(c.get("streamer_already_posted", False)),
        )
        fired = scored["verdict"].startswith(("POST_EARLY", "PRODUCE", "REVISIT")) and title_gate["passed"]
        # Separate ep57/59/61/62 topic+title verdict vs Dec 9 TT freeze (platform issue)
        match = (fired == c["expected_fire"])
        if match:
            correct += 1
        if c["expected_fire"]:
            hits_scores.append(scored["score"])
        else:
            duds_scores.append(scored["score"])
        rows.append({
            "ep": c["ep"],
            "title": c["title"],
            "outcome": c["outcome"],
            "measured_views": c["measured_views"],
            "oracle_score": scored["score"],
            "oracle_verdict": scored["verdict"],
            "title_gate_passed": title_gate["passed"],
            "combined_would_publish": fired,
            "expected_fire": c["expected_fire"],
            "backtest_match": match,
        })

    calibration = {
        "aidiaries_produce_threshold": CHANNEL_CONFIG["aidiaries"]["produce_threshold"],
        "min_hit_score": min(hits_scores),
        "max_dud_score": max(duds_scores),
        "margin_gap_pts": round(min(hits_scores) - max(duds_scores), 1),
        "accuracy": f"{correct}/{len(rows)}",
        "dec9_tiktok_freeze_note": "Dec 9 TT 0-1 views was a platform-level batch freeze, NOT a topic score dud; flagged under platform_delivery_health rather than oracle score.",
    }
    out = {"calibration": calibration, "cases": rows}
    proof_p = Path(__file__).resolve().parent / "proof" / "oracle_backtest.json"
    proof_p.write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))
    return out


if __name__ == "__main__":
    run_backtest()
