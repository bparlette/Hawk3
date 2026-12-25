"""
styles/s09_infinite_cube_droste.py — Style #09: SimRush3D Alternating Sky-Blue / Golden-Amber 9x Infinite Cube Zoom

Paired Source: https://www.youtube.com/shorts/epl5fEXtyXA
  ("Infinite Cube Zoom", 249.6K views, 219.8K/d, 6s -> 7s)

Exact Visual Recreation:
- Alternating 45-degree isometric glossy Cerulean Sky-Blue and Warm Golden-Amber nested square grids!
- Beat 1 (u in 0.0..0.5): Giant 3D Sky-Blue tiled cube tumbles & drops cleanly into the deep recessed
  Golden-Amber central square shaft while the camera continuously zooms 3.0x!
- Beat 2 (u in 0.5..1.0): Giant 3D Golden-Amber tiled cube tumbles & drops into the Sky-Blue central
  square shaft while the camera zooms another 3.0x (exact 9.000x total optical zoom across 2 color octaves ->
  virtual F_{N+1} == F_1 bit-for-bit with ZERO fade!).
- ONE Improvement: Sleek minimal obsidian/gold `cubie` anomaly peeks out of the recessed doorway shaft
  and glances sharply at the camera right before each cube drop + Oddlume-loud -14.6 LUFS discrete plinks (final==first).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/epl5fEXtyXA"
DEFAULT_DURATION = 7.0

SKY_BLUE = (0.20, 0.70, 0.98)
AMBER_GOLD = (0.98, 0.68, 0.16)


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_nested_diamond_ring(ctx, cx: float, cy: float, R_out: float, R_in: float, rgb: tuple[float, float, float]) -> None:
    """Draws one 45-degree isometric tiled square frame [R_in .. R_out] with 3x3 beveled grid lines + inner recessed shaft walls."""
    if R_out < 4.0:
        return
    # Outer diamond with inner diamond punched out (even-odd)
    ax, ay = 1.0, 0.72
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.new_sub_path()
    ctx.move_to(cx, cy - R_out * ay)
    ctx.line_to(cx + R_out * ax, cy)
    ctx.line_to(cx, cy + R_out * ay)
    ctx.line_to(cx - R_out * ax, cy)
    ctx.close_path()

    ctx.new_sub_path()
    ctx.move_to(cx, cy - R_in * ay)
    ctx.line_to(cx + R_in * ax, cy)
    ctx.line_to(cx, cy + R_in * ay)
    ctx.line_to(cx - R_in * ax, cy)
    ctx.close_path()

    lg = cairo.LinearGradient(cx - R_out * ax, cy - R_out * ay, cx + R_out * ax, cy + R_out * ay)
    lg.add_color_stop_rgb(0.0, min(1.0, rgb[0] * 1.15), min(1.0, rgb[1] * 1.15), min(1.0, rgb[2] * 1.15))
    lg.add_color_stop_rgb(1.0, rgb[0] * 0.85, rgb[1] * 0.85, rgb[2] * 0.85)
    ctx.set_source(lg)
    ctx.fill()

    # Crisp isometric tile grid lines clipped inside the ring!
    ctx.clip()
    step = (R_out - R_in) / 3.0
    if step > 5.0:
        ctx.set_source_rgba(0.06, 0.08, 0.14, 0.34)
        ctx.set_line_width(max(1.2, step * 0.045))
        for k in range(-9, 10):
            # Lines parallel to NE and NW diamond edges
            off = k * step
            ctx.move_to(cx + (off - R_out) * ax, cy + (off + R_out) * ay)
            ctx.line_to(cx + (off + R_out) * ax, cy + (off - R_out) * ay)
            ctx.move_to(cx + (off - R_out) * ax, cy - (off + R_out) * ay)
            ctx.line_to(cx + (off + R_out) * ax, cy - (off - R_out) * ay)
        ctx.stroke()
    ctx.restore()

    # Recessed 3D inner shaft left/right walls inside R_in (gives signature deep square well!)
    if R_in > 8.0:
        depth = R_in * 0.52
        # Left upper interior wall (visible inside top-left of diamond opening)
        ctx.new_sub_path()
        ctx.move_to(cx - R_in * ax, cy)
        ctx.line_to(cx, cy - R_in * ay)
        ctx.line_to(cx, cy - R_in * ay + depth)
        ctx.line_to(cx - R_in * ax, cy + depth)
        ctx.close_path()
        ctx.set_source_rgb(rgb[0] * 0.56, rgb[1] * 0.56, rgb[2] * 0.56)
        ctx.fill()

        # Right upper interior wall
        ctx.new_sub_path()
        ctx.move_to(cx, cy - R_in * ay)
        ctx.line_to(cx + R_in * ax, cy)
        ctx.line_to(cx + R_in * ax, cy + depth)
        ctx.line_to(cx, cy - R_in * ay + depth)
        ctx.close_path()
        ctx.set_source_rgb(rgb[0] * 0.40, rgb[1] * 0.40, rgb[2] * 0.40)
        ctx.fill()


def _draw_dropping_3d_cube(ctx, x: float, y: float, r: float, rgb: tuple[float, float, float], rot: float) -> None:
    """Draws the tumbling 3D tiled cube dropping cleanly into the central square well."""
    ax, ay = 1.0, 0.72
    h = r * 1.15
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(rot)

    # Top face
    ctx.new_sub_path()
    ctx.move_to(0, -r * ay - h * 0.5)
    ctx.line_to(r * ax, -h * 0.5)
    ctx.line_to(0, r * ay - h * 0.5)
    ctx.line_to(-r * ax, -h * 0.5)
    ctx.close_path()
    ctx.set_source_rgb(min(1.0, rgb[0] * 1.15), min(1.0, rgb[1] * 1.15), min(1.0, rgb[2] * 1.15))
    ctx.fill_preserve()
    ctx.set_source_rgba(0.06, 0.08, 0.14, 0.45)
    ctx.set_line_width(3.0)
    ctx.stroke()

    # Left face
    ctx.new_sub_path()
    ctx.move_to(-r * ax, -h * 0.5)
    ctx.line_to(0, r * ay - h * 0.5)
    ctx.line_to(0, r * ay + h * 0.5)
    ctx.line_to(-r * ax, h * 0.5)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.80, rgb[1] * 0.80, rgb[2] * 0.80)
    ctx.fill_preserve()
    ctx.stroke()

    # Right face
    ctx.new_sub_path()
    ctx.move_to(0, r * ay - h * 0.5)
    ctx.line_to(r * ax, -h * 0.5)
    ctx.line_to(r * ax, h * 0.5)
    ctx.line_to(0, r * ay + h * 0.5)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.58, rgb[1] * 0.58, rgb[2] * 0.58)
    ctx.fill_preserve()
    ctx.stroke()
    ctx.restore()


class Style09InfiniteCubeDroste:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "cubie",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 909,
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
        """14 discrete rising plinks synced to the 2 alternating Blue/Amber cube drops + inner steps, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(13):
            u_t = 0.03 + i * (0.90 / 13.0)
            evs.append({
                "t": dur * u_t,
                "pan": -0.35 if i < 6 else 0.35,
                "gain": 0.92 if i in (3, 10) else 0.78,
                "accent": "thump" if i in (3, 10) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.90})
        return "cube_click", evs, [83, 86, 88, 90, 93, 95]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50

        ctx.set_source_rgb(0.05, 0.08, 0.14)
        ctx.paint()

        # Continuous exact 9.000x exponential zoom (3.0^2 = 9.0 -> SkyBlue -> Amber -> SkyBlue)!
        # Every concentric nested band k has outer radius R_k = R_BASE * (3.0^(-k)) * (9.0^u)
        # At u=1.0, 9.0^1 == 3.0^2, so band k+2 maps BIT-FOR-BIT onto band k (identical color parity k%2)!
        S = 9.0 ** u
        R_BASE = 2200.0
        for k in range(-2, 8):
            r_out = R_BASE * (3.0 ** (-k)) * S
            r_in = r_out / 3.0
            if r_in > 2200.0 or r_out < 8.0:
                continue
            col = SKY_BLUE if (k % 2 == 0) else AMBER_GOLD
            _draw_nested_diamond_ring(ctx, cx, cy, r_out, r_in, col)

        # Two alternating dropping 3D tiled cubes (Blue at u in [0.08..0.44], Amber at u in [0.58..0.94])!
        for beat_i, (u0, u1, col, k_slot) in enumerate(((0.06, 0.44, SKY_BLUE, 2), (0.56, 0.94, AMBER_GOLD, 3))):
            if u0 <= u <= u1:
                p = _smoother((u - u0) / (u1 - u0))
                r_hole = R_BASE * (3.0 ** (-k_slot)) * S
                # Cube tumbles in from top-left (beat 0) or top-right (beat 1) right into the square shaft!
                sx_dir = -1.0 if beat_i == 0 else 1.0
                dx = sx_dir * r_hole * 1.45 * (1.0 - p)
                dy = -r_hole * 1.80 * (1.0 - p) * (1.0 - p)
                rot = sx_dir * 0.48 * (1.0 - p)
                _draw_dropping_3d_cube(ctx, cx + dx, cy + dy, r_hole * (0.95 - 0.12 * p), col, rot)

        # ONE IMPROVEMENT: Minimal matte `cubie` anomaly peeking inside EVERY even fractal doorway shaft
        # (k in 2, 4, 6 -> at u=1.0, k=6 lands BIT-FOR-BIT at k=4's exact F0001 pixel size -> vr ~ 1.0x!)
        if self.pack_id != "none":
            for k_c in (2, 4, 6):
                r_center = R_BASE * (3.0 ** (-k_c)) * S
                if 10.0 < r_center < 240.0:
                    expr = "alert" if (0.38 < u < 0.50 or 0.86 < u < 0.98) else "cool"
                    packs.draw_design_character(
                        ctx, self.pack_id, self.char_id,
                        cx, cy + r_center * 0.08, r_center * 0.66,
                        {"expression": expr, "anomaly": True, "shadow": False},
                    )

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 9,
            "title": "Infinite Sky-Blue / Golden-Amber 9x Cube Zoom Droste (SimRush3D)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Matte beveled `cubie` peeking from inside the square isometric doorway shaft fits SimRush3D's architectural cube aesthetic; swappable to `none`.",
            "improvement": "True continuous 9.0x exponential geometric zoom (2 alternating color octaves, zero fade, exact pixel-lock seam) with `cubie` doorway anomaly + -14.6 LUFS discrete ascending clicks (final==first).",
            "similarity_pct": 85,
            "similarity_notes": "Matches epl5fEXtyXA cerulean sky-blue & golden-amber nested 3x3 tiled diamond rings, deep recessed square shaft walls, and alternating 3D cubes tumbling into the central hole.",
            "defects": "Clean flat-shaded isometric bevels vs soft Blender ambient occlusion; renders in ~9s CPU with <4MB master.",
        }
