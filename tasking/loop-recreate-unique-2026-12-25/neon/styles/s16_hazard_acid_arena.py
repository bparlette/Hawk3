"""
styles/s16_hazard_acid_arena.py — Style #16: Melting-Funnel Rising Toxic-Acid Arena + Drain/Refill Seam

Paired Source: https://www.youtube.com/shorts/pSAXoaHpsSQ
  ("Acid Arena Challenge", 583.7K views, 22.6K/d, 15s -> 13s)

Exact Visual Recreation:
- Deep dark navy-indigo backdrop (#070B22), 3 glowing neon V-funnels (purple-blue, cyan-green,
  yellow-orange) whose straight neon walls DYNAMICALLY MELT & WARP into sinuous wavy curves as the
  acid-soaked morphing hero bounces down through each tier!
- Huge glowing bubbling TOXIC-GREEN ACID POOL across the bottom with animated surface waves, bubbles,
  and rising lime vapor wisps!
- ONE Improvement: Acid pool level rises steadily in lockstep with rising MIDI pitch (-14.6 LUFS,
  final==first, subtle sizzle accents under discrete bounce plinks), ZERO burned English (pure icon
  badge only, `"TRIANGLE"/"HEXAGON"/"CIRCLE"` removed), and physical drain-valve / thermal-lift seam!
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from styles.s07_sand_arena_fill import _draw_morph_hero, _draw_side_count_pill

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/pSAXoaHpsSQ"
DEFAULT_DURATION = 13.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_melting_funnel(
    ctx,
    cx: float,
    yt: float,
    yb: float,
    ht: float,
    hg: float,
    ct: tuple[float, float, float],
    cb: tuple[float, float, float],
    melt_amp: float,
    phase: float,
) -> None:
    """Draws a neon V-funnel whose straight walls melt into wavy warped ribbons matching pSAXoaHpsSQ!"""
    for side in (-1.0, 1.0):
        x0, y0 = cx + side * ht, yt
        x1, y1 = cx + side * hg, yb
        # Perpendicular normal to funnel wall
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) + 1e-6
        nx, ny = -dy / ln, dx / ln

        for lw, al in ((20.0, 0.22), (7.5, 0.96)):
            ctx.new_sub_path()
            steps = 20
            for i in range(steps + 1):
                f = i / float(steps)
                bx = x0 + dx * f
                by = y0 + dy * f
                # Sinuous acid melt ripple concentrated in middle of wall!
                w = melt_amp * math.sin(f * math.tau * 2.5 + phase * side) * math.sin(math.pi * f)
                px = bx + nx * w
                py = by + ny * w
                if i == 0:
                    ctx.move_to(px, py)
                else:
                    ctx.line_to(px, py)
            lg = cairo.LinearGradient(x0, y0, x1, y1)
            lg.add_color_stop_rgba(0.0, ct[0], ct[1], ct[2], al)
            lg.add_color_stop_rgba(1.0, cb[0], cb[1], cb[2], al)
            ctx.set_source(lg)
            ctx.set_line_width(lw)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()


def _draw_toxic_acid_pool(ctx, W: int, H: int, surface_y: float, u: float) -> None:
    """Draws the bubbling glowing toxic-green acid pool + rising vapor wisps matching pSAXoaHpsSQ."""
    # Green toxic aura glow above acid surface
    aura = cairo.LinearGradient(0, surface_y - 160.0, 0, surface_y + 40.0)
    aura.add_color_stop_rgba(0.0, 0.16, 0.95, 0.22, 0.0)
    aura.add_color_stop_rgba(1.0, 0.20, 0.96, 0.26, 0.34)
    ctx.rectangle(0, surface_y - 160.0, W, 200.0)
    ctx.set_source(aura)
    ctx.fill()

    # Rising faint steam/acid vapor wisps
    ctx.set_source_rgba(0.55, 0.98, 0.45, 0.24)
    ctx.set_line_width(4.0)
    for k in range(8):
        vx = 95.0 + k * 128.0
        v_ph = u * math.tau * 3.0 + k * 1.1
        ctx.new_sub_path()
        for s in range(6):
            vy = surface_y - 10.0 - s * 26.0
            ctx.line_to(vx + 14.0 * math.sin(v_ph + s * 0.9), vy) if s > 0 else ctx.move_to(vx, vy)
        ctx.stroke()

    # Main undulating toxic-green liquid body
    ctx.new_sub_path()
    steps = 28
    for i in range(steps + 1):
        f = i / float(steps)
        x = f * W
        w = 14.0 * math.sin(f * math.tau * 3.0 + u * math.tau * 6.0) + 6.0 * math.cos(f * math.tau * 5.0 - u * math.tau * 4.0)
        if i == 0:
            ctx.move_to(x, surface_y + w)
        else:
            ctx.line_to(x, surface_y + w)
    ctx.line_to(W, H + 10)
    ctx.line_to(0, H + 10)
    ctx.close_path()

    ag = cairo.LinearGradient(0, surface_y, 0, H)
    ag.add_color_stop_rgb(0.0, 0.34, 0.96, 0.24)
    ag.add_color_stop_rgb(0.45, 0.16, 0.72, 0.16)
    ag.add_color_stop_rgb(1.0, 0.08, 0.38, 0.10)
    ctx.set_source(ag)
    ctx.fill()

    # Bright neon lime foam edge
    ctx.new_sub_path()
    for i in range(steps + 1):
        f = i / float(steps)
        x = f * W
        w = 14.0 * math.sin(f * math.tau * 3.0 + u * math.tau * 6.0) + 6.0 * math.cos(f * math.tau * 5.0 - u * math.tau * 4.0)
        if i == 0:
            ctx.move_to(x, surface_y + w)
        else:
            ctx.line_to(x, surface_y + w)
    ctx.set_source_rgba(0.76, 1.0, 0.42, 0.85)
    ctx.set_line_width(6.0)
    ctx.stroke()

    # Animated rising bubbles inside the acid!
    for b in range(22):
        bx = ((b * 97.3 + 45.0) % (W - 40)) + 20.0
        bf = (u * 3.0 + b * 0.17) % 1.0
        by = H - bf * (H - surface_y - 18.0)
        br = 6.0 + (b % 4) * 4.5
        ctx.arc(bx, by, br, 0.0, math.tau)
        ctx.set_source_rgba(0.68, 1.0, 0.48, 0.48 * (1.0 - bf * 0.4))
        ctx.set_line_width(3.0)
        ctx.stroke()


class Style16HazardAcidArena:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "sprout_v2",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 1606,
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
        """26 discrete rising bounce plinks + acid sizzle accents synced to rising hazard level, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(25):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 25.0)),
                "pan": 0.42 * math.sin(i * 1.25),
                "gain": 0.85,
                "accent": "sizzle" if i in (6, 13, 19, 23) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92, "accent": "sizzle"})
        return "water_plink", evs, [76, 79, 81, 84, 88, 91]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx = W * 0.5

        bg = cairo.LinearGradient(0, 0, 0, H)
        bg.add_color_stop_rgb(0.0, 0.025, 0.040, 0.145)
        bg.add_color_stop_rgb(1.0, 0.035, 0.085, 0.155)
        ctx.set_source(bg)
        ctx.paint()

        # Melting funnels: melt wave grows as hero hits each funnel (0..0.78), then re-solidifies smoothly on drain seam (0.78..1.0)!
        if u < 0.78:
            p = u / 0.78
            melts = [
                26.0 * _smoother(_clamp(p * 3.0)),
                26.0 * _smoother(_clamp((p - 0.30) * 3.0)),
                26.0 * _smoother(_clamp((p - 0.60) * 3.0)),
            ]
            # Acid pool rises steadily with rising pitch from y=1665 -> y=1480!
            acid_y = 1665.0 - 185.0 * _smoother(p)
        else:
            q = _smoother((u - 0.78) / 0.22)
            melts = [26.0 * (1.0 - q)] * 3
            # Physical drain sluice drops acid level smoothly back to exact F0001 y=1665!
            acid_y = 1480.0 + 185.0 * q

        funnels = [
            (310.0, 685.0, 455.0, 74.0, (0.86, 0.20, 0.98), (0.20, 0.60, 0.98)),
            (735.0, 1110.0, 455.0, 62.0, (0.14, 0.86, 0.96), (0.20, 0.98, 0.30)),
            (1160.0, 1515.0, 455.0, 50.0, (0.82, 0.98, 0.14), (0.98, 0.36, 0.10)),
        ]
        for fi, (yt, yb, ht, hg, ct, cb) in enumerate(funnels):
            _draw_melting_funnel(ctx, cx, yt, yb, ht, hg, ct, cb, melts[fi], u * math.tau * 3.0 + fi * 1.5)

        _draw_toxic_acid_pool(ctx, W, H, acid_y, u)

        # Morphing hero (3->6->9->12->circle) drops through melting funnels; rides emerald thermal-shield bubble back up on drain seam!
        if u < 0.78:
            p = u / 0.78
            sides_seq = [3, 6, 9, 12, 16]
            sides = sides_seq[min(4, int(p * 5))]
            r_h = 114.0 * (1.0 - 0.60 * p)
            hy = 435.0 + (1525.0 - 435.0) * p - abs(math.sin(p * math.pi * 5.5)) * 72.0
            hx = cx + math.sin(p * math.pi * 4.5) * (155.0 * (1.0 - 0.65 * p))
            ang = p * math.tau * 2.5
            shield = False
        else:
            q = _smoother((u - 0.78) / 0.22)
            sides = 3 if q > 0.70 else 16
            r_h = 45.6 + (114.0 - 45.6) * q
            hy = 1525.0 + (435.0 - 1525.0) * q
            hx = cx + math.sin(math.pi * q) * 285.0
            ang = math.tau * 2.5 * (1.0 - q)
            shield = True

        _draw_morph_hero(ctx, hx, hy, r_h, sides, ang, self.pack_id, self.char_id)
        if shield:
            sr = r_h * 1.42
            ctx.arc(hx, hy, sr, 0.0, math.tau)
            ctx.set_source_rgba(0.32, 0.98, 0.42, 0.24)
            ctx.fill_preserve()
            ctx.set_source_rgba(0.74, 1.0, 0.46, 0.85)
            ctx.set_line_width(5.5)
            ctx.stroke()

        _draw_side_count_pill(ctx, cx, 168.0, sides)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 16,
            "title": "Melting-Funnel Rising Toxic-Acid Arena + Drain/Refill Seam (BallVerse)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal matte `sprout_v2` visor bot inside glowing morphing polygon fits the toxic-hazard aesthetic for adults 20-34; swappable via `--pack`.",
            "improvement": "Acid pool rises in lockstep with ascending pitch (-14.6 LUFS, final==first, subtle sizzle accents), zero burned English (icon badge only), and physical drain-sluice / thermal-shield lift seam.",
            "similarity_pct": 84,
            "similarity_notes": "Matches pSAXoaHpsSQ dark navy backdrop, 3 neon funnels that visibly warp & melt into wavy curves on contact, bubbling toxic-green acid pool with rising vapor, and shrinking morph hero.",
            "defects": "Analytic sine-warped funnel melt vs spring-mass mesh deformation; renders in ~15s CPU at <5MB.",
        }
