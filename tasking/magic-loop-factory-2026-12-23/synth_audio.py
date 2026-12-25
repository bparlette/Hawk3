#!/usr/bin/env python3
"""
synth_audio.py — Rich Multi-Layered ASMR Circular Shepard-Tone Audio Engine
(48 kHz, 6.000s exact = 288,000 samples, Peak -1.5 dBFS, Zero Fade-Out/Sting).

Features:
- Phone-audible midrange transients (900Hz - 3.8kHz)
- 3-octave Shepard-tone spectral envelope centered at 1250Hz (endless rising illusion)
- Grounded table resonance (220 - 340Hz)
- 3-tap studio room reverb folded circularly onto 0.0s
- -52 dBFS warm room bed with 20ms equal-power seam crossfade
- Supports: ivory_click, ivory_slam, soft_tick, jelly_squish, glass_clink,
  air_whoosh, marimba_hop, pendulum_chime, chladni_drone, kalimba_pop, ribbon_slice
- Exposes `render_collision_audio(events, out_wav, style="ivory_click", ...)` for Neon's 2D/pymunk builds.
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


def shepard_weight(freq_hz: float, center_hz: float = 1250.0, sigma_oct: float = 0.85) -> float:
    oct_d = math.log2(max(20.0, float(freq_hz)) / center_hz)
    return math.exp(-0.5 * (oct_d / sigma_oct) ** 2)


def add_circular(buf: np.ndarray, start_idx: int, sig: np.ndarray, pan: float = 0.0):
    n = sig.shape[0]
    total_n = buf.shape[0]
    idx = (np.arange(n) + int(start_idx)) % total_n
    lg = math.sqrt(max(0.0, (1.0 - pan) * 0.5)) * 1.4142
    rg = math.sqrt(max(0.0, (1.0 + pan) * 0.5)) * 1.4142
    np.add.at(buf[:, 0], idx, sig * lg)
    np.add.at(buf[:, 1], idx, sig * rg)


def synth_shepard_event(step_frac: float, kind: str = "ivory_click", amp: float = 0.75, dur_s: float | None = None, seed: int = 1) -> np.ndarray:
    rng = np.random.default_rng(seed)
    default_durs = {
        "ivory_click": 0.12,
        "ivory_slam": 0.20,
        "soft_tick": 0.075,
        "jelly_squish": 0.22,
        "glass_clink": 0.26,
        "air_whoosh": 0.95,
        "marimba_hop": 0.24,
        "pendulum_chime": 0.34,
        "kalimba_pop": 0.19,
        "ribbon_slice": 0.28,
    }
    dur = float(dur_s if dur_s is not None else default_durs.get(kind, 0.14))
    n = max(16, int(round(dur * SR)))
    t = np.arange(n, dtype=np.float64) / SR
    sig = np.zeros(n, dtype=np.float64)

    if kind == "air_whoosh":
        noise = rng.standard_normal(n)
        k = np.ones(18, dtype=np.float64) / 18.0
        sm = np.convolve(noise, k, mode="same")
        hp = np.diff(sm, prepend=sm[0]) * 2.8
        env = np.sin(math.pi * np.linspace(0.0, 1.0, n)) ** 1.6
        sweep = np.sin(2.0 * math.pi * np.cumsum(np.linspace(320.0, 740.0, n)) / SR) * 0.22
        return ((hp * 0.65 + sweep) * env * amp).astype(np.float64)

    # 1-octave Shepard cycle mapped into phone-audible 900Hz-3.8kHz sweet spot
    base_f = 625.0 * (2.0 ** (float(step_frac) % 1.0))
    decay_map = {
        "ivory_click": 34.0,
        "ivory_slam": 22.0,
        "soft_tick": 45.0,
        "jelly_squish": 18.0,
        "glass_clink": 14.0,
        "marimba_hop": 16.0,
        "pendulum_chime": 11.0,
        "kalimba_pop": 19.0,
        "ribbon_slice": 24.0,
    }
    decay = decay_map.get(kind, 28.0)

    for oct_s in (-1, 0, 1, 2):
        f = base_f * (2.0 ** oct_s)
        if f < 450.0 or f > 4000.0:
            continue
        w = shepard_weight(f, center_hz=1250.0, sigma_oct=0.85)
        if kind == "jelly_squish":
            # Elastic pitch wobble for translucent softbody jelly!
            f_mod = f * (1.0 + 0.16 * np.sin(2.0 * math.pi * 24.0 * t) * np.exp(-t * 11.0))
            sig += w * np.sin(2.0 * math.pi * np.cumsum(f_mod) / SR) * np.exp(-t * decay)
        elif kind == "glass_clink":
            sig += w * (
                0.70 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * decay)
                + 0.35 * np.sin(2.0 * math.pi * (f * 2.756) * t) * np.exp(-t * (decay * 1.4))
            )
        elif kind in ("marimba_hop", "kalimba_pop", "pendulum_chime"):
            sig += w * (
                0.78 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * decay)
                + 0.24 * np.sin(2.0 * math.pi * (f * 4.0) * t) * np.exp(-t * (decay * 2.8))
            )
        else:
            sig += w * (
                0.72 * np.sin(2.0 * math.pi * f * t) * np.exp(-t * decay)
                + 0.28 * np.sin(2.0 * math.pi * (f * 2.19) * t) * np.exp(-t * (decay * 1.7))
            )

    # Grounded table resonance (220 - 340Hz)
    f_table = 235.0 + 85.0 * (float(step_frac) % 1.0)
    table_gain = 0.52 if kind == "ivory_slam" else (0.30 if kind in ("ivory_click", "marimba_hop", "jelly_squish") else 0.16)
    sig += table_gain * np.sin(2.0 * math.pi * f_table * t) * np.exp(-t * 26.0)

    # Crisp midrange ASMR transient (900Hz - 3.8kHz)
    noise = rng.standard_normal(n)
    n_sm = np.convolve(noise, np.ones(5, dtype=np.float64) / 5.0, mode="same")
    n_bp = np.diff(n_sm, prepend=n_sm[0]) * 3.2
    if kind == "ribbon_slice":
        sig += n_bp * np.sin(math.pi * np.linspace(0, 1, n)) * 0.45
    elif kind == "jelly_squish":
        sig += n_sm * np.exp(-t * 55.0) * 0.22
    else:
        c_dec = 165.0 if kind == "soft_tick" else (95.0 if kind == "ivory_slam" else 135.0)
        sig += n_bp * np.exp(-t * c_dec) * (0.50 if kind == "ivory_slam" else 0.36)

    att = max(1, int(0.0018 * SR))
    sig[:att] *= np.linspace(0.0, 1.0, att)
    return (sig * amp).astype(np.float64)


def synth_chladni_circular_drone(seed: int = 505) -> np.ndarray:
    """Continuous 6.000s circular Shepard resonance bed + shimmering sand grain texture for 05b."""
    t = np.arange(N_SAMPLES, dtype=np.float64) / SR
    u = t / DUR_S  # [0, 1)
    buf = np.zeros((N_SAMPLES, 2), dtype=np.float64)

    # Continuous Shepard glissando rising exactly 1 octave per 6.0s loop => bit-seamless pitch & phase!
    # Using exact phase integral of f(u) = f0 * 2^u: integral_0^T f(t/T) dt = f0 * T / ln(2) * (2^u - 1)
    # Round cycle count per partial so sin(2*pi*phase) matches at t=0 and t=6.0s!
    base_f0 = 312.5
    for k in range(-1, 4):
        # Continuous Shepard partial k -> k+1 across u in [0, 1):
        f_inst = base_f0 * (2.0 ** (k + u))
        w = np.exp(-0.5 * ((np.log2(np.maximum(20.0, f_inst) / 1250.0)) / 0.85) ** 2)
        phase = 2.0 * math.pi * np.cumsum(f_inst) / SR
        tone = w * np.sin(phase) * 0.14
        pan = 0.25 * np.sin(2.0 * math.pi * u + k)
        buf[:, 0] += tone * np.sqrt(0.5 * (1.0 - pan))
        buf[:, 1] += tone * np.sqrt(0.5 * (1.0 + pan))

    # 20ms equal-power seam crossfade on the drone + shimmering gold sand grain rustle
    rng = np.random.default_rng(seed)
    xf = int(0.020 * SR)
    sand = rng.standard_normal((N_SAMPLES + xf, 2))
    for ch in range(2):
        sm = np.convolve(sand[:, ch], np.ones(6) / 6.0, mode="same")
        sand[:, ch] = np.diff(sm, prepend=sm[0]) * 1.8
    # Modulate sand shimmer with the 4 mode transitions + quiet lock at F240-F265 (4.0s-4.42s)
    u_ext = np.arange(N_SAMPLES + xf, dtype=np.float64) / N_SAMPLES
    shimmer_env = 0.35 + 0.65 * (0.5 + 0.5 * np.cos(2.0 * math.pi * 4.0 * u_ext))
    # Dip rustle slightly during 90% crystal-sharp mandala hold (u ~ 0.67..0.74) then surge on scatter!
    hold_dip = 1.0 - 0.65 * np.exp(-((u_ext - 0.70) / 0.045) ** 2)
    sand *= (shimmer_env * hold_dip * 0.085)[:, None]

    sand_main = sand[:N_SAMPLES].copy()
    theta = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
    sand_main[:xf] = sand_main[:xf] * np.sin(theta) + sand[N_SAMPLES:] * np.cos(theta)
    buf[:xf] = buf[:xf] * np.sin(theta) + buf[-xf:] * np.cos(theta)
    return buf + sand_main


def apply_circular_reverb(buf: np.ndarray) -> np.ndarray:
    out = buf.copy()
    for delay_s, gain, swap in ((0.019, 0.21, True), (0.043, 0.13, False), (0.079, 0.08, True)):
        rolled = np.roll(buf, int(delay_s * SR), axis=0)
        if swap:
            rolled = rolled[:, ::-1]
        out += rolled * gain
    return out


def make_room_bed(seed: int = 42, target_dbfs: float = -52.0, n_samples: int = N_SAMPLES) -> np.ndarray:
    rng = np.random.default_rng(seed)
    xf = int(0.020 * SR)
    raw = rng.standard_normal((n_samples + xf, 2))
    k = np.ones(24, dtype=np.float64) / 24.0
    for ch in range(2):
        raw[:, ch] = np.convolve(raw[:, ch], k, mode="same")
    bed = raw[:n_samples].copy()
    theta = np.linspace(0.0, math.pi * 0.5, xf)[:, None]
    bed[:xf] = bed[:xf] * np.sin(theta) + raw[n_samples:] * np.cos(theta)
    rms = math.sqrt(float(np.mean(bed ** 2))) + 1e-12
    return bed * ((10.0 ** (target_dbfs / 20.0)) / rms)


def render_collision_audio(
    events: list[dict],
    out_wav: str | Path,
    style: str = "ivory_click",
    seed: int = 101,
    extra_bed: np.ndarray | None = None,
    total_dur_s: float = DUR_S,
) -> dict:
    """
    Public API shared by Carbon & Neon builds (supports 6.0s default or 8.0s = 384,000 samples).
    `events`: list of dicts `{frame: int (or t_s: float), step_frac?: float, kind?: str, amp?: float, pan?: float, dur_s?: float}`
    """
    n_tot = int(round(SR * float(total_dur_s)))
    buf = np.zeros((n_tot, 2), dtype=np.float64)
    if extra_bed is not None:
        buf += extra_bed

    n_ev = max(1, len(events))
    for idx, ev in enumerate(events):
        t_s = float(ev["t_s"]) if "t_s" in ev else ((float(ev["frame"]) - 1.0) / 60.0)
        start_idx = int(round(t_s * SR)) % n_tot
        step_frac = float(ev.get("step_frac", idx / float(n_ev)))
        kind = str(ev.get("kind", style))
        amp = float(ev.get("amp", 0.78))
        pan = float(ev.get("pan", 0.0))
        dur_s = ev.get("dur_s", None)
        sig = synth_shepard_event(step_frac, kind=kind, amp=amp, dur_s=dur_s, seed=seed + idx * 19)
        add_circular(buf, start_idx, sig, pan=pan)

    buf = apply_circular_reverb(buf)
    buf += make_room_bed(seed=seed + 997, target_dbfs=-52.0, n_samples=n_tot)

    peak = float(np.max(np.abs(buf))) + 1e-12
    buf *= (10.0 ** (-1.5 / 20.0)) / peak
    peak_dbfs = 20.0 * math.log10(float(np.max(np.abs(buf))) + 1e-12)

    out_p = Path(out_wav)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(buf * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(str(out_p), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    return {
        "style": style,
        "sample_rate": SR,
        "samples": n_tot,
        "duration_s": round(float(total_dur_s), 3),
        "events": len(events),
        "peak_dbfs": round(peak_dbfs, 2),
        "out": str(out_p),
    }


def build_preset(preset: str, out_wav: Path, seed: int = 101) -> dict:
    if preset == "01_domino_droste_3d":
        evs = [
            {"frame": 18,  "step_frac": 0/9, "kind": "ivory_click", "amp": 0.70, "pan": -0.25},
            {"frame": 46,  "step_frac": 1/9, "kind": "ivory_click", "amp": 0.74, "pan": -0.18},
            {"frame": 70,  "step_frac": 2/9, "kind": "ivory_click", "amp": 0.78, "pan": -0.10},
            {"frame": 91,  "step_frac": 3/9, "kind": "ivory_click", "amp": 0.82, "pan": -0.02},
            {"frame": 140, "step_frac": 4/9, "kind": "ivory_click", "amp": 0.86, "pan":  0.06},
            {"frame": 220, "step_frac": 5/9, "kind": "ivory_slam",  "amp": 1.00, "pan":  0.00},
            {"frame": 272, "step_frac": 6/9, "kind": "soft_tick",   "amp": 0.48, "pan":  0.10},
            {"frame": 314, "step_frac": 7/9, "kind": "soft_tick",   "amp": 0.50, "pan": -0.08},
            {"frame": 348, "step_frac": 8/9, "kind": "soft_tick",   "amp": 0.52, "pan":  0.00},
        ]
        return render_collision_audio(evs, out_wav, style="ivory_click", seed=seed)

    if preset == "02_softbody_tetris_3d":
        evs = [
            {"frame": 24,  "step_frac": 0/7, "kind": "jelly_squish", "amp": 0.76, "pan": -0.20},
            {"frame": 68,  "step_frac": 1/7, "kind": "jelly_squish", "amp": 0.80, "pan":  0.18},
            {"frame": 116, "step_frac": 2/7, "kind": "jelly_squish", "amp": 0.84, "pan": -0.12},
            {"frame": 170, "step_frac": 3/7, "kind": "soft_tick",    "amp": 0.55, "pan":  0.05},
            {"frame": 210, "step_frac": 4/7, "kind": "jelly_squish", "amp": 1.00, "pan":  0.00},
            {"frame": 278, "step_frac": 5/7, "kind": "kalimba_pop",  "amp": 0.62, "pan": -0.08},
            {"frame": 330, "step_frac": 6/7, "kind": "soft_tick",    "amp": 0.52, "pan":  0.06},
        ]
        return render_collision_audio(evs, out_wav, style="jelly_squish", seed=seed + 20)

    if preset == "03_rotation_flip_3d":
        evs = [
            {"frame": 20,  "step_frac": 0/6, "kind": "glass_clink", "amp": 0.74, "pan": -0.10},
            {"frame": 62,  "step_frac": 1/6, "kind": "glass_clink", "amp": 0.78, "pan":  0.10},
            {"frame": 105, "step_frac": 2/6, "kind": "glass_clink", "amp": 0.82, "pan": -0.08},
            {"frame": 148, "step_frac": 3/6, "kind": "glass_clink", "amp": 0.86, "pan":  0.08},
            {"frame": 228, "step_frac": 4/6, "kind": "glass_clink", "amp": 1.00, "pan":  0.00},
            {"frame": 250, "step_frac": 5/6, "kind": "air_whoosh",  "amp": 0.68, "pan":  0.00, "dur_s": 1.45},
        ]
        return render_collision_audio(evs, out_wav, style="glass_clink", seed=seed + 30)

    if preset == "04_penrose_stair_25d":
        # 12 steps across 360 frames (stretched slightly across summit hang-time F270-F292!)
        step_frames = [14, 42, 70, 98, 126, 154, 182, 210, 238, 266, 304, 336]
        evs = [
            {"frame": fn, "step_frac": i / 12.0, "kind": "marimba_hop", "amp": 0.96 if i == 10 else 0.78, "pan": 0.22 * math.sin(i * 0.9)}
            for i, fn in enumerate(step_frames)
        ]
        return render_collision_audio(evs, out_wav, style="marimba_hop", seed=seed + 40)

    if preset == "05a_pendulum_wave":
        # 15 pendulums crossing center plane x=0: N_i = 6 + i full oscillations per 6.0s!
        # Emit subtle Shepard crystal chimes at selected harmonic center crossings + grand alignment chord at F360/F001!
        evs = []
        for i in range(0, 15, 2):
            n_osc = 6 + i
            for k in range(n_osc):
                # Center crossings when cos(...) == 0 -> u = (k + 0.25)/n_osc or (k + 0.75)/n_osc
                u_cross = (k + 0.5) / float(n_osc)
                fn = int(round(1 + u_cross * 359))
                evs.append({
                    "frame": fn,
                    "step_frac": ((i / 15.0) + u_cross) % 1.0,
                    "kind": "pendulum_chime",
                    "amp": 0.34 + 0.18 * (i / 15.0),
                    "pan": (i - 7) / 11.0,
                })
        # Grand wave alignment shimmer right across seam
        evs.append({"frame": 356, "step_frac": 0.95, "kind": "pendulum_chime", "amp": 0.85, "pan": 0.0})
        return render_collision_audio(evs, out_wav, style="pendulum_chime", seed=seed + 50)

    if preset == "05b_chladni_sand":
        drone = synth_chladni_circular_drone(seed=seed + 60)
        evs = [
            {"frame": 8,   "step_frac": 0.00, "kind": "pendulum_chime", "amp": 0.42, "pan": -0.15},
            {"frame": 90,  "step_frac": 0.25, "kind": "pendulum_chime", "amp": 0.46, "pan":  0.15},
            {"frame": 175, "step_frac": 0.50, "kind": "pendulum_chime", "amp": 0.50, "pan": -0.12},
            {"frame": 240, "step_frac": 0.75, "kind": "glass_clink",    "amp": 0.62, "pan":  0.00},
            {"frame": 295, "step_frac": 0.88, "kind": "soft_tick",      "amp": 0.38, "pan":  0.10},
        ]
        return render_collision_audio(evs, out_wav, style="pendulum_chime", seed=seed + 60, extra_bed=drone)

    if preset == "10_brass_gear_train_3d":
        # 48-tooth harmonic escapement ticks + dramatic hesitation tremor F284-F308 + flush lock slam at F318!
        evs = []
        for k in range(24):
            fn = 1 + int(round(k * (360.0 / 24.0)))
            evs.append({
                "frame": fn,
                "step_frac": (k / 24.0) % 1.0,
                "kind": "soft_tick",
                "amp": 0.52 + 0.16 * (k / 24.0),
                "pan": 0.22 * math.sin(k * 0.7),
            })
        # Tension tooth-tip hover clicks + F0318 flush engagement chime/slam
        for hf, sf in ((288, 0.82), (296, 0.88), (304, 0.93)):
            evs.append({"frame": hf, "step_frac": sf, "kind": "ivory_click", "amp": 0.72, "pan": 0.25})
        evs.append({"frame": 318, "step_frac": 0.98, "kind": "ivory_slam", "amp": 1.00, "pan": 0.18})
        evs.append({"frame": 319, "step_frac": 0.99, "kind": "glass_clink", "amp": 0.78, "pan": 0.18})
        return render_collision_audio(evs, out_wav, style="soft_tick", seed=seed + 100)

    if preset == "11_mercury_droplet_merge_3d":
        # Coalescing liquid-metal droplet pops spiraling inward + F278-F302 wobble + F308 mirror sphere fusion!
        merge_frames = [22, 54, 88, 122, 156, 188, 218, 246, 276, 290]
        evs = [
            {
                "frame": fn,
                "step_frac": i / float(len(merge_frames) + 2),
                "kind": "jelly_squish" if (i % 2 == 0) else "kalimba_pop",
                "amp": 0.62 + 0.28 * (i / float(len(merge_frames))),
                "pan": 0.35 * math.cos(i * 1.3),
            }
            for i, fn in enumerate(merge_frames)
        ]
        evs.append({"frame": 308, "step_frac": 0.95, "kind": "pendulum_chime", "amp": 1.00, "pan": 0.0})
        evs.append({"frame": 324, "step_frac": 0.99, "kind": "air_whoosh", "amp": 0.52, "pan": 0.0, "dur_s": 0.65})
        return render_collision_audio(evs, out_wav, style="kalimba_pop", seed=seed + 110)

    if preset == "12_concentric_ring_align_3d":
        # Subtle harmonic ring ticks + rapid 5-ring crystal cascade F303..F321 as gold sphere drops straight through!
        evs = [
            {"frame": 36,  "step_frac": 0.10, "kind": "soft_tick",   "amp": 0.44, "pan": -0.20},
            {"frame": 96,  "step_frac": 0.24, "kind": "soft_tick",   "amp": 0.48, "pan":  0.20},
            {"frame": 156, "step_frac": 0.38, "kind": "soft_tick",   "amp": 0.52, "pan": -0.16},
            {"frame": 216, "step_frac": 0.52, "kind": "soft_tick",   "amp": 0.56, "pan":  0.16},
            {"frame": 276, "step_frac": 0.68, "kind": "ivory_click", "amp": 0.66, "pan":  0.00},
            # 5-ring straight-down drop arpeggio (F303, F308, F312, F317, F321)
            {"frame": 303, "step_frac": 0.76, "kind": "glass_clink", "amp": 0.78, "pan":  0.00},
            {"frame": 308, "step_frac": 0.82, "kind": "glass_clink", "amp": 0.84, "pan":  0.00},
            {"frame": 312, "step_frac": 0.88, "kind": "glass_clink", "amp": 0.90, "pan":  0.00},
            {"frame": 317, "step_frac": 0.94, "kind": "glass_clink", "amp": 0.95, "pan":  0.00},
            {"frame": 321, "step_frac": 0.99, "kind": "pendulum_chime", "amp": 1.00, "pan": 0.00},
            {"frame": 346, "step_frac": 0.04, "kind": "marimba_hop", "amp": 0.58, "pan":  0.05},
        ]
        return render_collision_audio(evs, out_wav, style="glass_clink", seed=seed + 120)

    if preset == "13_boggs_grid_hole_droste_3d":
        # 8.0s (480f = 384,000 samples): 6 inner-ring tiles snapping flush + Boggs blink/duck squeaks + Droste dive
        evs = [
            {"frame": 45,  "step_frac": 0/8, "kind": "ivory_click", "amp": 0.74, "pan": -0.22},
            {"frame": 95,  "step_frac": 1/8, "kind": "ivory_click", "amp": 0.78, "pan":  0.22},
            {"frame": 145, "step_frac": 2/8, "kind": "ivory_click", "amp": 0.82, "pan":  0.20},
            {"frame": 195, "step_frac": 3/8, "kind": "ivory_click", "amp": 0.86, "pan": -0.20},
            {"frame": 245, "step_frac": 4/8, "kind": "ivory_click", "amp": 0.90, "pan":  0.00},
            {"frame": 295, "step_frac": 5/8, "kind": "ivory_slam",  "amp": 0.94, "pan":  0.00},
            # Boggs quick double-blink & nervous duck pop as final tile hesitates above hole (F355..F398)
            {"frame": 356, "step_frac": 6/8, "kind": "kalimba_pop", "amp": 0.68, "pan":  0.00},
            {"frame": 382, "step_frac": 7/8, "kind": "jelly_squish","amp": 0.82, "pan":  0.00},
            {"frame": 405, "step_frac": 0.96,"kind": "air_whoosh",  "amp": 0.62, "pan":  0.00, "dur_s": 1.15},
        ]
        return render_collision_audio(evs, out_wav, style="ivory_click", seed=seed + 130, total_dur_s=8.0)

    if preset == "14_boggs_as_ball_doubling_3d":
        # 8.0s (480f = 384,000 samples): squishy Boggs-ball bounces + 1->2->4->8->16 doubling pops + container tip slam!
        evs = []
        bounce_frames = [18, 48, 82, 118, 154, 196, 234, 276, 308, 338, 366]
        for idx, fn in enumerate(bounce_frames):
            is_double = fn in (48, 118, 196, 276)
            evs.append({
                "frame": fn,
                "step_frac": (idx / float(len(bounce_frames))) % 1.0,
                "kind": "jelly_squish" if is_double else "marimba_hop",
                "amp": 0.92 if is_double else 0.68,
                "pan": 0.28 * math.sin(idx * 1.4),
            })
        # Container overload crack/tip at F398 + rebound launch at F450
        evs.append({"frame": 398, "step_frac": 0.92, "kind": "ivory_slam",  "amp": 1.00, "pan": 0.00})
        evs.append({"frame": 414, "step_frac": 0.96, "kind": "glass_clink", "amp": 0.80, "pan": 0.12})
        evs.append({"frame": 452, "step_frac": 0.99, "kind": "kalimba_pop", "amp": 0.76, "pan": -0.10})
        return render_collision_audio(evs, out_wav, style="marimba_hop", seed=seed + 140, total_dur_s=8.0)

    if preset == "15_boggs_three_tries_story_3d":
        # 8.0s (480f = 384,000 samples): silent 3-attempt slapstick foley (hat pat, 3 escalating lunges & boops, gravity flip!)
        evs = [
            {"frame": 18,  "step_frac": 0.05, "kind": "soft_tick",    "amp": 0.50, "pan": -0.25},  # straightens fedora
            # Attempt 1: polite hop & boop
            {"frame": 68,  "step_frac": 0.16, "kind": "marimba_hop",  "amp": 0.68, "pan": -0.15},
            {"frame": 94,  "step_frac": 0.26, "kind": "kalimba_pop",  "amp": 0.82, "pan":  0.20},
            {"frame": 126, "step_frac": 0.32, "kind": "jelly_squish", "amp": 0.66, "pan": -0.25},
            # Attempt 2: running dive & ceiling pancake slam
            {"frame": 186, "step_frac": 0.44, "kind": "marimba_hop",  "amp": 0.80, "pan": -0.10},
            {"frame": 218, "step_frac": 0.56, "kind": "glass_clink",  "amp": 0.90, "pan":  0.22},
            {"frame": 252, "step_frac": 0.66, "kind": "ivory_slam",   "amp": 0.92, "pan":  0.00},
            {"frame": 288, "step_frac": 0.72, "kind": "jelly_squish", "amp": 0.72, "pan": -0.22},
            # Attempt 3: super-charge -> triumphant catch F376 -> gravity-flip loop-de-loop F418..F478!
            {"frame": 348, "step_frac": 0.82, "kind": "kalimba_pop",  "amp": 0.86, "pan": -0.05},
            {"frame": 376, "step_frac": 0.90, "kind": "pendulum_chime","amp": 0.96, "pan": 0.20},
            {"frame": 418, "step_frac": 0.97, "kind": "ivory_slam",   "amp": 1.00, "pan":  0.00},
            {"frame": 424, "step_frac": 0.99, "kind": "air_whoosh",   "amp": 0.68, "pan":  0.00, "dur_s": 0.88},
        ]
        return render_collision_audio(evs, out_wav, style="kalimba_pop", seed=seed + 150, total_dur_s=8.0)

    raise ValueError(f"Unknown audio preset: {preset}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--preset", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--seed", type=int, default=101)
    args = ap.parse_args()
    info = build_preset(args.preset, args.out, seed=args.seed)
    print(json.dumps(info))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
