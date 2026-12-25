"""
engine/audio_synth.py — 48kHz Circular-Reverb Foley + Shepard Rising-Pitch Loop Synth

Rules enforced:
- No narration, zero voice.
- Clicks, pops, boings, squeaks, impacts, chimes with Shepard rising pitch where
  FINAL NOTE EQUALS FIRST (`frac = N/N == 1.0 == 0.0` octave-invariant Shepard bell!).
- Exact circular buffer wrap (`idx % n_samples`) so loop seam has zero audio click/pop.
- Peak normalized to -1.8 dBFS (strictly under the -1.0 dBFS hard gate).
"""

from __future__ import annotations

import math
import wave
from pathlib import Path
from typing import Any

import numpy as np

SR = 48000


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


def shepard_tone(dur_s: float, phase_0_1: float, kind: str = "click", gain: float = 0.5) -> np.ndarray:
    """
    Synthesizes an octave-invariant Shepard note so `phase_0_1` rising from 0 -> (N-1)/N -> 1.0
    sounds strictly higher on every hit while phase=1.0 equals phase=0.0 bit-for-bit!
    """
    n = max(16, int(round(dur_s * SR)))
    t = np.arange(n, dtype=np.float32) / float(SR)
    frac = float(phase_0_1) % 1.0

    # 4-octave Shepard stack centered around f_center = 520 Hz
    f_low = 130.0
    f_center_log = math.log2(520.0)
    sig = np.zeros(n, dtype=np.float32)
    for k in range(4):
        freq = f_low * (2.0 ** (k + frac))
        dist = (math.log2(freq) - f_center_log) / 2.0  # in [-1, 1]
        if abs(dist) < 1.0:
            w = 0.5 * (1.0 + math.cos(math.pi * dist))
            if kind == "boing":
                # Bouncy pitch-bend upward chirp!
                f_curve = freq * (0.82 + 0.28 * (1.0 - np.exp(-t * 18.0)))
                ph = 2.0 * math.pi * np.cumsum(f_curve) / float(SR)
                sig += float(w) * np.sin(ph)
            elif kind == "squeak":
                f_curve = freq * 1.8 * (1.0 + 0.18 * np.sin(2.0 * math.pi * 26.0 * t))
                ph = 2.0 * math.pi * np.cumsum(f_curve) / float(SR)
                sig += float(w) * np.sin(ph)
            else:
                sig += float(w) * (0.78 * np.sin(2.0 * math.pi * freq * t) + 0.22 * np.sin(4.0 * math.pi * freq * t))

    if kind == "click":
        env = np.exp(-t * 42.0)
        rng = np.random.default_rng(1007)
        transient = rng.normal(0.0, 0.28, size=n).astype(np.float32) * np.exp(-t * 180.0)
        mono = (sig * env + transient) * gain
    elif kind == "pop":
        env = np.sin(np.minimum(1.0, t * 240.0) * math.pi * 0.5) * np.exp(-t * 28.0)
        mono = sig * env * gain
    elif kind == "boing":
        env = np.exp(-t * 10.5)
        mono = sig * env * gain
    elif kind == "squeak":
        env = np.sin(np.minimum(1.0, t * 140.0) * math.pi * 0.5) * np.exp(-t * 22.0)
        mono = sig * env * (gain * 0.82)
    elif kind == "impact":
        env = np.exp(-t * 16.0)
        thump = np.sin(2.0 * math.pi * (95.0 * np.exp(-t * 14.0) + 42.0) * t) * np.exp(-t * 19.0)
        mono = (0.55 * sig * env + 0.65 * thump) * gain
    else:  # chime / laser
        env = np.exp(-t * 13.0)
        mono = sig * env * gain

    return mono


def synthesize_loop_wav(
    out_wav: Path,
    duration_s: float,
    events: list[dict[str, Any]],
    seed: int = 42,
) -> dict[str, Any]:
    """
    Renders a seamless circular-wrapped stereo 48kHz WAV of exact `duration_s` (7, 10, or 13s).
    Each event: {"t": float_seconds, "kind": "click|pop|boing|squeak|impact|chime",
                 "pitch_step": float_0_to_1, "pan": float_-1_to_1, "gain": float}.
    Guarantees final note wrap == first note!
    """
    n_samples = int(round(duration_s * SR))
    buf = np.zeros((n_samples, 2), dtype=np.float32)

    # Subtle warm studio room bed (exact integer harmonic waves so F_end -> F_start is bit-continuous!)
    t_bed = np.arange(n_samples, dtype=np.float32) / float(duration_s * SR)
    bed = 0.006 * np.sin(2.0 * math.pi * round(duration_s * 110.0) * t_bed)
    buf[:, 0] += bed
    buf[:, 1] += bed

    n_ev = max(1, len(events))
    for idx, ev in enumerate(events):
        t_ev = float(ev.get("t", 0.0)) % duration_s
        kind = str(ev.get("kind", "pop"))
        # If pitch_step not explicitly set, climb evenly from 0/N to (N-1)/N so step N wraps to step 0!
        p_step = float(ev.get("pitch_step", idx / float(n_ev))) % 1.0
        gain = float(ev.get("gain", 0.55))
        pan = max(-0.85, min(0.85, float(ev.get("pan", 0.0))))

        dur_map = {"click": 0.09, "pop": 0.14, "boing": 0.30, "squeak": 0.13, "impact": 0.26, "chime": 0.28}
        mono = shepard_tone(dur_map.get(kind, 0.16), p_step, kind=kind, gain=gain)

        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        st = np.column_stack([mono * gl, mono * gr]).astype(np.float32)

        s_idx = int(round(t_ev * SR)) % n_samples
        _add_circular(buf, s_idx, st)
        # Circular soft room early reflection (+29ms & +53ms)
        _add_circular(buf, s_idx + int(0.029 * SR), st[:, ::-1] * 0.18)
        _add_circular(buf, s_idx + int(0.053 * SR), st * 0.09)

    peak = float(np.max(np.abs(buf)))
    target_lin = 10.0 ** (-1.8 / 20.0)  # -1.8 dBFS (safely under -1.0 dBFS hard gate)
    if peak > 1e-6:
        buf *= (target_lin / peak)

    pcm16 = np.clip(buf * 32767.0, -32767, 32767).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm16.tobytes())

    return {"duration_s": duration_s, "samples": n_samples, "events": len(events), "target_peak_dbfs": -1.8}
