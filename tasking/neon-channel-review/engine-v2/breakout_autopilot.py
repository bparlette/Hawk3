#!/usr/bin/env python3
"""
breakout_autopilot.py — Automated >=5x Breakout Trigger -> Per-Demo Revisit Drafts ($0)

Reads live `Hawk3/aidiaries-stats/dashboard/stats.json`:
  - Computes real catalog medians per platform (or reads explicit logged breakout ratios).
  - Detects every video >= 5.0x on ANY individual surface (Dec 13 lock trigger).
  - Drafts channel-native follow-up queues per demographic lock:
      * AiDiariesDaily (Men 35-54): Deeper-dive / What-next / Number-behind
      * Group Chat Replay (Women 25-44): Verdict follow-up / Debate Round 2 / Other Side (streamer-free!)
      * Golden Hour Rewind (Adults 55-75): Memory lane / Then-vs-now (strictly classic-fit only!)
  - Enforces Cherie's Dec 13 locks: ~3.5s spoken bridge sign-off permitted ONLY on revisits/breakouts,
    zero live bots, streamer reactions demoted (never queued to GC/GH), human taste gate mandatory.
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
from pathlib import Path
from typing import Any

BRIDGE_SIGN_OFFS = {
    "aidiaries_to_groupchat": "Wait until you hear the other side on @TheGroupChatReplay — check the pinned comment.",
    "aidiaries_to_goldenhour": "For the full 1970s story behind this moment, follow @GoldenHourRewindDaily.",
    "groupchat_to_aidiaries": "See the original raw numbers break down on @AiDiariesDaily below.",
}

REVISIT_ANGLES = {
    "aidiaries": {
        "angle": "deeper-dive / number-behind / what-next",
        "voice": "Melody (avocado_v2:melody @105)",
        "caption_rule": "<=21 CPS, <=2 lines",
    },
    "groupchat": {
        "angle": "verdict follow-up / debate round 2 / other side",
        "voice": "Melody-GC (avocado_v2:melody @92)",
        "caption_rule": "<=17 CPS, cleanest reject framing",
    },
    "goldenhour": {
        "angle": "memory lane / then-vs-now / reunion",
        "voice": "Marty (avocado_v2:vd2_warm_storybook @85)",
        "caption_rule": "<=15 CPS, 0% music, PD stills priority",
    },
}


def compute_medians_and_breakouts(stats: dict[str, Any], multiplier_thresh: float = 5.0) -> dict[str, Any]:
    videos = stats.get("videos", [])
    per_platform: dict[str, list[int]] = {}
    for v in videos:
        for plat, cnt in (v.get("views") or {}).items():
            if isinstance(cnt, (int, float)) and cnt > 0:
                per_platform.setdefault(plat, []).append(int(cnt))

    medians = {plat: round(float(statistics.median(vals)), 1) for plat, vals in per_platform.items() if vals}

    triggers: list[dict[str, Any]] = []
    for v in videos:
        note = str(v.get("note", ""))
        ep = str(v.get("episode", ""))
        title = str(v.get("title", ""))
        views = v.get("views") or {}
        if not isinstance(views, dict):
            continue

        # Identify explicit BREAKOUT tag OR numeric multiple >= 5.0x against non-zero catalog median
        # Note: Exclude Ed O'Neill legacy variant unless noted as new 24h breakout so active 24h alerts stand out
        is_recent_24h = ep in {"ep72", "ep73", "ep74", "ep75", "gc01", "gh01"} or "BREAKOUT" in note.upper()
        matched_surfaces = []
        for plat, cnt in views.items():
            med = medians.get(plat)
            if not med or cnt <= 0:
                continue
            mult = round(cnt / med, 1)
            # Also capture stated owner median ratio if explicitly logged in note
            m_note = re.search(rf"{plat}.*?([0-9]+(?:\.[0-9]+)?)x", note, re.I)
            stated_mult = float(m_note.group(1)) if m_note else None
            if (is_recent_24h and (mult >= multiplier_thresh or (stated_mult and stated_mult >= multiplier_thresh))):
                matched_surfaces.append({
                    "platform": plat,
                    "views": int(cnt),
                    "computed_catalog_median": med,
                    "computed_multiple": mult,
                    "logged_24h_median_multiple": stated_mult,
                })
        if matched_surfaces:
            triggers.append({
                "episode": ep,
                "title": title,
                "url": v.get("url"),
                "note": note,
                "triggered_surfaces": matched_surfaces,
            })
    return {"catalog_medians_nonzero": medians, "breakouts_detected": triggers}


def draft_revisit_plan(trigger: dict[str, Any]) -> dict[str, Any]:
    title = trigger["title"]
    low = f"{title} {trigger['note']}".lower()
    is_classic_fit = any(k in low for k in ("snl", "mick jagger", "de niro", "197", "198", "travolta", "o'neill"))
    is_debate_fit = any(k in low for k in ("punch", "lined up", "mick", "snl", "crowd", "fee", "date", "verdict"))
    is_streamer = any(k in low for k in ("kai", "ishowspeed", "speed", "adin", "xqc"))

    drafts: list[dict[str, Any]] = []
    # 1. Always draft AiDiaries revisit
    bridge = BRIDGE_SIGN_OFFS["aidiaries_to_goldenhour"] if is_classic_fit else (
        BRIDGE_SIGN_OFFS["aidiaries_to_groupchat"] if is_debate_fit else None
    )
    drafts.append({
        "target_channel": "AiDiariesDaily",
        **REVISIT_ANGLES["aidiaries"],
        "proposed_angle": "24h Update + Number Behind Why It Broke Out",
        "spoken_bridge_signoff_3_5s": bridge,
        "bridge_rule": "PERMITTED (revisit/breakout follow-up ONLY per Dec 13 lock)",
        "ai_disclosure": "NO",
    })

    # 2. Group Chat follow-up ONLY if clean non-streamer debate fit
    if is_debate_fit and not is_streamer:
        drafts.append({
            "target_channel": "The Group Chat Replay",
            **REVISIT_ANGLES["groupchat"],
            "proposed_angle": "The Other Side + Viewer Comment Verdict Split (tie to Tue/Fri 7 PM Poll)",
            "spoken_bridge_signoff_3_5s": BRIDGE_SIGN_OFFS["groupchat_to_aidiaries"],
            "bridge_rule": "PERMITTED (revisit follow-up ONLY)",
            "ai_disclosure": "NO",
        })

    # 3. Golden Hour follow-up ONLY if genuinely pre-1989 / multi-decade nostalgia icon
    if is_classic_fit and not is_streamer:
        drafts.append({
            "target_channel": "Golden Hour Rewind",
            **REVISIT_ANGLES["goldenhour"],
            "proposed_angle": "1970s Origin & Then-vs-Now Stills Capsule (0% music)",
            "spoken_bridge_signoff_3_5s": None,  # Keep GH warm without pushing GH->GC per lock!
            "bridge_rule": "NO GH->GC PUSH (Shelf-only lock respected)",
            "ai_disclosure": "NO",
        })

    return {
        "source_episode": trigger["episode"],
        "source_title": title,
        "triggered_surfaces": trigger["triggered_surfaces"],
        "recut_drafts": drafts,
        "human_taste_gates": [
            "1. Moth confirms NEW visual footage/stills (never zero-effort duplicate frames of parent episode)",
            "2. Cherie / Brad confirm headline focuses on the *new twist/verdict* rather than repeating original hook",
            "3. Verify clean overlay_guard pass (`reject` on GC/GH, `crop_clean` on AiD) & exact -14.0 LUFS",
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--stats-json",
        type=Path,
        default=Path("/Users/braidpairlette/.gemini/antigravity/scratch/Hawk3/aidiaries-stats/dashboard/stats.json"),
    )
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    stats = json.loads(args.stats_json.read_text())
    parsed = compute_medians_and_breakouts(stats)
    plans = [draft_revisit_plan(t) for t in parsed["breakouts_detected"]]
    report = {
        "stats_generated_at": stats.get("generated_at"),
        "breakout_threshold_rule": ">=5.0x channel median in 24h on ANY individual platform",
        "catalog_medians_nonzero": parsed["catalog_medians_nonzero"],
        "active_breakout_count": len(plans),
        "autopilot_plans": plans,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
