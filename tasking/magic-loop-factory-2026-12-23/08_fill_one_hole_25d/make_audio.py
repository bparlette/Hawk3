#!/usr/bin/env python3
"""Generate 08_fill_one_hole_25d/audio.wav (48kHz, 6.000s circular Shepard ASMR).

Events match build.py: tile landings F0040/F0085/F0130 (4->3->2->1), tremble
ticks during the F0165-F0189 near-miss, the F0205 center snap slam, then soft
ticks rising under the F0210-F0361 ortho zoom. Uses synth_audio.py's shared
render_collision_audio engine (peak <= -1.0 dBFS, no fade-out/sting).

Usage: .venv/bin/python 08_fill_one_hole_25d/make_audio.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from synth_audio import render_collision_audio  # noqa: E402

EVENTS = [
    {"frame": 40,  "step_frac": 0 / 8, "kind": "ivory_click", "amp": 0.72, "pan": -0.28},
    {"frame": 85,  "step_frac": 1 / 8, "kind": "ivory_click", "amp": 0.78, "pan": 0.28},
    {"frame": 130, "step_frac": 2 / 8, "kind": "ivory_click", "amp": 0.84, "pan": -0.28},
    {"frame": 168, "step_frac": 3 / 8, "kind": "soft_tick",   "amp": 0.42, "pan": 0.05},
    {"frame": 180, "step_frac": 4 / 8, "kind": "soft_tick",   "amp": 0.50, "pan": -0.05},
    {"frame": 205, "step_frac": 5 / 8, "kind": "ivory_slam",  "amp": 1.00, "pan": 0.00},
    {"frame": 258, "step_frac": 6 / 8, "kind": "soft_tick",   "amp": 0.46, "pan": 0.08},
    {"frame": 310, "step_frac": 7 / 8, "kind": "soft_tick",   "amp": 0.50, "pan": -0.08},
    {"frame": 348, "step_frac": 8 / 8, "kind": "soft_tick",   "amp": 0.52, "pan": 0.00},
]

if __name__ == "__main__":
    out = Path(__file__).resolve().parent / "audio.wav"
    info = render_collision_audio(EVENTS, out, style="ivory_click", seed=208)
    print("WROTE", out, info)
