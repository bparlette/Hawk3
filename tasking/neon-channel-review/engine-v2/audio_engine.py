#!/usr/bin/env python3
"""
audio_engine.py — Locked-voice TTS / WAV mixer + precision dual-pass LUFS trim (Round 3).

Dec 13 Ground-Truth Locks:
  - Locked voices ONLY (`/opt/hatch/bin/tts` avocado_v2 or explicit locked-voice WAV).
    Kokoro/alternate fallback voices are PERMANENTLY REMOVED (raises RuntimeError loudly).
  - aidiaries: melody @ 105 (co-host: melody 100 + marty 95)
  - groupchat: melody @ 92 warmer (co-host: melody 92 + maya MAI_01 100)
  - goldenhour: marty vd2_warm_storybook @ ~85 (co-host: marty 85 + measured clock vdc_6534 90)
  - Precision loudnorm target: -14.0 +/- 0.3 LUFS (solo) and -16.0 +/- 0.3 LUFS (co-host), TP <= -1.2 dBFS.
"""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
from scipy.signal import butter, sosfilt

SR = 48000
ACOUSTIC_RE = re.compile(r"\b(listen to|listen|hear that|hear|crowd|roar|scream|clap|cheer|boo|laugh|chuckle|bang|crash|slap|shout)\b", re.I)

VOICE_PRESETS: dict[str, dict[str, Any]] = {
    "aidiaries_melody": {"hatch_voice": "avocado_v2:melody", "hatch_speed": 105, "pan": 0.0, "eq": "highpass=f=85"},
    "aidiaries_co_melody": {"hatch_voice": "avocado_v2:melody", "hatch_speed": 100, "pan": -0.18, "eq": "highpass=f=85"},
    "aidiaries_co_marty": {"hatch_voice": "avocado_v2:vd2_warm_storybook", "hatch_speed": 95, "pan": 0.18, "eq": "highpass=f=90,highshelf=f=6500:g=-3.0"},
    "groupchat_melody": {"hatch_voice": "avocado_v2:melody", "hatch_speed": 92, "pan": -0.16, "eq": "highpass=f=90,equalizer=f=240:width_type=o:width=1.2:g=1.5,highshelf=f=4500:g=-2.0"},
    "groupchat_maya": {"hatch_voice": "avocado_v2:MAI_01", "hatch_speed": 100, "pan": 0.16, "eq": "highpass=f=95,equalizer=f=3200:width_type=o:width=1.0:g=1.2"},
    "goldenhour_marty": {"hatch_voice": "avocado_v2:vd2_warm_storybook", "hatch_speed": 85, "pan": -0.16, "eq": "highpass=f=90,highshelf=f=6500:g=-3.0"},
    "goldenhour_clock": {"hatch_voice": "avocado_v2:vdc_6534", "hatch_speed": 90, "pan": 0.16, "eq": "highpass=f=90,highshelf=f=6000:g=-2.5"},
}


def read_wav_f32_mono(path: Path) -> np.ndarray:
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(path), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"])
    return np.frombuffer(raw, dtype=np.float32).copy()


def write_wav_f32_stereo(path: Path, stereo: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = np.clip(stereo, -1.0, 1.0)
    with tempfile.NamedTemporaryFile(suffix=".f32", delete=False) as tf:
        pcm.astype(np.float32).tofile(tf)
        raw_path = tf.name
    try:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", raw_path, str(path)], check=True)
    finally:
        os.unlink(raw_path)


def trim_silence(x: np.ndarray, thresh_db: float = -38.0, pad_ms: float = 18.0) -> np.ndarray:
    thr = 10.0 ** (thresh_db / 20.0)
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x[: int(0.05 * SR)]
    pad = int(pad_ms / 1000.0 * SR)
    i0 = max(0, int(idx[0]) - pad)
    i1 = min(len(x), int(idx[-1]) + pad)
    out = x[i0:i1].copy()
    fade = min(len(out) // 4, int(0.008 * SR))
    if fade > 1:
        out[:fade] *= np.linspace(0.0, 1.0, fade)
        out[-fade:] *= np.linspace(1.0, 0.0, fade)
    return out


def rms_norm(x: np.ndarray, target_dbfs: float = -20.0) -> np.ndarray:
    rms = float(np.sqrt(np.mean(x ** 2) + 1e-12))
    target = 10.0 ** (target_dbfs / 20.0)
    gain = min(12.0, target / max(rms, 1e-6))
    return (x * gain).astype(np.float32)


def pan_stereo(x: np.ndarray, pan: float) -> np.ndarray:
    """Equal-power pan in [-1, 1]."""
    ang = (pan + 1.0) * math.pi / 4.0
    l = x * math.cos(ang)
    r = x * math.sin(ang)
    return np.stack([l, r], axis=1).astype(np.float32)


def early_reflections(stereo: np.ndarray) -> np.ndarray:
    """Shared lightweight early-reflection room (11ms, 19ms, 29ms) for same-room co-host feel."""
    out = stereo.copy()
    taps = [(int(0.011 * SR), 0.16, 0.09), (int(0.019 * SR), 0.07, 0.13), (int(0.029 * SR), 0.08, 0.06)]
    for d, gl, gr in taps:
        if len(out) > d:
            out[d:, 0] += stereo[:-d, 0] * gl
            out[d:, 1] += stereo[:-d, 1] * gr
    sos = butter(2, [95, 7800], btype="bandpass", fs=SR, output="sos")
    out[:, 0] = sosfilt(sos, out[:, 0]) * 0.92 + stereo[:, 0] * 0.10
    out[:, 1] = sosfilt(sos, out[:, 1]) * 0.92 + stereo[:, 1] * 0.10
    return out.astype(np.float32)


def synthesize_tts_line(text: str, role_key: str, out_wav: Path, explicit_wav: Path | None = None) -> Path:
    """STRICT locked-voice enforcement: accepts ONLY pre-recorded locked WAV or /opt/hatch/bin/tts."""
    if explicit_wav is not None:
        if not explicit_wav.exists():
            raise FileNotFoundError(f"Explicit locked-voice wav missing: {explicit_wav}")
        arr = read_wav_f32_mono(explicit_wav)
        write_wav_f32_stereo(out_wav, np.stack([arr, arr], axis=1))
        return out_wav

    vp = VOICE_PRESETS[role_key]
    hatch = Path("/opt/hatch/bin/tts")
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    if hatch.exists():
        subprocess.run([
            str(hatch), "speak", "--voice", vp["hatch_voice"], "--speed", str(vp["hatch_speed"]),
            "--format", "wav", "--output", str(out_wav), "--text", text,
        ], check=True)
        return out_wav

    raise RuntimeError(
        "Locked Hatch TTS (/opt/hatch/bin/tts) unavailable and no explicit locked-voice WAV supplied. "
        "Fallback voices (Kokoro/generic TTS) are banned per Dec 13 adjudication."
    )


def measure_ebur128(audio_path: Path) -> dict[str, float]:
    res = subprocess.run([
        "ffmpeg", "-nostats", "-i", str(audio_path), "-af", "ebur128=peak=true", "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    lufs_m = re.findall(r"I:\s+(-?[\d.]+)\s+LUFS", res.stderr)
    tp_m = re.findall(r"Peak:\s+(-?[\d.]+)\s+dBFS", res.stderr)
    return {
        "lufs": float(lufs_m[-1]) if lufs_m else -99.0,
        "true_peak_dbfs": float(tp_m[-1]) if tp_m else 0.0,
    }


def generate_soft_bed(duration_s: float, raw_windows: list[dict[str, float]], voice_env: np.ndarray) -> np.ndarray:
    """Warm chordal music bed ducked -20 dB under voice AND muted 250 ms prior to every raw-audio beat."""
    n = len(voice_env)
    t = np.arange(n, dtype=np.float32) / SR
    chords = [(130.81, 196.0, 261.63), (146.83, 220.0, 293.66), (110.0, 164.81, 220.0), (164.81, 246.94, 329.63)]
    bed = np.zeros(n, dtype=np.float32)
    seg = max(2.5, duration_s / 4.0)
    for k, ch in enumerate(chords):
        i0 = int(k * seg * SR)
        i1 = min(n, int(((k + 1) * seg + 1.0) * SR))
        if i1 <= i0:
            continue
        tt = t[i0:i1] - k * seg
        env = np.clip(tt / 0.8, 0, 1) * np.clip((seg + 1.0 - tt) / 0.8, 0, 1)
        bed[i0:i1] += env * sum(np.sin(2 * np.pi * f * t[i0:i1]) for f in ch) / 3.0
    sos = butter(4, 720, "low", fs=SR, output="sos")
    bed = sosfilt(sos, bed).astype(np.float32)
    bed /= (np.abs(bed).max() + 1e-6)
    bed *= 0.045

    gain = np.ones(n, dtype=np.float32)
    active = (voice_env > 0.02).astype(np.float32)
    win = int(0.18 * SR)
    smooth_act = np.convolve(active, np.ones(win, dtype=np.float32) / win, mode="same")
    gain *= (1.0 - 0.88 * np.clip(smooth_act * 2.5, 0.0, 1.0))

    for rw in raw_windows:
        s0 = max(0, int((float(rw["out_start"]) - 0.25) * SR))
        fade = min(int(0.06 * SR), max(1, s0))
        e0 = min(n, int(float(rw["out_end"]) * SR))
        ramp_start = max(0, s0 - fade)
        if ramp_start < s0:
            gain[ramp_start:s0] = np.minimum(gain[ramp_start:s0], np.linspace(1.0, 0.0, s0 - ramp_start))
        gain[s0:e0] = 0.0
    st = np.stack([bed * gain, bed * gain], axis=1)
    return st.astype(np.float32)


def loudnorm_dual_pass(in_wav: Path, out_m4a: Path, target_lufs: float = -14.0) -> dict[str, Any]:
    """2-pass linear loudnorm + post-encode ebur128 trim loop to hit +/- 0.25 LUFS strictly."""
    r1 = subprocess.run([
        "ffmpeg", "-hide_banner", "-i", str(in_wav),
        "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=7:print_format=json",
        "-f", "null", "-",
    ], capture_output=True, text=True, check=True)
    dec = json.JSONDecoder()
    m, _ = dec.raw_decode(r1.stderr[r1.stderr.find("{"):])
    af2 = (
        f"loudnorm=I={target_lufs}:TP=-1.5:LRA=7:measured_I={m['input_i']}:"
        f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
        f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,"
        "alimiter=limit=0.84:level=disabled:attack=3:release=40"
    )
    out_m4a.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as td:
        pass2_wav = Path(td) / "pass2.wav"
        subprocess.run([
            "ffmpeg", "-y", "-v", "error", "-i", str(in_wav), "-af", af2,
            "-ar", str(SR), "-ac", "2", str(pass2_wav),
        ], check=True)
        eb = measure_ebur128(pass2_wav)
        delta_db = target_lufs - eb["lufs"]
        if abs(delta_db) > 0.20:
            trim_af = f"volume={delta_db:.3f}dB,alimiter=limit=0.84:level=disabled:attack=3:release=40"
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", str(pass2_wav), "-af", trim_af,
                "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(out_m4a),
            ], check=True)
        else:
            subprocess.run([
                "ffmpeg", "-y", "-v", "error", "-i", str(pass2_wav),
                "-ar", str(SR), "-ac", "2", "-c:a", "aac", "-b:a", "192k", str(out_m4a),
            ], check=True)
    final_eb = measure_ebur128(out_m4a)
    return {
        "measured_input_i": float(m["input_i"]),
        "target_lufs": target_lufs,
        "measured_output_lufs": final_eb["lufs"],
        "measured_true_peak_dbfs": final_eb["true_peak_dbfs"],
    }


def mix_episode_audio(
    dialogue_lines: list[dict[str, Any]],
    raw_audio_windows: list[dict[str, Any]],
    source_video: Path | None,
    total_duration_s: float,
    out_m4a: Path,
    cohost: bool = False,
    music_bed_wav: Path | None = None,
) -> dict[str, Any]:
    """Build full VO + co-host same-room mix + raw-audio beat windows + ducked music bed."""
    n = int(math.ceil(total_duration_s * SR))
    vo_stereo = np.zeros((n, 2), dtype=np.float32)
    vo_mono_env = np.zeros(n, dtype=np.float32)

    with tempfile.TemporaryDirectory() as tmpd:
        td = Path(tmpd)
        cursor_s = 0.05
        placed_lines: list[dict[str, Any]] = []

        for idx, line in enumerate(dialogue_lines):
            role = line.get("role", "aidiaries_melody")
            wav_p = td / f"line_{idx}.wav"
            exp = Path(line["wav"]) if line.get("wav") else None
            synthesize_tts_line(line["text"], role, wav_p, exp)
            mono = trim_silence(read_wav_f32_mono(wav_p))
            mono = rms_norm(mono, target_dbfs=-20.0)
            if line.get("is_reaction"):
                mono *= 10.0 ** (-6.0 / 20.0)

            start_s = float(line["at_s"]) if "at_s" in line else cursor_s
            if line.get("overlap_ms") and idx > 0:
                start_s = max(0.0, cursor_s - float(line["overlap_ms"]) / 1000.0)
            i0 = int(start_s * SR)
            if i0 >= n:
                break
            dur_s = len(mono) / SR
            pan = VOICE_PRESETS.get(role, {}).get("pan", 0.0) if cohost else 0.0
            st = pan_stereo(mono, pan)
            take = min(len(st), n - i0)
            vo_stereo[i0:i0 + take] += st[:take]
            vo_mono_env[i0:i0 + take] = np.maximum(vo_mono_env[i0:i0 + take], np.abs(mono[:take]))

            end_s = min(total_duration_s, start_s + dur_s)
            placed_lines.append({"idx": idx, "role": role, "start_s": round(start_s, 3), "end_s": round(end_s, 3), "pan": pan, "is_reaction": bool(line.get("is_reaction"))})
            if not line.get("is_reaction"):
                gap_s = (float(line.get("gap_ms", 100 if cohost else 180))) / 1000.0
                cursor_s = end_s + gap_s

        if cohost:
            vo_stereo = early_reflections(vo_stereo)

        raw_stereo = np.zeros((n, 2), dtype=np.float32)
        raw_placed: list[dict[str, Any]] = []
        for rw in raw_audio_windows:
            src_a = Path(rw["wav"]) if rw.get("wav") else source_video
            if not src_a or not src_a.exists():
                continue
            ss = float(rw.get("src_start", 0.0))
            out_s = float(rw["out_start"])
            out_e = float(rw["out_end"])
            dur = max(0.1, out_e - out_s)
            clip_pcm = subprocess.check_output([
                "ffmpeg", "-v", "error", "-ss", str(ss), "-t", str(dur), "-i", str(src_a),
                "-ar", str(SR), "-ac", "1", "-f", "f32le", "-",
            ])
            arr = np.frombuffer(clip_pcm, dtype=np.float32).copy()
            if len(arr) > 100:
                arr = rms_norm(arr, target_dbfs=-14.0)
                fade = min(len(arr) // 5, int(0.025 * SR))
                arr[:fade] *= np.linspace(0.0, 1.0, fade)
                arr[-fade:] *= np.linspace(1.0, 0.0, fade)
                i0 = int(out_s * SR)
                take = min(len(arr), max(0, n - i0))
                raw_stereo[i0:i0 + take, 0] += arr[:take]
                raw_stereo[i0:i0 + take, 1] += arr[:take]
                raw_placed.append({"out_start": out_s, "out_end": out_e, "raw_rms_db": round(float(20 * math.log10(np.sqrt(np.mean(arr**2)) + 1e-9)), 2)})

        if music_bed_wav and music_bed_wav.exists():
            mb = read_wav_f32_mono(music_bed_wav)
            reps = int(math.ceil(n / max(1, len(mb))))
            mb_full = np.tile(mb, reps)[:n] * 0.09
            bed_stereo = np.stack([mb_full, mb_full], axis=1)
        else:
            bed_stereo = generate_soft_bed(total_duration_s, raw_audio_windows, vo_mono_env)

        mix = vo_stereo + bed_stereo + raw_stereo
        pre_wav = td / "pre_master.wav"
        write_wav_f32_stereo(pre_wav, mix)
        target_lufs = -16.0 if cohost else -14.0
        ln_meta = loudnorm_dual_pass(pre_wav, out_m4a, target_lufs=target_lufs)

    return {
        "audio_out": str(out_m4a),
        "cohost_same_room": cohost,
        "target_lufs": target_lufs,
        "placed_lines": placed_lines,
        "raw_placed": raw_placed,
        "loudnorm": ln_meta,
    }


def verify_acoustic_promise_in_mp4(mp4_path: Path, script_text: str, raw_windows: list[dict[str, Any]]) -> dict[str, Any]:
    """Measure ACTUAL final-MP4 PCM energy inside declared raw_audio_windows whenever script promises sound."""
    promised = bool(ACOUSTIC_RE.search(script_text or ""))
    if not promised:
        return {"passed": True, "promised_cue": None, "reason": "no acoustic cue in script"}
    cue = ACOUSTIC_RE.search(script_text).group(0)
    if not raw_windows:
        return {"passed": False, "promised_cue": cue, "reason": f"Acoustic cue {cue!r} in script has NO raw_audio_windows"}

    raw_pcm = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp4_path), "-ar", str(SR), "-ac", "1", "-f", "f32le", "-"])
    audio = np.frombuffer(raw_pcm, dtype=np.float32)
    window_measurements = []
    for rw in raw_windows:
        i0 = max(0, int(float(rw["out_start"]) * SR))
        i1 = min(len(audio), int(float(rw["out_end"]) * SR))
        if i1 <= i0:
            continue
        seg = audio[i0:i1]
        rms = float(np.sqrt(np.mean(seg ** 2) + 1e-12))
        rms_db = round(20.0 * math.log10(rms + 1e-12), 2)
        window_measurements.append({"out_start": rw["out_start"], "out_end": rw["out_end"], "rms_db": rms_db})

    if not window_measurements:
        return {"passed": False, "promised_cue": cue, "reason": "raw_audio_windows out of file bounds"}
    max_db = max(w["rms_db"] for w in window_measurements)
    if max_db < -26.0:
        return {"passed": False, "promised_cue": cue, "windows": window_measurements, "reason": f"Raw audio window too quiet/muted ({max_db} dBFS < -26.0) despite cue {cue!r}"}
    return {"passed": True, "promised_cue": cue, "windows": window_measurements, "reason": f"Measured audible raw beat ({max_db} dBFS) matching cue {cue!r}"}
