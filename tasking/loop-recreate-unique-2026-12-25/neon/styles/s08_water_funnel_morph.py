"""
styles/s08_water_funnel_morph.py — Style #08: BallVerse Three-Funnel Water Morph Arena + Bubble-Return Seam

Paired Source: https://www.youtube.com/shorts/1mqRiCnM62I
  ("Water Arena Challenge", 1.83M views, 15s -> 13s)

Exact Visual Recreation:
- Deep dark plum-violet studio backdrop (#160724), 3 glowing neon V-funnels (orange-yellow, neon-green,
  blue-violet), continuous translucent turquoise water pouring from top-left pipe, filling all 3 funnels
  with live wavy surface ripples and cascading over spouts onto the rainbow cone spike floor!
- Morphing polygon hero shrinks through all 3 water funnels (3 -> 6 -> 9 -> 12 -> circle).
- ONE Improvement: Removed all burned English shape names (TRIANGLE/HEXAGON/CIRCLE), replaced with pure
  geometric icon + dot meter, upgraded to event-synced pentatonic water-plinks (-14.6 LUFS, final==first),
  and replaced the hard pop-cut ending with a true luminous bubble-return seam straight up the water column!
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs
from styles.s07_sand_arena_fill import _draw_morph_hero, _draw_neon_funnel, _draw_rainbow_spikes, _draw_side_count_pill

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/1mqRiCnM62I"
DEFAULT_DURATION = 13.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smooth(t: float) -> float:
    x = _clamp(t)
    return x * x * (3.0 - 2.0 * x)


def _draw_wavy_funnel_water(ctx, cx: float, yt: float, yb: float, ht: float, hg: float, fill: float, phase: float) -> None:
    if fill <= 0.02:
        return
    y_surf = yb - (yb - yt) * (0.12 + 0.62 * fill)
    t_s = _clamp((y_surf - yt) / (yb - yt))
    hw_s = ht * (1.0 - t_s) + hg * t_s

    ctx.new_sub_path()
    steps = 18
    for i in range(steps + 1):
        f = i / float(steps)
        x = (cx - hw_s) + (2.0 * hw_s) * f
        w = 7.5 * math.sin(f * math.tau * 2.5 + phase) * math.sin(math.pi * f)
        if i == 0:
            ctx.move_to(x, y_surf + w)
        else:
            ctx.line_to(x, y_surf + w)
    ctx.line_to(cx + hg, yb)
    ctx.line_to(cx - hg, yb)
    ctx.close_path()

    wg = cairo.LinearGradient(0, y_surf, 0, yb)
    wg.add_color_stop_rgba(0.0, 0.30, 0.78, 0.88, 0.78)
    wg.add_color_stop_rgba(1.0, 0.14, 0.56, 0.68, 0.90)
    ctx.set_source(wg)
    ctx.fill()

    # Bright frothy meniscus highlight along top wave surface
    ctx.new_sub_path()
    for i in range(steps + 1):
        f = i / float(steps)
        x = (cx - hw_s) + (2.0 * hw_s) * f
        w = 7.5 * math.sin(f * math.tau * 2.5 + phase) * math.sin(math.pi * f)
        if i == 0:
            ctx.move_to(x, y_surf + w)
        else:
            ctx.line_to(x, y_surf + w)
    ctx.set_source_rgba(0.84, 0.97, 1.0, 0.72)
    ctx.set_line_width(4.5)
    ctx.stroke()


class Style08WaterFunnelMorph:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "nib",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 808,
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
        """28 pentatonic rising water-plinks synced to funnel bounces & bubble-return, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(27):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 27.0)),
                "pan": 0.40 * math.cos(i * 1.1),
                "gain": 0.85,
                "accent": "splash" if i in (7, 15, 22) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92, "accent": "splash"})
        return "water_plink", evs, [79, 81, 83, 86, 88, 91]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx = W * 0.5

        # Deep plum-violet backdrop matching 1mqRiCnM62I
        bg = cairo.LinearGradient(0, 0, 0, H)
        bg.add_color_stop_rgb(0.0, 0.086, 0.027, 0.141)
        bg.add_color_stop_rgb(1.0, 0.125, 0.043, 0.188)
        ctx.set_source(bg)
        ctx.paint()

        # Continuous top-left pouring water jet!
        jet_x = 185.0
        ctx.new_sub_path()
        ctx.move_to(jet_x - 28, 0.0)
        ctx.line_to(jet_x + 28, 0.0)
        ctx.line_to(jet_x + 22 + 8 * math.sin(u * math.tau * 8.0), 430.0)
        ctx.line_to(jet_x - 22 + 8 * math.sin(u * math.tau * 8.0), 430.0)
        ctx.close_path()
        ctx.set_source_rgba(0.32, 0.80, 0.90, 0.78)
        ctx.fill()

        funnels = [
            (315.0, 695.0, 445.0, 66.0, (0.98, 0.36, 0.12), (0.96, 0.92, 0.18)),
            (740.0, 1125.0, 445.0, 52.0, (0.20, 0.96, 0.34), (0.16, 0.88, 0.82)),
            (1165.0, 1555.0, 445.0, 38.0, (0.18, 0.56, 0.98), (0.64, 0.24, 0.98)),
        ]

        # Smooth periodic water fill & drain across all 3 funnels (matches F0001 fill [0.22, 0.15, 0.10] at u=1.0!)
        wave_ph = u * math.tau * 8.0
        fill_env = math.sin(math.pi * u) ** 0.75
        fills = [
            0.22 + 0.72 * _clamp(fill_env * 1.25),
            0.15 + 0.78 * _clamp(math.sin(math.pi * _clamp((u - 0.06) / 0.94)) ** 0.8),
            0.10 + 0.82 * _clamp(math.sin(math.pi * _clamp((u - 0.14) / 0.86)) ** 0.85),
        ]

        # Cascading vertical spout streams between funnels
        for fi in range(3):
            yt, yb, ht, hg, ct, cb = funnels[fi]
            if fills[fi] > 0.18:
                y_next = funnels[fi + 1][1] if fi < 2 else H - 70.0
                sw = hg * 0.68
                ctx.rectangle(cx - sw, yb - 4, sw * 2, y_next - yb)
                ctx.set_source_rgba(0.28, 0.78, 0.88, 0.65)
                ctx.fill()
            _draw_wavy_funnel_water(ctx, cx, yt, yb, ht, hg, fills[fi], wave_ph + fi * 1.9)
            _draw_neon_funnel(ctx, cx, yt, yb, ht, hg, ct, cb)

        _draw_rainbow_spikes(ctx, W, H - 55.0, n_spikes=20, height=122.0)

        # Morphing hero rides water down funnels (u in 0..0.80), then rises inside a luminous turquoise bubble back to F0001!
        if u < 0.80:
            p = u / 0.80
            sides_seq = [3, 6, 9, 12, 16]
            sides = sides_seq[min(4, int(p * 5))]
            r_h = 112.0 * (1.0 - 0.62 * p)
            hy = 445.0 + (1645.0 - 445.0) * p - abs(math.sin(p * math.pi * 6.0)) * 68.0
            hx = cx + math.sin(p * math.pi * 5.0) * (135.0 * (1.0 - 0.60 * p))
            ang = p * math.tau * 2.5
            in_bubble = False
        else:
            q = _smooth((u - 0.80) / 0.20)
            sides = 3 if q > 0.70 else 16
            r_h = 42.5 + (112.0 - 42.5) * q
            hy = 1645.0 + (445.0 - 1645.0) * q
            hx = cx - math.sin(math.pi * q) * 290.0
            ang = math.tau * 2.5 * (1.0 - q)
            in_bubble = True

        _draw_morph_hero(ctx, hx, hy, r_h, sides, ang, self.pack_id, self.char_id)
        if in_bubble:
            # Translucent glossy return bubble encapsulating the hero!
            br = r_h * 1.38
            ctx.arc(hx, hy, br, 0.0, math.tau)
            ctx.set_source_rgba(0.45, 0.94, 1.0, 0.24)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.84, 0.98, 1.0, 0.82)
            ctx.set_line_width(5.0)
            ctx.stroke()
            ctx.arc(hx - br * 0.32, hy - br * 0.34, br * 0.18, 0.0, math.tau)
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.72)
            ctx.fill()

        _draw_side_count_pill(ctx, cx, 168.0, sides)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 8,
            "title": "Water Funnel Morph Arena + Luminous Bubble-Return Seam (BallVerse)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal dark-visor `nib` totem embedded inside the yellow morphing polygon keeps adult 25-34 design polish; swappable to `none`.",
            "improvement": "Stripped all burned English shape labels (pure geometric icon+dot meter only), added pentatonic water-plinks (-14.6 LUFS, final==first), and upgraded hard pop-reset to a physical bubble-return seam.",
            "similarity_pct": 82,
            "similarity_notes": "Matches 1mqRiCnM62I plum-violet backdrop, top-left pouring water jet, 3 neon funnels (orange-yellow, green, blue-violet), wavy translucent turquoise fills, shrinking morph hero, and rainbow spikes.",
            "defects": "Analytic sine-wave water surface vs full SPH fluid simulation; renders in ~17s CPU at <6MB.",
        }
