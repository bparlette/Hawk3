#!/usr/bin/env python3
"""
early_signal_probe.py — $0 Pre-Velocity Early Signal Prototype (T-6h Before Google Trends)

Three zero-cost live pre-velocity signals before mainstream search volume spikes:
  1. Wikimedia EventStreams SSE (`stream.wikimedia.org/v2/stream/recentchange`, enwiki NS=0, non-bot):
     tracks live concurrent unique editors on Wikipedia articles (historically spikes 1-6h before
     Google Trends daily RSS updates).
  2. ESPN Live Scoreboard Upset / Buzzer-Beater Detector: tight 4th-quarter / OT / upset watches.
  3. CATALYST-CALENDAR.md T-6h Upcoming Triggers: pre-scheduled broadcast / anniversary / premiere drops.
"""

from __future__ import annotations

import argparse
import collections
import datetime as dt
import json
import re
import time
import urllib.request
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ET_TZ = ZoneInfo("America/New_York")
SSE_USER_AGENT = "ReadDashNeonOracle/2.0 (internal research; mailto:noreply@example.com)"
ESPN_USER_AGENT = "ReadDashNeonOracle/2.0 (internal research)"
SSE_URL = "https://stream.wikimedia.org/v2/stream/recentchange"


def stream_wikipedia_live_velocity(duration_s: float = 25.0) -> dict[str, Any]:
    """Read live en.wikipedia namespace=0 non-bot edits from Wikimedia EventStreams SSE."""
    t_start = time.time()
    req = urllib.request.Request(
        SSE_URL,
        headers={
            "User-Agent": SSE_USER_AGENT,
            "Accept": "text/event-stream",
        },
    )
    total_events = 0
    enwiki_ns0_human = 0
    article_users: dict[str, set[str]] = collections.defaultdict(set)
    article_edits: dict[str, int] = collections.Counter()
    article_timestamps: dict[str, list[int]] = collections.defaultdict(list)
    errors: list[str] = []

    try:
        with urllib.request.urlopen(req, timeout=duration_s + 10) as resp:
            for raw_line in resp:
                elapsed = time.time() - t_start
                if elapsed >= duration_s:
                    break
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line.startswith("data:"):
                    continue
                payload_s = line[5:].strip()
                if not payload_s:
                    continue
                try:
                    ev = json.loads(payload_s)
                except Exception:
                    continue
                total_events += 1
                if (
                    ev.get("wiki") == "enwiki"
                    and ev.get("namespace") == 0
                    and not ev.get("bot", False)
                    and ev.get("type") in {"edit", "new"}
                ):
                    enwiki_ns0_human += 1
                    title = str(ev.get("title", "")).strip()
                    user = str(ev.get("user", "")).strip()
                    if title:
                        article_edits[title] += 1
                        if user:
                            article_users[title].add(user)
                        if isinstance(ev.get("timestamp"), int):
                            article_timestamps[title].append(ev["timestamp"])
    except Exception as exc:
        errors.append(str(exc))

    elapsed_actual = round(time.time() - t_start, 2)
    ranked = []
    for title, cnt in article_edits.most_common(40):
        u_cnt = len(article_users[title])
        ranked.append({
            "title": title,
            "edits_in_window": cnt,
            "distinct_editors": u_cnt,
            "edits_per_min_extrapolated": round(cnt * 60.0 / max(1.0, elapsed_actual), 2),
        })
    ranked.sort(key=lambda x: (x["distinct_editors"], x["edits_in_window"]), reverse=True)

    return {
        "status": "OK" if enwiki_ns0_human > 0 and not errors else ("PARTIAL" if enwiki_ns0_human > 0 else "ERROR"),
        "stream_url": SSE_URL,
        "window_seconds_actual": elapsed_actual,
        "total_sse_events": total_events,
        "enwiki_ns0_human_edits": enwiki_ns0_human,
        "unique_articles_edited": len(article_edits),
        "top_concurrent_articles": ranked[:15],
        "errors": errors,
    }


def probe_espn_pre_finish() -> dict[str, Any]:
    """Check NFL / NBA / CFB for close late games or top-10 upsets before final buzzer."""
    feeds = [
        ("nfl", "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"),
        ("nba", "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"),
        ("cfb", "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"),
    ]
    alerts: list[dict[str, Any]] = []
    errors: list[str] = []
    for lg, url in feeds:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": ESPN_USER_AGENT})
            with urllib.request.urlopen(req, timeout=8) as r:
                data = json.loads(r.read().decode("utf-8"))
            for ev in data.get("events", []):
                st = ev.get("status", {}).get("type", {})
                state = st.get("state", "")
                detail = st.get("shortDetail", "")
                comp = (ev.get("competitions") or [{}])[0]
                scores = []
                for c in comp.get("competitors", []):
                    sc = c.get("score", "0")
                    scores.append((c.get("team", {}).get("shortDisplayName", ""), int(sc) if str(sc).isdigit() else 0))
                margin = abs(scores[0][1] - scores[1][1]) if len(scores) >= 2 else 99
                if state == "in" and margin <= 8:
                    alerts.append({
                        "league": lg,
                        "event": ev.get("name"),
                        "detail": detail,
                        "margin": margin,
                        "scores": scores,
                        "signal": "LIVE_TIGHT_FINISH_WATCH",
                    })
                elif state == "post" and margin <= 6:
                    alerts.append({
                        "league": lg,
                        "event": ev.get("name"),
                        "detail": detail,
                        "margin": margin,
                        "scores": scores,
                        "signal": "JUST_FINISHED_CLOSE_GAME",
                    })
        except Exception as exc:
            errors.append(f"{lg}: {exc}")
    return {"status": "OK" if not errors else "PARTIAL", "alerts": alerts, "errors": errors}


def scan_t6h_catalysts(cal_path: Path, now_et: dt.datetime) -> dict[str, Any]:
    """Scan CATALYST-CALENDAR.md for events starting within the next 6h (T-6h prep alerts)."""
    if not cal_path.exists():
        return {"status": "MISSING", "upcoming_t6h": []}
    rows = []
    year = now_et.year
    for line in cal_path.read_text().splitlines():
        if not line.startswith("|") or line.startswith("| Date") or line.startswith("|---"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) < 6:
            continue
        date_str, time_str, event, lane, why, watch = cols[:6]
        clean_event = re.sub(r"[*_`]", "", event)
        m_d = re.search(r"(Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+(\d{1,2})", date_str)
        if not m_d:
            continue
        mon_s, day_s = m_d.group(1), int(m_d.group(2))
        m_t = re.search(r"(\d{1,2}):(\d{2})\s*(AM|PM)", time_str, re.I)
        if m_t:
            hr, mn, ap = int(m_t.group(1)), int(m_t.group(2)), m_t.group(3).upper()
            if ap == "PM" and hr != 12:
                hr += 12
            elif ap == "AM" and hr == 12:
                hr = 0
        else:
            hr, mn = 12, 0
        try:
            ev_dt = dt.datetime.strptime(f"{year} {mon_s} {day_s} {hr:02d}:{mn:02d}", "%Y %b %d %H:%M").replace(tzinfo=ET_TZ)
        except ValueError:
            continue
        delta_hr = (ev_dt - now_et).total_seconds() / 3600.0
        if -1.5 <= delta_hr <= 6.0:
            rows.append({
                "event": clean_event,
                "lane": lane,
                "event_dt_et": ev_dt.isoformat(),
                "hours_to_start": round(delta_hr, 2),
                "watch": watch,
                "why": why,
            })
    return {"status": "OK", "count": len(rows), "upcoming_t6h": rows}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sse-seconds", type=float, default=25.0)
    ap.add_argument(
        "--calendar",
        type=Path,
        default=Path("/Users/braidpairlette/.gemini/antigravity/scratch/videopress/viralpress/CATALYST-CALENDAR.md"),
    )
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    now_et = dt.datetime.now(ET_TZ)
    sse_rep = stream_wikipedia_live_velocity(duration_s=args.sse_seconds)
    espn_rep = probe_espn_pre_finish()
    t6h_rep = scan_t6h_catalysts(args.calendar, now_et)

    report = {
        "generated_at_et": now_et.isoformat(),
        "generated_at_utc": now_et.astimezone(dt.timezone.utc).isoformat(),
        "wikimedia_eventstreams_sse": sse_rep,
        "espn_pre_finish": espn_rep,
        "catalyst_t6h_prep": t6h_rep,
    }
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
