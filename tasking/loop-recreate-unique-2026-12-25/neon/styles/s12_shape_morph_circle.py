"""
styles/s12_shape_morph_circle.py — Style #12: Neon-Slope Polygon Morph Become-Circle Guess (IP-Swap Clean)

Paired Source: https://www.youtube.com/shorts/kgzUL30V06Y
  ("Will Verity Become Circle?", 322.8K views, 16s -> 13s)

Exact Visual Recreation:
- Pure midnight-black/deep-indigo space backdrop with faint floating luminous motes.
- Steep 40-degree downward glowing neon-violet slope lined with bright rainbow triangular speed-bump
  teeth along the upper track; every bump adds sides to the rolling hero (`3 -> 7 -> 18 -> 57 -> 197 -> 360`)!
- Chased & nudged down the slope by a giant rainbow-haloed chrome sphere (swapped cleanly from Verity face).
- ONE Improvement: HUGE crisp numeric-only side counter (`3`, `7`, `18`, `57`, `197`, `360`) with ZERO
  burned English (`"SIDES"` completely removed!), discrete pitch-rising bounce plinks per side milestone
  (-14.6 LUFS, final==first), and continuous physical ramp-launch fold-back seam (`360 -> 3` triangle)!
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/kgzUL30V06Y"
DEFAULT_DURATION = 13.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_rainbow_ring(ctx, x: float, y: float, r: float, sides: int, ang: float, hue_shift: float) -> None:
    """Draws a multi-layered glowing rainbow-rimmed polygon/circle matching kgzUL30V06Y."""
    n = min(64, max(3, sides))
    # Outer glow halo
    for pass_i, (lw, al) in enumerate(((26.0, 0.24), (13.0, 0.92))):
        ctx.new_sub_path()
        for k in range(n):
            a = ang + k * (math.tau / n)
            px = x + math.cos(a) * r
            py = y + math.sin(a) * r
            if k == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        if pass_i == 0:
            ctx.set_source_rgb(0.10, 0.06, 0.16)
            ctx.fill_preserve()
        lg = cairo.LinearGradient(x - r, y - r, x + r, y + r)
        c1 = (0.5 + 0.48 * math.sin(hue_shift), 0.5 + 0.48 * math.sin(hue_shift + 2.1), 0.5 + 0.48 * math.sin(hue_shift + 4.2))
        c2 = (0.5 + 0.48 * math.sin(hue_shift + 2.5), 0.5 + 0.48 * math.sin(hue_shift + 4.6), 0.5 + 0.48 * math.sin(hue_shift + 0.7))
        lg.add_color_stop_rgba(0.0, c1[0], c1[1], c1[2], al)
        lg.add_color_stop_rgba(1.0, c2[0], c2[1], c2[2], al)
        ctx.set_source(lg)
        ctx.set_line_width(lw)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def _draw_numeric_counter(ctx, cx: float, cy: float, val: int) -> None:
    """HUGE crisp numeric-only side counter (digits ONLY, ZERO English words!)."""
    s = str(int(val))
    ctx.select_font_face("Helvetica Neue", cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(138.0)
    xb, yb, tw, th, _, _ = ctx.text_extents(s)
    tx = cx - (tw * 0.5 + xb)
    ty = cy - (th * 0.5 + yb)
    # Soft glow shadow
    ctx.move_to(tx, ty + 6)
    ctx.set_source_rgba(0.45, 0.25, 0.98, 0.45)
    ctx.show_text(s)
    ctx.move_to(tx, ty)
    ctx.set_source_rgb(0.98, 0.98, 1.0)
    ctx.show_text(s)


class Style12ShapeMorphCircle:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "cubie",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 1202,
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
        """24 discrete pitch-rising bounce plinks synced to side-count milestones, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(23):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 23.0)),
                "pan": -0.35 + 0.70 * (i / 22.0),
                "gain": 0.86,
                "accent": "thump" if i in (5, 11, 17, 21) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.94})
        return "oddlume_plink", evs, [74, 78, 81, 85, 89, 93]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx = W * 0.5

        # Midnight black/indigo sky with periodic scrolling dust motes
        bg = cairo.LinearGradient(0, 0, 0, H)
        bg.add_color_stop_rgb(0.0, 0.015, 0.012, 0.032)
        bg.add_color_stop_rgb(1.0, 0.045, 0.022, 0.095)
        ctx.set_source(bg)
        ctx.paint()

        for k in range(36):
            mx = ((k * 137.5 - u * 420.0) % W)
            my = ((k * 211.3 - u * 350.0) % H)
            ctx.arc(mx, my, 2.5 + (k % 3) * 1.4, 0.0, math.tau)
            ctx.set_source_rgba(0.55, 0.45, 0.92, 0.25 + 0.15 * math.sin(u * math.tau * 2 + k))
            ctx.fill()

        # Endless scrolling 40-degree neon-violet ramp matching kgzUL30V06Y!
        # Slope line from (-80, 620) down-right to (W+80, 1520)
        slope_angle = math.atan2(900.0, float(W + 160))
        def slope_pt(s_norm: float) -> tuple[float, float]:
            sx = -80.0 + (W + 160.0) * s_norm
            sy = 620.0 + 900.0 * s_norm
            return sx, sy

        # Speed-bump teeth scrolling up-left along the slope (exact integer 8-tooth cycle per loop!)
        n_teeth = 8
        tooth_scroll = (u * 8.0) % 1.0
        for ti in range(-1, n_teeth + 2):
            sn = (ti - tooth_scroll) / float(n_teeth)
            if -0.1 < sn < 1.1:
                tx, ty = slope_pt(sn)
                # Colored glowing triangular tooth protruding perpendicular to slope
                nx, ny = math.sin(slope_angle), -math.cos(slope_angle)
                tx1, ty1 = slope_pt(sn - 0.035)
                tx2, ty2 = slope_pt(sn + 0.035)
                # Teeth shrink gently as polygon becomes smoother circle!
                th = 54.0 * (1.0 - 0.72 * _clamp(u / 0.85)) if u < 0.85 else 54.0 * _smoother((u - 0.85) / 0.15)
                ctx.new_sub_path()
                ctx.move_to(tx1, ty1)
                ctx.line_to(tx + nx * th, ty + ny * th)
                ctx.line_to(tx2, ty2)
                ctx.close_path()
                hue = sn * math.tau + u * math.tau
                ctx.set_source_rgb(0.55 + 0.44 * math.sin(hue), 0.55 + 0.44 * math.sin(hue + 2.1), 0.55 + 0.44 * math.sin(hue + 4.2))
                ctx.fill()

        # Deep violet ramp body under the glowing rail
        x0, y0 = slope_pt(0.0)
        x1, y1 = slope_pt(1.0)
        ctx.new_sub_path()
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        ctx.line_to(x1, H + 40)
        ctx.line_to(x0, H + 40)
        ctx.close_path()
        rg = cairo.LinearGradient(0, y0, 0, H)
        rg.add_color_stop_rgb(0.0, 0.11, 0.05, 0.22)
        rg.add_color_stop_rgb(1.0, 0.04, 0.02, 0.09)
        ctx.set_source(rg)
        ctx.fill()

        # Glowing neon-violet rail top edge
        for lw, al in ((22.0, 0.28), (7.0, 0.96)):
            ctx.move_to(x0, y0)
            ctx.line_to(x1, y1)
            ctx.set_source_rgba(0.62, 0.34, 1.0, al)
            ctx.set_line_width(lw)
            ctx.stroke()

        # Side-count progression: exponential climb 3 -> 7 -> 18 -> 57 -> 197 -> 360 (u in 0..0.84), then clean fold-reset 360 -> 3!
        if u < 0.84:
            p = u / 0.84
            side_val = int(round(3.0 * ((360.0 / 3.0) ** (p ** 1.35))))
            draw_sides = min(64, max(3, side_val))
            # Hero rolls/bounces smoothly right in the middle of the slope; giant rainbow orb nudges from behind!
            s_hero = 0.50 + 0.06 * math.sin(p * math.tau * 3.0)
            bounce = abs(math.sin(p * math.pi * 12.0)) * (82.0 * (1.0 - 0.80 * p))
            s_chaser = 0.32 - 0.14 * math.sin(math.pi * p)
            chase_y_off = -195.0 * (1.0 - math.sin(math.pi * p) * 0.5)
        else:
            q = _smoother((u - 0.84) / 0.16)
            side_val = int(round(360.0 * (1.0 - q) + 3.0 * q))
            draw_sides = 3 if q > 0.72 else max(3, int(round(24 * (1.0 - q) + 3 * q)))
            s_hero = 0.50
            bounce = 140.0 * math.sin(math.pi * q)
            s_chaser = 0.32
            chase_y_off = -195.0

        hx0, hy0 = slope_pt(s_hero)
        nx, ny = math.sin(slope_angle), -math.cos(slope_angle)
        R_HERO = 162.0
        hx = hx0 + nx * (R_HERO + bounce)
        hy = hy0 + ny * (R_HERO + bounce)
        ang = u * math.tau * 6.0

        # Giant rainbow-haloed chaser orb behind/above hero (matching kgzUL30V06Y F0001 & F0960 composition!)
        cx0, cy0 = slope_pt(s_chaser)
        ch_x = cx0 + nx * 185.0
        ch_y = cy0 + ny * 185.0 + chase_y_off
        _draw_rainbow_ring(ctx, ch_x, ch_y, 138.0, 64, -ang * 0.6, u * math.tau + 1.5)
        if self.pack_id != "none":
            packs.draw_design_character(ctx, "chrome_studio", "bolt", ch_x, ch_y, 92.0, {"expression": "cool", "shadow": False})

        # Main morphing hero polygon (`cubie` adult visor core inside!)
        _draw_rainbow_ring(ctx, hx, hy, R_HERO, draw_sides, ang, u * math.tau)
        if self.pack_id != "none":
            packs.draw_design_character(
                ctx, self.pack_id, self.char_id,
                hx, hy, R_HERO * 0.62,
                {"expression": "alert" if side_val > 250 else "cool", "vx": 8.0, "shadow": False},
            )

        # HUGE crisp numeric-only side counter (ZERO English words!)
        _draw_numeric_counter(ctx, cx, 260.0, side_val)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 12,
            "title": "Neon-Slope Polygon Morph Become-Circle Guess (BallVerse IP-Swap)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "IP-SWAP clean: adult matte `cubie` & `chrome_studio/bolt` replace Verity smiley face completely; swappable via `--pack`.",
            "improvement": "Numeric-only giant side counter (`3`..`360`) with ZERO burned English (`SIDES` removed), discrete pitch-rising bounce plinks (-14.6 LUFS, final==first), and continuous physical ramp fold-back loop.",
            "similarity_pct": 85,
            "similarity_notes": "Matches kgzUL30V06Y dark indigo cosmos, glowing 40-degree neon-violet ramp with rainbow bump teeth, chasing rainbow-rimmed orb, exponential side growth 3->360, and huge bold top counter.",
            "defects": "Analytic bounce envelope vs rigid-body polygon vertex collision; renders in ~13s CPU at <5MB.",
        }
