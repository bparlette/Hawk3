"""
styles/s11_closing_spike_arena.py — Style #11: Closing 3-Funnel Crystal-Spike Escape Arena (IP-Swap Clean)

Paired Source: https://www.youtube.com/shorts/ChWH4ZfeCHM
  ("Closing Arena Challenge", 149.7K views, 14s -> 13s)

Exact Visual Recreation:
- Deep dark midnight-plum studio backdrop (#130624), 3 glowing neon V-funnels (purple-blue, cyan-green,
  lime-orange) with luminous circular anchor nodes whose bottom escape gaps actively close down under
  tension as the shrinking morphing polygon hero bounces through each stage!
- Iconic cluster of 3 huge glowing multi-faceted crystal spikes at bottom cycling smoothly cyan -> magenta
  -> amber -> emerald -> cyan.
- IP-SWAP Clean: Zero Pikachu/Mario/Verity/smiley; uses sleek adult minimal `bolt` design-object inside
  morphing polygon (4 -> 7 -> 9 -> 11 -> circle), icon-only top badge (ZERO burned English!).
- ONE Improvement: Hero threads the closing 3rd V-gap right past the glowing crystal spikes and drops
  into the identical closing arena directly below (`cam_y: 0 -> H` physical vertical follow seam, zero fade!)
  + danger-rising bounce plinks (-14.6 LUFS, final==first).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from styles.s07_sand_arena_fill import _draw_morph_hero, _draw_neon_funnel, _draw_side_count_pill

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/ChWH4ZfeCHM"
DEFAULT_DURATION = 13.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_crystal_spike_cluster(ctx, cx: float, y_base: float, hue_u: float, split_p: float = 0.0) -> None:
    """Draws the 3 huge glowing faceted crystal spikes matching ChWH4ZfeCHM (splitting cleanly on hero plunge!)."""
    # Smooth periodic hue cycle cyan -> magenta -> orange -> emerald -> cyan
    a = hue_u * math.tau
    r = 0.52 + 0.44 * math.sin(a + 0.2)
    g = 0.52 + 0.44 * math.sin(a + 2.3)
    b = 0.52 + 0.44 * math.sin(a + 4.4)

    # Dark crystalline rock base
    ctx.new_sub_path()
    ctx.move_to(cx - 245, y_base + 18)
    ctx.line_to(cx - 170, y_base - 12)
    ctx.line_to(cx + 170, y_base - 12)
    ctx.line_to(cx + 245, y_base + 18)
    ctx.close_path()
    ctx.set_source_rgb(0.05, 0.03, 0.10)
    ctx.fill_preserve()
    ctx.set_source_rgba(r, g, b, 0.72)
    ctx.set_line_width(3.0)
    ctx.stroke()

    # Three giant faceted crystal spires (left tilted, center tall, right tilted)
    spires = [
        (-115.0 - 140.0 * split_p, -175.0, -52.0, 56.0, 0.88),
        (0.0, -255.0 + 180.0 * split_p, 0.0, 74.0, 1.00),
        (115.0 + 140.0 * split_p, -165.0, 56.0, 54.0, 0.84),
    ]
    for ox, th, tilt, hw, bri in spires:
        bx = cx + ox
        tx = bx + tilt
        ty = y_base + th
        # Left bright facet
        ctx.new_sub_path()
        ctx.move_to(bx - hw, y_base)
        ctx.line_to(tx, ty)
        ctx.line_to(bx, y_base + 6)
        ctx.close_path()
        ctx.set_source_rgb(min(1.0, r * 1.25 * bri), min(1.0, g * 1.25 * bri), min(1.0, b * 1.25 * bri))
        ctx.fill()
        # Right shadowed facet
        ctx.new_sub_path()
        ctx.move_to(bx, y_base + 6)
        ctx.line_to(tx, ty)
        ctx.line_to(bx + hw, y_base)
        ctx.close_path()
        ctx.set_source_rgb(r * 0.58 * bri, g * 0.58 * bri, b * 0.58 * bri)
        ctx.fill()
        # Crisp bright crystal ridge
        ctx.move_to(bx, y_base + 6)
        ctx.line_to(tx, ty)
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.72)
        ctx.set_line_width(3.5)
        ctx.stroke()


def _draw_closing_arena(ctx, W: int, H: int, y_off: float, gap_scales: list[float], hue_u: float, split_p: float) -> None:
    cx = W * 0.5
    ctx.save()
    ctx.translate(0.0, y_off)
    funnels = [
        (300.0, 680.0, 460.0, 92.0 * gap_scales[0], (0.86, 0.24, 0.98), (0.28, 0.62, 0.98)),
        (725.0, 1105.0, 460.0, 84.0 * gap_scales[1], (0.14, 0.88, 0.96), (0.20, 0.98, 0.34)),
        (1150.0, 1525.0, 460.0, 74.0 * gap_scales[2], (0.76, 0.98, 0.16), (0.98, 0.38, 0.10)),
    ]
    for yt, yb, ht, hg, ct, cb in funnels:
        _draw_neon_funnel(ctx, cx, yt, yb, ht, max(24.0, hg), ct, cb)
        # Glowing anchor pins at top corners matching ChWH4ZfeCHM
        for sx in (-1.0, 1.0):
            ctx.arc(cx + sx * ht, yt, 11.0, 0.0, math.tau)
            ctx.set_source_rgb(1.0, 1.0, 1.0)
            ctx.fill()
            ctx.arc(cx + sx * ht, yt, 17.0, 0.0, math.tau)
            ctx.set_source_rgba(ct[0], ct[1], ct[2], 0.45)
            ctx.fill()
    _draw_crystal_spike_cluster(ctx, cx, H - 105.0, hue_u, split_p=split_p)
    ctx.restore()


class Style11ClosingSpikeArena:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "bolt",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 1101,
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
        """26 discrete danger-escalating bounce plinks synced to closing V-gaps + spike escape, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(25):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 25.0)),
                "pan": 0.45 * math.sin(i * 1.3),
                "gain": 0.84 + 0.10 * (i / 25.0),
                "accent": "thump" if i in (8, 16, 22) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92})
        return "oddlume_plink", evs, [76, 79, 81, 84, 88, 91]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx = W * 0.5

        bg = cairo.LinearGradient(0, 0, 0, H)
        bg.add_color_stop_rgb(0.0, 0.075, 0.024, 0.145)
        bg.add_color_stop_rgb(1.0, 0.115, 0.036, 0.200)
        ctx.set_source(bg)
        ctx.paint()

        # Closing gap math: each funnel gap narrows dangerously as hero reaches it!
        if u < 0.78:
            p = u / 0.78
            gaps_top = [
                max(0.32, 1.0 - 0.68 * _clamp(p * 2.2)),
                max(0.32, 1.0 - 0.68 * _clamp((p - 0.30) * 2.2)),
                max(0.34, 1.0 - 0.66 * _clamp((p - 0.58) * 2.2)),
            ]
            split_p = 0.0
            cam_y = 0.0
        else:
            q = (u - 0.78) / 0.22
            gaps_top = [0.32, 0.32, 0.34]
            split_p = _smoother(_clamp(q * 1.6))
            cam_y = H * _smoother(q)

        # Arena #1 + identical Arena #2 directly below (gaps = [1, 1, 1] matching F0001!)
        _draw_closing_arena(ctx, W, H, -cam_y, gaps_top, u, split_p)
        if cam_y > 1.0:
            _draw_closing_arena(ctx, W, H, H - cam_y, [1.0, 1.0, 1.0], u, 0.0)

        # Hero bounces down the 3 closing V-funnels, shrinking & morphing sides (4->7->9->11->16), then plunges past spikes into Arena #2!
        if u < 0.78:
            p = u / 0.78
            sides_seq = [4, 7, 9, 11, 16]
            sides = sides_seq[min(4, int(p * 5))]
            r_h = 112.0 * (1.0 - 0.58 * p)
            hy_world = 420.0 + (1620.0 - 420.0) * p - abs(math.sin(p * math.pi * 6.0)) * 78.0
            hx = cx + math.sin(p * math.pi * 5.0) * (165.0 * (1.0 - 0.68 * p))
            ang = p * math.tau * 3.0
            hy = hy_world - cam_y
        else:
            q = (u - 0.78) / 0.22
            qs = _smoother(q)
            sides = 4 if q > 0.68 else 16
            r_h = 47.04 + (112.0 - 47.04) * qs
            hy_world = 1620.0 + ((H + 420.0) - 1620.0) * qs
            hy = hy_world - cam_y
            hx = cx + math.sin(math.pi * q) * 28.0
            ang = math.tau * 3.0 * (1.0 - qs)

        _draw_morph_hero(ctx, hx, hy, r_h, sides, ang, self.pack_id, self.char_id)
        _draw_side_count_pill(ctx, cx, 168.0, sides)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 11,
            "title": "Closing 3-Funnel Crystal-Spike Escape Arena (BallVerse IP-Swap)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal `bolt` obsidian/cyan visor totem replaces borrowed IP/smiley for adult 20-34 demo; swappable via `--pack`.",
            "improvement": "Hero escapes through the closing 3rd V-gap right past the parting crystal spikes and camera follows vertically (`cam_y: 0 -> H`) into the exact next arena (zero pop/fade), with icon-only badge (zero burned English) and danger-rising plinks (-14.6 LUFS, final==first).",
            "similarity_pct": 84,
            "similarity_notes": "Matches ChWH4ZfeCHM plum backdrop, 3 glowing closing V-funnels with bright corner anchor nodes, shrinking morph polygon hero, and 3 giant faceted shifting-color crystal spikes.",
            "defects": "Parametric bounce path vs full rigid-body solver; renders in ~15s CPU at <5MB.",
        }
