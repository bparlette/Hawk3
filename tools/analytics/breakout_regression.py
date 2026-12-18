#!/usr/bin/env python3
"""Empirical breakout predictor regression across all owner-insights/*.json snapshots
and aidiaries-stats/stats.json. Pure Python 3 stdlib, deterministic, 100% anonymized."""

from __future__ import annotations

import argparse
import json
import math
import statistics
import sys
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parent.parent

METRICS = (
    "retention_3s",
    "retention_7s",
    "retention_15s",
    "avg_watch_s",
    "avg_pct_viewed",
    "completion_rate",
    "net_follows_per_1k_views",
    "engagement_rate",
    "comment_rate",
)


def _rank_average_ties(vals: list[float]) -> list[float]:
    n = len(vals)
    indexed = sorted(enumerate(vals), key=lambda x: x[1])
    ranks = [0.0] * n
    i = 0
    while i < n:
        j = i + 1
        while j < n and indexed[j][1] == indexed[i][1]:
            j += 1
        avg_r = (i + 1 + j) / 2.0
        for k in range(i, j):
            ranks[indexed[k][0]] = avg_r
        i = j
    return ranks


def pearson_r(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    mx = sum(xs) / len(xs)
    my = sum(ys) / len(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = math.sqrt(sum((x - mx) ** 2 for x in xs))
    dy = math.sqrt(sum((y - my) ** 2 for y in ys))
    if dx == 0.0 or dy == 0.0:
        return None
    return round(num / (dx * dy), 4)


def spearman_rho(xs: list[float], ys: list[float]) -> float | None:
    if len(xs) != len(ys) or len(xs) < 3:
        return None
    return pearson_r(_rank_average_ties(xs), _rank_average_ties(ys))


def roc_auc(scores: list[float], labels: list[bool]) -> float | None:
    pos = [s for s, y in zip(scores, labels) if y]
    neg = [s for s, y in zip(scores, labels) if not y]
    if not pos or not neg:
        return None
    wins = 0.0
    total = len(pos) * len(neg)
    for p in pos:
        for n in neg:
            if p > n:
                wins += 1.0
            elif p == n:
                wins += 0.5
    return round(wins / total, 4)


def _extract_rows_from_snapshot(data: dict[str, Any], snap_name: str) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    def _add_row(raw: dict[str, Any], default_platform: str) -> None:
        if not isinstance(raw, dict):
            return
        plat = str(raw.get("platform") or default_platform)
        views = raw.get("views")
        if not isinstance(views, (int, float)):
            return
        url = str(raw.get("url") or "").strip()
        ep = str(raw.get("episode") or raw.get("episode_id") or "unknown").strip()
        key_id = url if url else f"{plat}::{ep}::{raw.get('label', '')[:40]}"
        eng = raw.get("engagements")
        com = raw.get("comments")
        v = float(views)
        row = {
            "key": key_id,
            "snapshot": snap_name,
            "platform": plat,
            "episode": ep,
            "url": url,
            "views": v,
            "retention_3s": raw.get("retention_3s"),
            "retention_7s": raw.get("retention_7s"),
            "retention_15s": raw.get("retention_15s"),
            "avg_watch_s": raw.get("avg_watch_s"),
            "avg_pct_viewed": raw.get("avg_pct_viewed"),
            "completion_rate": raw.get("completion_rate"),
            "net_follows_per_1k_views": raw.get("net_follows_per_1k_views"),
            "engagement_rate": (round(float(eng) / v * 100.0, 4) if isinstance(eng, (int, float)) and v > 0 else None),
            "comment_rate": (round(float(com) / v * 100.0, 4) if isinstance(com, (int, float)) and v > 0 else None),
        }
        rows.append(row)

    fb = data.get("facebook")
    if isinstance(fb, dict):
        for r in fb.get("reels") or []:
            _add_row(r, "Facebook")
    tt = data.get("tiktok")
    if isinstance(tt, dict):
        pb = tt.get("public_browser") or {}
        if isinstance(pb, dict):
            for r in pb.get("rows") or []:
                _add_row(r, "TikTok @aidiariesdaily")
        elif isinstance(pb, list):
            for r in pb:
                _add_row(r, "TikTok @aidiariesdaily")
    ig = data.get("instagram")
    if isinstance(ig, dict):
        for r in ig.get("reels") or []:
            _add_row(r, "Instagram")
    th = data.get("threads")
    if isinstance(th, dict):
        for r in th.get("posts_views") or []:
            _add_row(r, "Threads")
    return rows


def load_latest_surface_rows(insights_dir: Path, stats_json: Path | None = None) -> dict[str, list[dict[str, Any]]]:
    dedup: dict[tuple[str, str], dict[str, Any]] = {}
    snaps = sorted(
        p for p in insights_dir.glob("*.json")
        if p.name != "TEMPLATE.json" and not p.name.startswith(".")
    )
    for snap in snaps:
        try:
            data = json.loads(snap.read_text(encoding="utf-8"))
        except Exception:
            continue
        for r in _extract_rows_from_snapshot(data, snap.name):
            dedup[(r["platform"], r["key"])] = r

    # Optionally fold in YouTube view distribution from stats.json
    if stats_json and stats_json.exists():
        st = json.loads(stats_json.read_text(encoding="utf-8"))
        for vrow in st.get("videos") or []:
            if not isinstance(vrow, dict):
                continue
            views_map = vrow.get("views") or {}
            yt_v = views_map.get("YouTube")
            if isinstance(yt_v, (int, float)) and yt_v > 0:
                url = str(vrow.get("url") or "").strip()
                ep = str(vrow.get("episode") or "unknown").strip()
                key = url or f"yt::{ep}::{vrow.get('title', '')[:40]}"
                dedup[("YouTube @AiDiariesDaily (stats.json)", key)] = {
                    "key": key,
                    "snapshot": stats_json.name,
                    "platform": "YouTube @AiDiariesDaily (stats.json)",
                    "episode": ep,
                    "url": url,
                    "views": float(yt_v),
                    "retention_3s": None,
                    "retention_7s": None,
                    "retention_15s": None,
                    "avg_watch_s": None,
                    "avg_pct_viewed": None,
                    "completion_rate": None,
                    "net_follows_per_1k_views": None,
                    "engagement_rate": None,
                    "comment_rate": None,
                }

    by_plat: dict[str, list[dict[str, Any]]] = {}
    for row in dedup.values():
        by_plat.setdefault(row["platform"], []).append(row)
    for plat in by_plat:
        by_plat[plat].sort(key=lambda r: (-r["views"], r["key"]))
    return dict(sorted(by_plat.items()))


def _bucket_stats(rows: list[dict[str, Any]], metric: str, threshold_breakout: float, edges: list[tuple[str, float, float]]) -> list[dict[str, Any]]:
    out = []
    for label, lo, hi in edges:
        sub = [
            r for r in rows
            if isinstance(r.get(metric), (int, float)) and lo <= float(r[metric]) < hi
        ]
        if not sub:
            out.append({"bucket": label, "n": 0, "median_views": None, "max_views": None, "breakout_rate_pct": None, "median_follows_per_1k": None})
            continue
        vs = [r["views"] for r in sub]
        br = sum(1 for r in sub if r["views"] >= threshold_breakout)
        fl = [float(r["net_follows_per_1k_views"]) for r in sub if isinstance(r.get("net_follows_per_1k_views"), (int, float))]
        out.append({
            "bucket": label,
            "n": len(sub),
            "median_views": round(statistics.median(vs), 1),
            "max_views": int(max(vs)),
            "breakout_rate_pct": round(br / len(sub) * 100.0, 1),
            "median_follows_per_1k": round(statistics.median(fl), 2) if fl else None,
        })
    return out


def analyze(insights_dir: Path, stats_json: Path | None = None, min_views: int = 50) -> dict[str, Any]:
    by_plat = load_latest_surface_rows(insights_dir, stats_json)
    surfaces_report: dict[str, Any] = {}

    ret15_edges = [("<15%", -1e9, 15.0), ("15-25%", 15.0, 25.0), ("25-35%", 25.0, 35.0), (">=35%", 35.0, 1e9)]
    ret7_edges = [("<20%", -1e9, 20.0), ("20-35%", 20.0, 35.0), ("35-50%", 35.0, 50.0), (">=50%", 50.0, 1e9)]

    for plat, all_rows in by_plat.items():
        mature = [r for r in all_rows if r["views"] >= min_views]
        immature_cnt = len(all_rows) - len(mature)
        if not mature:
            surfaces_report[plat] = {
                "total_rows": len(all_rows),
                "mature_rows": 0,
                "immature_excluded": immature_cnt,
                "median_views": None,
                "breakout_threshold_5x": None,
                "breakouts": 0,
                "metric_predictors": {},
            }
            continue
        med = float(statistics.median(r["views"] for r in mature))
        thresh = 5.0 * med
        breakout_cnt = sum(1 for r in mature if r["views"] >= thresh)

        predictors: dict[str, Any] = {}
        for m in METRICS:
            pairs = [
                (float(r[m]), math.log10(max(1.0, r["views"])), r["views"] >= thresh)
                for r in mature if isinstance(r.get(m), (int, float))
            ]
            if len(pairs) < 4:
                continue
            xs = [p[0] for p in pairs]
            ys = [p[1] for p in pairs]
            lbls = [p[2] for p in pairs]
            predictors[m] = {
                "n": len(pairs),
                "spearman_rho": spearman_rho(xs, ys),
                "pearson_r_log10": pearson_r(xs, ys),
                "roc_auc_5x_breakout": roc_auc(xs, lbls),
                "median_all": round(statistics.median(xs), 2),
                "median_breakout": round(statistics.median([x for x, _, b in pairs if b]), 2) if any(lbls) else None,
                "median_non_breakout": round(statistics.median([x for x, _, b in pairs if not b]), 2) if any(not b for b in lbls) else None,
            }

        surfaces_report[plat] = {
            "total_rows": len(all_rows),
            "mature_rows": len(mature),
            "immature_excluded": immature_cnt,
            "median_views": round(med, 1),
            "breakout_threshold_5x": round(thresh, 1),
            "breakouts": breakout_cnt,
            "breakout_rate_pct": round(breakout_cnt / len(mature) * 100.0, 1),
            "metric_predictors": predictors,
            "ret15_buckets": _bucket_stats(mature, "retention_15s", thresh, ret15_edges) if "retention_15s" in predictors else [],
            "ret7_buckets": _bucket_stats(mature, "retention_7s", thresh, ret7_edges) if "retention_7s" in predictors else [],
        }

    # Audit YouTube telemetry gap explicitly
    yt_gap = {
        "youtube_insights_dir_present": (REPO_ROOT / "aidiaries-stats" / "youtube-insights").exists(),
        "missing_fields": [
            "engaged_views",
            "engaged_to_public_ratio",
            "viewed_vs_swiped_away_pct",
            "yt_avg_pct_viewed",
            "long_impressions_ctr",
            "long_avd_s",
        ],
        "recommendation": "Export YouTube Studio Shorts & Longs CSV/JSON into aidiaries-stats/youtube-insights/ using youtube_insights_template.json so Engaged Views + VvS feed this regression directly.",
    }

    return {
        "min_views_maturity_filter": min_views,
        "snapshot_count": len(list(insights_dir.glob("2026-*.json"))),
        "surfaces": surfaces_report,
        "youtube_telemetry_gap": yt_gap,
    }


def render_markdown(report: dict[str, Any]) -> str:
    lines = [
        "# Breakout Predictor Regression Report (`tools/analytics/breakout_regression.py`)",
        "",
        f"- **Owner-insights snapshots scanned:** `{report['snapshot_count']}`",
        f"- **Maturity filter:** `views >= {report['min_views_maturity_filter']}` (excludes newborn `<50`-view artifacts with `100%` single-viewer retention)",
        f"- **YouTube insights directory present:** `{report['youtube_telemetry_gap']['youtube_insights_dir_present']}`",
        "",
        "## Cross-Surface Predictor Summary",
        "",
        "| Surface | Mature `n` | Excluded (`<50`) | Median Views | `>=5x` Breakouts | Strongest Predictor (ROC-AUC / Spearman `rho`) |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for plat, s in report["surfaces"].items():
        if not s["mature_rows"]:
            lines.append(f"| {plat} | 0 | {s['immature_excluded']} | — | 0 | *No mature rows* |")
            continue
        preds = s.get("metric_predictors") or {}
        if preds:
            best_m, best_d = max(
                preds.items(),
                key=lambda kv: (kv[1].get("roc_auc_5x_breakout") or 0.0, abs(kv[1].get("spearman_rho") or 0.0)),
            )
            best_str = f"`{best_m}` (`AUC={best_d['roc_auc_5x_breakout']}`, `rho={best_d['spearman_rho']}`)"
        else:
            best_str = "*Retention/engagement telemetry unavailable on this surface*"
        lines.append(
            f"| {plat} | {s['mature_rows']} | {s['immature_excluded']} | {s['median_views']:.0f} | "
            f"{s['breakouts']} ({s['breakout_rate_pct']}%) | {best_str} |"
        )

    for plat, s in report["surfaces"].items():
        preds = s.get("metric_predictors") or {}
        if not preds:
            continue
        lines.extend([
            "",
            f"## {plat} (`n={s['mature_rows']}`, median=`{s['median_views']:.0f}`, `>=5x` threshold=`{s['breakout_threshold_5x']:.0f}`)",
            "",
            "| Metric | `n` | Spearman `rho` (`log10` views) | Pearson `r` | `>=5x` Breakout ROC-AUC | Median Non-Breakout | Median Breakout |",
            "|---|---:|---:|---:|---:|---:|---:|",
        ])
        for m, d in sorted(preds.items(), key=lambda kv: -(kv[1].get("roc_auc_5x_breakout") or 0.0)):
            lines.append(
                f"| `{m}` | {d['n']} | {d['spearman_rho']} | {d['pearson_r_log10']} | "
                f"**{d['roc_auc_5x_breakout']}** | {d['median_non_breakout']} | {d['median_breakout']} |"
            )

        if s.get("ret15_buckets"):
            lines.extend([
                "",
                f"### `{plat}` — `retention_15s` Bucket Lift",
                "",
                "| `retention_15s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |",
                "|---|---:|---:|---:|---:|---:|",
            ])
            for b in s["ret15_buckets"]:
                lines.append(
                    f"| `{b['bucket']}` | {b['n']} | {b['median_views']} | {b['max_views']} | "
                    f"{b['breakout_rate_pct']}% | {b['median_follows_per_1k']} |"
                )

        if s.get("ret7_buckets"):
            lines.extend([
                "",
                f"### `{plat}` — `retention_7s` Hook-Cliff Lift",
                "",
                "| `retention_7s` Bucket | `n` | Median Views | Max Views | `>=5x` Breakout Rate | Median Follows / 1K |",
                "|---|---:|---:|---:|---:|---:|",
            ])
            for b in s["ret7_buckets"]:
                lines.append(
                    f"| `{b['bucket']}` | {b['n']} | {b['median_views']} | {b['max_views']} | "
                    f"{b['breakout_rate_pct']}% | {b['median_follows_per_1k']} |"
                )

    lines.extend([
        "",
        "## YouTube Telemetry Gap Audit",
        "",
        f"- **Missing fields preventing YT regression:** `{', '.join(report['youtube_telemetry_gap']['missing_fields'])}`",
        f"- **Action:** {report['youtube_telemetry_gap']['recommendation']}",
        "",
    ])
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Empirical breakout predictor regression on Hawk3 stats.")
    ap.add_argument("--insights-dir", type=Path, default=REPO_ROOT / "aidiaries-stats" / "owner-insights")
    ap.add_argument("--stats-json", type=Path, default=REPO_ROOT / "aidiaries-stats" / "stats.json")
    ap.add_argument("--min-views", type=int, default=50)
    ap.add_argument("--out-json", type=Path, default=None)
    ap.add_argument("--out-md", type=Path, default=None)
    args = ap.parse_args(argv)

    rep = analyze(args.insights_dir, args.stats_json, min_views=args.min_views)
    md = render_markdown(rep)

    if args.out_json:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(json.dumps(rep, indent=2) + "\n", encoding="utf-8")
    if args.out_md:
        args.out_md.parent.mkdir(parents=True, exist_ok=True)
        args.out_md.write_text(md, encoding="utf-8")
    if not args.out_md and not args.out_json:
        print(md)
    else:
        print(f"OK: analyzed {len(rep['surfaces'])} surfaces across {rep['snapshot_count']} snapshots")
    return 0


if __name__ == "__main__":
    sys.exit(main())
