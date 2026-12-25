"""
lib/packs.py — Adult Minimal Design-Object Swappable Character Packs (20-34 Demo Gate)

STRICT CHERIE DEC 25 DEMO GATE ENFORCED:
- Cool minimal design-objects with attitude (Teenage Engineering / vinyl-toy / industrial aesthetic).
- ZERO baby proportions, ZERO nursery pastels, ZERO giant sparkling baby eyes, ZERO rosy cheeks,
  ZERO borrowed IP.
- Swappable pack interface:
    - `design_matte`  : Matte ceramic/anodized vinyl design-objects (`cubie`, `bolt`, `nib`, `sprout_v2`)
    - `chrome_studio` : Brushed metallic/obsidian architectural variant pack (for swap proofs!)
    - `none`          : Pure object / zero character mode when pure geometry beats adding a face.
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo

cairo = import_cairo()

PACKS: dict[str, dict[str, Any]] = {
    "design_matte": {
        "id": "design_matte",
        "name": "Minimal Design-Objects (Matte Vinyl)",
        "characters": {
            "cubie": {"shape": "bevel_cube", "body": (0.14, 0.16, 0.20), "rim": (0.95, 0.74, 0.22), "visor": (0.06, 0.07, 0.10), "optic": (0.28, 0.92, 1.00)},
            "bolt":  {"shape": "hex_core",   "body": (0.93, 0.94, 0.96), "rim": (0.96, 0.36, 0.18), "visor": (0.10, 0.11, 0.15), "optic": (1.00, 0.42, 0.16)},
            "nib":   {"shape": "totem_pill", "body": (0.18, 0.21, 0.28), "rim": (0.22, 0.88, 0.72), "visor": (0.06, 0.08, 0.11), "optic": (0.24, 0.96, 0.78)},
            "sprout_v2": {"shape": "capsule_v2", "body": (0.90, 0.91, 0.88), "rim": (0.20, 0.62, 0.64), "visor": (0.09, 0.11, 0.14), "optic": (0.34, 0.95, 0.88)},
        },
    },
    "chrome_studio": {
        "id": "chrome_studio",
        "name": "Architectural Brushed Metal (Swap Proof Pack)",
        "characters": {
            "cubie": {"shape": "bevel_cube", "body": (0.82, 0.84, 0.88), "rim": (0.15, 0.17, 0.22), "visor": (0.08, 0.09, 0.12), "optic": (1.00, 0.82, 0.20)},
            "bolt":  {"shape": "hex_core",   "body": (0.20, 0.22, 0.28), "rim": (0.26, 0.90, 0.96), "visor": (0.05, 0.06, 0.09), "optic": (0.26, 0.94, 1.00)},
            "nib":   {"shape": "totem_pill", "body": (0.88, 0.72, 0.36), "rim": (0.16, 0.16, 0.20), "visor": (0.08, 0.08, 0.11), "optic": (0.98, 0.34, 0.44)},
            "sprout_v2": {"shape": "capsule_v2", "body": (0.22, 0.25, 0.30), "rim": (0.94, 0.76, 0.26), "visor": (0.06, 0.07, 0.10), "optic": (1.00, 0.84, 0.28)},
        },
    },
    "none": {
        "id": "none",
        "name": "Pure Geometric Object (No Face)",
        "characters": {},
    },
}


def rrect(ctx, x: float, y: float, w: float, h: float, rad: float) -> None:
    rad = max(0.0, min(rad, w * 0.5, h * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - rad, y + rad, rad, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - rad, y + h - rad, rad, 0.0, math.pi * 0.5)
    ctx.arc(x + rad, y + h - rad, rad, math.pi * 0.5, math.pi)
    ctx.arc(x + rad, y + rad, rad, math.pi, math.pi * 1.5)
    ctx.close_path()


def _trace_design_body(ctx, shape: str, r: float) -> None:
    if shape == "bevel_cube":
        rrect(ctx, -r * 0.90, -r * 0.90, r * 1.80, r * 1.80, r * 0.24)
    elif shape == "hex_core":
        ctx.new_sub_path()
        for i in range(6):
            a = -math.pi / 2 + i * (math.tau / 6.0)
            px, py = math.cos(a) * r * 1.02, math.sin(a) * r * 1.02
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
    elif shape == "totem_pill":
        rrect(ctx, -r * 0.72, -r * 0.98, r * 1.44, r * 1.96, r * 0.68)
    else:  # capsule_v2
        rrect(ctx, -r * 0.84, -r * 0.92, r * 1.68, r * 1.84, r * 0.52)


def draw_design_character(
    ctx,
    pack_id: str,
    char_id: str,
    x: float,
    y: float,
    r: float,
    state: dict[str, Any] | None = None,
) -> None:
    """
    Renders a sleek, adult-demo (20-34) minimal design-object character with attitude:
    directional bevel lighting, recessed dark glass visor, crisp LED/geometric optics,
    velocity-aware gaze (`vx`, `vy`), attitude brows, blink (`blink`), and zero baby tropes!
    """
    if pack_id == "none" or char_id == "none":
        return
    pack = PACKS.get(pack_id, PACKS["design_matte"])
    spec = pack["characters"].get(char_id, next(iter(pack["characters"].values())))
    st = state or {}

    sx = float(st.get("squash_x", 1.0))
    sy = float(st.get("squash_y", 1.0))
    ang = float(st.get("angle", 0.0))
    expr = str(st.get("expression", "cool"))
    blink = float(st.get("blink", 0.0))
    vx = float(st.get("vx", 0.0))
    vy = float(st.get("vy", 0.0))
    anomaly = bool(st.get("anomaly", False))

    body_col = spec["rim"] if anomaly else spec["body"]
    rim_col = spec["body"] if anomaly else spec["rim"]
    visor_col = spec["visor"]
    optic_col = (1.0, 0.95, 0.82) if anomaly else spec["optic"]

    ctx.save()
    ctx.translate(x, y)

    # Crisp directional ambient occlusion drop shadow
    if st.get("shadow", True):
        ctx.save()
        ctx.translate(r * 0.08, r * 0.16)
        ctx.rotate(ang)
        ctx.scale(sx, sy)
        _trace_design_body(ctx, spec["shape"], r)
        ctx.restore()
        ctx.set_source_rgba(0.02, 0.03, 0.06, 0.34)
        ctx.fill()

    ctx.rotate(ang)
    ctx.scale(sx, sy)

    # Optional sleek metallic leaf-fin on sprout_v2 (architectural, NOT baby-cartoon)
    if spec["shape"] == "capsule_v2":
        ctx.move_to(0.0, -r * 0.92)
        ctx.line_to(0.0, -r * 1.24)
        ctx.set_source_rgb(*rim_col)
        ctx.set_line_width(max(3.0, r * 0.10))
        ctx.stroke()
        ctx.move_to(0.0, -r * 1.24)
        ctx.line_to(r * 0.28, -r * 1.38)
        ctx.line_to(r * 0.12, -r * 1.12)
        ctx.close_path()
        ctx.set_source_rgb(*optic_col)
        ctx.fill()

    # Main 3D-shaded industrial body with directional key + rim bevel
    _trace_design_body(ctx, spec["shape"], r)
    lg = cairo.LinearGradient(-r, -r, r, r)
    lg.add_color_stop_rgb(0.0, min(1.0, body_col[0] * 1.24 + 0.08), min(1.0, body_col[1] * 1.24 + 0.08), min(1.0, body_col[2] * 1.24 + 0.08))
    lg.add_color_stop_rgb(0.55, *body_col)
    lg.add_color_stop_rgb(1.0, body_col[0] * 0.62, body_col[1] * 0.62, body_col[2] * 0.62)
    ctx.set_source(lg)
    ctx.fill_preserve()

    # Crisp anodized chamfer border
    ctx.set_source_rgb(*rim_col)
    ctx.set_line_width(max(2.4, r * 0.08))
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()

    # Top-left metallic specular edge catch
    ctx.save()
    _trace_design_body(ctx, spec["shape"], r * 0.94)
    ctx.clip()
    rrect(ctx, -r * 0.78, -r * 0.84, r * 1.56, r * 0.24, r * 0.12)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.22)
    ctx.fill()
    ctx.restore()

    # Recessed dark obsidian visor slit (industrial minimal — ZERO rosy cheeks!)
    vw, vh = r * 1.24, r * 0.56
    rrect(ctx, -vw * 0.5, -vh * 0.52, vw, vh, vh * 0.36)
    ctx.set_source_rgb(*visor_col)
    ctx.fill_preserve()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.16)
    ctx.set_line_width(max(1.5, r * 0.03))
    ctx.stroke()

    # Geometric LED optics inside visor (attitude slits, alert rings, or sharp > < impact)
    vmag = math.hypot(vx, vy) or 1.0
    lx = (vx / vmag) * min(1.0, vmag / 10.0) * r * 0.10
    ly = (vy / vmag) * min(1.0, vmag / 10.0) * r * 0.07
    ex_off = r * 0.28
    ey = -r * 0.02

    for sgn in (-1.0, 1.0):
        ex = sgn * ex_off + lx
        if blink > 0.65:
            ctx.move_to(ex - r * 0.14, ey + ly)
            ctx.line_to(ex + r * 0.14, ey + ly)
            ctx.set_source_rgb(*optic_col)
            ctx.set_line_width(max(2.5, r * 0.08))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()
        elif expr == "impact":
            ctx.move_to(ex - sgn * r * 0.12, ey - r * 0.12)
            ctx.line_to(ex + sgn * r * 0.09, ey)
            ctx.line_to(ex - sgn * r * 0.12, ey + r * 0.12)
            ctx.set_source_rgb(*optic_col)
            ctx.set_line_width(max(2.4, r * 0.085))
            ctx.stroke()
        elif expr == "alert":
            # Sharp widened geometric ring + core dot (subtle surprised reaction, adult design!)
            ctx.arc(ex, ey + ly, r * 0.14, 0.0, math.tau)
            ctx.set_source_rgb(*optic_col)
            ctx.set_line_width(max(2.2, r * 0.065))
            ctx.stroke()
            ctx.arc(ex, ey + ly, r * 0.055, 0.0, math.tau)
            ctx.fill()
        elif expr == "attitude":
            # Angled focused sleek pill optics
            ctx.save()
            ctx.translate(ex, ey + ly)
            ctx.rotate(sgn * -0.20)
            rrect(ctx, -r * 0.15, -r * 0.08, r * 0.30, r * 0.16, r * 0.06)
            ctx.restore()
            ctx.set_source_rgb(*optic_col)
            ctx.fill()
        else:
            # Signature cool minimal vertical pill LEDs (Teenage Engineering / Braun vibe)
            rrect(ctx, ex - r * 0.085, ey + ly - r * 0.14, r * 0.17, r * 0.28, r * 0.075)
            ctx.set_source_rgb(*optic_col)
            ctx.fill()

    ctx.restore()
