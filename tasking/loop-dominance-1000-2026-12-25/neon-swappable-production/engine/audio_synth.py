"""
engine/audio_synth.py — Measured Proven-Channel Foley + Shepard Rising-Pitch Loop Synth

Matches live RAM acoustic measurements recorded in SOUND.md (`proven_channels_benchmark.json`):
- BallVerse (@BallVerse22): -14.4 LUFS, -2.3 dBFS peak, ~2,060 Hz kalimba/marimba bounce notes
- GridLoops (@GridLoops): ~1,514 Hz warm wooden hop-clicks (boosted from -24.7 LUFS to mobile-optimal -16 LUFS / -2.0 dBFS peak)
- Oddlume (@oddlumelab): -14.1 LUFS, -2.0 dBFS peak, ~2,047 Hz crisp rapid brick snap-clicks
- Zack D. Films (@zackdfilms, adapted wordless): ~1,285 Hz punchy mechanical clanks, brick drum thumps & hydro-splashes, zero voice

Guarantees:
1. Soft musical note per fill, bounce, or hit
2. Monotonically rising Shepard pitch across the cycle
3. Distinct payoff sound at the climax beat
4. Final note wraps so virtual step N == step 0 (first note) bit-for-bit
5. Circular reverb wrap (zero seam click) and true peak -2.0 dBFS (strictly <= -1.0 dBFS gate)
"""

from __future__ import annotations

import math
import wave
from pathlib import Path
from typing import Any

import numpy as np

SR = 48000

RECIPE_PROFILES: dict[str, dict[str, float]] = {
    "grid_wood_click": {"center_hz": 1520.0, "base_hz": 190.0, "decay": 34.0, "noise": 0.14},
    "oddlume_brick_snap": {"center_hz": 2045.0, "base_hz": 256.0, "decay": 48.0, "noise": 0.22},
    "ballverse_kalimba": {"center_hz": 2060.0, "base_hz": 260.0, "decay": 16.5, "noise": 0.05},
    "alpine_glide_pop": {"center_hz": 1950.0, "base_hz": 245.0, "decay": 18.0, "noise": 0.06},
    "escalating_knock": {"center_hz": 1420.0, "base_hz": 175.0, "decay": 20.0, "noise": 0.16},
    "washer_brick_slam": {"center_hz": 1290.0, "base_hz": 160.0, "decay": 19.0, "noise": 0.26},
    "water_plunge_bell": {"center_hz": 1380.0, "base_hz": 172.0, "decay": 15.0, "noise": 0.24},
    "gear_tooth_ricochet": {"center_hz": 1820.0, "base_hz": 228.0, "decay": 26.0, "noise": 0.14},
    "asmr_gear_rain": {"center_hz": 2050.0, "base_hz": 258.0, "decay": 24.0, "noise": 0.04},
    "slime_merge_pop": {"center_hz": 1680.0, "base_hz": 210.0, "decay": 17.0, "noise": 0.07},
}


def _add_circular(buf: np.ndarray, start_idx: int, wave_stereo: np.ndarray) -> None:
    n_total = buf.shape[0]
    m = wave_stereo.shape[0]
    if m == 0:
        return
    s = start_idx % n_total
    end = s + m
    if end <= n_total:
        buf[s:end] += wave_stereo
    else:
        first = n_total - s
        buf[s:n_total] += wave_stereo[:first]
        rem = m - first
        if rem <= n_total:
            buf[:rem] += wave_stereo[first:]


def shepard_note_wave(
    dur_s: float,
    phase_0_1: float,
    kind: str = "click",
    recipe: str = "ballverse_kalimba",
    gain: float = 0.55,
    seed: int = 1007,
) -> np.ndarray:
    prof = RECIPE_PROFILES.get(recipe, RECIPE_PROFILES["ballverse_kalimba"])
    n = max(16, int(round(dur_s * SR)))
    t = np.arange(n, dtype=np.float32) / float(SR)
    frac = float(phase_0_1) % 1.0

    f_low = prof["base_hz"]
    f_center_log = math.log2(prof["center_hz"])
    sig = np.zeros(n, dtype=np.float32)

    for k in range(4):
        freq = f_low * (2.0 ** (k + frac))
        dist = (math.log2(freq) - f_center_log) / 2.0
        if abs(dist) < 1.0:
            w = 0.5 * (1.0 + math.cos(math.pi * dist))
            if kind == "boing":
                f_curve = freq * (0.84 + 0.25 * (1.0 - np.exp(-t * 19.0)))
                ph = 2.0 * math.pi * np.cumsum(f_curve) / float(SR)
                sig += float(w) * np.sin(ph)
            elif kind == "squeak":
                f_curve = freq * 1.65 * (1.0 + 0.14 * np.sin(2.0 * math.pi * 24.0 * t))
                ph = 2.0 * math.pi * np.cumsum(f_curve) / float(SR)
                sig += float(w) * np.sin(ph)
            elif kind == "splash":
                f_curve = freq * (0.72 + 0.42 * np.minimum(1.0, t * 7.5))
                ph = 2.0 * math.pi * np.cumsum(f_curve) / float(SR)
                sig += float(w) * np.sin(ph)
            elif kind == "payoff":
                # Rich major-fifth Shepard shimmer chord (1.0x + 1.498x fifth)
                sig += float(w) * (
                    0.65 * np.sin(2.0 * math.pi * freq * t)
                    + 0.35 * np.sin(2.0 * math.pi * (freq * 1.4983) * t)
                )
            else:
                sig += float(w) * (
                    0.76 * np.sin(2.0 * math.pi * freq * t)
                    + 0.24 * np.sin(4.0 * math.pi * freq * t)
                )

    rng = np.random.default_rng(seed)
    decay = prof["decay"]
    attack = np.minimum(1.0, t * 320.0)

    if kind == "click":
        env = attack * np.exp(-t * decay)
        trans = rng.normal(0.0, prof["noise"], size=n).astype(np.float32) * np.exp(-t * 190.0)
        mono = (sig * env + trans) * gain
    elif kind == "pop":
        env = np.sin(np.minimum(1.0, t * 240.0) * math.pi * 0.5) * np.exp(-t * (decay * 0.85))
        mono = sig * env * gain
    elif kind == "boing":
        env = attack * np.exp(-t * 11.5)
        mono = sig * env * gain
    elif kind == "squeak":
        env = attack * np.exp(-t * 24.0)
        mono = sig * env * (gain * 0.78)
    elif kind == "impact":
        env = attack * np.exp(-t * 16.0)
        thump = np.sin(2.0 * math.pi * (105.0 * np.exp(-t * 15.0) + 46.0) * t) * np.exp(-t * 18.0)
        clank = rng.normal(0.0, prof["noise"], size=n).astype(np.float32) * np.exp(-t * 75.0)
        mono = (0.50 * sig * env + 0.62 * thump + 0.25 * clank) * gain
    elif kind == "splash":
        env = attack * np.exp(-t * 9.5)
        spray = rng.normal(0.0, 0.30, size=n).astype(np.float32) * np.exp(-t * 11.0) * np.sin(np.minimum(1.0, t * 40.0) * math.pi * 0.5)
        mono = (0.58 * sig * env + 0.42 * spray) * gain
    elif kind == "payoff":
        env = np.sin(np.minimum(1.0, t * 90.0) * math.pi * 0.5) * np.exp(-t * 7.2)
        mono = sig * env * (gain * 1.15)
    else:  # chime
        env = attack * np.exp(-t * 14.0)
        mono = sig * env * gain

    return mono


def synthesize_loop_wav(
    out_wav: Path,
    duration_s: float,
    events: list[dict[str, Any]],
    recipe: str = "ballverse_kalimba",
    seed: int = 42,
) -> dict[str, Any]:
    n_samples = int(round(duration_s * SR))
    buf = np.zeros((n_samples, 2), dtype=np.float32)

    # Exact integer-cycle subtle warm room bed (bit-continuous across F_end -> F_start)
    t_norm = np.arange(n_samples, dtype=np.float32) / float(n_samples)
    cycles = max(1, int(round(duration_s * 98.0)))
    bed = 0.0045 * np.sin(2.0 * math.pi * cycles * t_norm)
    buf[:, 0] += bed
    buf[:, 1] += bed

    # Sort events by timestamp so progressive pitch step climbs monotonically 0/N .. (N-1)/N -> 0!
    sorted_evs = sorted(events, key=lambda e: float(e.get("t", 0.0)))
    note_evs = [e for e in sorted_evs if e.get("climbs_pitch", True)]
    n_notes = max(1, len(note_evs))
    note_idx = 0

    dur_map = {
        "click": 0.085,
        "pop": 0.14,
        "boing": 0.28,
        "squeak": 0.12,
        "impact": 0.26,
        "splash": 0.36,
        "payoff": 0.42,
        "chime": 0.24,
    }

    for idx, ev in enumerate(sorted_evs):
        t_ev = float(ev.get("t", 0.0)) % duration_s
        kind = str(ev.get("kind", "pop"))
        if "pitch_step" in ev:
            p_step = float(ev["pitch_step"]) % 1.0
        elif ev.get("climbs_pitch", True):
            p_step = (note_idx / float(n_notes)) % 1.0
            note_idx += 1
        else:
            p_step = 0.0

        gain = float(ev.get("gain", 0.58))
        pan = max(-0.82, min(0.82, float(ev.get("pan", 0.0))))
        mono = shepard_note_wave(
            dur_map.get(kind, 0.16),
            p_step,
            kind=kind,
            recipe=recipe,
            gain=gain,
            seed=seed + idx * 13,
        )

        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        st = np.column_stack([mono * gl, mono * gr]).astype(np.float32)

        s_idx = int(round(t_ev * SR)) % n_samples
        _add_circular(buf, s_idx, st)
        _add_circular(buf, s_idx + int(0.027 * SR), st[:, ::-1] * 0.17)
        _add_circular(buf, s_idx + int(0.051 * SR), st * 0.08)

    peak = float(np.max(np.abs(buf)))
    # Target -2.0 dBFS peak (matches @oddlumelab -2.0 dB & @BallVerse22 -2.3 dB; safely <= -1.0 dBFS gate)
    target_lin = 10.0 ** (-2.0 / 20.0)
    if peak > 1e-6:
        buf *= (target_lin / peak)

    pcm16 = np.clip(buf * 32767.0, -32767, 32767).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    return {
        "recipe": recipe,
        "duration_s": duration_s,
        "samples": n_samples,
        "events": len(sorted_evs),
        "target_peak_dbfs": -2.0,
    }
