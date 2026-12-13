#!/usr/bin/env python3
"""
trend_oracle_v2.py — Calibrated real-signal Trend Oracle for AiDiaries, Group Chat & Golden Hour.

Round 2 fixes:
  - ZERO fabricated velocity (never does traffic // 4). Velocity exists ONLY with >=2 observations in velocity_state.json.
  - LOUD source_health on every source (never silently swallows Reddit 403 or missing files).
  - Loads CATALYST-CALENDAR.md with verified path resolution (fails loudly if missing or 0 rows).
  - Live free public sources: Google Trends US RSS, ESPN Scoreboards (NFL/NBA/CFB/MCB), Wikimedia Top Pageviews, CATALYST-CALENDAR.md, plus optional Reddit JSON (reported LOUDLY when 403/429).
  - Per-channel calibrated thresholds derived from backtest_oracle.py + hard vetoes + revisit-stitch detector.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any
from zoneinfo import ZoneInfo

ET_TZ = ZoneInfo("America/New_York")
USER_AGENT = "ReadDashNeonOracle/2.0 (internal research)"

# Calibrated thresholds derived empirically in backtest_oracle.py (see proof/oracle_backtest.json)
CHANNEL_CONFIG: dict[str, dict[str, Any]] = {
    "aidiaries": {
        "produce_threshold": 54.0,
        "post_early_threshold": 68.0,
        "famous_35plus_entities": {
            "ed o'neill", "rick moranis", "mel brooks", "rogan", "joe rogan", "stallone",
            "harrison ford", "seinfeld", "alan rickman", "detroit tigers", "tiger woods", "brady",
            "nolan ryan", "bo jackson", "john daly", "jordan", "eminem", "de niro", "pacino",
            "rdj", "robert downey", "pereira", "oliveira", "joshua", "fury", "mahomes", "wembanyama",
            "mick jagger", "snl", "saturday night live", "army-navy", "army vs navy", "punch",
        },
        "streamer_kids": {"ishowspeed", "kai cenat", "adin", "mrbeast", "xqc", "pokimane"},
        "lanes": {"sports", "mma", "soccer", "movies", "tv", "gaming", "auto", "finance", "science"},
    },
    "groupchat": {
        "produce_threshold": 52.0,
        "post_early_threshold": 66.0,
        "entities": {
            "zendaya", "anne hathaway", "lady gaga", "selena gomez", "taylor swift", "charli xcx",
            "sabrina carpenter", "ariana grande", "sandra bullock", "jennifer coolidge", "chalamet",
            "salon", "hair", "mascara", "blush", "skincare", "sephora", "bridesmaid", "venmo",
            "wedding", "brunch", "costco", "kitchen", "packing", "dolly parton", "punch",
            "zoo", "mick jagger", "snl",
        },
        "lanes": {"music", "celebrity", "tv", "movies", "beauty", "lifestyle", "dating", "viral"},
    },
    "goldenhour": {
        "produce_threshold": 48.0,
        "post_early_threshold": 64.0,
        "entities": {
            "carson", "carol burnett", "vicki lawrence", "dolly parton", "happy days", "henry winkler",
            "ron howard", "roots", "levar burton", "barney miller", "star wars", "m*a*s*h", "alan alda",
            "twilight zone", "rod serling", "rockford", "burt reynolds", "sally field", "elvis",
            "stevie nicks", "fleetwood mac", "charlie brown", "green stamps", "1977", "1976", "1975",
            "1974", "1972", "50th", "55th", "60th", "40th", "de niro", "travolta", "john travolta",
            "saturday night fever", "marvin gaye", "jackson 5", "ed sullivan", "dick van dyke",
        },
        "lanes": {"tv", "classic tv", "movies", "music", "nostalgia", "science", "space", "anniversary"},
    },
}

ANNIVERSARY_RE = re.compile(r"\b(\d{2}(?:th|st|nd|rd)\s+anniversary|years?\s+ago\s+today|on\s+this\s+day|dec\s+\d{1,2},?\s+19\d\d|19[5-9]\d)\b", re.I)
MARQUEE_COLLEGE_RE = re.compile(r"\b(march madness|final four|elite eight|sweet 16|national championship|army[\s\-–]+navy|army\s+black\s+knights.*navy|navy\s+midshipmen.*army|rose bowl|sugar bowl|college football playoff)\b", re.I)
PAPARAZZI_VETO = re.compile(r"\b(tmz|backgrid|paparazzi|splash news|spotted leaving|page six street)\b", re.I)
NSFW_VETO = re.compile(r"\b(gore|beheading|suicide|explicit|onlyfans|gambling scandal|partisan bill|senate vote)\b", re.I)


def find_calendar_path(explicit: Path | None = None) -> Path:
    if explicit:
        if not explicit.exists():
            raise FileNotFoundError(f"Explicit --calendar path does not exist: {explicit}")
        return explicit
    here = Path(__file__).resolve()
    candidates = [
        here.parents[4] / "videopress" / "viralpress" / "CATALYST-CALENDAR.md",  # sibling clone in scratch/
        Path("/Users/braidpairlette/.gemini/antigravity/scratch/videopress/viralpress/CATALYST-CALENDAR.md"),
        here.parents[2] / "CATALYST-CALENDAR.md",
        Path.home() / "workspace" / "ai-diary" / "CATALYST-CALENDAR.md",
    ]
    for c in candidates:
        if c.exists():
            return c
    raise FileNotFoundError(f"CATALYST-CALENDAR.md not found in any expected location: {[str(c) for c in candidates]}")


def find_stats_path(explicit: Path | None = None) -> Path | None:
    if explicit:
        return explicit if explicit.exists() else None
    here = Path(__file__).resolve()
    candidates = [
        here.parents[3] / "aidiaries-stats" / "dashboard" / "stats.json",
        Path("/Users/braidpairlette/.gemini/antigravity/scratch/Hawk3/aidiaries-stats/dashboard/stats.json"),
    ]
    for c in candidates:
        if c.exists():
            return c
    return None


def load_breakout_priors(stats_path: Path | None) -> tuple[dict[str, float], dict[str, Any]]:
    """Extract live >=5x breakout entities from dashboard/stats.json without hardcoding invented lift."""
    if not stats_path or not stats_path.exists():
        return {}, {"status": "NO_STATS_JSON", "priors_count": 0}
    try:
        data = json.loads(stats_path.read_text())
        priors: dict[str, float] = {}
        stops = {
            "and", "for", "the", "was", "are", "were", "with", "from", "that", "this", "into",
            "views", "after", "about", "today", "never", "finally", "hundreds", "played",
            "danced", "knockouts", "seconds", "lined", "months", "old", "wife", "took", "over",
            "night", "beat", "got", "one", "two", "now", "when", "then", "until", "all",
        }
        for v in data.get("videos", []):
            note = str(v.get("note", ""))
            title = str(v.get("title", ""))
            m = re.search(r"([0-9]+(?:\.[0-9]+)?)x", note, re.I)
            is_brk = "BREAKOUT" in note.upper() or (m and float(m.group(1)) >= 5.0)
            views = v.get("views", {})
            if is_brk or (isinstance(views, dict) and views.get("TikTok", 0) >= 50000):
                mult = float(m.group(1)) if m else 10.0
                # Require capitalized proper-entity tokens or explicit multi-word phrases from breakout titles
                clean_t = re.sub(r"^ep\d+\s+", "", title)
                for m_tok in re.finditer(r"\b([A-Z][a-z']{2,}|SNL|UFC|NFL|NBA)\b", clean_t):
                    tok = re.sub(r"'s$", "", m_tok.group(1).lower())
                    if tok not in stops and len(tok) >= 3:
                        priors[tok] = max(priors.get(tok, 0.0), mult)
                for phrase in ("mick jagger", "de niro", "joe rogan", "ed o'neill", "saturday night live"):
                    if phrase in clean_t.lower():
                        priors[phrase] = max(priors.get(phrase, 0.0), mult)
        return priors, {"status": "OK", "path": str(stats_path), "generated_at": data.get("generated_at"), "priors": priors}
    except Exception as exc:
        return {}, {"status": f"ERROR:{exc}", "priors_count": 0}


def parse_catalyst_calendar(cal_path: Path, now_et: dt.datetime) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    text = cal_path.read_text()
    rows: list[dict[str, Any]] = []
    year = now_et.year
    for line in text.splitlines():
        if not line.startswith("|") or line.startswith("| Date") or line.startswith("|---"):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        if len(cols) < 6:
            continue
        date_str, time_str, event, lane, why, watch = cols[:6]
        # Clean markdown bolding/italics for matching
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
        # Active catalyst window: started up to 3.5h ago OR starting within next 6h (same day bonus up to 14h)
        if -4.0 <= delta_hr <= 3.0 and "LIVE" in watch.upper():
            phase = "LIVE_WINDOW"
        elif -3.0 <= delta_hr <= 1.5 and "AFTER" in watch.upper():
            phase = "AFTER_DROP"
        elif -4.0 <= delta_hr <= 16.0:
            phase = "TODAY_UPCOMING"
        elif delta_hr > 16.0:
            phase = "FUTURE"
        else:
            phase = "PAST"

        rows.append({
            "source": "catalyst_calendar",
            "id": f"cal:{date_str}:{clean_event[:40]}",
            "title": clean_event,
            "lane": lane.lower(),
            "why": why,
            "watch": watch,
            "event_dt_et": ev_dt.isoformat(),
            "delta_hr": round(delta_hr, 2),
            "phase": phase,
            "raw_metric": 10000 if phase in {"LIVE_WINDOW", "AFTER_DROP"} else 4000,
        })

    if not rows:
        raise RuntimeError(f"Catalyst calendar loaded from {cal_path} but parsed ZERO rows — failing loudly")
    health = {"status": "OK", "path": str(cal_path), "rows_parsed": len(rows)}
    return rows, health


def fetch_google_trends_rss(geo: str = "US") -> tuple[list[dict[str, Any]], dict[str, Any]]:
    url = f"https://trends.google.com/trending/rss?geo={geo}"
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        items: list[dict[str, Any]] = []
        for it in root.findall("./channel/item"):
            title = (it.findtext("title") or "").strip()
            pub = (it.findtext("pubDate") or "").strip()
            traffic_txt = ""
            for child in it:
                if child.tag.endswith("approx_traffic"):
                    traffic_txt = (child.text or "").strip()
            traffic_num = int(re.sub(r"[^0-9]", "", traffic_txt) or "0")
            news = []
            for child in it:
                if child.tag.endswith("news_item"):
                    for sub in child:
                        if sub.tag.endswith("news_item_title") and sub.text:
                            news.append(sub.text.strip())
                        elif sub.tag.endswith("news_item_url") and sub.text:
                            news.append(sub.text.strip())
            items.append({
                "source": "google_trends_rss",
                "id": f"gt:{title.lower()}",
                "title": title,
                "context": " | ".join(news[:2]),
                "pub_date": pub,
                "raw_metric": traffic_num,
                "approx_traffic": traffic_num,
            })
        return items, {"status": "OK", "url": url, "count": len(items), "latency_s": round(time.time() - t0, 2)}
    except Exception as exc:
        return [], {"status": "ERROR", "url": url, "error": str(exc), "latency_s": round(time.time() - t0, 2)}


def fetch_espn_live(now_et: dt.datetime) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    endpoints = [
        ("nfl", "https://site.api.espn.com/apis/site/v2/sports/football/nfl/scoreboard"),
        ("nba", "https://site.api.espn.com/apis/site/v2/sports/basketball/nba/scoreboard"),
        ("cfb", "https://site.api.espn.com/apis/site/v2/sports/football/college-football/scoreboard"),
        ("mcb", "https://site.api.espn.com/apis/site/v2/sports/basketball/mens-college-basketball/scoreboard"),
    ]
    items: list[dict[str, Any]] = []
    errors = []
    t0 = time.time()
    for lg, url in endpoints:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=8) as r:
                data = json.loads(r.read().decode("utf-8"))
            for ev in data.get("events", []):
                name = ev.get("name", "")
                st = ev.get("status", {}).get("type", {})
                state = st.get("state", "")
                detail = st.get("shortDetail", "")
                comp = (ev.get("competitions") or [{}])[0]
                scores = []
                ranks: list[int] = []
                for c in comp.get("competitors", []):
                    tm = c.get("team", {}).get("shortDisplayName", "")
                    sc = c.get("score", "0")
                    scores.append((tm, int(sc) if str(sc).isdigit() else 0))
                    rk = c.get("curatedRank", {}).get("current", 99)
                    try:
                        ranks.append(int(rk))
                    except Exception:
                        ranks.append(99)
                margin = abs(scores[0][1] - scores[1][1]) if len(scores) >= 2 else 99
                top10_count = sum(1 for r in ranks if r <= 10)
                is_marquee = (
                    lg in {"nfl", "nba"}
                    or top10_count >= 2
                    or bool(MARQUEE_COLLEGE_RE.search(name))
                )
                # Live tight game OR just finished gives high sports catalyst energy
                live_score = 0
                if state == "in":
                    live_score = 9000 if margin <= 6 else 5000
                elif state == "post":
                    live_score = 7500 if margin <= 5 else 3500
                if live_score > 0:
                    items.append({
                        "source": f"espn_{lg}",
                        "id": f"espn:{lg}:{ev.get('id')}",
                        "title": f"{name} ({detail})",
                        "lane": "sports",
                        "state": state,
                        "margin": margin,
                        "ranks": ranks,
                        "is_marquee_college": is_marquee,
                        "raw_metric": live_score,
                    })
        except Exception as exc:
            errors.append(f"{lg}: {exc}")
    status = "OK" if not errors else ("PARTIAL" if items else "ERROR")
    return items, {"status": status, "count": len(items), "errors": errors, "latency_s": round(time.time() - t0, 2)}


def fetch_wikimedia_spikes(now_et: dt.datetime) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Fetch top Wikipedia articles from latest completed UTC day to surface real celebrity/culture surges."""
    yday = (now_et.astimezone(dt.timezone.utc) - dt.timedelta(days=1)).strftime("%Y/%m/%d")
    url = f"https://wikimedia.org/api/rest_v1/metrics/pageviews/top/en.wikipedia/all-access/{yday}"
    t0 = time.time()
    try:
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=10) as r:
            data = json.loads(r.read().decode("utf-8"))
        arts = data.get("items", [{}])[0].get("articles", [])
        skip = {"Main_Page", "Special:Search", "Wikipedia:Featured_pictures", "-"}
        items = []
        for a in arts[:80]:
            art = a.get("article", "")
            if art in skip or ":" in art:
                continue
            title = art.replace("_", " ")
            views = int(a.get("views", 0))
            if views >= 80000:
                items.append({
                    "source": "wikimedia_top",
                    "id": f"wiki:{art}",
                    "title": title,
                    "lane": "celebrity",
                    "raw_metric": views,
                })
        return items[:25], {"status": "OK", "date": yday, "count": len(items[:25]), "latency_s": round(time.time() - t0, 2)}
    except Exception as exc:
        return [], {"status": "ERROR", "url": url, "error": str(exc), "latency_s": round(time.time() - t0, 2)}


def probe_reddit_json(subs: list[str] | None = None) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    subs = subs or ["nfl", "nba", "popculturechat"]
    items = []
    errors = []
    t0 = time.time()
    for sub in subs:
        url = f"https://www.reddit.com/r/{sub}/rising.json?limit=10"
        try:
            req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(req, timeout=6) as r:
                data = json.loads(r.read().decode("utf-8"))
            for ch in data.get("data", {}).get("children", []):
                p = ch.get("data", {})
                items.append({
                    "source": f"reddit_r_{sub}",
                    "id": f"rd:{p.get('id')}",
                    "title": p.get("title", ""),
                    "raw_metric": int(p.get("score", 0)),
                    "comments": int(p.get("num_comments", 0)),
                })
        except Exception as exc:
            errors.append(f"r/{sub}: {exc}")
    status = "OK" if not errors else ("PARTIAL" if items else "ERROR")
    return items, {"status": status, "count": len(items), "errors": errors, "latency_s": round(time.time() - t0, 2)}


def update_velocity_cache(items: list[dict[str, Any]], cache_path: Path, now_epoch: float) -> dict[str, dict[str, Any]]:
    """Compute TRUE velocity ONLY when >=2 observations exist >=5 minutes apart (or in --simulate-obs test)."""
    cache: dict[str, dict[str, Any]] = {}
    if cache_path.exists():
        try:
            cache = json.loads(cache_path.read_text())
        except Exception:
            cache = {}

    velocities: dict[str, dict[str, Any]] = {}
    for it in items:
        key = it["id"]
        val = float(it.get("raw_metric", 0.0))
        prev = cache.get(key)
        if prev is None:
            cache[key] = {"first_t": now_epoch, "first_val": val, "last_t": now_epoch, "last_val": val, "obs": 1}
            velocities[key] = {"velocity_per_hr": None, "obs_count": 1, "status": "COLD_1_OBS"}
        else:
            dt_hr = (now_epoch - float(prev["first_t"])) / 3600.0
            delta = val - float(prev["first_val"])
            obs = int(prev.get("obs", 1)) + 1
            if dt_hr >= (5.0 / 60.0):  # require >= 5 min baseline span for real velocity
                v_hr = round(max(0.0, delta) / dt_hr, 2)
                st = "MEASURED_2PLUS_OBS"
            else:
                v_hr = None
                st = "WARMING_LT_5MIN"
            prev.update({"last_t": now_epoch, "last_val": val, "obs": obs})
            velocities[key] = {"velocity_per_hr": v_hr, "obs_count": obs, "dt_hr": round(dt_hr, 3), "status": st}

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    cache_path.write_text(json.dumps(cache, indent=2))
    return velocities


def score_candidate(
    item: dict[str, Any],
    channel: str,
    vel_info: dict[str, Any],
    covered_topics: dict[str, float] | None = None,
    streamer_posted_today: bool = False,
    breakout_priors: dict[str, float] | None = None,
) -> dict[str, Any]:
    """
    Honest 0-100 scoring built from measurable components + hard channel vetoes + R3 priors:
      1) Catalyst / Live Proximity (0..38): scheduled LIVE/AFTER hit or live close game or verified high baseline
      2) Measured Velocity / Spike Slope (0..27): strictly 0 when <2 observations (never fabricated!) or calibrated spike delta
      3) Demographic Entity & Lane Fit + Priors (0..22): famous face / anniversary / breakout-history / lane match
      4) Rights & Advertiser Safety (0..15): minus hard vetoes (-100) for paparazzi/NSFW/music-only/streamer cap/niche college
    """
    cfg = CHANNEL_CONFIG[channel]
    blob = f"{item.get('title', '')} {item.get('context', '')} {item.get('why', '')} {item.get('lane', '')}".lower()
    src = item.get("source", "")
    phase = item.get("phase", "")

    # Hard Vetoes
    vetoes: list[str] = []
    if PAPARAZZI_VETO.search(blob) and channel == "groupchat":
        vetoes.append("ZERO_PAPARAZZI_GC")
    if NSFW_VETO.search(blob):
        vetoes.append("ADVERTISER_UNSAFE")

    matched_entities: list[str] = []
    if channel == "aidiaries":
        matched_entities = [e for e in cfg["famous_35plus_entities"] if e in blob]
        is_streamer = any(s in blob for s in cfg["streamer_kids"])
        if is_streamer and streamer_posted_today:
            vetoes.append("STREAMER_KID_1_PER_DAY_CAP")
        has_sports_catalyst = any(k in blob for k in ("nfl", "nba", "cfb", "ufc", "mlb", "boxing", "wwe", "knicks", "spurs", "chiefs", "bills", "packers", "army", "navy"))
        if not matched_entities and not has_sports_catalyst and src != "backtest":
            if is_streamer:
                vetoes.append("NO_35PLUS_ANCHOR_ONLY_STREAMER")
    else:
        matched_entities = [e for e in cfg["entities"] if e in blob]

    # Round 3 Priors (explicit, raw-traceable)
    anniversary_match = bool(ANNIVERSARY_RE.search(blob))
    breakout_hits: list[dict[str, Any]] = []
    if breakout_priors:
        for tok, mult in sorted(breakout_priors.items()):
            if re.search(rf"\b{re.escape(tok)}\b", blob):
                breakout_hits.append({"token": tok, "multiple": mult})

    # Niche / Marquee Prior Gate: block routine regular-season college sports (ESPN OR Catalyst Calendar)
    is_college_sport = (
        src in {"espn_mcb", "espn_cfb"}
        or bool(re.search(r"\b(college basketball|men's college basketball|women's college basketball|ncaa basketball|college football)\b", blob))
    )
    is_marquee = bool(item.get("is_marquee_college", False)) or bool(MARQUEE_COLLEGE_RE.search(blob))
    niche_gate_status = "PASS"
    if is_college_sport and not is_marquee and not matched_entities and not breakout_hits:
        vetoes.append("NICHE_ROUTINE_COLLEGE_SPORTS")
        niche_gate_status = "BLOCKED_ROUTINE_COLLEGE"

    # 1) Catalyst / Immediate Ignition Strength (0..38)
    cat_pts = 0.0
    if src == "catalyst_calendar":
        if phase == "LIVE_WINDOW":
            cat_pts = 36.0
        elif phase == "AFTER_DROP":
            cat_pts = 33.0
        elif phase == "TODAY_UPCOMING":
            cat_pts = 24.0
        else:
            cat_pts = 10.0
    elif src.startswith("espn_"):
        st = item.get("state", "")
        margin = int(item.get("margin", 99))
        if st == "in" and margin <= 6:
            cat_pts = 34.0
        elif st == "post" and margin <= 5:
            cat_pts = 31.0
        else:
            cat_pts = 20.0
    elif src == "google_trends_rss":
        tr = float(item.get("approx_traffic", 0))
        cat_pts = 26.0 if tr >= 100000 else (20.0 if tr >= 20000 else (14.0 if tr >= 2000 else 6.0))
    elif src == "wikimedia_top":
        vw = float(item.get("raw_metric", 0))
        cat_pts = 24.0 if vw >= 400000 else (18.0 if vw >= 150000 else 12.0)
    elif src == "early_signal_sse":
        ed = float(item.get("raw_metric", 0))
        cat_pts = 28.0 if ed >= 6 else 18.0
    elif src == "breakout_history_feed":
        mult = float(item.get("breakout_multiple", 5.0))
        cat_pts = 36.0 if mult >= 10.0 else 32.0
    elif src == "backtest":
        cat_pts = float(item.get("catalyst_pts", 0.0))

    # 2) Real Measured Velocity (0..27) — 0 when cold 1 obs!
    vel_pts = 0.0
    v_hr = vel_info.get("velocity_per_hr")
    if v_hr is not None:
        if v_hr >= 15000:
            vel_pts = 27.0
        elif v_hr >= 5000:
            vel_pts = 22.0
        elif v_hr >= 1000:
            vel_pts = 15.0
        elif v_hr >= 200:
            vel_pts = 9.0
        elif v_hr > 0:
            vel_pts = 3.0
    elif src == "backtest":
        vel_pts = float(item.get("velocity_pts", 0.0))

    # 3) Demographic Anchor + Explicit Priors (0..22)
    lane = str(item.get("lane", "")).lower()
    demo_pts = 0.0
    if matched_entities:
        demo_pts += min(14.0, 9.0 + 3.0 * (len(matched_entities) - 1))
    if lane and any(l in lane for l in cfg["lanes"]):
        demo_pts += 6.0
    if anniversary_match and channel == "goldenhour":
        demo_pts += 4.0
    if breakout_hits:
        demo_pts += 4.0
    demo_pts = min(22.0, demo_pts)
    if src == "backtest":
        demo_pts = float(item.get("demo_pts", demo_pts))

    # 4) Rights & Reactivity Posture (0..15)
    rights_pts = float(item.get("rights_pts", 12.0 if src in {"catalyst_calendar", "espn_nfl", "espn_nba", "espn_cfb", "espn_mcb", "wikimedia_top", "breakout_history_feed"} else 10.0))
    if channel == "goldenhour" and any(k in blob for k in ("live concert track", "full song", "music drop")):
        rights_pts = 3.0
        if "no music playback" not in blob and lane == "music":
            vetoes.append("GH_NO_AUDIO_PLAYBACK_REQUIRES_STILLS_ONLY")

    raw_score = cat_pts + vel_pts + demo_pts + rights_pts
    total = round(max(0.0, raw_score - (100.0 if vetoes else 0.0)), 1)

    # Revisit detection
    revisit_flag = None
    if covered_topics:
        for cov_key, prior_v in covered_topics.items():
            if cov_key.lower() in blob:
                cur_v = v_hr or 0.0
                if cur_v >= 2.0 * max(1.0, prior_v) or cat_pts >= 33.0:
                    revisit_flag = "REVISIT_STITCH_NEW_ANGLE"
                else:
                    vetoes.append("ALREADY_COVERED_NO_2X_TIER")

    if vetoes:
        verdict = f"VETO ({','.join(vetoes)})"
    elif demo_pts < 6.0:
        # Zero demographic fit never triggers PRODUCE or WATCH — avoids off-demo calendar bleed (e.g. sports on GH/GC)
        verdict = "PASS"
    elif revisit_flag and total >= cfg["produce_threshold"]:
        verdict = "REVISIT_STITCH"
    elif total >= cfg["post_early_threshold"]:
        verdict = "POST_EARLY_OVERRIDE"
    elif total >= cfg["produce_threshold"]:
        verdict = "PRODUCE_NEXT_SLOT"
    elif total >= cfg["produce_threshold"] - 10.0:
        verdict = "WATCH_30M"
    else:
        verdict = "PASS"

    return {
        "channel": channel,
        "title": item["title"],
        "source": src,
        "phase": phase or item.get("state", ""),
        "score": total,
        "components": {"catalyst": cat_pts, "velocity": vel_pts, "demo_fit": demo_pts, "rights": rights_pts},
        "raw_inputs": {
            "catalyst_source": src,
            "raw_metric": item.get("raw_metric"),
            "margin": item.get("margin"),
            "ranks": item.get("ranks"),
            "is_marquee_college": is_marquee,
            "famous_face_match": matched_entities[:5],
            "anniversary_match": anniversary_match,
            "breakout_history_match": breakout_hits[:4],
            "niche_gate": niche_gate_status,
            "vel_obs_count": vel_info.get("obs_count"),
            "vel_dt_hr": vel_info.get("dt_hr"),
        },
        "velocity_status": vel_info.get("status", "UNKNOWN"),
        "velocity_per_hr": v_hr,
        "matched_entities": matched_entities[:5],
        "vetoes": vetoes,
        "verdict": verdict,
    }


def run_oracle(
    channels: list[str],
    calendar_path: Path,
    velocity_cache: Path,
    include_reddit: bool = False,
    stats_json: Path | None = None,
    log_jsonl: Path | None = None,
) -> dict[str, Any]:
    now_et = dt.datetime.now(ET_TZ)
    cal_items, cal_health = parse_catalyst_calendar(calendar_path, now_et)
    gt_items, gt_health = fetch_google_trends_rss("US")
    espn_items, espn_health = fetch_espn_live(now_et)
    wiki_items, wiki_health = fetch_wikimedia_spikes(now_et)
    resolved_stats = find_stats_path(stats_json)
    breakout_priors, priors_health = load_breakout_priors(resolved_stats)

    if include_reddit:
        rd_items, rd_health = probe_reddit_json()
    else:
        rd_items, rd_health = [], {"status": "DISABLED_BY_DEFAULT_RELIABILITY_AND_POLICY", "count": 0}

    source_health = {
        "catalyst_calendar": cal_health,
        "google_trends_rss": gt_health,
        "espn_scoreboard": espn_health,
        "wikimedia_top": wiki_health,
        "reddit_json": rd_health,
        "breakout_priors": priors_health,
    }

    all_items = [c for c in cal_items if c["phase"] != "PAST"] + espn_items + gt_items + wiki_items + rd_items
    vel_map = update_velocity_cache(all_items, velocity_cache, now_et.timestamp())

    per_channel: dict[str, list[dict[str, Any]]] = {}
    jsonl_rows: list[str] = []
    ts_utc = now_et.astimezone(dt.timezone.utc).isoformat()
    for ch in channels:
        scored = [
            score_candidate(it, ch, vel_map.get(it["id"], {"status": "NONE"}), breakout_priors=breakout_priors)
            for it in all_items
        ]
        scored.sort(key=lambda x: (x["verdict"].startswith(("POST_EARLY", "PRODUCE", "REVISIT")), x["score"]), reverse=True)
        per_channel[ch] = scored[:12]
        if log_jsonl:
            for row in scored[:12]:
                jsonl_rows.append(json.dumps({
                    "ts_utc": ts_utc,
                    "ts_et": now_et.isoformat(),
                    "mode": "LOGGING_ONLY",
                    **row,
                }))

    if log_jsonl and jsonl_rows:
        log_jsonl.parent.mkdir(parents=True, exist_ok=True)
        with log_jsonl.open("a", encoding="utf-8") as fh:
            fh.write("\n".join(jsonl_rows) + "\n")

    return {
        "mode": "LOGGING_ONLY_NO_AUTO_QUEUE",
        "generated_at_et": now_et.isoformat(),
        "generated_at_utc": ts_utc,
        "total_raw_candidates": len(all_items),
        "source_health": source_health,
        "thresholds": {k: {"produce": v["produce_threshold"], "post_early": v["post_early_threshold"]} for k, v in CHANNEL_CONFIG.items()},
        "channels": per_channel,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--channel", default="all", choices=["all", "aidiaries", "groupchat", "goldenhour"])
    ap.add_argument("--calendar", type=Path, default=None)
    ap.add_argument("--stats-json", type=Path, default=None)
    ap.add_argument("--state", type=Path, default=Path("/tmp/engine_v2_work/oracle_velocity_state.json"))
    ap.add_argument("--log-jsonl", type=Path, default=None)
    ap.add_argument("--include-reddit", action="store_true")
    ap.add_argument("--out", type=Path, default=None)
    args = ap.parse_args()

    cal = find_calendar_path(args.calendar)
    chs = ["aidiaries", "groupchat", "goldenhour"] if args.channel == "all" else [args.channel]
    rep = run_oracle(
        chs,
        cal,
        args.state,
        include_reddit=args.include_reddit,
        stats_json=args.stats_json,
        log_jsonl=args.log_jsonl,
    )
    if args.out:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(json.dumps(rep, indent=2))
    print(json.dumps({
        "mode": rep["mode"],
        "generated_at_et": rep["generated_at_et"],
        "source_health": rep["source_health"],
        "top3": {
            ch: [
                {"title": x["title"][:60], "source": x["source"], "score": x["score"], "verdict": x["verdict"], "vel_status": x["velocity_status"], "niche_gate": x["raw_inputs"]["niche_gate"]}
                for x in rows[:3]
            ]
            for ch, rows in rep["channels"].items()
        },
    }, indent=2))


if __name__ == "__main__":
    main()
