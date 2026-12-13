#!/usr/bin/env python3
"""
trend_oracle.py — 6-hour pre-peak trend & catalyst scoring engine for all 3 channels.
Polls deterministic catalysts + Reddit rising/top velocity + Google Trends US RSS,
scores 0..100 with rights-safety vetoes, and emits ranked oracle_queue.json.

Usage:
  python3 trend_oracle.py --channel all --dry-run
  python3 trend_oracle.py --channel groupchat --out /tmp/oracle_queue.json
"""

from __future__ import annotations

import argparse
import json
import re
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

UA = {"User-Agent": "VideoPressTrendOracle/1.0 (+https://github.com/bparlette/videopress)"}

CHANNEL_RULES: dict[str, dict[str, Any]] = {
    "aidiaries": {
        "trigger_score": 72,
        "post_early_score": 86,
        "subreddits": ["nfl", "baseball", "golf", "mma", "SquaredCircle", "movies", "nostalgia"],
        "boost_terms": [
            "ejection", "umpire", "knockout", "trailer", "reunion", "contract",
            "salary", "rogan", "brady", "moranis", "arnold", "stallone", "jordan",
            "tiger", "seinfeld", "90s", "80s", "anniversary",
        ],
        "veto_terms": ["nsfw", "gore", "shooting", "tragedy", "politics", "election"],
        "streamer_cap_terms": ["kaicenat", "kai cenat", "ishowspeed", "mrbeast", "streamer", "adin", "xqc"],
    },
    "groupchat": {
        "trigger_score": 70,
        "post_early_score": 84,
        "subreddits": ["popculturechat", "Fauxmoi", "HaircareScience", "SkincareAddiction", "MakeupAddiction", "relationship_advice", "CleaningTips"],
        "boost_terms": [
            "salon", "bangs", "hair", "concealer", "makeup", "skincare", "hack",
            "venmo", "date", "wedding", "bridesmaid", "interview", "red carpet",
            "zendaya", "hathaway", "coolidge", "sabrina", "dolly", "hack",
        ],
        "veto_terms": ["paparazzi", "tmz", "backgrid", "splash news", "ozempic medical claim", "botched surgery"],
        "streamer_cap_terms": [],
    },
    "goldenhour": {
        "trigger_score": 68,
        "post_early_score": 82,
        "subreddits": ["GenX", "ClassicTV", "VintageTV", "nostalgia", "70s", "60s", "classicfilms"],
        "boost_terms": [
            "1977", "1967", "1972", "1982", "anniversary", "reunion", "where are they",
            "carol burnett", "happy days", "mash", "columbo", "roots", "star wars",
            "smokey", "bandit", "fleetwood", "carpenter", "dolly", "johnny carson",
        ],
        "veto_terms": ["full song audio", "music video mirror", "tmz", "gore"],
        "streamer_cap_terms": [],
    },
}


def fetch_google_trends_us() -> list[dict[str, Any]]:
    url = "https://trends.google.com/trending/rss?geo=US"
    req = urllib.request.Request(url, headers=UA)
    items: list[dict[str, Any]] = []
    try:
        xml_bytes = urllib.request.urlopen(req, timeout=8).read()
        root = ET.fromstring(xml_bytes)
        ns = {"ht": "https://trends.google.com/trending/rss"}
        for item in root.findall("./channel/item"):
            title = (item.findtext("title") or "").strip()
            traffic_raw = (item.findtext("ht:approx_traffic", namespaces=ns) or "0").replace("+", "").replace(",", "")
            traffic = int(traffic_raw) if traffic_raw.isdigit() else 0
            news = item.find("ht:news_item/ht:news_item_title", namespaces=ns)
            headline = (news.text or "") if news is not None else ""
            if title:
                items.append({
                    "source": "google_trends_rss",
                    "title": f"{title} — {headline}" if headline else title,
                    "approx_traffic": traffic,
                    "velocity_per_hr": max(1000, traffic // 4),
                    "comments": 0,
                    "url": (item.findtext("link") or ""),
                })
    except Exception as e:
        items.append({"source": "google_trends_rss", "error": str(e), "title": "", "velocity_per_hr": 0, "comments": 0})
    return items


def fetch_reddit_rising(subreddit: str, limit: int = 8) -> list[dict[str, Any]]:
    url = f"https://www.reddit.com/r/{subreddit}/rising.json?limit={limit}"
    req = urllib.request.Request(url, headers=UA)
    out: list[dict[str, Any]] = []
    now = datetime.now(timezone.utc).timestamp()
    try:
        data = json.loads(urllib.request.urlopen(req, timeout=6).read())
        for child in data.get("data", {}).get("children", []):
            d = child.get("data", {})
            age_hr = max(0.25, (now - float(d.get("created_utc", now))) / 3600.0)
            score = int(d.get("score", 0))
            comms = int(d.get("num_comments", 0))
            out.append({
                "source": f"reddit:r/{subreddit}",
                "title": d.get("title", ""),
                "score": score,
                "comments": comms,
                "age_hr": round(age_hr, 2),
                "velocity_per_hr": round(score / age_hr, 1),
                "comment_heat": round(comms / max(1, score), 3),
                "url": "https://reddit.com" + d.get("permalink", ""),
                "domain": d.get("domain", ""),
            })
    except Exception:
        pass
    return out


def parse_catalyst_calendar(cal_path: Path) -> list[dict[str, Any]]:
    if not cal_path.exists():
        return []
    out: list[dict[str, Any]] = []
    for ln in cal_path.read_text(errors="ignore").splitlines():
        if re.match(r"^\|\s*Dec|\|\s*Jan|\-\s*\*\*", ln) and len(ln) > 18:
            out.append({
                "source": "catalyst_calendar",
                "title": ln.strip("| ").strip(),
                "velocity_per_hr": 5000,  # Deterministic calendar event weight
                "comments": 200,
                "comment_heat": 0.4,
                "deterministic": True,
            })
    return out[:25]


def score_candidate(item: dict[str, Any], channel: str) -> dict[str, Any]:
    cfg = CHANNEL_RULES[channel]
    title_lc = item.get("title", "").lower()
    if not title_lc:
        return {**item, "channel": channel, "trend_score": -1, "decision": "skip"}

    # Hard rights/safety vetoes
    for v in cfg["veto_terms"]:
        if v in title_lc:
            return {**item, "channel": channel, "trend_score": -100, "decision": f"vetoed:{v}"}

    vel = float(item.get("velocity_per_hr", 0))
    vel_pts = min(35.0, (vel / 400.0) * 35.0) if "reddit" in item.get("source", "") else min(35.0, (vel / 20000.0) * 35.0)
    if item.get("deterministic"):
        vel_pts = 28.0

    heat = float(item.get("comment_heat", 0.1))
    heat_pts = min(25.0, heat * 45.0)

    matches = [t for t in cfg["boost_terms"] if t in title_lc]
    entity_pts = min(20.0, len(matches) * 8.0)

    domain = item.get("domain", "").lower()
    rights_pts = 20.0 if any(x in domain for x in ("self.", "youtube.com", "youtu.be", "reddit.com", "i.redd.it")) or item.get("deterministic") else 10.0

    is_streamer = any(s in title_lc for s in cfg["streamer_cap_terms"])
    total = round(vel_pts + heat_pts + entity_pts + rights_pts, 1)

    if total >= cfg["post_early_score"]:
        decision = "POST_EARLY_OVERRIDE"
    elif total >= cfg["trigger_score"]:
        decision = "PRODUCE_NEXT_SLOT"
    else:
        decision = "WATCH_1H"

    return {
        "channel": channel,
        "trend_score": total,
        "decision": decision,
        "matched_entities": matches,
        "streamer_cap": is_streamer,
        "title": item.get("title"),
        "source": item.get("source"),
        "url": item.get("url", ""),
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", default="all", choices=["all", *CHANNEL_RULES.keys()])
    ap.add_argument("--calendar", type=Path, default=Path(__file__).resolve().parents[3] / "videopress/viralpress/CATALYST-CALENDAR.md")
    ap.add_argument("--out", type=Path, default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    channels = list(CHANNEL_RULES.keys()) if args.channel == "all" else [args.channel]
    gtrends = fetch_google_trends_us()
    cal_items = parse_catalyst_calendar(args.calendar)

    results: dict[str, Any] = {"generated_utc": datetime.now(timezone.utc).isoformat(), "channels": {}}
    for ch in channels:
        raw_pool = list(gtrends) + list(cal_items)
        # In dry-run, poll first 2 subs/channel to keep smoke test fast
        subs = CHANNEL_RULES[ch]["subreddits"][:2] if args.dry_run else CHANNEL_RULES[ch]["subreddits"]
        for sub in subs:
            raw_pool.extend(fetch_reddit_rising(sub))
        scored = [score_candidate(it, ch) for it in raw_pool]
        scored = [s for s in scored if s["trend_score"] > 0]
        scored.sort(key=lambda x: x["trend_score"], reverse=True)
        results["channels"][ch] = scored[:10]

    payload = json.dumps(results, indent=2)
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload)
    print(payload[:2500])


if __name__ == "__main__":
    main()
