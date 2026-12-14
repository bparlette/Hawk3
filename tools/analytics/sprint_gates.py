#!/usr/bin/env python3
"""Sequential Sprint Gate State Machine (stdlib-only, $0, deterministic).

Implements the approved Sequential Sprint experiment rules:
- Fixed 11 AM ET Lab slot on AiDiariesDaily; 3 PM ET nostalgia anchor protected.
- Group Chat & Golden Hour locked to 100% standard formula for first 20 episodes
  (LAB_LOCKED_STANDARD_FIRST_20), then 11 AM sequential Lab.
- Strict format_id allowlist with explicit warnings on unknown or mismatched IDs.
- One active ungraduated pilot per channel at a time (active_pilot_overflow guard).
- Episode-count gates (no calendar verdicts, no 2-video raw-view kills):
  Gate 1 (ep 5 retention-only), Gate 2 (ep 10-12 graduation), Gate 3 (ep 20+ 30d+).
- Matched controls with honest fallback labeling (matched vs channel_median_fallback).
- Separate Consistency vs Viral Ceiling scores (promotion requires Consistency).
- Paired sibling format evaluation via pair_id.
- Thompson Sampling eligibility lock (date >= 2027-01-20 AND >= 20 eps/surviving arm).
- Median-only Breakout (>= 5x) and Flop (< 0.5x) queues with 3-in-7d cause clustering.

All outputs are recommendation-only and never fabricate missing metrics.
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import glob
import hashlib
import json
import math
import os
import re
import statistics
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple


SCHEMA_VERSION = "sprint_gates.v1"

CHANNELS: Dict[str, Dict[str, Any]] = {
    "AiDiariesDaily": {
        "handle": "@AiDiariesDaily",
        "demographic": "Men 35-54",
        "lock_first_n_episodes": 0,
        "lab_slot": "11 AM ET",
    },
    "TheGroupChatReplay": {
        "handle": "@TheGroupChatReplay",
        "demographic": "Women 25-44",
        "lock_first_n_episodes": 20,
        "lab_slot": "11 AM ET (opens after ep20)",
    },
    "GoldenHourRewindDaily": {
        "handle": "@GoldenHourRewindDaily",
        "demographic": "Adults 55-75",
        "lock_first_n_episodes": 20,
        "lab_slot": "11 AM ET (opens after ep20)",
    },
}

SLOT_MAP: Dict[str, Dict[str, Any]] = {
    "6 AM": {
        "role": "core_viral_exploit",
        "protected": False,
        "override": "breakout_follow_up_and_sibling_first",
    },
    "11 AM": {
        "role": "lab_sprint_slot",
        "protected": False,
        "quality_over_slot": "skip_rather_than_ship_filler",
        "override": "breakout_follow_up",
    },
    "3 PM": {
        "role": "compounding_nostalgia_anchor",
        "protected": True,
        "note": "Lab never cannibalizes 3 PM",
    },
    "7 PM": {
        "role": "core_viral_exploit",
        "protected": False,
        "override": "breakout_follow_up_and_sibling_first",
    },
}

APPROVED_FORMATS: Dict[str, Dict[str, Any]] = {
    "core": {
        "label": "Standard Replica Core",
        "is_pilot": False,
        "allowed_channels": [
            "AiDiariesDaily",
            "GoldenHourRewindDaily",
            "TheGroupChatReplay",
        ],
        "nostalgia_search_dna": False,
        "parked_until_gh_ep20": False,
    },
    "frame_receipt_ledger": {
        "label": "Frame-by-Frame Receipt Ledger",
        "is_pilot": True,
        "allowed_channels": ["AiDiariesDaily"],
        "nostalgia_search_dna": False,
        "parked_until_gh_ep20": False,
    },
    "two_eras_same_play": {
        "label": "Two Eras, Same Play",
        "is_pilot": True,
        "allowed_channels": ["AiDiariesDaily", "GoldenHourRewindDaily"],
        "nostalgia_search_dna": True,
        "parked_until_gh_ep20": False,
    },
    "sticker_price_time_machine": {
        "label": "Sticker-Price Time Machine",
        "is_pilot": True,
        "allowed_channels": ["AiDiariesDaily"],
        "nostalgia_search_dna": True,
        "parked_until_gh_ep20": False,
    },
    "still_photo_time_capsule": {
        "label": "Still-Photo Time Capsule",
        "is_pilot": True,
        "allowed_channels": ["GoldenHourRewindDaily"],
        "nostalgia_search_dna": True,
        "parked_until_gh_ep20": True,
    },
}

THOMPSON_UNLOCK_DATE = dt.date(2027, 1, 20)
THOMPSON_MIN_EPISODES_PER_ARM = 20
FLOP_CAUSES = (
    "hook",
    "moment",
    "timing-peaked",
    "demo-mismatch",
    "packaging",
    "distribution-block",
    "unknown",
)

# Gate thresholds (verbatim from Sequential Sprint spec)
GATE1_MIN_EPISODES = 5
GATE2_MIN_EPISODES = 10
GATE2_MAX_EPISODES = 12
GATE3_MIN_MATURE_30D = 20

GATE1_VVS_KILL = 58.0
GATE1_VVS_ADVANCE = 65.0
APV_SHORT_MAX_DURATION_S = 43.5
APV_SHORT_KILL = 70.0
APV_SHORT_DEFAULT_ADVANCE = 75.0
APV_LONG_KILL = 62.0
APV_LONG_DEFAULT_ADVANCE = 68.0

GATE2_BURST_RATIO_PROMOTE = 1.25
GATE2_BURST_FLAT_MIN = 0.70
GATE2_BURST_FLAT_MAX = 1.24
GATE2_TAIL_RATIO_MIN = 0.20
GATE2_YT_SEARCH_PCT_MIN = 15.0
GATE2_SHARES_PER_1K_MIN = 4.0

GATE3_D0_30_RATIO_MIN = 1.30
GATE3_D0_30_RATIO_RANGE_NOTE = "1.30x-1.50x range; threshold set at 1.30x"

BREAKOUT_MULTIPLE = 5.0
FLOP_MULTIPLE = 0.5
FRESH_EPISODE_WATCH_HOURS = 12.0
# Denominator guard (Cherie Dec 14): breakout/flop medians require >=5
# age-confirmed (>=12h, published_at known) episodes per channel/platform.
# Prevents infant-channel medians like 1 view firing 495x/970x 'breakouts'.
QUEUE_MIN_DENOMINATOR_EPS = 5
QUEUE_MIN_AGE_HOURS = 12.0


def _median(values: Iterable[float]) -> Optional[float]:
    clean = [float(v) for v in values if v is not None and not math.isnan(float(v))]
    if not clean:
        return None
    return round(float(statistics.median(clean)), 4)


def _mean(values: Iterable[float]) -> Optional[float]:
    clean = [float(v) for v in values if v is not None and not math.isnan(float(v))]
    if not clean:
        return None
    return round(float(statistics.fmean(clean)), 4)


def _iqr(values: List[float]) -> Optional[float]:
    clean = sorted(float(v) for v in values if v is not None and not math.isnan(float(v)))
    n = len(clean)
    if n < 2:
        return 0.0 if n == 1 else None
    mid = n // 2
    lower = clean[:mid]
    upper = clean[mid:] if n % 2 == 0 else clean[mid + 1 :]
    q1 = statistics.median(lower)
    q3 = statistics.median(upper)
    return round(float(q3 - q1), 4)


def _mad(values: List[float]) -> Optional[float]:
    clean = [float(v) for v in values if v is not None and not math.isnan(float(v))]
    if not clean:
        return None
    med = statistics.median(clean)
    devs = [abs(v - med) for v in clean]
    return round(float(statistics.median(devs)), 4)


def _parse_iso_dt(raw: Optional[str]) -> Optional[dt.datetime]:
    if not raw or not isinstance(raw, str):
        return None
    text = raw.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = dt.datetime.fromisoformat(text)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed
    except ValueError:
        try:
            d = dt.date.fromisoformat(text[:10])
            return dt.datetime(d.year, d.month, d.day, tzinfo=dt.timezone.utc)
        except ValueError:
            return None


def _parse_as_of_date(raw: Optional[str]) -> Optional[dt.date]:
    if not raw or not isinstance(raw, str):
        return None
    parsed = _parse_iso_dt(raw)
    if parsed is not None:
        return parsed.date()
    try:
        return dt.date.fromisoformat(raw[:10])
    except ValueError:
        return None


def _infer_channel(ep_id: Optional[str], title: Optional[str] = None, explicit: Optional[str] = None) -> str:
    if explicit:
        norm = explicit.strip()
        aliases = {
            "aidiariesdaily": "AiDiariesDaily",
            "@aidiariesdaily": "AiDiariesDaily",
            "aid": "AiDiariesDaily",
            "thegroupchatreplay": "TheGroupChatReplay",
            "@thegroupchatreplay": "TheGroupChatReplay",
            "group chat": "TheGroupChatReplay",
            "gc": "TheGroupChatReplay",
            "goldenhourrewinddaily": "GoldenHourRewindDaily",
            "@goldenhourrewinddaily": "GoldenHourRewindDaily",
            "golden hour": "GoldenHourRewindDaily",
            "gh": "GoldenHourRewindDaily",
        }
        if norm in CHANNELS:
            return norm
        lowered = norm.lower()
        if lowered in aliases:
            return aliases[lowered]
    eid = (ep_id or "").strip().lower()
    if re.match(r"^gc\d+", eid):
        return "TheGroupChatReplay"
    if re.match(r"^gh\d+", eid):
        return "GoldenHourRewindDaily"
    if title and title.lower().startswith("group chat "):
        return "TheGroupChatReplay"
    return "AiDiariesDaily"


def _normalize_slot(raw: Optional[str]) -> Optional[str]:
    if not raw or not isinstance(raw, str):
        return None
    text = raw.strip().upper().replace("ET", "").strip()
    mapping = {
        "6AM": "6 AM",
        "6 AM": "6 AM",
        "06:00": "6 AM",
        "6:00 AM": "6 AM",
        "11AM": "11 AM",
        "11 AM": "11 AM",
        "11:00": "11 AM",
        "11:00 AM": "11 AM",
        "3PM": "3 PM",
        "3 PM": "3 PM",
        "15:00": "3 PM",
        "3:00 PM": "3 PM",
        "7PM": "7 PM",
        "7 PM": "7 PM",
        "19:00": "7 PM",
        "7:00 PM": "7 PM",
    }
    return mapping.get(text, raw.strip())


def _is_long_form(ep_id: str, title: str, row: Optional[Dict[str, Any]] = None) -> bool:
    if row and row.get("is_short") is False:
        return True
    eid = (ep_id or "").strip().lower()
    tl = (title or "").strip().lower()
    return eid.startswith("recap") or "(long-form)" in tl or "long-form" in tl


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _extract_pct(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    if isinstance(val, bool):
        return None
    v = float(val)
    if 0.0 < v <= 1.0:
        return round(v * 100.0, 4)
    return round(v, 4)


def _extract_ratio(val: Any) -> Optional[float]:
    if val is None or val == "":
        return None
    if isinstance(val, bool):
        return None
    v = float(val)
    if v > 1.5 and v <= 100.0:
        # Handle percentage inputs like 22.0 meaning 0.22 tail ratio cleanly
        return round(v / 100.0, 4)
    return round(v, 4)


def load_real_inputs(
    stats_path: Optional[Path],
    owner_insights_dir: Optional[Path],
    scorecard_path: Optional[Path],
    tail_math_path: Optional[Path],
    yt_tail_path: Optional[Path],
    as_of_override: Optional[str],
) -> Dict[str, Any]:
    """Load real-repo inputs or synthetic fixture JSON in one normalized shape."""
    if scorecard_path and scorecard_path.exists():
        if scorecard_path.suffix.lower() == ".json":
            with scorecard_path.open("r", encoding="utf-8") as fh:
                sc_data = json.load(fh)
            if isinstance(sc_data, dict) and "episodes" in sc_data and "channels" in sc_data:
                # Full scorecard/fixture schema
                as_of = as_of_override or sc_data.get("as_of") or "unknown"
                return {
                    "mode": "synthetic_fixture" if sc_data.get("synthetic") else "scorecard_json",
                    "synthetic": bool(sc_data.get("synthetic", False)),
                    "as_of": as_of,
                    "channels_meta": sc_data.get("channels", {}),
                    "episodes": sc_data.get("episodes", []),
                    "excluded_non_shorts": sc_data.get("excluded_non_shorts", []),
                    "data_quality_flags": list(sc_data.get("data_quality_flags", [])),
                    "inputs_meta": [
                        {
                            "path": str(scorecard_path),
                            "sha256": _sha256_file(scorecard_path),
                            "kind": "scorecard_json",
                        }
                    ],
                }

    inputs_meta: List[Dict[str, Any]] = []
    data_quality_flags: List[Dict[str, Any]] = []
    episodes_by_key: Dict[str, Dict[str, Any]] = {}
    excluded_non_shorts: List[Dict[str, Any]] = []
    channels_meta: Dict[str, Dict[str, Any]] = {
        ch: {"published_episodes": 0, "handle": cfg["handle"]}
        for ch, cfg in CHANNELS.items()
    }
    as_of = as_of_override

    stats_data: Dict[str, Any] = {}
    if stats_path and stats_path.exists():
        with stats_path.open("r", encoding="utf-8") as fh:
            stats_data = json.load(fh)
        inputs_meta.append(
            {
                "path": str(stats_path),
                "sha256": _sha256_file(stats_path),
                "kind": "stats_json",
                "generated_at": stats_data.get("generated_at"),
                "video_count": len(stats_data.get("videos", [])),
            }
        )
        if not as_of:
            as_of = stats_data.get("generated_at")

        for acc in stats_data.get("accounts", []):
            plat = acc.get("platform")
            if plat == "YouTube":
                channels_meta["AiDiariesDaily"]["published_episodes"] = max(
                    channels_meta["AiDiariesDaily"]["published_episodes"],
                    int(acc.get("videos") or 0),
                )
            elif plat == "Group Chat":
                channels_meta["TheGroupChatReplay"]["published_episodes"] = max(
                    channels_meta["TheGroupChatReplay"]["published_episodes"],
                    int(acc.get("videos") or 0),
                )
            elif plat == "Golden Hour":
                channels_meta["GoldenHourRewindDaily"]["published_episodes"] = max(
                    channels_meta["GoldenHourRewindDaily"]["published_episodes"],
                    int(acc.get("videos") or 0),
                )

        for idx, vid in enumerate(stats_data.get("videos", [])):
            ep_raw = str(vid.get("episode") or "").strip()
            title = str(vid.get("title") or "").strip()
            channel = _infer_channel(ep_raw, title)
            if _is_long_form(ep_raw, title, vid):
                excluded_non_shorts.append(
                    {
                        "episode_id": ep_raw or f"row_{idx}",
                        "channel": channel,
                        "title": title,
                        "reason": "long_form_excluded_from_shorts_baselines",
                        "views": dict(vid.get("views") or {}),
                    }
                )
                continue

            if ep_raw and ep_raw != "—":
                key = f"{channel}::{ep_raw}"
            else:
                slug = re.sub(r"[^a-z0-9]+", "_", title.lower()).strip("_") or f"row_{idx}"
                key = f"{channel}::unnumbered_{slug}"

            views_map = {k: v for k, v in (vid.get("views") or {}).items() if v is not None}
            note_lower = str(vid.get("note") or "").lower()
            is_fresh_unconfirmed = (
                "age unconfirmed" in note_lower
                or "ages unconfirmed" in note_lower
                or "just posted" in note_lower
                or (vid.get("url") is None and all(v == 0 for v in views_map.values()) if views_map else False)
            )
            episodes_by_key[key] = {
                "episode_id": ep_raw if (ep_raw and ep_raw != "—") else f"unnumbered:{title}",
                "channel": channel,
                "title": title,
                "url": vid.get("url"),
                "format_id": vid.get("format_id"),
                "pair_id": vid.get("pair_id"),
                "slot": _normalize_slot(vid.get("slot")),
                "topic_category": vid.get("topic_category"),
                "trend_tier": vid.get("trend_tier"),
                "published_at": vid.get("published_at"),
                "age_unconfirmed": is_fresh_unconfirmed,
                "views": views_map,
                "duration_s": vid.get("duration_s"),
                "vvs_manual": vid.get("vvs_manual"),
                "engaged_rate": vid.get("engaged_rate"),
                "apv": vid.get("apv"),
                "d0_3_engaged_views": vid.get("d0_3_engaged_views"),
                "d0_3_views": vid.get("d0_3_views"),
                "tail_ratio_d4_14": vid.get("tail_ratio_d4_14"),
                "yt_search_pct": vid.get("yt_search_pct"),
                "shares_per_1k": vid.get("shares_per_1k"),
                "subs_per_1k": vid.get("subs_per_1k"),
                "mature_30d": bool(vid.get("mature_30d", False)),
                "d0_30_engaged_views": vid.get("d0_30_engaged_views"),
                "d15_30_tail_views": vid.get("d15_30_tail_views"),
                "flop_cause": vid.get("flop_cause"),
                "nostalgia_search_dna": bool(vid.get("nostalgia_search_dna", False)),
                "sources": ["stats.json"],
            }

    # Owner-insights ingestion + collision / staleness detection
    oi_files: List[Path] = []
    if owner_insights_dir and owner_insights_dir.exists():
        for p in sorted(owner_insights_dir.glob("*.json")):
            if p.name == "TEMPLATE.json" or p.name.endswith("TEMPLATE.json"):
                continue
            oi_files.append(p)

    oi_timestamps: List[dt.datetime] = []
    stats_ep56_titles = {
        ep["title"].lower(): ep["title"]
        for ep in episodes_by_key.values()
        if ep["episode_id"].lower() == "ep56"
    }
    collision_seen = False
    tiktok_undercount_seen = False

    latest_oi: Optional[Dict[str, Any]] = None
    for p in oi_files:
        with p.open("r", encoding="utf-8") as fh:
            oi = json.load(fh)
        ts = _parse_iso_dt(oi.get("generated_at"))
        if ts:
            oi_timestamps.append(ts)
        inputs_meta.append(
            {
                "path": str(p),
                "sha256": _sha256_file(p),
                "kind": "owner_insights_snapshot",
                "generated_at": oi.get("generated_at"),
            }
        )
        latest_oi = oi
        if not as_of:
            as_of = oi.get("generated_at")

    if oi_timestamps:
        span_hours = round((max(oi_timestamps) - min(oi_timestamps)).total_seconds() / 3600.0, 2)
        if span_hours < 24.0 * 7.0:
            data_quality_flags.append(
                {
                    "code": "history_span_short",
                    "severity": "info",
                    "earliest_snapshot": min(oi_timestamps).isoformat(),
                    "latest_snapshot": max(oi_timestamps).isoformat(),
                    "span_hours": span_hours,
                    "baselines_status": "collecting",
                    "note": "Owner-insights snapshot history is under 7 days; 24h/7d/14d baselines remain collecting.",
                }
            )

    if latest_oi:
        # Check TikTok staleness / undercount vs public stats.json
        tt_block = latest_oi.get("tiktok") or {}
        tt_rows = tt_block.get("videos") or []
        for row in tt_rows:
            ep_tag = str(row.get("episode") or "")
            label = str(row.get("label") or "")
            views = row.get("views")
            if ("ed o'neill" in ep_tag.lower() or "ed o'neill" in label.lower()) and views is not None:
                stats_ed = next(
                    (
                        ep
                        for ep in episodes_by_key.values()
                        if ep["title"].lower() == "ed o'neill"
                    ),
                    None,
                )
                pub_tt = (stats_ed or {}).get("views", {}).get("TikTok")
                if pub_tt is not None and int(views) < int(pub_tt) and not tiktok_undercount_seen:
                    tiktok_undercount_seen = True
                    data_quality_flags.append(
                        {
                            "code": "tiktok_owner_insights_undercount",
                            "severity": "warning",
                            "episode_label": ep_tag,
                            "owner_insights_views": int(views),
                            "public_grid_views": int(pub_tt),
                            "owner_metrics_collected_at": tt_block.get("metrics_collected_at"),
                            "action": "treat_owner_insights_tiktok_as_floor_preserve_public_count",
                        }
                    )

        # Merge owner-insights non-colliding episode platform metrics into episodes_by_key
        platform_rows = [
            ("Facebook", (latest_oi.get("facebook") or {}).get("reels") or []),
            ("Instagram", (latest_oi.get("instagram") or {}).get("reels") or []),
            ("Threads", (latest_oi.get("threads") or {}).get("posts_views") or []),
            ("TikTok", (latest_oi.get("tiktok") or {}).get("videos") or []),
        ]
        for plat_name, rows in platform_rows:
            for row in rows:
                ep_raw = str(row.get("episode") or "").strip()
                label = str(row.get("label") or "").strip()
                plat_label = str(row.get("platform") or "").lower()
                if not ep_raw:
                    continue
                # Extract base episode code like ep75, gc02, gh01
                m = re.match(r"^(ep\d+|gc\d+|gh\d+)\b", ep_raw.lower())
                if not m:
                    continue
                base_ep = m.group(1)
                # Determine channel from owner-insights platform label or episode prefix
                if "group chat" in plat_label or base_ep.startswith("gc"):
                    ch = "TheGroupChatReplay"
                elif "golden hour" in plat_label or base_ep.startswith("gh"):
                    ch = "GoldenHourRewindDaily"
                else:
                    ch = "AiDiariesDaily"

                # Preserve ep56 collision honestly: do not merge owner-insights ep56 ("9th Ejection") into stats.json ep56 ("Ed O'Neill")
                if base_ep == "ep56" and "ed o'neill" in stats_ep56_titles and "ejection" in label.lower():
                    if not collision_seen:
                        collision_seen = True
                        data_quality_flags.append(
                            {
                                "code": "episode_id_collision",
                                "severity": "warning",
                                "episode_id": "ep56",
                                "stats_title": stats_ep56_titles["ed o'neill"],
                                "owner_insights_label": label,
                                "action": "not_merged_kept_separate",
                            }
                        )
                    continue

                # Skip duplicate copy tags when merging primary episode counts
                if "dup" in ep_raw.lower() or "duplicate" in label.lower() or "es " in ep_raw.lower():
                    continue

                key = f"{ch}::{base_ep}"
                if key in episodes_by_key and row.get("views") is not None:
                    val = int(row["views"])
                    existing = episodes_by_key[key]["views"].get(plat_name)
                    # Preserve higher non-stale public count if owner TikTok is stale/lower
                    if plat_name == "TikTok" and existing is not None and existing > val:
                        continue
                    episodes_by_key[key]["views"][plat_name] = val
                    if "owner-insights" not in episodes_by_key[key]["sources"]:
                        episodes_by_key[key]["sources"].append("owner-insights")

                # Propagate optional sprint schema fields if logged in owner-insights
                if key in episodes_by_key:
                    for opt_k in (
                        "format_id",
                        "pair_id",
                        "slot",
                        "topic_category",
                        "trend_tier",
                        "published_at",
                        "flop_cause",
                        "vvs_manual",
                    ):
                        if row.get(opt_k) is not None and episodes_by_key[key].get(opt_k) is None:
                            val = _normalize_slot(row[opt_k]) if opt_k == "slot" else row[opt_k]
                            episodes_by_key[key][opt_k] = val

    # Optional external scorecard.json (CSV or scorecard_5p.json)
    if scorecard_path and scorecard_path.exists():
        if scorecard_path.suffix.lower() == ".csv":
            with scorecard_path.open("r", encoding="utf-8", newline="") as fh:
                reader = csv.DictReader(fh)
                sc_rows = list(reader)
            inputs_meta.append(
                {
                    "path": str(scorecard_path),
                    "sha256": _sha256_file(scorecard_path),
                    "kind": "scorecard_csv",
                    "rows": len(sc_rows),
                }
            )
            for row in sc_rows:
                ep_id = str(row.get("episode_id") or "").strip()
                title = str(row.get("title") or "").strip()
                if not ep_id:
                    continue
                if _is_long_form(ep_id, title):
                    continue
                ch = _infer_channel(ep_id, title, row.get("channel"))
                key = f"{ch}::{ep_id}"
                if key not in episodes_by_key:
                    views = {}
                    for plat in ("YouTube", "Facebook", "Instagram", "Threads", "TikTok"):
                        if row.get(plat) not in (None, "", "null", "None"):
                            views[plat] = int(float(row[plat]))
                    episodes_by_key[key] = {
                        "episode_id": ep_id,
                        "channel": ch,
                        "title": title,
                        "url": None,
                        "format_id": row.get("format_id") or None,
                        "pair_id": row.get("pair_id") or None,
                        "slot": _normalize_slot(row.get("slot")),
                        "topic_category": row.get("topic_category") or None,
                        "trend_tier": row.get("trend_tier") or None,
                        "published_at": row.get("published_at") or None,
                        "age_unconfirmed": False,
                        "views": views,
                        "duration_s": float(row["duration_s"]) if row.get("duration_s") not in (None, "") else None,
                        "vvs_manual": _extract_pct(row.get("vvs_manual")),
                        "engaged_rate": _extract_pct(row.get("engaged_rate")),
                        "apv": _extract_pct(row.get("apv")),
                        "d0_3_engaged_views": None,
                        "d0_3_views": None,
                        "tail_ratio_d4_14": None,
                        "yt_search_pct": None,
                        "shares_per_1k": None,
                        "subs_per_1k": None,
                        "mature_30d": False,
                        "d0_30_engaged_views": None,
                        "d15_30_tail_views": None,
                        "flop_cause": row.get("flop_cause") or None,
                        "nostalgia_search_dna": False,
                        "sources": ["scorecard_csv"],
                    }
        elif scorecard_path.suffix.lower() == ".json":
            with scorecard_path.open("r", encoding="utf-8") as fh:
                sc = json.load(fh)
            inputs_meta.append(
                {
                    "path": str(scorecard_path),
                    "sha256": _sha256_file(scorecard_path),
                    "kind": "scorecard_json",
                }
            )
            sc_rows = sc if isinstance(sc, list) else (sc.get("episodes") or sc.get("rows") or [])
            for row in sc_rows:
                ep_id = str(row.get("episode_id") or "").strip()
                title = str(row.get("title") or "").strip()
                if not ep_id or _is_long_form(ep_id, title, row):
                    continue
                ch = _infer_channel(ep_id, title, row.get("channel"))
                key = f"{ch}::{ep_id}"
                target = episodes_by_key.get(key)
                if target is None:
                    episodes_by_key[key] = dict(row, channel=ch, sources=["scorecard_json"])
                else:
                    for k, v in row.items():
                        if v is not None and target.get(k) is None:
                            target[k] = v

    # Optional tail_math.json overlay
    if tail_math_path and tail_math_path.exists():
        with tail_math_path.open("r", encoding="utf-8") as fh:
            tm = json.load(fh)
        inputs_meta.append(
            {
                "path": str(tail_math_path),
                "sha256": _sha256_file(tail_math_path),
                "kind": "tail_math_json",
            }
        )
        tm_eps = tm.get("episodes", tm if isinstance(tm, dict) else {})
        if isinstance(tm_eps, list):
            tm_map = {str(r.get("episode_id")): r for r in tm_eps if r.get("episode_id")}
        elif isinstance(tm_eps, dict):
            tm_map = tm_eps
        else:
            tm_map = {}
        for ep in episodes_by_key.values():
            row = tm_map.get(ep["episode_id"])
            if not isinstance(row, dict):
                continue
            for field in ("d0_3_views", "d0_3_engaged_views", "tail_ratio_d4_14", "d0_30_engaged_views", "d15_30_tail_views"):
                if row.get(field) is not None:
                    ep[field] = row[field]
            if row.get("mature_30d") is not None:
                ep["mature_30d"] = bool(row["mature_30d"])
    else:
        data_quality_flags.append(
            {
                "code": "tail_math_absent",
                "severity": "info",
                "note": "No tail_math JSON supplied; D0-3/D4-14/D15-30 tail fields remain null unless supplied per episode.",
            }
        )

    # Optional yt_tail_analytics.py overlay (OAuth retention/search/shares)
    if yt_tail_path and yt_tail_path.exists():
        with yt_tail_path.open("r", encoding="utf-8") as fh:
            yt = json.load(fh)
        inputs_meta.append(
            {
                "path": str(yt_tail_path),
                "sha256": _sha256_file(yt_tail_path),
                "kind": "yt_tail_json",
            }
        )
        yt_eps = yt.get("episodes", yt if isinstance(yt, dict) else {})
        if isinstance(yt_eps, list):
            yt_map = {str(r.get("episode_id")): r for r in yt_eps if r.get("episode_id")}
        elif isinstance(yt_eps, dict):
            yt_map = yt_eps
        else:
            yt_map = {}
        for ep in episodes_by_key.values():
            row = yt_map.get(ep["episode_id"])
            if not isinstance(row, dict):
                continue
            for field in (
                "engaged_rate",
                "apv",
                "duration_s",
                "d0_3_engaged_views",
                "yt_search_pct",
                "shares_per_1k",
                "subs_per_1k",
                "d0_30_engaged_views",
                "d15_30_tail_views",
            ):
                if row.get(field) is not None:
                    ep[field] = row[field]
            if row.get("mature_30d") is not None:
                ep["mature_30d"] = bool(row["mature_30d"])
    else:
        data_quality_flags.append(
            {
                "code": "yt_tail_oauth_unavailable",
                "severity": "info",
                "note": "No yt_tail OAuth output supplied (blocked/unauthenticated); engaged_rate/APV/YT_SEARCH/shares remain collecting.",
            }
        )

    # Recompute channel episode counts cleanly
    episodes = sorted(episodes_by_key.values(), key=lambda x: (x["channel"], x["episode_id"], x.get("title", "")))
    for ch in CHANNELS:
        ch_count = sum(1 for ep in episodes if ep["channel"] == ch)
        channels_meta[ch]["published_episodes"] = max(channels_meta[ch]["published_episodes"], ch_count)

    # Flag schema gaps on real data honestly
    has_format_tags = any(ep.get("format_id") is not None for ep in episodes)
    if not has_format_tags:
        data_quality_flags.append(
            {
                "code": "format_id_missing_upstream",
                "severity": "info",
                "note": "Upstream stats.json / owner-insights do not yet carry format_id tags; pilot formats remain COLLECTING.",
            }
        )
    has_pair_tags = any(ep.get("pair_id") is not None for ep in episodes)
    if not has_pair_tags:
        data_quality_flags.append(
            {
                "code": "pair_id_missing_upstream",
                "severity": "info",
                "note": "No pair_id sibling tags present in current inputs; paired sibling analysis reports gap.",
            }
        )

    return {
        "mode": "real_or_combined",
        "synthetic": False,
        "as_of": as_of or "unknown",
        "channels_meta": channels_meta,
        "episodes": episodes,
        "excluded_non_shorts": excluded_non_shorts,
        "data_quality_flags": data_quality_flags,
        "inputs_meta": inputs_meta,
    }


def _episode_primary_metric(ep: Dict[str, Any]) -> Tuple[Optional[float], str]:
    if ep.get("d0_3_engaged_views") is not None:
        return float(ep["d0_3_engaged_views"]), "d0_3_engaged_views"
    if ep.get("d0_3_views") is not None:
        return float(ep["d0_3_views"]), "d0_3_views"
    views = ep.get("views") or {}
    if views.get("YouTube") is not None:
        return float(views["YouTube"]), "YouTube"
    if views:
        numeric = [float(v) for v in views.values() if v is not None]
        if numeric:
            return float(sum(numeric)), "known_total_views"
    return None, "unavailable"


def _resolve_episode_vvs(ep: Dict[str, Any]) -> Tuple[Optional[float], str]:
    vvs_m = _extract_pct(ep.get("vvs_manual"))
    if vvs_m is not None:
        return vvs_m, "manual_studio_vvs"
    er = _extract_pct(ep.get("engaged_rate"))
    if er is not None:
        return er, "yt_tail_engaged_rate_proxy"
    return None, "unavailable"


def _compute_matched_controls(
    pilot_eps: List[Dict[str, Any]],
    core_eps: List[Dict[str, Any]],
    prefer_30d: bool = False,
) -> Dict[str, Any]:
    """Compare pilot episodes against matched same-channel core controls."""
    ratios: List[float] = []
    d0_3_ratios: List[float] = []
    d0_30_ratios: List[float] = []
    d15_30_ratios: List[float] = []
    matched_count = 0
    fallback_count = 0
    unavailable_count = 0
    metrics_used: set[str] = set()

    # Pre-index core episodes with primary metric
    core_pool = []
    for cep in core_eps:
        val, metric_name = _episode_primary_metric(cep)
        if val is not None and val > 0:
            core_pool.append((cep, val, metric_name))

    all_core_median = _median([v for _, v, _ in core_pool])

    for pep in pilot_eps:
        pval, pmetric = _episode_primary_metric(pep)
        if pval is None:
            unavailable_count += 1
            continue
        metrics_used.add(pmetric)

        # Match same-channel core episodes on available (slot, topic_category, trend_tier)
        match_keys = [
            k
            for k in ("slot", "topic_category", "trend_tier")
            if pep.get(k) is not None
        ]
        matched_vals: List[float] = []
        if match_keys:
            for cep, cval, cmetric in core_pool:
                if cmetric != pmetric and not ({cmetric, pmetric} <= {"d0_3_engaged_views", "d0_3_views"}):
                    continue
                if all(cep.get(k) == pep.get(k) for k in match_keys):
                    matched_vals.append(cval)

        if matched_vals:
            baseline = float(statistics.median(matched_vals))
            matched_count += 1
        elif all_core_median and all_core_median > 0:
            # Restrict fallback to same metric if possible
            same_metric_core = [cval for _, cval, cmetric in core_pool if cmetric == pmetric]
            if same_metric_core:
                baseline = float(statistics.median(same_metric_core))
            else:
                baseline = all_core_median
            fallback_count += 1
        else:
            unavailable_count += 1
            continue

        if baseline > 0:
            ratios.append(pval / baseline)

        # Strict D0-3 ratio for Gate 2 criterion (a)
        p_d03 = pep.get("d0_3_engaged_views")
        if p_d03 is None:
            p_d03 = pep.get("d0_3_views")
        if p_d03 is not None:
            c_d03_matched = [
                float(c.get("d0_3_engaged_views") if c.get("d0_3_engaged_views") is not None else c.get("d0_3_views"))
                for c, _, _ in core_pool
                if (c.get("d0_3_engaged_views") is not None or c.get("d0_3_views") is not None)
                and match_keys
                and all(c.get(k) == pep.get(k) for k in match_keys)
            ]
            c_d03_all = [
                float(c.get("d0_3_engaged_views") if c.get("d0_3_engaged_views") is not None else c.get("d0_3_views"))
                for c, _, _ in core_pool
                if (c.get("d0_3_engaged_views") is not None or c.get("d0_3_views") is not None)
            ]
            c_base = _median(c_d03_matched) or _median(c_d03_all)
            if c_base and c_base > 0:
                d0_3_ratios.append(float(p_d03) / c_base)

        # Gate 3 30d ratios when mature_30d
        if prefer_30d and pep.get("mature_30d"):
            p30 = pep.get("d0_30_engaged_views")
            p15 = pep.get("d15_30_tail_views")
            c30_list = [
                float(c["d0_30_engaged_views"])
                for c, _, _ in core_pool
                if c.get("mature_30d") and c.get("d0_30_engaged_views") is not None
            ]
            c15_list = [
                float(c["d15_30_tail_views"])
                for c, _, _ in core_pool
                if c.get("mature_30d") and c.get("d15_30_tail_views") is not None
            ]
            c30_base = _median(c30_list)
            c15_base = _median(c15_list)
            if p30 is not None and c30_base and c30_base > 0:
                d0_30_ratios.append(float(p30) / c30_base)
            if p15 is not None and c15_base and c15_base > 0:
                d15_30_ratios.append(float(p15) / c15_base)

    if matched_count > 0 and fallback_count == 0:
        quality = "matched"
    elif matched_count > 0 and fallback_count > 0:
        quality = "mixed_matched_and_fallback"
    elif fallback_count > 0:
        quality = "channel_median_fallback"
    else:
        quality = "unavailable"

    med_rel = _median(ratios)
    pct_beating = (
        round(100.0 * sum(1 for r in ratios if r >= 1.0) / len(ratios), 2)
        if ratios
        else None
    )
    iqr_rel = _iqr(ratios)
    mad_rel = _mad(ratios)
    winsor_mean: Optional[float] = None
    if ratios and med_rel is not None:
        cap = 3.0 * max(med_rel, 0.0)
        winsor_vals = [min(r, cap) for r in ratios] if cap > 0 else ratios
        winsor_mean = _mean(winsor_vals)

    consistency_passed: Optional[bool] = None
    if med_rel is not None and pct_beating is not None:
        consistency_passed = bool(med_rel >= 1.0 and pct_beating >= 50.0)

    breakout_5x = sum(1 for r in ratios if r >= BREAKOUT_MULTIPLE)
    viral_ceiling = {
        "breakout_count_5x": breakout_5x,
        "breakout_rate_5x_pct": round(100.0 * breakout_5x / len(ratios), 2) if ratios else None,
        "max_multiple_vs_control": round(max(ratios), 4) if ratios else None,
        "promotes_format": False,
        "note": "upside_only_never_promotes_alone",
    }
    consistency = {
        "median_relative_vs_control": med_rel,
        "pct_beating_control": pct_beating,
        "iqr_relative": iqr_rel,
        "mad_relative": mad_rel,
        "winsorized_mean_relative": winsor_mean,
        "consistency_passed": consistency_passed,
        "episodes_compared": len(ratios),
    }

    return {
        "control_quality": quality,
        "matched_episodes": matched_count,
        "fallback_episodes": fallback_count,
        "unavailable_episodes": unavailable_count,
        "comparison_metrics_used": sorted(metrics_used),
        "consistency": consistency,
        "viral_ceiling": viral_ceiling,
        "median_d0_3_relative": _median(d0_3_ratios),
        "median_d0_30_relative": _median(d0_30_ratios),
        "median_d15_30_tail_relative": _median(d15_30_ratios),
    }


def _evaluate_pilot_format(
    channel: str,
    format_id: str,
    eps: List[Dict[str, Any]],
    core_eps: List[Dict[str, Any]],
    channel_locked: bool,
    episodes_remaining: int,
    channel_median_apv: Optional[float],
    baseline_subs_per_1k: Optional[float],
    warnings: List[Dict[str, Any]],
) -> Dict[str, Any]:
    fmt_meta = APPROVED_FORMATS.get(format_id)
    n = len(eps)
    mature_30d_eps = [e for e in eps if e.get("mature_30d")]
    mature_30d_count = len(mature_30d_eps)

    # Check approved allowlist & channel rules
    if fmt_meta is None:
        warnings.append(
            {
                "code": "unknown_format_id",
                "severity": "warning",
                "channel": channel,
                "format_id": format_id,
                "episode_ids": sorted(e["episode_id"] for e in eps),
                "note": "Unapproved/invented format_id rejected by Sprint allowlist.",
            }
        )
        return {
            "channel": channel,
            "format_id": format_id,
            "approved": False,
            "is_pilot": False,
            "state": "UNAPPROVED_FORMAT_WARNING",
            "episodes_n": n,
            "mature_30d_n": mature_30d_count,
            "reason": f"unknown format_id '{format_id}' is banned by the approved Sprint slate (n={n} episodes).",
            "frozen_by_overflow": False,
        }

    if channel not in fmt_meta["allowed_channels"]:
        warnings.append(
            {
                "code": "format_channel_mismatch",
                "severity": "warning",
                "channel": channel,
                "format_id": format_id,
                "allowed_channels": fmt_meta["allowed_channels"],
                "episode_ids": sorted(e["episode_id"] for e in eps),
                "note": f"Format '{format_id}' is restricted to {fmt_meta['allowed_channels']}.",
            }
        )

    # Check protected 3 PM nostalgia anchor violation
    slot_3pm_violations = [
        e["episode_id"]
        for e in eps
        if fmt_meta["is_pilot"] and _normalize_slot(e.get("slot")) == "3 PM"
    ]
    if slot_3pm_violations:
        warnings.append(
            {
                "code": "protected_slot_3pm_cannibalization",
                "severity": "warning",
                "channel": channel,
                "format_id": format_id,
                "episode_ids": sorted(slot_3pm_violations),
                "note": "3 PM ET nostalgia anchor is protected; Lab formats must run in fixed 11 AM ET slot.",
            }
        )

    # Core format stays LEGACY_CORE
    if format_id == "core":
        vvs_vals = [v for v, _ in (_resolve_episode_vvs(e) for e in eps) if v is not None]
        apv_vals = [_extract_pct(e.get("apv")) for e in eps if _extract_pct(e.get("apv")) is not None]
        return {
            "channel": channel,
            "format_id": "core",
            "approved": True,
            "is_pilot": False,
            "state": "LEGACY_CORE",
            "episodes_n": n,
            "mature_30d_n": mature_30d_count,
            "median_vvs": _median(vvs_vals),
            "median_apv": _median(apv_vals),
            "reason": f"Standard replica core baseline ({n} episodes on {channel}).",
            "frozen_by_overflow": False,
        }

    # Standard-first-20 lock for Group Chat & Golden Hour
    if channel_locked:
        substate = "PARKED_UNTIL_GH_EP20" if fmt_meta.get("parked_until_gh_ep20") else None
        return {
            "channel": channel,
            "format_id": format_id,
            "approved": True,
            "is_pilot": True,
            "state": "LAB_LOCKED_STANDARD_FIRST_20",
            "substate": substate,
            "episodes_n": n,
            "mature_30d_n": mature_30d_count,
            "episodes_remaining_to_unlock": episodes_remaining,
            "reason": (
                f"{channel} has {20 - episodes_remaining}/20 standard episodes published; "
                f"Lab locked until ep20 ({episodes_remaining} episodes remaining)."
            ),
            "frozen_by_overflow": False,
        }

    # Resolve VvS & APV & duration
    vvs_pairs = [_resolve_episode_vvs(e) for e in eps]
    vvs_vals = [v for v, _ in vvs_pairs if v is not None]
    vvs_sources = {src for v, src in vvs_pairs if v is not None}
    if not vvs_sources:
        vvs_source = "unavailable"
    elif len(vvs_sources) == 1:
        vvs_source = next(iter(vvs_sources))
    else:
        vvs_source = "mixed"

    apv_vals = [a for a in (_extract_pct(e.get("apv")) for e in eps) if a is not None]
    dur_vals = [float(e["duration_s"]) for e in eps if e.get("duration_s") is not None]
    median_vvs = _median(vvs_vals)
    median_apv = _median(apv_vals)
    median_dur = _median(dur_vals)

    duration_missing = median_dur is None
    if median_dur is None or median_dur <= APV_SHORT_MAX_DURATION_S:
        length_bucket = "30-42s"
        apv_kill_floor = APV_SHORT_KILL
        apv_default_adv = APV_SHORT_DEFAULT_ADVANCE
    else:
        length_bucket = "45-58s"
        apv_kill_floor = APV_LONG_KILL
        apv_default_adv = APV_LONG_DEFAULT_ADVANCE

    if channel_median_apv is not None:
        apv_advance_floor = round(float(channel_median_apv), 4)
        apv_bar_source = "channel_median_apv"
    else:
        apv_advance_floor = apv_default_adv
        apv_bar_source = "length_bucket_default"

    controls = _compute_matched_controls(eps, core_eps, prefer_30d=(mature_30d_count >= GATE3_MIN_MATURE_30D))

    # Gate 2 metric medians
    tail_vals = [r for r in (_extract_ratio(e.get("tail_ratio_d4_14")) for e in eps) if r is not None]
    search_vals = [s for s in (_extract_pct(e.get("yt_search_pct")) for e in eps) if s is not None]
    shares_vals = [float(e["shares_per_1k"]) for e in eps if e.get("shares_per_1k") is not None]
    subs_vals = [float(e["subs_per_1k"]) for e in eps if e.get("subs_per_1k") is not None]

    median_tail = _median(tail_vals)
    median_search = _median(search_vals)
    median_shares = _median(shares_vals)
    median_subs = _median(subs_vals)
    is_nostalgia = bool(fmt_meta["nostalgia_search_dna"]) or any(
        bool(e.get("nostalgia_search_dna")) for e in eps
    )

    missing_fields: List[str] = []
    if median_vvs is None:
        missing_fields.append("vvs_manual_or_engaged_rate")
    if median_apv is None:
        missing_fields.append("apv")
    if duration_missing:
        missing_fields.append("duration_s (defaulted_to_30_42s_bar)")

    base_record: Dict[str, Any] = {
        "channel": channel,
        "format_id": format_id,
        "approved": True,
        "is_pilot": True,
        "episodes_n": n,
        "mature_30d_n": mature_30d_count,
        "nostalgia_search_dna": is_nostalgia,
        "metrics": {
            "median_vvs": median_vvs,
            "vvs_source": vvs_source,
            "median_apv": median_apv,
            "median_duration_s": median_dur,
            "length_bucket": length_bucket,
            "apv_kill_floor": apv_kill_floor,
            "apv_advance_floor": apv_advance_floor,
            "apv_bar_source": apv_bar_source,
            "median_d0_3_relative": controls["median_d0_3_relative"],
            "median_tail_ratio_d4_14": median_tail,
            "median_yt_search_pct": median_search,
            "median_shares_per_1k": median_shares,
            "median_subs_per_1k": median_subs,
            "baseline_subs_per_1k": baseline_subs_per_1k,
            "median_d0_30_relative": controls["median_d0_30_relative"],
            "median_d15_30_tail_relative": controls["median_d15_30_tail_relative"],
        },
        "control_quality": controls["control_quality"],
        "consistency": controls["consistency"],
        "viral_ceiling": controls["viral_ceiling"],
        "missing_fields": missing_fields,
        "frozen_by_overflow": False,
        "gate3_status": None,
        "consistency_blocked_promotion": False,
    }

    # --- Pre-Gate 1: never verdict before n=5, never kill on 2-video raw views ---
    if n < GATE1_MIN_EPISODES:
        base_record["state"] = "COLLECTING"
        base_record["gate_evaluated"] = "pre_gate1"
        base_record["reason"] = (
            f"COLLECTING: {n}/{GATE1_MIN_EPISODES} episodes logged "
            f"(need {GATE1_MIN_EPISODES - n} more before Gate 1 retention check; never verdict on n<5)."
        )
        return base_record

    # Need retention metrics at Gate 1 and Gate 2
    if median_vvs is None or median_apv is None:
        base_record["state"] = "COLLECTING"
        base_record["gate_evaluated"] = "gate1_blocked_missing_retention"
        base_record["reason"] = (
            f"COLLECTING at n={n}: missing required retention fields {missing_fields}; "
            "refusing to fabricate VvS/APV."
        )
        return base_record

    in_g1_kill = (median_vvs < GATE1_VVS_KILL) and (median_apv < apv_kill_floor)
    g1_advance_holds = (median_vvs >= GATE1_VVS_ADVANCE) and (median_apv >= apv_advance_floor)

    # --- Gate 1 (episodes 5..9): retention ONLY, ignore raw views ---
    if n < GATE2_MIN_EPISODES:
        base_record["gate_evaluated"] = "gate1_pulse_check"
        if in_g1_kill:
            base_record["state"] = "KILL"
            base_record["reason"] = (
                f"Gate 1 KILL at n={n}: median VvS {median_vvs:.1f}% < {GATE1_VVS_KILL}% "
                f"AND median APV {median_apv:.1f}% < {apv_kill_floor:.1f}% ({length_bucket})."
            )
        elif g1_advance_holds:
            base_record["state"] = "ADVANCE_TO_GATE2"
            base_record["reason"] = (
                f"Gate 1 ADVANCE_TO_GATE2 at n={n}: median VvS {median_vvs:.1f}% >= {GATE1_VVS_ADVANCE}% "
                f"AND median APV {median_apv:.1f}% >= {apv_advance_floor:.1f}% ({length_bucket}; raw views ignored)."
            )
        else:
            base_record["state"] = "REVISE_ONCE"
            base_record["reason"] = (
                f"Gate 1 REVISE_ONCE at n={n}: median VvS {median_vvs:.1f}%, "
                f"median APV {median_apv:.1f}% (advance bar: VvS>={GATE1_VVS_ADVANCE}%, "
                f"APV>={apv_advance_floor:.1f}% for {length_bucket}). Run 5 more, final check at Gate 2."
            )
        return base_record

    # --- Gate 2 (n >= 10) & Gate 3 (mature_30d_count >= 20) ---
    base_record["gate_evaluated"] = "gate2_graduation"
    if in_g1_kill or not g1_advance_holds:
        base_record["state"] = "KILL"
        base_record["reason"] = (
            f"Gate 2 KILL at n={n}: retention failed to hold "
            f"(median VvS {median_vvs:.1f}% vs {GATE1_VVS_ADVANCE}%, "
            f"median APV {median_apv:.1f}% vs {apv_advance_floor:.1f}% for {length_bucket})."
        )
        return base_record

    d0_3_rel = controls["median_d0_3_relative"]
    c_burst: Optional[bool] = (d0_3_rel >= GATE2_BURST_RATIO_PROMOTE) if d0_3_rel is not None else None
    c_tail: Optional[bool] = (median_tail >= GATE2_TAIL_RATIO_MIN) if median_tail is not None else None
    c_search: Optional[bool] = (median_search >= GATE2_YT_SEARCH_PCT_MIN) if median_search is not None else None
    if median_shares is not None and median_subs is not None and baseline_subs_per_1k is not None:
        c_share_sub: Optional[bool] = bool(
            median_shares >= GATE2_SHARES_PER_1K_MIN and median_subs >= baseline_subs_per_1k
        )
    else:
        c_share_sub = None

    criteria = {
        "burst_d0_3_ge_1_25x": c_burst,
        "tail_d4_14_ge_20pct": c_tail,
        "yt_search_ge_15pct": c_search,
        "shares_and_subs": c_share_sub,
    }
    base_record["gate2_criteria"] = criteria

    g2_missing = []
    if c_burst is None:
        g2_missing.append("d0_3_engaged_views")
    if c_tail is None:
        g2_missing.append("tail_ratio_d4_14")
    if c_search is None:
        g2_missing.append("yt_search_pct")
    if c_share_sub is None:
        g2_missing.append("shares_per_1k_and_subs_per_1k")

    any_g2_pass = any(v is True for v in criteria.values())
    cons_ok = controls["consistency"]["consistency_passed"]

    # Check Gate 3 first if 20+ mature 30d+ episodes
    if mature_30d_count >= GATE3_MIN_MATURE_30D:
        d30_rel = controls["median_d0_30_relative"]
        d15_rel = controls["median_d15_30_tail_relative"]
        if d30_rel is None or d15_rel is None:
            g3_missing = []
            if d30_rel is None:
                g3_missing.append("d0_30_engaged_views")
            if d15_rel is None:
                g3_missing.append("d15_30_tail_views")
            base_record["gate3_status"] = "COLLECTING"
            base_record["missing_fields"] = sorted(set(missing_fields + g3_missing))
        else:
            if d30_rel >= GATE3_D0_30_RATIO_MIN and d15_rel >= 1.0 and cons_ok is True:
                base_record["gate_evaluated"] = "gate3_core_pivot"
                base_record["gate3_status"] = "CORE_PIVOT_ELIGIBLE"
                base_record["state"] = "CORE_PIVOT"
                base_record["reason"] = (
                    f"Gate 3 CORE_PIVOT at mature_30d={mature_30d_count} (n={n}): "
                    f"D0-30 engaged views {d30_rel:.2f}x core >= {GATE3_D0_30_RATIO_MIN:.2f}x "
                    f"AND D15-30 tail {d15_rel:.2f}x >= 1.00x core with consistency passed ({GATE3_D0_30_RATIO_RANGE_NOTE})."
                )
                return base_record
            base_record["gate3_status"] = "NOT_MET"

    if any_g2_pass:
        if cons_ok is False:
            base_record["consistency_blocked_promotion"] = True
            base_record["state"] = "KILL"
            base_record["reason"] = (
                f"Gate 2 KILL (consistency_blocked_promotion) at n={n}: hit >=1 Gate 2 bar "
                f"(viral_ceiling max={controls['viral_ceiling']['max_multiple_vs_control']}x) "
                f"but failed Consistency (median_rel={controls['consistency']['median_relative_vs_control']}x, "
                f"pct_beating={controls['consistency']['pct_beating_control']}%)."
            )
            return base_record
        if cons_ok is None:
            base_record["state"] = "COLLECTING"
            base_record["missing_fields"] = sorted(set(missing_fields + ["core_matched_control_baseline"]))
            base_record["reason"] = f"COLLECTING at n={n}: matched-control baseline unavailable for consistency check."
            return base_record

        passing_names = [k for k, v in criteria.items() if v is True]
        base_record["state"] = "PROMOTE"
        base_record["reason"] = (
            f"Gate 2 PROMOTE at n={n}: Gate 1 retention holds (VvS {median_vvs:.1f}%, APV {median_apv:.1f}%), "
            f"passed {passing_names}, consistency passed "
            f"(median_rel={controls['consistency']['median_relative_vs_control']}x, "
            f"pct_beating={controls['consistency']['pct_beating_control']}%)."
        )
        return base_record

    # Nostalgia/search DNA flat-burst deferral -> PAUSE_FOR_TAIL
    if is_nostalgia and d0_3_rel is not None and GATE2_BURST_FLAT_MIN <= d0_3_rel <= GATE2_BURST_FLAT_MAX:
        base_record["state"] = "PAUSE_FOR_TAIL"
        base_record["recheck_trigger"] = "when >= 5 episodes reach 30d+"
        base_record["reason"] = (
            f"Gate 2 PAUSE_FOR_TAIL at n={n}: strong retention (VvS {median_vvs:.1f}%, APV {median_apv:.1f}%), "
            f"nostalgia/search DNA with flat burst {d0_3_rel:.2f}x in [{GATE2_BURST_FLAT_MIN:.2f}x, {GATE2_BURST_FLAT_MAX:.2f}x]; "
            "re-check when >=5 episodes reach 30d+."
        )
        return base_record

    # If no Gate 2 criteria had data at all -> COLLECTING
    if all(v is None for v in criteria.values()):
        base_record["state"] = "COLLECTING"
        base_record["missing_fields"] = sorted(set(missing_fields + g2_missing))
        base_record["reason"] = (
            f"COLLECTING at n={n}: Gate 1 retention holds, but all Gate 2 metrics missing {g2_missing}."
        )
        return base_record

    base_record["state"] = "KILL"
    base_record["reason"] = (
        f"Gate 2 KILL at n={n}: retention held (VvS {median_vvs:.1f}%, APV {median_apv:.1f}%) "
        f"but no Gate 2 graduation criterion passed ({criteria})."
    )
    return base_record


def _compute_paired_siblings(episodes: List[Dict[str, Any]]) -> Dict[str, Any]:
    groups: Dict[str, List[Dict[str, Any]]] = {}
    for ep in episodes:
        pid = ep.get("pair_id")
        if pid:
            groups.setdefault(str(pid), []).append(ep)

    if not groups:
        return {
            "status": "gap_no_pair_id_tags",
            "pairs_count": 0,
            "pairs": [],
            "rotation_coverage": {},
            "note": "No pair_id tags found in current inputs (labeled gap, not an error).",
        }

    pairs_out: List[Dict[str, Any]] = []
    rotation_pairs: Dict[str, int] = {}

    for pid in sorted(groups.keys()):
        members = sorted(groups[pid], key=lambda e: (e["channel"], e["episode_id"]))
        entries = []
        for ep in members:
            vvs, vvs_src = _resolve_episode_vvs(ep)
            apv = _extract_pct(ep.get("apv"))
            metric_val, metric_name = _episode_primary_metric(ep)
            entries.append(
                {
                    "channel": ep["channel"],
                    "episode_id": ep["episode_id"],
                    "format_id": ep.get("format_id") or "unspecified",
                    "vvs": vvs,
                    "vvs_source": vvs_src,
                    "apv": apv,
                    "views_metric": metric_name,
                    "views_value": metric_val,
                }
            )
            key = f"{ep['channel']}:{ep.get('format_id') or 'unspecified'}"
            rotation_pairs[key] = rotation_pairs.get(key, 0) + 1

        # Compute deltas (retention FIRST, views SECOND) across sibling entries
        deltas: List[Dict[str, Any]] = []
        for i in range(len(entries)):
            for j in range(i + 1, len(entries)):
                a, b = entries[i], entries[j]
                if a["channel"] == b["channel"]:
                    continue
                vvs_delta = (
                    round(b["vvs"] - a["vvs"], 4)
                    if (a["vvs"] is not None and b["vvs"] is not None)
                    else None
                )
                apv_delta = (
                    round(b["apv"] - a["apv"], 4)
                    if (a["apv"] is not None and b["apv"] is not None)
                    else None
                )
                views_ratio = (
                    round(b["views_value"] / a["views_value"], 4)
                    if (
                        a["views_value"] is not None
                        and b["views_value"] is not None
                        and a["views_value"] > 0
                        and a["views_metric"] == b["views_metric"]
                    )
                    else None
                )
                deltas.append(
                    {
                        "pair": f"{a['channel']} ({a['format_id']}) vs {b['channel']} ({b['format_id']})",
                        "retention_first": {
                            "vvs_delta_pct_pts": vvs_delta,
                            "apv_delta_pct_pts": apv_delta,
                        },
                        "views_second": {
                            "metric": a["views_metric"] if a["views_metric"] == b["views_metric"] else "mixed",
                            "ratio_b_over_a": views_ratio,
                        },
                    }
                )

        pairs_out.append(
            {
                "pair_id": pid,
                "channels_count": len({e["channel"] for e in members}),
                "different_formats_assigned": len({e.get("format_id") for e in members if e.get("format_id")}) > 1,
                "arms": entries,
                "paired_deltas": deltas,
            }
        )

    return {
        "status": "evaluated",
        "pairs_count": len(pairs_out),
        "pairs": pairs_out,
        "rotation_coverage": dict(sorted(rotation_pairs.items())),
    }


def _compute_queues(episodes: List[Dict[str, Any]], as_of: str) -> Dict[str, Any]:
    """Build median-only Breakout (>=5x) and Flop (<0.5x) queues per channel & platform."""
    as_of_dt = _parse_iso_dt(as_of)
    # Collect non-null Shorts counts per (channel, platform)
    buckets: Dict[Tuple[str, str], List[Tuple[Dict[str, Any], int]]] = {}
    for ep in episodes:
        for plat, raw_val in sorted((ep.get("views") or {}).items()):
            if raw_val is None:
                continue
            buckets.setdefault((ep["channel"], plat), []).append((ep, int(raw_val)))

    platform_medians: Dict[str, Dict[str, Any]] = {}
    breakouts: List[Dict[str, Any]] = []
    flops: List[Dict[str, Any]] = []
    fresh_watch: List[Dict[str, Any]] = []

    suppressed: List[Dict[str, Any]] = []
    for (ch, plat) in sorted(buckets.keys()):
        rows = buckets[(ch, plat)]
        # Denominator: only age-confirmed >=12h episodes count toward median.
        denom_vals: List[int] = []
        for ep, val in rows:
            pub_dt = _parse_iso_dt(ep.get("published_at"))
            if pub_dt is not None and as_of_dt is not None and not ep.get("age_unconfirmed"):
                if (as_of_dt - pub_dt).total_seconds() / 3600.0 >= QUEUE_MIN_AGE_HOURS:
                    denom_vals.append(val)
        guard_met = len(denom_vals) >= QUEUE_MIN_DENOMINATOR_EPS
        med = _median(denom_vals) if guard_met else None
        key = f"{ch}::{plat}"
        platform_medians[key] = {
            "channel": ch,
            "platform": plat,
            "n_episodes": len(rows),
            "n_age_confirmed_12h": len(denom_vals),
            "denominator_guard": {
                "required_eps": QUEUE_MIN_DENOMINATOR_EPS,
                "min_age_hours": QUEUE_MIN_AGE_HOURS,
                "met": guard_met,
            },
            "median_views": med,
            "nonzero_median_views": _median([v for v in denom_vals if v > 0]) if guard_met else None,
        }
        if not guard_met:
            suppressed.append({
                "channel": ch, "platform": plat,
                "n_episodes": len(rows), "n_age_confirmed_12h": len(denom_vals),
                "required_eps": QUEUE_MIN_DENOMINATOR_EPS,
                "reason": "denominator_guard_unmet_queues_suppressed",
            })
            continue
        if med is None or med <= 0:
            continue

        for ep, val in rows:
            ratio = round(val / med, 3)
            pub_dt = _parse_iso_dt(ep.get("published_at"))
            age_hours: Optional[float] = None
            if pub_dt is not None and as_of_dt is not None:
                age_hours = round((as_of_dt - pub_dt).total_seconds() / 3600.0, 2)

            window_label = (
                f"age_{age_hours}h"
                if age_hours is not None
                else "current_snapshot_within_3d_target_24h"
            )

            # Breakout queue: >= 5x median (within <= 3d when publish date known, else snapshot labeled)
            if ratio >= BREAKOUT_MULTIPLE:
                if age_hours is None or age_hours <= 72.0:
                    breakouts.append(
                        {
                            "channel": ch,
                            "platform": plat,
                            "episode_id": ep["episode_id"],
                            "title": ep["title"],
                            "views": val,
                            "platform_median": med,
                            "multiple_of_median": ratio,
                            "window": window_label,
                            "action": "follow_up_and_sibling_versions_within_24h",
                        }
                    )

            # Flop queue: < 0.5x median at ~24h (do not classify brand-new <12h or unconfirmed-age 0-view uploads as flops)
            elif ratio < FLOP_MULTIPLE:
                is_too_fresh = bool(ep.get("age_unconfirmed")) or (
                    age_hours is not None and age_hours < FRESH_EPISODE_WATCH_HOURS
                )
                if is_too_fresh:
                    fresh_watch.append(
                        {
                            "channel": ch,
                            "platform": plat,
                            "episode_id": ep["episode_id"],
                            "title": ep["title"],
                            "views": val,
                            "platform_median": med,
                            "window": window_label,
                            "status": "watch_too_fresh_for_flop_queue",
                        }
                    )
                else:
                    cause = ep.get("flop_cause") or "unknown"
                    if cause not in FLOP_CAUSES:
                        cause = "unknown"
                    flops.append(
                        {
                            "channel": ch,
                            "platform": plat,
                            "episode_id": ep["episode_id"],
                            "title": ep["title"],
                            "views": val,
                            "platform_median": med,
                            "multiple_of_median": ratio,
                            "window": window_label,
                            "published_at": ep.get("published_at"),
                            "cause": cause,
                            "needs_human_diagnosis": cause == "unknown",
                        }
                    )

    # Check >= 3 identical non-unknown causes in trailing 7 days
    cause_alerts: List[Dict[str, Any]] = []
    cause_counts_7d: Dict[str, int] = {}
    for item in flops:
        c = item["cause"]
        if c == "unknown":
            continue
        pub_dt = _parse_iso_dt(item.get("published_at"))
        in_7d = True
        if as_of_dt is not None and pub_dt is not None:
            in_7d = (as_of_dt - pub_dt).total_seconds() <= 7 * 86400.0
        if in_7d:
            cause_counts_7d[c] = cause_counts_7d.get(c, 0) + 1

    for cause_name, cnt in sorted(cause_counts_7d.items()):
        if cnt >= 3:
            cause_alerts.append(
                {
                    "code": "repeated_flop_cause_alert",
                    "cause": cause_name,
                    "count_in_7d": cnt,
                    "threshold": 3,
                    "action": "systemic_fix_required_before_next_lab_upload",
                }
            )

    breakouts.sort(key=lambda x: (-x["multiple_of_median"], x["channel"], x["platform"], x["episode_id"]))
    flops.sort(key=lambda x: (x["multiple_of_median"], x["channel"], x["platform"], x["episode_id"]))
    fresh_watch.sort(key=lambda x: (x["channel"], x["platform"], x["episode_id"]))

    return {
        "platform_medians": platform_medians,
        "breakout_queue": breakouts,
        "flop_queue": flops,
        "fresh_watch_excluded_from_flops": fresh_watch,
        "repeated_flop_cause_alerts": cause_alerts,
        "denominator_guard_suppressed": suppressed,
    }


def _compute_thompson_eligibility(
    as_of: str,
    channel_reports: Dict[str, Dict[str, Any]],
    format_results: List[Dict[str, Any]],
) -> Dict[str, Any]:
    as_of_date = _parse_as_of_date(as_of)
    date_met = bool(as_of_date is not None and as_of_date >= THOMPSON_UNLOCK_DATE)

    # Surviving arms on open channels: non-killed, approved formats (core + surviving pilots)
    open_channels = {
        ch for ch, info in channel_reports.items() if info["lab_status"] == "LAB_OPEN"
    }
    surviving_arms: Dict[str, int] = {}
    for fmt in format_results:
        if not fmt.get("approved"):
            continue
        if fmt["channel"] not in open_channels:
            continue
        if fmt["state"] in {"KILL", "UNAPPROVED_FORMAT_WARNING", "LAB_LOCKED_STANDARD_FIRST_20"}:
            continue
        arm_key = f"{fmt['channel']}::{fmt['format_id']}"
        surviving_arms[arm_key] = max(surviving_arms.get(arm_key, 0), int(fmt["episodes_n"]))

    # Also ensure 'core' count on open channels reflects published core episodes
    for ch in sorted(open_channels):
        arm_key = f"{ch}::core"
        if arm_key not in surviving_arms:
            surviving_arms[arm_key] = int(channel_reports[ch]["core_episodes_count"])

    min_arm_n = min(surviving_arms.values()) if surviving_arms else 0
    enough_arms = len(surviving_arms) >= 2
    sample_size_met = bool(enough_arms and min_arm_n >= THOMPSON_MIN_EPISODES_PER_ARM)
    eligible = bool(date_met and sample_size_met)

    reasons: List[str] = []
    if not date_met:
        reasons.append(f"as_of date {as_of_date.isoformat() if as_of_date else 'unknown'} < unlock_date {THOMPSON_UNLOCK_DATE.isoformat()}")
    if not enough_arms:
        reasons.append(f"only {len(surviving_arms)} surviving arm(s) on open channels (need >= 2)")
    elif not sample_size_met:
        short_arms = {k: v for k, v in sorted(surviving_arms.items()) if v < THOMPSON_MIN_EPISODES_PER_ARM}
        reasons.append(f"arms below {THOMPSON_MIN_EPISODES_PER_ARM} episodes: {short_arms}")

    return {
        "thompson_eligible": eligible,
        "date_condition": {
            "as_of_date": as_of_date.isoformat() if as_of_date else "unknown",
            "unlock_date": THOMPSON_UNLOCK_DATE.isoformat(),
            "met": date_met,
        },
        "sample_size_condition": {
            "min_episodes_per_arm": THOMPSON_MIN_EPISODES_PER_ARM,
            "surviving_arms": dict(sorted(surviving_arms.items())),
            "min_arm_episodes": min_arm_n,
            "enough_surviving_arms": enough_arms,
            "met": sample_size_met,
        },
        "policy_spec": {
            "reward": "APV+VvS_composite",
            "never_raw_views": True,
            "allocation_floor": 0.15,
            "allocation_cap": 0.50,
            "human_only_add_remove_formats": True,
            "auto_allocation": False,
        },
        "reason": "ELIGIBLE (manual enablement required; sampler not executed)" if eligible else "LOCKED: " + "; ".join(reasons),
    }


def evaluate_sprint(data: Dict[str, Any]) -> Dict[str, Any]:
    """Run the deterministic Sequential Sprint state machine on normalized inputs."""
    as_of = str(data.get("as_of") or "unknown")
    channels_meta = data.get("channels_meta", {})
    episodes: List[Dict[str, Any]] = list(data.get("episodes", []))
    warnings: List[Dict[str, Any]] = []

    channel_reports: Dict[str, Dict[str, Any]] = {}
    format_results: List[Dict[str, Any]] = []

    for ch in sorted(CHANNELS.keys()):
        cfg = CHANNELS[ch]
        ch_meta = channels_meta.get(ch, {})
        ch_eps = [e for e in episodes if e.get("channel") == ch]
        published_eps = int(ch_meta.get("published_episodes") or len(ch_eps))
        lock_n = cfg["lock_first_n_episodes"]
        channel_locked = lock_n > 0 and published_eps < lock_n
        episodes_remaining = max(0, lock_n - published_eps) if channel_locked else 0

        core_eps = [e for e in ch_eps if e.get("format_id") == "core"]
        # Channel baseline APV / subs per 1k from core (or all tagged channel episodes if core has none)
        apv_pool = [
            a for a in (_extract_pct(e.get("apv")) for e in (core_eps or ch_eps)) if a is not None
        ]
        subs_pool = [
            float(e["subs_per_1k"])
            for e in (core_eps or ch_eps)
            if e.get("subs_per_1k") is not None
        ]
        channel_median_apv = _median(apv_pool)
        baseline_subs_per_1k = _median(subs_pool)

        # Group episodes by format_id
        by_fmt: Dict[str, List[Dict[str, Any]]] = {}
        untagged_eps: List[Dict[str, Any]] = []
        for ep in ch_eps:
            fid = ep.get("format_id")
            if fid:
                by_fmt.setdefault(str(fid), []).append(ep)
            else:
                untagged_eps.append(ep)

        ch_formats: List[Dict[str, Any]] = []
        for fid in sorted(by_fmt.keys()):
            res = _evaluate_pilot_format(
                channel=ch,
                format_id=fid,
                eps=by_fmt[fid],
                core_eps=core_eps,
                channel_locked=channel_locked,
                episodes_remaining=episodes_remaining,
                channel_median_apv=channel_median_apv,
                baseline_subs_per_1k=baseline_subs_per_1k,
                warnings=warnings,
            )
            ch_formats.append(res)

        # Enforce 1 active ungraduated pilot per channel at a time
        active_pilots = [
            f
            for f in ch_formats
            if f.get("approved")
            and f.get("is_pilot")
            and f["state"] in {"COLLECTING", "ADVANCE_TO_GATE2", "REVISE_ONCE"}
        ]
        active_leader: Optional[str] = None
        if len(active_pilots) == 1:
            active_leader = active_pilots[0]["format_id"]
        elif len(active_pilots) > 1:
            ranked = sorted(active_pilots, key=lambda x: (-x["episodes_n"], x["format_id"]))
            active_leader = ranked[0]["format_id"]
            frozen_ids = [r["format_id"] for r in ranked[1:]]
            warnings.append(
                {
                    "code": "active_pilot_overflow",
                    "severity": "warning",
                    "channel": ch,
                    "active_count": len(active_pilots),
                    "leader_format_id": active_leader,
                    "frozen_format_ids": frozen_ids,
                    "note": "Exactly ONE active pilot per channel at a time; froze non-leader pilot formats.",
                }
            )
            for f in ch_formats:
                if f["format_id"] in frozen_ids:
                    f["frozen_by_overflow"] = True
                    f["operational_action"] = "FREEZE_OVERFLOW"
                    f["reason"] += f" [WARNING: active_pilot_overflow — frozen behind leader '{active_leader}']"

        format_results.extend(ch_formats)

        # Summary headline state for the channel
        if channel_locked:
            headline_state = "LAB_LOCKED_STANDARD_FIRST_20"
            headline_reason = (
                f"{published_eps}/{lock_n} standard episodes published; "
                f"{episodes_remaining} remaining before 11 AM ET Lab opens."
            )
            parked = [
                fid
                for fid, meta in sorted(APPROVED_FORMATS.items())
                if ch in meta["allowed_channels"] and meta["is_pilot"]
            ]
        else:
            if active_leader:
                leader_obj = next(f for f in ch_formats if f["format_id"] == active_leader)
                headline_state = leader_obj["state"]
                headline_reason = f"Active pilot '{active_leader}' ({leader_obj['episodes_n']} eps): {leader_obj['reason']}"
            elif ch_formats:
                non_core = [f for f in ch_formats if f["format_id"] != "core"]
                if non_core:
                    headline_state = non_core[-1]["state"]
                    headline_reason = non_core[-1]["reason"]
                else:
                    headline_state = "LEGACY_CORE_NO_PILOT_STARTED"
                    headline_reason = "Lab OPEN (11 AM ET fixed), only core episodes present."
            else:
                headline_state = "COLLECTING_NO_FORMAT_TAGS"
                headline_reason = (
                    f"Lab OPEN (11 AM ET fixed); {len(untagged_eps)} Shorts loaded without format_id tags yet."
                )
            parked = []

        channel_reports[ch] = {
            "channel": ch,
            "handle": cfg["handle"],
            "demographic": cfg["demographic"],
            "lab_status": "LAB_LOCKED_STANDARD_FIRST_20" if channel_locked else "LAB_OPEN",
            "lab_slot": cfg["lab_slot"],
            "published_episodes": published_eps,
            "lock_target_episodes": lock_n,
            "episodes_remaining": episodes_remaining,
            "headline_state": headline_state,
            "headline_reason": headline_reason,
            "active_pilot_format_id": active_leader,
            "core_episodes_count": len(core_eps),
            "untagged_episodes_count": len(untagged_eps),
            "channel_median_apv": channel_median_apv,
            "baseline_subs_per_1k": baseline_subs_per_1k,
            "parked_eligible_pilots": parked,
            "formats": ch_formats,
        }

    paired_siblings = _compute_paired_siblings(episodes)
    queues = _compute_queues(episodes, as_of)
    thompson = _compute_thompson_eligibility(as_of, channel_reports, format_results)

    # Sort warnings deterministically
    warnings.sort(key=lambda w: (w.get("code", ""), w.get("channel", ""), w.get("format_id", "")))

    return {
        "schema_version": SCHEMA_VERSION,
        "synthetic": bool(data.get("synthetic", False)),
        "as_of": as_of,
        "recommendation_only": True,
        "auto_actions_enabled": False,
        "slot_map": SLOT_MAP,
        "approved_format_ids": sorted(APPROVED_FORMATS.keys()),
        "channels": channel_reports,
        "format_decisions": format_results,
        "paired_siblings": paired_siblings,
        "thompson_sampling": thompson,
        "queues": queues,
        "warnings": warnings,
        "data_quality_flags": sorted(
            data.get("data_quality_flags", []),
            key=lambda x: (str(x.get("code", "")), str(x.get("episode_id", ""))),
        ),
        "excluded_non_shorts": data.get("excluded_non_shorts", []),
        "inputs_used": data.get("inputs_meta", []),
    }


def render_markdown_report(result: Dict[str, Any]) -> str:
    """Render concise human-readable Sequential Sprint report."""
    lines: List[str] = []
    if result.get("synthetic"):
        lines.append("# Sequential Sprint Gate Report — SYNTHETIC TEST OUTPUT ONLY")
        lines.append("")
        lines.append("> **WARNING:** Generated from synthetic test fixture data. Do NOT treat as live channel metrics.")
    else:
        lines.append("# Sequential Sprint Gate Report")
    lines.append("")
    lines.append(f"- **As of:** `{result['as_of']}`")
    lines.append(f"- **Policy:** Recommendation-only (`auto_actions_enabled: false`)")
    lines.append(f"- **Schema:** `{result['schema_version']}`")
    lines.append("")
    lines.append("## 1. Channel States")
    lines.append("")
    lines.append("| Channel | Handle | Lab Status | Ep Count / Remaining | Active Pilot | Headline State |")
    lines.append("|---|---|---|---|---|---|")
    for ch, info in result["channels"].items():
        lines.append(
            f"| {ch} | {info['handle']} | `{info['lab_status']}` | "
            f"{info['published_episodes']} / {info['episodes_remaining']} | "
            f"`{info['active_pilot_format_id'] or 'none'}` | `{info['headline_state']}` |"
        )
    lines.append("")
    for ch, info in result["channels"].items():
        lines.append(f"- **{ch}**: {info['headline_reason']}")
        if info["parked_eligible_pilots"]:
            lines.append(f"  - Parked eligible formats until ep20: `{info['parked_eligible_pilots']}`")
    lines.append("")

    lines.append("## 2. Format Gate Decisions, Consistency vs Viral Ceiling")
    lines.append("")
    if not result["format_decisions"]:
        lines.append("_No format-tagged pilot episodes present yet; all open pilot slots remain `COLLECTING`._")
    else:
        lines.append("| Channel | Format | State | n (30d+) | VvS (Source) | APV (Bar) | Control Quality | Consistency (Med / Beat%) | Viral Ceiling (>=5x / Max) |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for f in result["format_decisions"]:
            m = f.get("metrics", {})
            c = f.get("consistency", {})
            vc = f.get("viral_ceiling", {})
            vvs_str = (
                f"{m.get('median_vvs')}% (`{m.get('vvs_source')}`)"
                if m.get("median_vvs") is not None
                else f"null (`{m.get('vvs_source', 'unavailable')}`)"
            )
            apv_str = (
                f"{m.get('median_apv')}% (>= {m.get('apv_advance_floor')}% {m.get('length_bucket')})"
                if m.get("median_apv") is not None
                else "null"
            )
            cons_str = (
                f"{c.get('median_relative_vs_control')}x / {c.get('pct_beating_control')}%"
                if c.get("median_relative_vs_control") is not None
                else "n/a"
            )
            vc_str = (
                f"{vc.get('breakout_count_5x')} / {vc.get('max_multiple_vs_control')}x"
                if vc.get("max_multiple_vs_control") is not None
                else "n/a"
            )
            overflow_tag = " [FROZEN_OVERFLOW]" if f.get("frozen_by_overflow") else ""
            lines.append(
                f"| {f['channel']} | `{f['format_id']}` | `{f['state']}`{overflow_tag} | "
                f"{f['episodes_n']} ({f['mature_30d_n']}) | {vvs_str} | {apv_str} | "
                f"`{f.get('control_quality', 'n/a')}` | {cons_str} | {vc_str} |"
            )
    lines.append("")

    lines.append("## 3. Paired Sibling Format Tests (`pair_id`)")
    lines.append("")
    ps = result["paired_siblings"]
    lines.append(f"- **Status:** `{ps['status']}` (`pairs_count: {ps['pairs_count']}`)")
    if ps.get("note"):
        lines.append(f"- **Note:** {ps['note']}")
    for pair in ps.get("pairs", []):
        lines.append(f"- **Pair `{pair['pair_id']}`** (different formats: `{pair['different_formats_assigned']}`):")
        for d in pair["paired_deltas"]:
            lines.append(
                f"  - {d['pair']}: retention_first=`{d['retention_first']}`, views_second=`{d['views_second']}`"
            )
    lines.append("")

    lines.append("## 4. Thompson Sampling Gate")
    lines.append("")
    ts = result["thompson_sampling"]
    lines.append(f"- **`thompson_eligible`:** `{ts['thompson_eligible']}`")
    lines.append(f"- **Date Check (`>= {ts['date_condition']['unlock_date']}`):** `as_of={ts['date_condition']['as_of_date']}` -> `{ts['date_condition']['met']}`")
    lines.append(
        f"- **Sample Check (`>= {ts['sample_size_condition']['min_episodes_per_arm']}` eps/arm):** "
        f"`min_arm={ts['sample_size_condition']['min_arm_episodes']}`, "
        f"`arms={ts['sample_size_condition']['surviving_arms']}` -> `{ts['sample_size_condition']['met']}`"
    )
    lines.append(f"- **Reason:** {ts['reason']}")
    lines.append("")

    lines.append("## 5. Median-Only Breakout (>= 5x) & Flop (< 0.5x) Queues")
    lines.append("")
    q = result["queues"]
    lines.append(f"- **Breakout candidates (`>= 5.0x` platform median):** {len(q['breakout_queue'])}")
    for b in q["breakout_queue"]:
        lines.append(
            f"  - `{b['channel']}` [{b['platform']}] `{b['episode_id']}` ({b['title']}): "
            f"{b['views']:,} vs median {b['platform_median']:,.1f} ({b['multiple_of_median']}x, {b['window']})"
        )
    lines.append(f"- **Flop candidates (`< 0.5x` platform median):** {len(q['flop_queue'])}")
    for fl in q["flop_queue"][:25]:
        lines.append(
            f"  - `{fl['channel']}` [{fl['platform']}] `{fl['episode_id']}` ({fl['title']}): "
            f"{fl['views']:,} vs median {fl['platform_median']:,.1f} ({fl['multiple_of_median']}x) — cause: `{fl['cause']}`"
        )
    if len(q["flop_queue"]) > 25:
        lines.append(f"  - _... {len(q['flop_queue']) - 25} additional flop rows in `sprint_decisions.json`_")
    if q["fresh_watch_excluded_from_flops"]:
        lines.append(
            f"- **Fresh/age-unconfirmed episodes excluded from Flop queue (`< {FRESH_EPISODE_WATCH_HOURS:.0f}h` / `watch`):** "
            f"{len(q['fresh_watch_excluded_from_flops'])} ({', '.join(f['episode_id'] + '/' + f['platform'] for f in q['fresh_watch_excluded_from_flops'])})"
        )
    if q["repeated_flop_cause_alerts"]:
        lines.append("- **Repeated Flop Cause Alerts (`>= 3` in 7d):**")
        for al in q["repeated_flop_cause_alerts"]:
            lines.append(f"  - `{al['cause']}`: {al['count_in_7d']} occurrences in 7d -> `{al['action']}`")
    lines.append("")

    lines.append("## 6. Warnings & Data Quality Flags")
    lines.append("")
    if result["warnings"]:
        lines.append("### Rule Warnings")
        for w in result["warnings"]:
            lines.append(f"- `{w['code']}` ({w.get('channel', 'all')}): {w['note']}")
    if result["data_quality_flags"]:
        lines.append("### Honest Data Gaps & Quality Flags")
        for dq in result["data_quality_flags"]:
            lines.append(f"- `{dq['code']}` [{dq['severity']}]: {dq.get('note') or dq}")
    if not result["warnings"] and not result["data_quality_flags"]:
        lines.append("_None._")
    lines.append("")
    return "\n".join(lines)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Sequential Sprint gate evaluator (stdlib-only, deterministic)")
    parser.add_argument("--stats-json", type=Path, help="Path to aidiaries-stats/stats.json")
    parser.add_argument("--owner-insights-dir", type=Path, help="Path to aidiaries-stats/owner-insights directory")
    parser.add_argument("--scorecard-json", type=Path, help="Optional scorecard JSON/CSV or synthetic fixture JSON")
    parser.add_argument("--tail-math-json", type=Path, help="Optional tail_math.py JSON output")
    parser.add_argument("--yt-tail-json", type=Path, help="Optional yt_tail_analytics.py JSON output")
    parser.add_argument("--as-of", type=str, default=None, help="Deterministic ISO timestamp/date override")
    parser.add_argument("--out-json", type=Path, required=True, help="Output path for sprint_decisions.json")
    parser.add_argument("--out-md", type=Path, required=True, help="Output path for sprint_report.md")
    args = parser.parse_args(argv)

    data = load_real_inputs(
        stats_path=args.stats_json,
        owner_insights_dir=args.owner_insights_dir,
        scorecard_path=args.scorecard_json,
        tail_math_path=args.tail_math_json,
        yt_tail_path=args.yt_tail_json,
        as_of_override=args.as_of,
    )
    result = evaluate_sprint(data)
    md = render_markdown_report(result)

    args.out_json.parent.mkdir(parents=True, exist_ok=True)
    args.out_md.parent.mkdir(parents=True, exist_ok=True)
    args.out_json.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    args.out_md.write_text(md + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
