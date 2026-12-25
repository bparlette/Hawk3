"""
engine/containers.py — The 10 Visual Container / Theme Environments

Containers (all 10 required):
  dice, tables, doors, teeth, books, eggs, bricks, cups, rings, drawers

Each container provides:
1. High-contrast, bright, phone-first studio backdrop palette (never sparse/dark void).
2. `draw_studio_backdrop(ctx, W, H, container, u, beauty=False)`: warm tactile background + subtle floating studio shapes.
3. `draw_container_slot(ctx, cx, cy, w, h, container, filled=True, highlight=0.0, beauty=False)`:
   unmistakable thematic tile/cell art (LEGO-style dual studs for `bricks`, brass knobs for `doors`,
   pip recesses for `dice`, brass pulls for `drawers`, molar cusps for `teeth`, page ribs for `books`,
   speckled carton cups for `eggs`, ceramic handles/rims for `cups`, walnut legs/corners for `tables`,
   concentric chamfered bands for `rings`).
4. `draw_arena_vessel(ctx, cx, cy, radius, container, notch_ang, notch_span, tilt, beauty=False)`:
   large central container frame for physics/arena/doubling/merge/guess scenes.
"""

from __future__ import annotations

import math
from typing import Any

from engine.bootstrap import import_cairo

cairo = import_cairo()

CONTAINERS_10 = (
    "dice",
    "tables",
    "doors",
    "teeth",
    "books",
    "eggs",
    "bricks",
    "cups",
    "rings",
    "drawers",
)

INK = (0.102, 0.094, 0.133)  # #1A1822

CONTAINER_THEMES: dict[str, dict[str, Any]] = {
    "dice": {
        "bg_top": (0.95, 0.93, 0.84),
        "bg_bot": (0.86, 0.92, 0.84),
        "board": (0.18, 0.46, 0.36),
        "tile": (0.99, 0.97, 0.91),
        "tile_alt": (0.95, 0.91, 0.81),
        "accent": (0.92, 0.28, 0.34),
        "hole": (0.09, 0.12, 0.15),
    },
    "tables": {
        "bg_top": (0.98, 0.94, 0.86),
        "bg_bot": (0.93, 0.86, 0.75),
        "board": (0.42, 0.27, 0.17),
        "tile": (0.76, 0.52, 0.31),
        "tile_alt": (0.68, 0.45, 0.26),
        "accent": (0.96, 0.78, 0.28),
        "hole": (0.12, 0.09, 0.08),
    },
    "doors": {
        "bg_top": (0.96, 0.93, 0.88),
        "bg_bot": (0.88, 0.85, 0.94),
        "board": (0.28, 0.25, 0.38),
        "tile": (0.46, 0.76, 0.88),
        "tile_alt": (0.95, 0.64, 0.52),
        "accent": (0.99, 0.82, 0.26),
        "hole": (0.08, 0.08, 0.14),
    },
    "teeth": {
        "bg_top": (1.00, 0.91, 0.92),
        "bg_bot": (0.97, 0.80, 0.84),
        "board": (0.86, 0.38, 0.48),
        "tile": (0.99, 0.99, 1.00),
        "tile_alt": (0.94, 0.96, 0.99),
        "accent": (0.42, 0.88, 0.94),
        "hole": (0.24, 0.08, 0.14),
    },
    "books": {
        "bg_top": (0.97, 0.94, 0.85),
        "bg_bot": (0.88, 0.90, 0.82),
        "board": (0.24, 0.30, 0.44),
        "tile": (0.34, 0.56, 0.86),
        "tile_alt": (0.88, 0.42, 0.44),
        "accent": (0.98, 0.84, 0.36),
        "hole": (0.09, 0.11, 0.18),
    },
    "eggs": {
        "bg_top": (0.99, 0.96, 0.87),
        "bg_bot": (0.95, 0.89, 0.76),
        "board": (0.76, 0.68, 0.56),
        "tile": (0.99, 0.94, 0.84),
        "tile_alt": (0.96, 0.86, 0.72),
        "accent": (1.00, 0.72, 0.18),
        "hole": (0.16, 0.13, 0.11),
    },
    "bricks": {
        "bg_top": (0.98, 0.94, 0.86),
        "bg_bot": (0.92, 0.88, 0.80),
        "board": (0.20, 0.22, 0.28),
        "tile": (0.94, 0.32, 0.30),
        "tile_alt": (0.98, 0.78, 0.24),
        "accent": (0.28, 0.76, 0.94),
        "hole": (0.08, 0.09, 0.13),
    },
    "cups": {
        "bg_top": (0.92, 0.97, 0.96),
        "bg_bot": (0.82, 0.92, 0.92),
        "board": (0.22, 0.38, 0.42),
        "tile": (0.98, 0.97, 0.94),
        "tile_alt": (0.74, 0.92, 0.90),
        "accent": (0.96, 0.56, 0.38),
        "hole": (0.09, 0.15, 0.18),
    },
    "rings": {
        "bg_top": (0.96, 0.95, 0.89),
        "bg_bot": (0.86, 0.90, 0.95),
        "board": (0.17, 0.22, 0.32),
        "tile": (0.98, 0.78, 0.26),
        "tile_alt": (0.36, 0.84, 0.82),
        "accent": (1.00, 0.42, 0.56),
        "hole": (0.08, 0.10, 0.16),
    },
    "drawers": {
        "bg_top": (0.97, 0.93, 0.84),
        "bg_bot": (0.90, 0.83, 0.71),
        "board": (0.36, 0.24, 0.16),
        "tile": (0.84, 0.63, 0.40),
        "tile_alt": (0.76, 0.55, 0.34),
        "accent": (0.98, 0.82, 0.32),
        "hole": (0.12, 0.09, 0.07),
    },
}


def rrect(ctx, x: float, y: float, w: float, h: float, r: float) -> None:
    r = max(0.0, min(r, w * 0.5, h * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
    ctx.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
    ctx.arc(x + r, y + rad if False else y + r, r, math.pi, math.pi * 1.5)
    ctx.close_path()


def draw_studio_backdrop(ctx, W: int, H: int, container: str, u: float, beauty: bool = False) -> dict[str, Any]:
    th = CONTAINER_THEMES.get(container, CONTAINER_THEMES["bricks"])
    grad = cairo.LinearGradient(0, 0, 0, H)
    grad.add_color_stop_rgb(0.0, *th["bg_top"])
    grad.add_color_stop(1.0, *th["bg_bot"], 1.0) if hasattr(grad, "add_color_stop") else grad.add_color_stop_rgb(1.0, *th["bg_bot"])
    ctx.set_source(grad)
    ctx.paint()

    # Subtle periodic studio light beams / warm vignette in beauty mode (exact 1-cycle periodic in u!)
    if beauty:
        rg = cairo.RadialGradient(W * 0.5, H * 0.42, W * 0.12, W * 0.5, H * 0.5, H * 0.62)
        rg.add_color_stop_rgba(0.0, 1.0, 1.0, 0.96, 0.30)
        rg.add_color_stop_rgba(0.70, 1.0, 1.0, 1.0, 0.0)
        rg.add_color_stop_rgba(1.0, 0.08, 0.08, 0.14, 0.16)
        ctx.set_source(rg)
        ctx.paint()

    # Subtle periodic decorative studio dots so background breathes without grain bloat
    for i in range(6):
        ang = math.tau * u + i * (math.tau / 6.0)
        bx = W * (0.12 + 0.76 * ((i * 37 % 100) / 100.0)) + 14.0 * math.sin(ang)
        by = H * (0.08 + 0.84 * ((i * 53 % 100) / 100.0)) + 14.0 * math.cos(ang)
        ctx.arc(bx, by, 18.0 + (i % 3) * 6.0, 0.0, math.tau)
        ctx.set_source_rgba(*th["accent"], 0.10 if not beauty else 0.15)
        ctx.fill()

    return th


def draw_container_tile(
    ctx,
    cx: float,
    cy: float,
    w: float,
    h: float,
    container: str,
    alt: bool = False,
    beauty: bool = False,
) -> None:
    """Draws one unmistakable thematic container tile centered at (cx, cy)."""
    th = CONTAINER_THEMES.get(container, CONTAINER_THEMES["bricks"])
    col = th["tile_alt"] if alt else th["tile"]
    acc = th["accent"]
    lw = max(3.0, min(w, h) * 0.045)
    x0, y0 = cx - w * 0.5, cy - h * 0.5
    rad = min(w, h) * (0.34 if container in ("eggs", "teeth", "cups", "rings") else 0.16)

    # Tactile 3D extruded lip / drop shadow underneath tile
    rrect(ctx, x0 + 3, y0 + (10 if beauty else 7), w, h, rad)
    ctx.set_source_rgba(0.06, 0.07, 0.12, 0.28 if beauty else 0.20)
    ctx.fill()

    rrect(ctx, x0, y0, w, h, rad)
    if beauty:
        lg = cairo.LinearGradient(x0, y0, x0, y0 + h)
        lg.add_color_stop_rgb(0.0, min(1.0, col[0] * 1.09), min(1.0, col[1] * 1.09), min(1.0, col[2] * 1.09))
        lg.add_color_stop_rgb(1.0, col[0] * 0.86, col[1] * 0.86, col[2] * 0.86)
        ctx.set_source(lg)
    else:
        ctx.set_source_rgb(*col)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(lw)
    ctx.stroke()

    # Top bevel highlight bar
    rrect(ctx, x0 + lw, y0 + lw, max(4.0, w - 2 * lw), max(4.0, h * 0.14), rad * 0.5)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.34 if beauty else 0.24)
    ctx.fill()

    # Container-specific recognizable hardware details!
    if container == "bricks":
        for sy in (-h * 0.22, h * 0.22) if h > w * 1.15 else (0.0,):
            for sx in (-w * 0.22, w * 0.22):
                sr = min(w, h) * 0.15
                ctx.arc(cx + sx, cy + sy + 3, sr, 0.0, math.tau)
                ctx.set_source_rgba(0.0, 0.0, 0.0, 0.18)
                ctx.fill()
                ctx.arc(cx + sx, cy + sy, sr, 0.0, math.tau)
                ctx.set_source_rgb(*col)
                ctx.fill_preserve()
                ctx.set_source_rgb(*INK)
                ctx.set_line_width(lw * 0.7)
                ctx.stroke()
    elif container == "doors":
        pw, ph = w * 0.68, h * 0.34
        rrect(ctx, cx - pw * 0.5, cy - h * 0.38, pw, ph, rad * 0.4)
        rrect(ctx, cx - pw * 0.5, cy + h * 0.05, pw, ph, rad * 0.4)
        ctx.set_source_rgba(0.0, 0.0, 0.0, 0.10)
        ctx.fill_preserve()
        ctx.set_source_rgba(*INK, 0.55)
        ctx.set_line_width(lw * 0.55)
        ctx.stroke()
        # Brass doorknob!
        ctx.arc(cx + w * 0.28, cy + 0.02 * h, min(w, h) * 0.09, 0.0, math.tau)
        ctx.set_source_rgb(*acc)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.65)
        ctx.stroke()
    elif container == "dice":
        pr = min(w, h) * 0.085
        pts = [(-0.24, -0.24), (0.24, -0.24), (0.0, 0.0), (-0.24, 0.24), (0.24, 0.24)] if alt else [(-0.22, -0.22), (0.22, 0.22)]
        for px, py in pts:
            ctx.arc(cx + px * w, cy + py * h, pr, 0.0, math.tau)
            ctx.set_source_rgb(*(acc if not alt else INK))
            ctx.fill()
    elif container == "drawers":
        rrect(ctx, x0 + w * 0.12, y0 + h * 0.16, w * 0.76, h * 0.68, rad * 0.4)
        ctx.set_source_rgba(0.0, 0.0, 0.0, 0.09)
        ctx.fill()
        # Brass half-moon drawer pull
        ctx.arc(cx, cy - h * 0.04, w * 0.18, 0.0, math.pi)
        ctx.close_path()
        ctx.set_source_rgb(*acc)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
    elif container == "books":
        # Cream page block on right + gold spine bands on left
        rrect(ctx, x0 + w * 0.14, y0 + h * 0.08, w * 0.74, h * 0.84, rad * 0.3)
        ctx.set_source_rgba(1.0, 0.98, 0.90, 0.22)
        ctx.fill()
        for sy in (-0.26, 0.26):
            rrect(ctx, x0 + lw * 0.6, cy + sy * h - 4, w * 0.22, 8, 3)
            ctx.set_source_rgb(*acc)
            ctx.fill()
    elif container == "teeth":
        # Cute molar cusp dimple
        ctx.move_to(cx - w * 0.24, cy - h * 0.18)
        ctx.curve_to(cx - w * 0.08, cy - h * 0.04, cx + w * 0.08, cy - h * 0.04, cx + w * 0.24, cy - h * 0.18)
        ctx.set_source_rgba(0.65, 0.76, 0.88, 0.65)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
    elif container == "eggs":
        for px, py, sr in ((-0.18, -0.15, 0.045), (0.20, 0.12, 0.055), (0.05, -0.24, 0.035)):
            ctx.arc(cx + px * w, cy + py * h, sr * min(w, h), 0.0, math.tau)
            ctx.set_source_rgba(0.62, 0.44, 0.28, 0.45)
            ctx.fill()
    elif container == "cups":
        ctx.arc(cx, cy, min(w, h) * 0.30, 0.0, math.tau)
        ctx.set_source_rgb(*acc)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.65)
        ctx.stroke()
    elif container == "rings":
        ctx.arc(cx, cy, min(w, h) * 0.28, 0.0, math.tau)
        ctx.set_source_rgb(*th["board"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
    elif container == "tables":
        # Brass corner inlays
        for sx in (-1, 1):
            for sy in (-1, 1):
                ctx.arc(cx + sx * w * 0.34, cy + sy * h * 0.34, min(w, h) * 0.06, 0.0, math.tau)
                ctx.set_source_rgb(*acc)
                ctx.fill()


def draw_notched_arena_ring(
    ctx,
    cx: float,
    cy: float,
    radius: float,
    thickness: float,
    container: str,
    notch_ang: float,
    notch_span: float,
    beauty: bool = False,
) -> None:
    """Draws a bold container-themed rotating notched arena ring."""
    th = CONTAINER_THEMES.get(container, CONTAINER_THEMES["rings"])
    a0 = notch_ang + notch_span * 0.5
    a1 = notch_ang + math.tau - notch_span * 0.5

    if beauty:
        ctx.new_sub_path()
        ctx.arc(cx + 5, cy + 12, radius, a0, a1)
        ctx.set_source_rgba(0.05, 0.06, 0.12, 0.28)
        ctx.set_line_width(thickness + 10)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()

    # Outer dark #1A1822 comic border
    ctx.new_sub_path()
    ctx.arc(cx, cy, radius, a0, a1)
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(thickness + 12)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()

    # Inner themed ring fill
    ctx.new_sub_path()
    ctx.arc(cx, cy, radius, a0, a1)
    ctx.set_source_rgb(*th["tile"])
    ctx.set_line_width(thickness)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()

    # Specular highlight arc
    ctx.new_sub_path()
    ctx.arc(cx, cy, radius, a0 + 0.04, a1 - 0.04)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.35)
    ctx.set_line_width(max(3.0, thickness * 0.24))
    ctx.stroke()
