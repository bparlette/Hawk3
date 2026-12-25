"""
engine/measure_proven_channels.py — Live Proven-Channel Benchmark & RAM Audio Profiler

Measures recent Shorts (n=15) across the 4 target proven channels:
  1. BallVerse    (@BallVerse22)
  2. GridLoops    (@gridloops)
  3. Oddlume      (@oddlumelab)
  4. Zack D. Films (@zackdfilms)

Records: verified handle, subscriber count, recent median views, recent median views/day,
recent median duration, recent top-10 videos (title, views, age_days, views/day, duration),
and in-memory acoustic telemetry (Integrated LUFS, max/mean dBFS, onset hits/sec, spectral
centroid Hz) without saving or copying any source audio file.
"""

from __future__ import annotations

import concurrent.futures
import datetime
import json
import re
import shutil
import statistics
import subprocess
import time
from pathlib import Path
from typing import Any

import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
YTDLP = shutil.which("yt-dlp") or "/opt/homebrew/bin/yt-dlp"

CHANNELS = [
    ("BallVerse", "https://www.youtube.com/@ballverse22/shorts"),
    ("GridLoops", "https://www.youtube.com/@gridloops/shorts"),
    ("Oddlume", "https://www.youtube.com/@oddlumelab/shorts"),
    ("ZackDFilms", "https://www.youtube.com/@zackdfilms/shorts"),
]


def fetch_channel_ids(label: str, url: str, n: int = 15) -> tuple[str, dict[str, Any]]:
    p = subprocess.run(
        [YTDLP, "--flat-playlist", "--playlist-end", str(n), "-J", url],
        capture_output=True, text=True,
    )
    if p.returncode != 0 or not p.stdout.strip():
        return label, {"error": p.stderr[:250]}
    d = json.loads(p.stdout)
    ids = [e.get("id") for e in (d.get("entries") or [])[:n] if e.get("id")]
    return label, {
        "channel": d.get("channel"),
        "handle": d.get("uploader_id"),
        "channel_id": d.get("channel_id"),
        "followers": d.get("channel_follower_count"),
        "ids": ids,
    }


def fetch_vid(vid: str, now_ts: float) -> dict[str, Any] | None:
    p = subprocess.run(
        [YTDLP, "--skip-download", "--no-warnings", "-J", f"https://www.youtube.com/watch?v={vid}"],
        capture_output=True, text=True,
    )
    if p.returncode != 0 or not p.stdout.strip():
        return None
    d = json.loads(p.stdout)
    ts = d.get("timestamp") or d.get("release_timestamp")
    up = d.get("upload_date") or ""
    if ts:
        age_days = max(0.04, (now_ts - float(ts)) / 86400.0)
    elif len(up) == 8:
        dt = datetime.datetime.strptime(up, "%Y%m%d")
        age_days = max(0.25, (datetime.datetime.now() - dt).total_seconds() / 86400.0)
    else:
        age_days = 1.0
    views = int(d.get("view_count") or 0)
    return {
        "id": vid,
        "title": d.get("title"),
        "views": views,
        "upload_date": up,
        "age_days": round(age_days, 2),
        "views_per_day": int(round(views / age_days)),
        "duration_s": d.get("duration"),
        "likes": d.get("like_count"),
        "comments": d.get("comment_count"),
        "handle": d.get("uploader_id"),
        "followers": d.get("channel_follower_count"),
    }


def measure_audio_stream(vid: str) -> dict[str, Any]:
    yt = subprocess.Popen(
        [YTDLP, "-f", "ba", "-o", "-", "--no-warnings", f"https://www.youtube.com/watch?v={vid}"],
        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    raw_audio, _ = yt.communicate(timeout=30)
    if not raw_audio:
        return {"video_id": vid, "error": "empty stream"}

    ff = subprocess.run(
        ["ffmpeg", "-nostdin", "-i", "pipe:0", "-af", "volumedetect,ebur128=peak=true", "-f", "null", "-"],
        input=raw_audio, capture_output=True,
    )
    err = ff.stderr.decode("utf-8", errors="ignore")
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", err)
    m_mean = re.search(r"mean_volume:\s*([-\d.]+)\s*dB", err)
    m_lufs = re.findall(r"I:\s*([-\d.]+)\s*LUFS", err)
    m_lra = re.findall(r"LRA:\s*([-\d.]+)\s*LU", err)

    ff_pcm = subprocess.run(
        ["ffmpeg", "-nostdin", "-v", "error", "-i", "pipe:0", "-ac", "1", "-ar", "24000", "-f", "f32le", "pipe:1"],
        input=raw_audio, capture_output=True,
    )
    pcm = np.frombuffer(ff_pcm.stdout, dtype=np.float32)
    dur = len(pcm) / 24000.0 if len(pcm) else 1.0
    hop = 480
    n_hops = len(pcm) // hop
    if n_hops > 5:
        rms = np.sqrt(np.mean(pcm[: n_hops * hop].reshape(n_hops, hop) ** 2, axis=1))
        diff = np.maximum(0.0, np.diff(rms))
        thresh = max(0.012, float(np.percentile(diff, 84)))
        peaks = [
            i for i in range(1, len(diff) - 1)
            if diff[i] > thresh and diff[i] >= diff[i - 1] and diff[i] >= diff[i + 1]
        ]
        hits_per_sec = round(len(peaks) / dur, 2)
        n_fft = min(len(pcm), 24000 * 12)
        spec = np.abs(np.fft.rfft(pcm[:n_fft]))
        freqs = np.fft.rfftfreq(n_fft, 1 / 24000.0)
        mask = (freqs >= 120) & (freqs <= 4500)
        centroid_hz = round(float(np.sum(freqs[mask] * spec[mask]) / max(1e-9, np.sum(spec[mask]))), 1)
    else:
        hits_per_sec, centroid_hz = 0.0, 0.0

    return {
        "video_id": vid,
        "duration_s": round(dur, 2),
        "integrated_lufs": float(m_lufs[-1]) if m_lufs else None,
        "lra_lu": float(m_lra[-1]) if m_lra else None,
        "max_volume_db": float(m_max.group(1)) if m_max else None,
        "mean_volume_db": float(m_mean.group(1)) if m_mean else None,
        "measured_hits_per_sec": hits_per_sec,
        "spectral_centroid_hz": centroid_hz,
    }


def main() -> None:
    now_ts = time.time()
    report: dict[str, Any] = {
        "measured_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "channels": {},
        "audio_measurements": {},
    }

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        ch_infos = dict(ex.map(lambda c: fetch_channel_ids(c[0], c[1], 15), CHANNELS))

    all_tasks = [(label, vid) for label, info in ch_infos.items() for vid in info.get("ids", [])]
    by_ch: dict[str, list[dict[str, Any]]] = {k: [] for k in ch_infos}

    with concurrent.futures.ThreadPoolExecutor(max_workers=12) as ex:
        futs = {ex.submit(fetch_vid, vid, now_ts): (label, vid) for label, vid in all_tasks}
        for fut in concurrent.futures.as_completed(futs):
            label, _ = futs[fut]
            res = fut.result()
            if res:
                by_ch[label].append(res)

    for label, info in ch_infos.items():
        vids = by_ch.get(label, [])
        order = {v: i for i, v in enumerate(info.get("ids", []))}
        vids.sort(key=lambda x: order.get(x["id"], 999))
        views_list = [v["views"] for v in vids]
        vpd_list = [v["views_per_day"] for v in vids]
        dur_list = [v["duration_s"] for v in vids if v.get("duration_s")]
        top10 = sorted(vids, key=lambda x: x["views"], reverse=True)[:10]
        report["channels"][label] = {
            "channel": info.get("channel"),
            "verified_handle": vids[0].get("handle") if vids else info.get("handle"),
            "followers": vids[0].get("followers") if vids else info.get("followers"),
            "recent_sample_n": len(vids),
            "recent_median_views": int(statistics.median(views_list)) if views_list else 0,
            "recent_median_views_per_day": int(statistics.median(vpd_list)) if vpd_list else 0,
            "recent_median_duration_s": round(float(statistics.median(dur_list)), 1) if dur_list else 0,
            "recent_max_views": max(views_list) if views_list else 0,
            "recent_top_10": top10,
        }
        if top10:
            try:
                report["audio_measurements"][label] = measure_audio_stream(top10[0]["id"])
            except Exception as exc:
                report["audio_measurements"][label] = {"video_id": top10[0]["id"], "error": str(exc)}

    out_json = ROOT_DIR / "proven_channels_benchmark.json"
    out_json.write_text(json.dumps(report, indent=2), encoding="utf-8")

    for label, c in report["channels"].items():
        aud = report["audio_measurements"].get(label, {})
        print(
            f"=== {label} ({c['verified_handle']}, subs={c['followers']}) | "
            f"n={c['recent_sample_n']} med_views={c['recent_median_views']:,} "
            f"med_vpd={c['recent_median_views_per_day']:,}/d med_dur={c['recent_median_duration_s']}s ==="
        )
        print(
            f"  AUDIO [{aud.get('video_id')}]: LUFS={aud.get('integrated_lufs')}, "
            f"max={aud.get('max_volume_db')} dB, mean={aud.get('mean_volume_db')} dB, "
            f"hits/s={aud.get('measured_hits_per_sec')}, centroid={aud.get('spectral_centroid_hz')} Hz"
        )
        for idx, t in enumerate(c["recent_top_10"], 1):
            print(
                f"  #{idx:02d}: {t['id']} | {t['views']:>10,} views | "
                f"{t['views_per_day']:>9,}/d | {t['age_days']:>5}d | {t['duration_s']}s | {t['title']}"
            )


if __name__ == "__main__":
    main()
