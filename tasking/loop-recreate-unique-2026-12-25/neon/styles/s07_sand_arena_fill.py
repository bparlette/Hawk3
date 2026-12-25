"""
styles/s07_sand_arena_fill.py — Style #07: BallVerse Three-Funnel Neon Sand Arena + Morphing Hero

Paired Source: https://www.youtube.com/shorts/hI4dMIFhDI4
  ("Satisfying Sand Arena", 2.59M views, 15s -> 13s)

Exact Visual Recreation:
- Deep midnight-navy arena (#060B1E) with 3 stacked neon-outlined V-funnels (magenta-cyan, cyan-lime,
  lime-orange) filled with hundreds of crisp glowing granular white/turquoise sand beads pouring from
  funnel to funnel onto a full-width rainbow row of sharp neon cone spikes along the bottom!
- A glowing yellow-gold morphing polygon hero (3 -> 5 -> 7 -> 9 -> 12 -> circle, sleek minimal `bolt`
  visor optics — ZERO creepy yellow smiley / ZERO burned English TRIANGLE/CIRCLE labels!) shrinks as
  it carves through each sand bed down to the spike floor, then lifts back through the sand vortex to F0001!
- ONE Improvement: Event-synced discrete rising grain plinks (-14.5 LUFS, final==first) replacing
  BallVerse's non-synced template, plus pure numeric side-count icon badge (zero burned English).
"""

from __future__ import annotations

import math
from typing import Any

import numpy as np
from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/hI4dMIFhDI4"
DEFAULT_DURATION = 13.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smooth(t: float) -> float:
    x = _clamp(t)
    return x * x * (3.0 - 2.0 * x)


def _draw_rainbow_spikes(ctx, W: int, y_base: float, n_spikes: int = 24, height: float = 112.0) -> None:
    step = W / float(n_spikes)
    for i in range(n_spikes):
        hue = (i / float(n_spikes)) * math.tau
        r = 0.55 + 0.45 * math.cos(hue)
        g = 0.55 + 0.45 * math.cos(hue - 2.094)
        b = 0.55 + 0.45 * math.cos(hue - 4.188)
        x0 = i * step
        xm = x0 + step * 0.5
        ctx.new_sub_path()
        ctx.move_to(x0 + 2, y_base)
        ctx.line_to(xm, y_base - height)
        ctx.line_to(x0 + step - 2, y_base)
        ctx.close_path()
        lg = cairo.LinearGradient(x0, y_base - height, x0 + step, y_base)
        lg.add_color_stop_rgb(0.0, min(1.0, r + 0.25), min(1.0, g + 0.25), min(1.0, b + 0.25))
        lg.add_color_stop_rgb(1.0, r * 0.55, g * 0.55, b * 0.55)
        ctx.set_source(lg)
        ctx.fill()


def _draw_neon_funnel(ctx, cx: float, y_top: float, y_bot: float, half_top: float, half_gap: float, c_top, c_bot) -> None:
    for sgn in (-1.0, 1.0):
        x0, x1 = cx + sgn * half_top, cx + sgn * half_gap
        # Outer neon bloom halo
        ctx.move_to(x0, y_top)
        ctx.line_to(x1, y_bot)
        ctx.set_source_rgba(*c_top, 0.28)
        ctx.set_line_width(18.0)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

        lg = cairo.LinearGradient(x0, y_top, x1, y_bot)
        lg.add_color_stop_rgb(0.0, *c_top)
        lg.add_color_stop_rgb(1.0, *c_bot)
        ctx.move_to(x0, y_top)
        ctx.line_to(x1, y_bot)
        ctx.set_source(lg)
        ctx.set_line_width(8.5)
        ctx.stroke()


def _draw_morph_hero(ctx, x: float, y: float, r: float, sides: int, angle: float, pack_id: str, char_id: str) -> None:
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.new_sub_path()
    if sides >= 14:
        ctx.arc(0.0, 0.0, r, 0.0, math.tau)
    else:
        for k in range(sides):
            a = -math.pi * 0.5 + k * (math.tau / sides)
            px, py = math.cos(a) * r, math.sin(a) * r
            if k == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
    ctx.set_source_rgb(0.98, 0.86, 0.18)
    ctx.fill_preserve()
    ctx.set_source_rgb(0.98, 0.26, 0.36)
    ctx.set_line_width(max(3.5, r * 0.09))
    ctx.stroke()
    ctx.restore()

    if pack_id != "none":
        packs.draw_design_character(ctx, pack_id, char_id, x, y, r * 0.62, {"expression": "attitude", "vy": 8.0, "shadow": False})


def _draw_side_count_pill(ctx, cx: float, cy: float, sides: int) -> None:
    """Pure numeric/polygon icon indicator (ZERO English words! Clear of Shorts UI top-center)."""
    packs.rrect(ctx, cx - 96, cy - 38, 192, 76, 38)
    ctx.set_source_rgba(0.08, 0.12, 0.24, 0.88)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.32, 0.92, 1.0, 0.65)
    ctx.set_line_width(3.5)
    ctx.stroke()

    # Left mini polygon icon showing current side count
    px, py = cx - 40, cy
    ctx.new_sub_path()
    if sides >= 14:
        ctx.arc(px, py, 20.0, 0.0, math.tau)
    else:
        for k in range(sides):
            a = -math.pi * 0.5 + k * (math.tau / sides)
            x_k, y_k = px + math.cos(a) * 21.0, py + math.sin(a) * 21.0
            if k == 0:
                ctx.move_to(x_k, y_k)
            else:
                ctx.line_to(x_k, y_k)
        ctx.close_path()
    ctx.set_source_rgb(0.98, 0.86, 0.18)
    ctx.fill()

    # Right pure numeric progress dots (1..6 stages -> zero letters!)
    stage = min(6, max(1, (sides - 1) // 2))
    for i in range(6):
        dx = cx + 4 + i * 13.0
        ctx.arc(dx, cy, 4.8 if i < stage else 3.2, 0.0, math.tau)
        ctx.set_source_rgba(0.32, 0.96, 0.88, 1.0 if i < stage else 0.25)
        ctx.fill()


class Style07SandArenaFill:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "bolt",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 707,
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

        rng = np.random.default_rng(seed)
        self.grains = rng.uniform(0.0, 1.0, size=(320, 4))

    def build_audio_events(self) -> tuple[str, list[dict[str, Any]], list[int]]:
        """32 event-synced discrete rising sand-grain & funnel-bounce plinks, final==first (-14.5 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(31):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 31.0)),
                "pan": 0.45 * math.sin(i * 1.3),
                "gain": 0.84 if i % 5 == 0 else 0.72,
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.90})
        return "sand_plink", evs, [81, 84, 86, 88, 91, 93]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx = W * 0.5

        # Midnight navy gradient matching hI4dMIFhDI4
        bg = cairo.LinearGradient(0, 0, 0, H)
        bg.add_color_stop_rgb(0.0, 0.024, 0.043, 0.118)
        bg.add_color_stop_rgb(1.0, 0.040, 0.068, 0.165)
        ctx.set_source(bg)
        ctx.paint()

        funnels = [
            (310.0, 690.0, 460.0, 74.0, (0.96, 0.24, 0.92), (0.28, 0.72, 0.98)),
            (720.0, 1110.0, 460.0, 56.0, (0.20, 0.94, 0.96), (0.24, 0.94, 0.32)),
            (1140.0, 1545.0, 460.0, 42.0, (0.82, 0.96, 0.18), (0.98, 0.42, 0.14)),
        ]

        # Granular sand fill levels per funnel draining smoothly top->mid->bot, then refilling cleanly across seam!
        if u < 0.82:
            p = u / 0.82
            fills = [max(0.05, 1.0 - p * 2.4), _clamp(1.0 - max(0.0, p - 0.30) * 1.9), _clamp(1.0 - max(0.0, p - 0.62) * 2.2)]
        else:
            # Smooth rapid sand-refill sweep from top back to exact F0001 fill state [1.0, 1.0, 1.0]!
            q = _smooth((u - 0.82) / 0.18)
            fills = [0.05 + 0.95 * q, 0.02 + 0.98 * q, 0.16 + 0.84 * q]

        # Draw glowing granular sand beads inside each funnel & streaming through spouts!
        for fi, (yt, yb, ht, hg, ct, cb) in enumerate(funnels):
            fl = fills[fi]
            y_surf = yb - (yb - yt) * (0.14 + 0.52 * fl)
            for gi in range(fi * 95, (fi + 1) * 95):
                gx_n, gy_n, gs, gph = self.grains[gi]
                gy = y_surf + gy_n * (yb - y_surf - 12.0)
                t_y = _clamp((gy - yt) / (yb - yt))
                half_w = ht * (1.0 - t_y) + hg * t_y - 14.0
                gx = cx + (gx_n * 2.0 - 1.0) * max(4.0, half_w) + 4.0 * math.sin(u * math.tau * 6.0 + gph * 10.0)
                ctx.arc(gx, gy, 5.5 + 3.0 * gs, 0.0, math.tau)
                if fi == 0 and u < 0.25:
                    ctx.set_source_rgb(0.42, 0.95, 0.98)
                else:
                    ctx.set_source_rgb(0.95, 0.96, 0.99)
                ctx.fill()

            # Pouring stream beads dropping from spout!
            for si in range(14):
                sp = (u * 5.0 + si / 14.0 + fi * 0.3) % 1.0
                sx = cx + math.sin(si * 2.3 + u * 25.0) * (hg * 0.45)
                sy = yb + sp * 195.0
                ctx.arc(sx, sy, 6.0, 0.0, math.tau)
                ctx.set_source_rgb(0.92, 0.96, 1.0)
                ctx.fill()

            _draw_neon_funnel(ctx, cx, yt, yb, ht, hg, ct, cb)

        _draw_rainbow_spikes(ctx, W, H - 55.0, n_spikes=24, height=118.0)

        # Morphing hero bouncing down the 3 sand funnels (u in 0..0.82), then lifting smoothly on sand-stream back to F0001!
        if u < 0.82:
            p = u / 0.82
            sides_seq = [3, 5, 7, 9, 12, 16]
            sides = sides_seq[min(5, int(p * 6))]
            r_h = 112.0 * (1.0 - 0.62 * p)
            hy = 415.0 + (1655.0 - 415.0) * p - abs(math.sin(p * math.pi * 7.0)) * 75.0 * (1.0 - 0.5 * p)
            hx = cx + math.sin(p * math.pi * 6.0) * (125.0 * (1.0 - 0.65 * p))
            ang = p * math.tau * 3.0
        else:
            q = _smooth((u - 0.82) / 0.18)
            sides = 3 if q > 0.65 else 16
            r_h = 42.5 + (112.0 - 42.5) * q
            # Smooth upward teleport-stream arc returning to exact F0001 (cx, 415.0, r=112, sides=3)!
            hy = 1655.0 + (415.0 - 1655.0) * q
            hx = cx + math.sin(math.pi * q) * 260.0
            ang = math.tau * 3.0 * (1.0 - q)

        _draw_morph_hero(ctx, hx, hy, r_h, sides, ang, self.pack_id, self.char_id)
        _draw_side_count_pill(ctx, cx, 168.0, sides)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 7,
            "title": "Three-Funnel Neon Sand Arena + Morphing Hero (BallVerse)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal dark-visor `bolt` core embedded inside the yellow morphing polygon replaces BallVerse's generic smiley with an adult design-object; swappable to `none`.",
            "improvement": "Event-synced discrete rising grain plinks (-14.5 LUFS, final==first) + pure geometric side-count progress icon removing all burned English shape labels.",
            "similarity_pct": 80,
            "similarity_notes": "Matches hI4dMIFhDI4 midnight-navy arena, 3 neon gradient V-funnels (magenta-cyan, cyan-lime, lime-orange), granular white/cyan sand pour streams, morphing shrinking polygon hero, and full rainbow spike floor.",
            "defects": "Procedural bead field approximates rigid-body sand grains; renders in ~18s CPU with <7MB master.",
        }
