#!/usr/bin/env python3
"""
synth_audio.py — Shared Circular Shepard-Tone Audio Synthesizer (48 kHz, 6.000s exact).

Laws enforced:
- 48,000 Hz stereo, exact 288,000 samples (6.000s).
- Phone-audible midrange clicks/clinks (800Hz - 3.6kHz).
- 3-octave Shepard spectral envelope centered at 1250Hz so pitch rises endlessly across 3+ loops.
- 3-tap room reverb folded circularly onto 0.0s (zero tail truncation).
- -52 dBFS room bed with 20ms equal-power seam crossfade.
- Peak normalized to -1.5 dBFS, zero fade-out, zero resolving sting.
"""

from __future__ import annotations

import argparse
import json
import math
import wave
from pathlib import Path
import numpy as np

SR = 48000
DUR_S = 6.0
N_SAMPLES = int(SR * DUR_S)  # 288,000 exact


def shepard_envelope(freq_hz: float, center_hz: float = 1250.0, sigma_oct: float = 0.85) -> float:
    oct_dist = math.log2(max(20.0, freq_hz) / center_hz)
    return math.exp(-0.5 * (oct_dist / sigma_oct) ** 2)


def add_circular(buf: np.ndarray, start_idx: int, sig: np.ndarray, pan: float = 0.0):
    """Add mono transient circularly so reverb/decay wraps seamlessly onto 0.0s."""
    n = sig.shape[0]
    idx = (np.arange(n) + start_idx) % N_SAMPLES
    lg = math.sqrt(max(0.0, (1.0 - pan) * 0.5)) * 1.4142
    rg = math.sqrt(max(0.0, (1.0 + pan) * 0.5)) * 1.4142
    np.add.at(buf[:, 0], idx, sig * lg)
    np.add.at(buf[:, 1], idx, sig * rg)


def synth_shepard_hit(step_frac: float, kind: str = "ivory", amp: float = 0.7, seed: int = 1) -> np.ndarray:
    """Synthesize a crisp phone-audible midrange tactile click with 3-octave Shepard partials."""
    rng = np.random.default_rng(seed)
    dur = 0.16 if kind == "slam" else (0.075 if kind == "tick" else 0.11)
    n = int(dur * SR)
    t = np.arange(n, dtype=np.float64) / SR

    # Base pitch rises cleanly 1 full octave over step_frac in [0, 1)
    base_f = 625.0 * (2.0 ** (step_frac % 1.0))
    sig = np.zeros(n, dtype=np.float64)

    # 3-octave Shepard bank centered around 1250 Hz (bandpass 800Hz - 3.6kHz sweet spot)
    for oct_shift in (-1, 0, 1, 2):
        f = base_f * (2.0 ** oct_shift)
        if f < 420.0 or f > 4200.0:
            continue
        w = shepard_envelope(f, center_hz=1250.0, sigma_oct=0.85)
        decay = 38.0 if kind == "tick" else (24.0 if kind == "slam" else 34.0)
        sig += w * np.sin(2.0 * math.pi * f * t) * np.exp(-t * decay)
        # Subtle wood/ivory 2.3x body overtone
        f2 = f * 2.18
        if f2 <= 4200.0:
            sig += 0.28 * w * np.sin(2.0 * math.pi * f2 * t) * np.exp(-t * (decay * 1.7))

    # Crisp tactile attack transient (bandlimited noise impulse)
    noise = rng.standard_normal(n)
    k = np.ones(6, dtype=np.float64) / 6.0
    n_filt = np.convolve(noise, k, mode="same")
    # Highpass diff to keep it in 800Hz-3.6kHz phone speaker clarity
    n_hp = np.diff(n_filt, prepend=n_filt[0]) * 3.5
    click_decay = 160.0 if kind == "tick" else (95.0 if kind == "slam" else 135.0)
    sig += n_hp * np.exp(-t * click_decay) * (0.55 if kind == "slam" else 0.42)

    if kind == "slam":
        # Heavy tactile mid-low marble thud (still phone-audible ~260Hz-950Hz)
        f_thud = np.linspace(440.0, 165.0, n)
        sig += 0.65 * np.sin(2.0 * math.pi * np.cumsum(f_thud) / SR) * np.exp(-t * 22.0)

    # 1.5ms crisp attack ramp
    att = max(1, int(0.0015 * SR))
    sig[:att] *= np.linspace(0.0, 1.0, att)
    return (sig * amp).astype(np.float64)


def apply_circular_reverb(buf: np.ndarray) -> np.ndarray:
    """3-tap studio room reverb folded circularly onto 0.0s."""
    out = buf.copy()
    taps = [
        (int(0.019 * SR), 0.20, True),
        (int(0.043 * SR), 0.13, False),
        (int(0.079 * SR), 0.08, True),
    ]
    for delay, gain, swap in taps:
        rolled = np.roll(buf, delay, axis=0)
        if swap:
            rolled = rolled[:, ::-1]
        out += rolled * gain
    return out


def make_room_bed(seed: int = 42, target_dbfs: float = -52.0) -> np.ndarray:
    """Subtle -52 dBFS studio room air with 20ms equal-power circular seam crossfade."""
    rng = np.random.default_rng(seed)
    xf = int(0.020 * SR)  # 20ms = 960 samples
    raw = rng.standard_normal((N_SAMPLES + xf, 2))
    # Gentle low-pass smoothing for warm studio room tone
    k = np.ones(24, dtype=np.float64) / 24.0
    for ch in range(2):
        raw[:, ch] = np.convolve(raw[:, ch], k, mode="same")

    bed = raw[:N_SAMPLES].copy()
    tail = raw[N_SAMPLES:]
    theta = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
    bed[:xf] = bed[:xf] * np.sin(theta) + tail * np.cos(theta)

    rms = math.sqrt(float(np.mean(bed ** 2))) + 1e-12
    gain = (10.0 ** (target_dbfs / 20.0)) / rms
    return bed * gain


def build_domino_droste_audio(out_wav: Path, seed: int = 101) -> dict:
    """
    9-step Shepard ivory clicks:
      F0018, F0046, F0070, F0091, F0140, slam F0220, soft dive ticks F0272, F0314, F0348.
    """
    events = [
        (18,  0 / 9, "ivory", 0.68, -0.25),
        (46,  1 / 9, "ivory", 0.72, -0.18),
        (70,  2 / 9, "ivory", 0.76, -0.10),
        (91,  3 / 9, "ivory", 0.80, -0.02),
        (140, 4 / 9, "ivory", 0.84,  0.06),
        (220, 5 / 9, "slam",  1.00,  0.00),
        (272, 6 / 9, "tick",  0.46,  0.10),
        (314, 7 / 9, "tick",  0.48, -0.08),
        (348, 8 / 9, "tick",  0.50,  0.00),
    ]
    buf = np.zeros((N_SAMPLES, 2), dtype=np.float64)
    for idx, (frame, step_frac, kind, amp, pan) in enumerate(events):
        start_idx = int(round(((frame - 1) / 60.0) * SR)) % N_SAMPLES
        hit = synth_shepard_hit(step_frac, kind=kind, amp=amp, seed=seed + idx * 17)
        add_circular(buf, start_idx, hit, pan=pan)

    buf = apply_circular_reverb(buf)
    buf += make_room_bed(seed=seed + 999, target_dbfs=-52.0)

    # Peak normalize cleanly to -1.5 dBFS (zero fade-out, zero resolving sting)
    peak = float(np.max(np.abs(buf))) + 1e-12
    target_peak = 10.0 ** (-1.5 / 20.0)
    buf = buf * (target_peak / peak)
    peak_dbfs = 20.0 * math.log10(float(np.max(np.abs(buf))) + 1e-12)

    pcm = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    return {
        "preset": "01_domino_droste",
        "sample_rate": SR,
        "samples": N_SAMPLES,
        "duration_s": round(N_SAMPLES / SR, 4),
        "events": len(events),
        "peak_dbfs": round(peak_dbfs, 2),
        "out": str(out_wav),
    }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--loop", required=True, help="Loop slug (e.g. 01_domino_droste)")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--seed", type=int, default=101)
    args = ap.parse_args()
    if args.loop == "01_domino_droste":
        info = build_domino_droste_audio(args.out, seed=args.seed)
    else:
        raise ValueError(f"Unsupported loop audio: {args.loop}")
    print(json.dumps(info))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
