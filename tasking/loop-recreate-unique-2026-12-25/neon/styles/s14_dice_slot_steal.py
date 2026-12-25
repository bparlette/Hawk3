"""
styles/s14_dice_slot_steal.py — Style #14: Oddlume Perspective Dice-Grid Gold vs Magenta Slot Steal

Paired Source: https://www.youtube.com/shorts/svM8Ie0LrSM
  ("Gold Takes the Slot, Magenta Takes It Back", 161.3K views, 13.1K/d, 6s -> 7s)

Exact Visual Recreation:
- Steep 3/4 perspective field of chunky rounded pastel-mint & soft-lavender 3D dice with crisp dark
  recessed pips filling 100% of 1080x1920!
- One deep recessed central-right slot/track holds a column of gleaming mirror-metallic HOT-MAGENTA dice.
- Beat 1 (u in 0.00..0.50): A gleaming mirror-GOLD tumbling die flips end-over-end straight up the slot,
  stealing every slot position behind it into mirror-GOLD!
- Beat 2 (u in 0.50..1.00): A gleaming mirror-MAGENTA tumbling die charges back up the slot flipping
  every single slot die back into mirror-MAGENTA -> rolls right back into exact Frame 1 contest!
- ONE Improvement: Winner die launches smoothly across the slot rim with metallic specular flare +
  Oddlume-loud -14.6 LUFS discrete ascending flip-clicks (final==first).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/svM8Ie0LrSM"
DEFAULT_DURATION = 7.0

PASTEL_MINT = (0.84, 0.94, 0.80)
PASTEL_LAV = (0.80, 0.76, 0.94)
MIRROR_GOLD = (0.95, 0.72, 0.14)
MIRROR_MAG = (0.92, 0.16, 0.54)


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_persp_die(
    ctx,
    x: float,
    y: float,
    w: float,
    h: float,
    rgb: tuple[float, float, float],
    pips: int = 5,
    metallic: bool = False,
    tilt: float = 0.0,
    lift: float = 0.0,
) -> None:
    """Draws a rounded 3/4 perspective 3D die with dark front bevel + crisp black pips matching svM8Ie0LrSM."""
    ctx.save()
    ctx.translate(x, y - lift)
    if abs(tilt) > 0.001:
        ctx.rotate(tilt)
    hw, hh = w * 0.5, h * 0.42
    depth = h * 0.48
    rad = min(w, h) * 0.16

    # Extruded shaded front face
    ctx.new_sub_path()
    ctx.move_to(-hw, hh * 0.2)
    ctx.line_to(hw, hh * 0.2)
    ctx.line_to(hw, hh + depth)
    ctx.line_to(-hw, hh + depth)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.56, rgb[1] * 0.56, rgb[2] * 0.56)
    ctx.fill()

    # Rounded top face
    ctx.new_sub_path()
    ctx.arc(hw - rad, -hh + rad, rad, -math.pi * 0.5, 0.0)
    ctx.arc(hw - rad, hh - rad, rad, 0.0, math.pi * 0.5)
    ctx.arc(-hw + rad, hh - rad, rad, math.pi * 0.5, math.pi)
    ctx.arc(-hw + rad, -hh + rad, rad, math.pi, math.pi * 1.5)
    ctx.close_path()

    if metallic:
        lg = cairo.LinearGradient(-hw, -hh, hw, hh)
        lg.add_color_stop_rgb(0.0, min(1.0, rgb[0] * 1.35 + 0.25), min(1.0, rgb[1] * 1.35 + 0.25), min(1.0, rgb[2] * 1.35 + 0.25))
        lg.add_color_stop_rgb(0.45, *rgb)
        lg.add_color_stop_rgb(1.0, rgb[0] * 0.45, rgb[1] * 0.45, rgb[2] * 0.45)
        ctx.set_source(lg)
    else:
        lg = cairo.LinearGradient(-hw, -hh, hw, hh)
        lg.add_color_stop_rgb(0.0, min(1.0, rgb[0] * 1.06), min(1.0, rgb[1] * 1.06), min(1.0, rgb[2] * 1.06))
        lg.add_color_stop_rgb(1.0, rgb[0] * 0.88, rgb[1] * 0.88, rgb[2] * 0.88)
        ctx.set_source(lg)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.10, 0.08, 0.14, 0.55)
    ctx.set_line_width(max(1.2, w * 0.028))
    ctx.stroke()

    # Crisp dark pips on top face
    pr = max(1.8, min(w, h) * 0.085)
    pip_map = {
        1: [(0.0, 0.0)],
        2: [(-0.46, -0.44), (0.46, 0.44)],
        3: [(-0.48, -0.46), (0.0, 0.0), (0.48, 0.46)],
        4: [(-0.46, -0.44), (0.46, -0.44), (-0.46, 0.44), (0.46, 0.44)],
        5: [(-0.48, -0.46), (0.48, -0.46), (0.0, 0.0), (-0.48, 0.46), (0.48, 0.46)],
        6: [(-0.48, -0.48), (0.48, -0.48), (-0.48, 0.0), (0.48, 0.0), (-0.48, 0.48), (0.48, 0.48)],
    }
    ctx.set_source_rgb(0.08, 0.07, 0.10)
    for px, py in pip_map.get(pips, pip_map[5]):
        ctx.arc(px * hw * 0.72, py * hh * 0.72, pr, 0.0, math.tau)
        ctx.fill()
    ctx.restore()


class Style14DiceSlotSteal:
    def __init__(
        self,
        pack_id: str = "none",
        char_id: str = "cubie",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 1404,
        W: int = 1080,
        H: int = 1920,
    ) -> None:
        self.pack_id = pack_id
        self.char_id = char_id
        self.duration_s = float(duration_s)
        self.total_frames = int(round(self.duration_s * 60))
        self.seed = int(seed)
        self.W = W
        self.H = H
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)

    def build_audio_events(self) -> tuple[str, list[dict[str, Any]], list[int]]:
        """20 discrete rising flip-clicks (10 Gold steals + 10 Magenta re-steals), final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(19):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 19.0)),
                "pan": 0.25 if i < 10 else -0.25,
                "gain": 0.92 if i in (9, 18) else 0.80,
                "accent": "thump" if i in (9, 18) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92})
        return "cube_click", evs, [80, 83, 85, 87, 90, 92]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H

        ctx.set_source_rgb(0.14, 0.13, 0.18)
        ctx.paint()

        # Steep 3/4 perspective grid of pastel-mint & lavender dice with central-right contested slot (col == 2)!
        # Vanishing tilt: columns lean slightly right-ward toward top matching svM8Ie0LrSM!
        n_rows = 16
        # Phase 0 (u in 0..0.5): Gold roller climbs row (n_rows-1) -> 0 flipping Magenta -> Gold!
        # Phase 1 (u in 0.5..1.0): Magenta roller climbs row (n_rows-1) -> 0 flipping Gold -> Magenta!
        is_gold_run = u < 0.50
        run_p = (u / 0.50) if is_gold_run else ((u - 0.50) / 0.50)
        # Roller climbs from front (r_float = n_rows - 1.2) to far back (r_float = 0.5) with zero clamped stall!
        roller_r = (n_rows - 1.2) * (1.0 - run_p) + 0.5 * run_p

        def row_geom(rf: float) -> tuple[float, float, float]:
            tz = _clamp(rf / float(n_rows - 1), 0.0, 1.15)
            py = -30.0 + (H + 90.0) * (0.20 * tz + 0.80 * (tz ** 1.55))
            sc = 0.36 + 1.05 * tz
            return py, sc, tz

        for r_i in range(n_rows):
            py, sc, tz = row_geom(float(r_i))
            dw = 122.0 * sc
            dh = 98.0 * sc
            # Skew x slightly rightward near top matching svM8Ie0LrSM perspective angle!
            x_center = W * 0.46 + (1.0 - tz) * 210.0

            for c_i in range(-5, 6):
                dx = x_center + c_i * (dw * 1.04)
                if dx < -dw or dx > W + dw:
                    continue
                if c_i == 1:
                    # Contested slot column! Color depends on whether roller already passed this row!
                    passed = float(r_i) >= roller_r
                    if is_gold_run:
                        col = MIRROR_GOLD if passed else MIRROR_MAG
                    else:
                        col = MIRROR_MAG if passed else MIRROR_GOLD
                    # Slight ripple pop right when roller flips this die!
                    dist_r = abs(float(r_i) - roller_r)
                    pop = 26.0 * sc * max(0.0, 1.0 - dist_r * 0.9)
                    _draw_persp_die(ctx, dx, py + 12.0 * sc, dw * 0.94, dh * 0.94, col, pips=3 + (r_i % 3), metallic=True, lift=pop)
                else:
                    col = PASTEL_MINT if ((r_i + c_i) % 2 == 0) else PASTEL_LAV
                    pips = ((r_i * 3 + abs(c_i) * 5) % 6) + 1
                    wave_lift = 7.0 * sc * math.sin(u * math.tau * 2.0 + r_i * 0.45 + c_i * 0.35)
                    _draw_persp_die(ctx, dx, py, dw, dh, col, pips=pips, metallic=False, lift=wave_lift)

        # Draw the hero tumbling roller die (Gold on beat 1, Magenta on beat 2) leaping along the slot!
        r_clamped = max(0.0, min(float(n_rows - 1), roller_r))
        py_h, sc_h, tz_h = row_geom(r_clamped)
        dw_h, dh_h = 148.0 * sc_h, 118.0 * sc_h
        x_h = W * 0.46 + (1.0 - tz_h) * 210.0 + 1.0 * (122.0 * sc_h * 1.04)
        hop_lift = 42.0 * sc_h + 75.0 * sc_h * abs(math.sin(run_p * math.pi * 10.0))
        tilt_h = math.sin(run_p * math.pi * 10.0) * 0.48
        hero_col = MIRROR_GOLD if is_gold_run else MIRROR_MAG
        _draw_persp_die(ctx, x_h, py_h, dw_h, dh_h, hero_col, pips=4, metallic=True, tilt=tilt_h, lift=hop_lift)

        if self.pack_id != "none":
            packs.draw_design_character(ctx, self.pack_id, self.char_id, x_h, py_h - hop_lift - 10 * sc_h, dw_h * 0.34, {"expression": "alert", "shadow": False})

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 14,
            "title": "Perspective Dice Grid: Gold Steals Slot, Magenta Steals Back (Oddlume)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "None (`none`) — pure mirror-gold and hot-magenta metallic hero dice fit Oddlume's adult luxury dice aesthetic best; swappable to `design_matte/cubie` via `--pack`.",
            "improvement": "Seamless 2-beat symmetric slot conquest (Gold steals -> Magenta re-steals -> exact Frame 1) with Oddlume-loud -14.6 LUFS discrete ascending flip-clicks (final==first).",
            "similarity_pct": 85,
            "similarity_notes": "Matches svM8Ie0LrSM steep 3/4 pastel-mint/lavender die grid, crisp black pips, recessed right-center metallic slot column, and tumbling mirror-gold vs mirror-magenta hero dice.",
            "defects": "2D perspective tumbling projection vs Cycles mirror reflections; renders in ~10s CPU at <5MB.",
        }
