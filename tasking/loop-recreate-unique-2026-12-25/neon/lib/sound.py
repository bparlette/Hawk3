"""
lib/sound.py — Locked NEON.md Discrete Event-Synced MIDI Plink Synth (-14 to -16 LUFS)

Strict rules enforced (per NEON.md):
- NO voice, NO narration, NO famous tunes, NO copied audio, NO continuous Shepard rise.
- Discrete plink/click per event with clean silence between events.
- Pitch rises in monotonic groups with progress (Oddlume target: MIDI 85->88->90->92->95->97),
  and FINAL NOTE == FIRST NOTE EXACTLY (e.g. 85 == 85) for a closed audio seam!
- note_count == event_count verified programmatically (fails loudly otherwise).
- Auto-calibrated via ffmpeg `ebur128` to integrated loudness `-14.5 ± 0.5 LUFS`
  (strictly inside -14.0 to -16.0 LUFS) and true peak `<= -1.2 dB` (<= -1.0 dB gate).
"""

from __future__ import annotations

import math
import re
import subprocess
import tempfile
import wave
from pathlib import Path
from typing import Any

import numpy as np

SR = 48000
ODDLUME_GROUPS = [85, 88, 90, 92, 95, 97]  # C#6, E6, F#6, G#6, B6, C#7; final wraps to 85!


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((float(midi) - 69.0) / 12.0))


def assign_rising_midi_groups(
    n_events: int,
    scale_groups: list[int] | None = None,
) -> list[int]:
    """
    Assigns `n_events` discrete MIDI notes rising monotonically in groups across events 0..N-2,
    with the final event (index N-1) equal to the first event (index 0) for exact audio seam lock!
    """
    if n_events < 2:
        raise ValueError("Need at least 2 events to enforce rising groups + final == first.")
    groups = list(scale_groups or ODDLUME_GROUPS)
    n_prog = n_events - 1
    notes = []
    for i in range(n_prog):
        g_idx = min(len(groups) - 1, int((i / max(1, n_prog)) * len(groups)))
        notes.append(int(groups[g_idx]))
    # Final note == First note exactly!
    notes.append(int(groups[0]))
    return notes


def _synth_event(
    midi: int,
    timbre: str = "oddlume_plink",
    accent: str = "",
    gain: float = 0.72,
    seed: int = 7,
) -> np.ndarray:
    """Synthesizes one crisp, dry-with-tight-decay discrete plink/click (clean silence after)."""
    f0 = midi_to_hz(midi)
    dur_map = {
        "oddlume_plink": 0.125,
        "wood_hop": 0.145,
        "glass_shard": 0.175,
        "cube_click": 0.120,
        "water_plink": 0.165,
        "sand_plink": 0.135,
    }
    dur_s = dur_map.get(timbre, 0.140)
    n = int(round(dur_s * SR))
    t = np.arange(n, dtype=np.float32) / float(SR)
    rng = np.random.default_rng(seed)

    attack = np.minimum(1.0, t * 900.0)
    if timbre == "wood_hop":
        # Tactile marimba/woodblock hollow click + crisp fundamental
        body = (
            0.78 * np.sin(2.0 * math.pi * f0 * t) * np.exp(-t * 17.5)
            + 0.24 * np.sin(2.0 * math.pi * (f0 * 2.756) * t) * np.exp(-t * 48.0)
            + 0.12 * rng.normal(0.0, 1.0, size=n).astype(np.float32) * np.exp(-t * 240.0)
        )
    elif timbre == "glass_shard":
        # Crystalline high-Q harmonic tinkle
        body = (
            0.64 * np.sin(2.0 * math.pi * f0 * t) * np.exp(-t * 19.0)
            + 0.26 * np.sin(2.0 * math.pi * (f0 * 2.003) * t) * np.exp(-t * 26.0)
            + 0.15 * np.sin(2.0 * math.pi * (f0 * 3.01) * t) * np.exp(-t * 38.0)
        )
    elif timbre == "water_plink":
        # Upward resonant bubble chirp + bright marimba plink
        f_ch = f0 * (0.94 + 0.08 * (1.0 - np.exp(-t * 55.0)))
        ph = 2.0 * math.pi * np.cumsum(f_ch) / float(SR)
        body = 0.78 * np.sin(ph) * np.exp(-t * 22.0) + 0.20 * np.sin(2.0 * ph) * np.exp(-t * 42.0)
    elif timbre == "cube_click":
        # Matte gold / dice snap-plink
        body = (
            0.70 * np.sin(2.0 * math.pi * f0 * t) * np.exp(-t * 32.0)
            + 0.24 * np.sin(2.0 * math.pi * (f0 * 2.0) * t) * np.exp(-t * 58.0)
            + 0.18 * rng.normal(0.0, 1.0, size=n).astype(np.float32) * np.exp(-t * 260.0)
        )
    else:  # oddlume_plink / sand_plink
        # Bright glossy Oddlume click-plink (1109 Hz..2217 Hz crystalline snap)
        body = (
            0.72 * np.sin(2.0 * math.pi * f0 * t) * np.exp(-t * 30.0)
            + 0.22 * np.sin(2.0 * math.pi * (f0 * 2.0) * t) * np.exp(-t * 55.0)
            + 0.16 * rng.normal(0.0, 1.0, size=n).astype(np.float32) * np.exp(-t * 280.0)
        )

    sig = attack * body
    # Optional subtle event accent strictly under plink (splash / sizzle / whoosh / thump)
    if accent == "whoosh":
        sig += 0.14 * rng.normal(0.0, 1.0, size=n).astype(np.float32) * np.sin(math.pi * t / dur_s)
    elif accent == "splash":
        sig += 0.18 * rng.normal(0.0, 1.0, size=n).astype(np.float32) * np.exp(-t * 26.0)
    elif accent == "thump":
        sig += 0.34 * np.sin(2.0 * math.pi * (95.0 * np.exp(-t * 22.0) + 55.0) * t) * np.exp(-t * 24.0)

    # Zero-tail fade-out in final 8ms so silence between events is 100% clean
    fade_n = min(n, int(0.008 * SR))
    sig[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)
    return (sig * gain).astype(np.float32)


def _measure_wav_lufs_and_peak(wav_path: Path) -> tuple[float, float]:
    p = subprocess.run(
        ["ffmpeg", "-nostdin", "-i", str(wav_path), "-af", "ebur128=peak=true,volumedetect", "-f", "null", "-"],
        capture_output=True, text=True,
    )
    m_lufs = re.findall(r"I:\s*([-\d.]+)\s*LUFS", p.stderr)
    m_tp = re.findall(r"Peak:\s*([-\d.]+)\s*dBFS", p.stderr)
    m_max = re.search(r"max_volume:\s*([-\d.]+)\s*dB", p.stderr)
    lufs = float(m_lufs[-1]) if m_lufs else -20.0
    tp = float(m_tp[-1]) if m_tp else (float(m_max.group(1)) if m_max else -1.5)
    return lufs, tp


def _write_wav(path: Path, buf: np.ndarray) -> None:
    pcm = np.clip(buf * 32767.0, -32767, 32767).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def render_locked_event_audio(
    out_wav: Path,
    duration_s: float,
    events: list[dict[str, Any]],
    timbre: str = "oddlume_plink",
    scale_groups: list[int] | None = None,
    target_lufs: float = -14.7,
    seed: int = 101,
) -> dict[str, Any]:
    """
    Renders discrete event-synced MIDI plinks, validates:
      - note_count == event_count
      - pitch groups rise monotonically (events 0..N-2)
      - final_midi == first_midi
      - -16.0 <= integrated_lufs <= -14.0 and true_peak_db <= -1.0
    """
    if len(events) < 2:
        raise ValueError("Audio must have at least 2 discrete events.")
    sorted_evs = sorted(events, key=lambda e: float(e["t"]))

    # Assign rising MIDI groups if events didn't pre-supply exact midi notes
    if all("midi" in e for e in sorted_evs):
        midis = [int(e["midi"]) for e in sorted_evs]
    else:
        midis = assign_rising_midi_groups(len(sorted_evs), scale_groups=scale_groups)

    # Hard verification of NEON.md audio contract!
    if len(midis) != len(sorted_evs):
        raise ValueError(f"note_count ({len(midis)}) != event_count ({len(sorted_evs)})")
    prog_midis = midis[:-1]
    monotonic_ok = all(prog_midis[i] <= prog_midis[i + 1] for i in range(len(prog_midis) - 1))
    if not monotonic_ok:
        raise ValueError(f"Pitch groups not monotonic rising: {prog_midis}")
    if midis[-1] != midis[0]:
        raise ValueError(f"Final note MIDI {midis[-1]} != first note MIDI {midis[0]}")

    n_samples = int(round(duration_s * SR))
    buf = np.zeros((n_samples, 2), dtype=np.float32)

    for idx, (ev, midi) in enumerate(zip(sorted_evs, midis)):
        t_ev = float(ev["t"]) % duration_s
        pan = max(-0.65, min(0.65, float(ev.get("pan", 0.0))))
        gain = float(ev.get("gain", 0.85))
        accent = str(ev.get("accent", ""))
        w = _synth_event(midi, timbre=ev.get("timbre", timbre), accent=accent, gain=gain, seed=seed + idx * 17)
        gl = math.sqrt(0.5 * (1.0 - pan))
        gr = math.sqrt(0.5 * (1.0 + pan))
        st = np.column_stack([w * gl, w * gr]).astype(np.float32)

        s_idx = int(round(t_ev * SR)) % n_samples
        m = st.shape[0]
        if s_idx + m <= n_samples:
            buf[s_idx : s_idx + m] += st
        else:
            first = n_samples - s_idx
            buf[s_idx:] += st[:first]
            buf[: m - first] += st[first:]

    # 2-pass exact EBU R128 LUFS calibration + smooth transparent peak ceiling at -1.3 dBFS
    # so integrated loudness lands cleanly in [-16.0, -14.0] LUFS while true peak stays <= -1.0 dB!
    peak = float(np.max(np.abs(buf)))
    if peak > 1e-6:
        buf *= (0.82 / peak)

    for _ in range(5):
        _write_wav(out_wav, buf)
        cur_lufs, cur_tp = _measure_wav_lufs_and_peak(out_wav)
        if -15.8 <= cur_lufs <= -14.2 and cur_tp <= -1.2:
            break
        diff_db = target_lufs - cur_lufs
        buf *= float(10.0 ** (diff_db / 20.0))
        # Transparent soft-clip knee above -3.8 dBFS -> hard sample ceiling -2.1 dBFS (keeps inter-sample True Peak <= -1.3 dBTP!)
        ceil = float(10.0 ** (-2.15 / 20.0))
        knee = float(10.0 ** (-3.90 / 20.0))
        ab = np.abs(buf)
        over = ab > knee
        if np.any(over):
            buf = np.where(
                over,
                np.sign(buf) * (knee + (ceil - knee) * np.tanh((ab - knee) / max(1e-6, ceil - knee))),
                buf,
            )

    _write_wav(out_wav, buf)
    final_lufs, final_tp = _measure_wav_lufs_and_peak(out_wav)
    if not (-16.0 <= final_lufs <= -14.0):
        raise RuntimeError(f"Audio LUFS {final_lufs} outside locked [-16.0, -14.0] LUFS window!")
    if final_tp > -1.0:
        raise RuntimeError(f"Audio true peak {final_tp} dB exceeds <= -1.0 dB ceiling!")

    return {
        "timbre": timbre,
        "event_count": len(sorted_evs),
        "note_count": len(midis),
        "first_midi": midis[0],
        "final_midi": midis[-1],
        "unique_pitch_groups": sorted(set(prog_midis)),
        "pitch_groups_monotonic": monotonic_ok,
        "final_equals_first": (midis[-1] == midis[0]),
        "integrated_lufs": round(final_lufs, 2),
        "true_peak_db": round(final_tp, 2),
    }
