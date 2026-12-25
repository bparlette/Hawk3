"""
character-packs/shared_rig.py — Universal Swappable 2D Character Rig (Cairo + Sprite Blit)

Implements:
- 10 canonical roles: hero, grid_specialist, physics_specialist, heavy, light,
  floater, splitter, counter, beam_bender, story_actor
- 10 canonical abilities: tile, stack, roll, split, merge, float, count, refract, carry, story_act
- 20 expressions: happy, shocked, scared, dizzy, sleepy, determined, proud, sad, laughing,
  impact, blink, side_eye, heart_eyes, star_eyes, spiral_eyes, mouth_o, grin, worried, relieved, victory
- 20 squash/stretch poses, 20 rotation/view presets, 20 color/material variants, 20 vector props
- Strict pack validator + 24px / 44px / 64px / 128px / 512px tiny-readability tester
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from PIL import Image

import sys
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from engine.bootstrap import import_cairo

cairo = import_cairo()

CANONICAL_ROLES = (
    "hero",
    "grid_specialist",
    "physics_specialist",
    "heavy",
    "light",
    "floater",
    "splitter",
    "counter",
    "beam_bender",
    "story_actor",
)

CANONICAL_ABILITIES = (
    "tile",
    "stack",
    "roll",
    "split",
    "merge",
    "float",
    "count",
    "refract",
    "carry",
    "story_act",
)

EXPRESSIONS_20 = (
    "happy", "shocked", "scared", "dizzy", "sleepy",
    "determined", "proud", "sad", "laughing", "impact",
    "blink", "side_eye", "heart_eyes", "star_eyes", "spiral_eyes",
    "mouth_o", "grin", "worried", "relieved", "victory",
)

POSES_20 = (
    "idle", "squash_soft", "squash_hard", "stretch_fall", "stretch_jump",
    "lean_l", "lean_r", "spin", "tumble", "flattened",
    "inflated", "wobble_l", "wobble_r", "bounce_apex", "landing",
    "rolling", "sliding", "stuck", "escaping", "reset",
)

VIEWS_20 = (
    "front", "three_quarter_l", "three_quarter_r", "side_l", "side_r",
    "back", "top", "bottom", "upside_down", "tilt_15",
    "tilt_30", "tilt_45", "tilt_90", "roll_01", "roll_02",
    "roll_03", "roll_04", "roll_05", "roll_06", "roll_07",
)

VARIANTS_20 = (
    "hero", "wrong_color_anomaly", "gold", "rainbow", "night",
    "ice", "fire", "candy", "metal", "ghost",
    "shadow", "outline", "silhouette", "glow", "matte",
    "glossy", "sticker", "plush", "crystal", "cardboard",
)

PROPS_20 = (
    "sprout", "watering_can", "magnet", "spring", "balloon",
    "key", "door", "ring", "cup", "book",
    "egg", "brick", "tooth", "dice", "star",
    "heart", "bubble", "leaf", "gear", "portal",
)

INK = (0.102, 0.094, 0.133)  # #1A1822 bold Loop Soup comic ink


def hex_to_rgb(h: str) -> tuple[float, float, float]:
    s = h.lstrip("#")
    return (int(s[0:2], 16) / 255.0, int(s[2:4], 16) / 255.0, int(s[4:6], 16) / 255.0)


def mix_rgb(a: tuple[float, float, float], b: tuple[float, float, float], t: float) -> tuple[float, float, float]:
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def resolve_variant_colors(
    base_rgb: tuple[float, float, float],
    accent_rgb: tuple[float, float, float],
    variant: str = "hero",
    anomaly: bool = False,
) -> dict[str, Any]:
    v = "wrong_color_anomaly" if (anomaly and variant == "hero") else variant
    alpha = 1.0
    outline = INK
    outline_mul = 1.0
    glow_rgb = None
    sticker_border = False
    gloss_mul = 1.0

    if v == "wrong_color_anomaly":
        # High-contrast complementary coral-magenta / electric gold pop so anomaly reads in 0.2s!
        c = (0.99, 0.34, 0.46) if base_rgb[0] < 0.80 else (0.22, 0.92, 0.78)
        acc = (1.0, 0.86, 0.22)
        glow_rgb = c
    elif v == "gold":
        c, acc = (0.98, 0.79, 0.22), (1.0, 0.93, 0.58)
        gloss_mul = 1.35
    elif v == "rainbow":
        c, acc = (0.98, 0.48, 0.72), (0.36, 0.86, 0.98)
    elif v == "night":
        c, acc = (0.19, 0.23, 0.46), (0.52, 0.86, 1.0)
    elif v == "ice":
        c, acc = (0.68, 0.92, 1.0), (0.92, 0.99, 1.0)
        gloss_mul = 1.3
    elif v == "fire":
        c, acc = (0.99, 0.38, 0.16), (1.0, 0.84, 0.22)
        glow_rgb = (1.0, 0.45, 0.12)
    elif v == "candy":
        c, acc = (1.0, 0.56, 0.78), (0.62, 0.96, 0.88)
    elif v == "metal":
        c, acc = (0.74, 0.79, 0.86), (0.94, 0.97, 1.0)
        gloss_mul = 1.4
    elif v == "ghost":
        c, acc = mix_rgb(base_rgb, (0.92, 0.97, 1.0), 0.55), (0.85, 0.96, 1.0)
        alpha = 0.74
    elif v == "shadow":
        c, acc = (0.20, 0.19, 0.28), (0.48, 0.42, 0.68)
    elif v == "outline":
        c, acc = (0.99, 0.98, 0.95), base_rgb
        outline_mul = 1.35
    elif v == "silhouette":
        c, acc = (0.13, 0.12, 0.18), (0.26, 0.24, 0.34)
        gloss_mul = 0.0
    elif v == "glow":
        c, acc = mix_rgb(base_rgb, (1.0, 1.0, 0.85), 0.22), accent_rgb
        glow_rgb = base_rgb
    elif v == "matte":
        c, acc = base_rgb, accent_rgb
        gloss_mul = 0.15
    elif v == "glossy":
        c, acc = base_rgb, accent_rgb
        gloss_mul = 1.55
    elif v == "sticker":
        c, acc = base_rgb, accent_rgb
        sticker_border = True
    elif v == "plush":
        c, acc = mix_rgb(base_rgb, (0.96, 0.91, 0.86), 0.20), accent_rgb
        gloss_mul = 0.25
    elif v == "crystal":
        c, acc = mix_rgb(base_rgb, (0.82, 0.96, 1.0), 0.40), (1.0, 1.0, 1.0)
        gloss_mul = 1.5
    elif v == "cardboard":
        c, acc = (0.82, 0.66, 0.46), (0.68, 0.51, 0.33)
        gloss_mul = 0.15
    else:
        c, acc = base_rgb, accent_rgb

    return {
        "fill": c,
        "accent": acc,
        "shadow": mix_rgb(c, (0.06, 0.08, 0.14), 0.26),
        "hi": mix_rgb(c, (1.0, 1.0, 1.0), 0.52),
        "alpha": alpha,
        "outline": outline,
        "outline_mul": outline_mul,
        "glow_rgb": glow_rgb,
        "sticker_border": sticker_border,
        "gloss_mul": gloss_mul,
        "is_silhouette": (v == "silhouette"),
    }


def _rounded_rect_path(ctx, x: float, y: float, w: float, h: float, rad: float) -> None:
    rad = max(0.0, min(rad, w * 0.5, h * 0.5))
    ctx.new_sub_path()
    ctx.arc(x + w - rad, y + rad, rad, -math.pi * 0.5, 0.0)
    ctx.arc(x + w - rad, y + h - rad, rad, 0.0, math.pi * 0.5)
    ctx.arc(x + rad, y + h - rad, rad, math.pi * 0.5, math.pi)
    ctx.arc(x + rad, y + rad, rad, math.pi, math.pi * 1.5)
    ctx.close_path()


def _star_path(ctx, cx: float, cy: float, r_out: float, r_in: float, pts: int = 5, rot: float = -math.pi * 0.5) -> None:
    ctx.new_sub_path()
    for i in range(pts * 2):
        rr = r_out if i % 2 == 0 else r_in
        ang = rot + i * math.pi / pts
        px, py = cx + math.cos(ang) * rr, cy + math.sin(ang) * rr
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()


def _heart_path(ctx, cx: float, cy: float, sz: float) -> None:
    ctx.new_sub_path()
    ctx.move_to(cx, cy + sz * 0.85)
    ctx.curve_to(cx - sz * 1.2, cy + sz * 0.1, cx - sz * 0.95, cy - sz * 0.85, cx, cy - sz * 0.30)
    ctx.curve_to(cx + sz * 0.95, cy - sz * 0.85, cx + sz * 1.2, cy + sz * 0.1, cx, cy + sz * 0.85)
    ctx.close_path()


def _body_path(ctx, style: str, r: float) -> None:
    """Traces centered character silhouette inside radius ~r."""
    if style in ("cube", "nori", "dice_cube", "lifter_block", "crusty"):
        side = r * (1.76 if style != "nori" else 1.80)
        rad = r * (0.42 if style in ("nori", "crusty") else 0.34)
        _rounded_rect_path(ctx, -side * 0.5, -side * 0.5, side, side, rad)
    elif style in ("droplet", "gloop", "mercury_drop"):
        # Adorable Gloop slime-droplet with bouncy curled crest at top-right!
        ctx.new_sub_path()
        ctx.move_to(0.18 * r, -1.04 * r)
        ctx.curve_to(0.36 * r, -1.02 * r, 0.28 * r, -0.78 * r, 0.52 * r, -0.60 * r)
        ctx.curve_to(0.98 * r, -0.25 * r, 1.04 * r, 0.42 * r, 0.78 * r, 0.78 * r)
        ctx.curve_to(0.48 * r, 1.04 * r, -0.48 * r, 1.04 * r, -0.80 * r, 0.78 * r)
        ctx.curve_to(-1.05 * r, 0.42 * r, -0.96 * r, -0.32 * r, -0.44 * r, -0.74 * r)
        ctx.curve_to(-0.18 * r, -0.95 * r, 0.02 * r, -1.05 * r, 0.18 * r, -1.04 * r)
        ctx.close_path()
    elif style == "star":
        _star_path(ctx, 0.0, 0.0, r * 1.06, r * 0.58, pts=5)
    elif style in ("blob", "boo", "inky"):
        # Cute scalloped ghost/octopus bell silhouette
        ctx.new_sub_path()
        ctx.move_to(-0.88 * r, 0.30 * r)
        ctx.curve_to(-0.94 * r, -0.58 * r, -0.54 * r, -1.00 * r, 0.0, -1.00 * r)
        ctx.curve_to(0.54 * r, -1.00 * r, 0.94 * r, -0.58 * r, 0.88 * r, 0.30 * r)
        ctx.curve_to(0.92 * r, 0.82 * r, 0.62 * r, 1.00 * r, 0.42 * r, 0.76 * r)
        ctx.curve_to(0.24 * r, 1.02 * r, -0.24 * r, 1.02 * r, -0.42 * r, 0.76 * r)
        ctx.curve_to(-0.62 * r, 1.00 * r, -0.92 * r, 0.82 * r, -0.88 * r, 0.30 * r)
        ctx.close_path()
    elif style in ("capsule_bot", "sprout_bot", "buzz"):
        _rounded_rect_path(ctx, -0.86 * r, -0.94 * r, 1.72 * r, 1.88 * r, 0.74 * r)
    elif style in ("diamond", "prism_core", "nutty"):
        # Soft-cornered gem / acorn shield
        ctx.new_sub_path()
        ctx.move_to(0.0, -1.04 * r)
        ctx.curve_to(0.55 * r, -0.86 * r, 0.98 * r, -0.28 * r, 0.92 * r, 0.24 * r)
        ctx.curve_to(0.84 * r, 0.78 * r, 0.36 * r, 1.02 * r, 0.0, 1.04 * r)
        ctx.curve_to(-0.36 * r, 1.02 * r, -0.84 * r, 0.78 * r, -0.92 * r, 0.24 * r)
        ctx.curve_to(-0.98 * r, -0.28 * r, -0.55 * r, -0.86 * r, 0.0, -1.04 * r)
        ctx.close_path()
    elif style == "shroom":
        # Rounded mushroom buddy (stem + dome cap drawn with accessory)
        _rounded_rect_path(ctx, -0.68 * r, -0.35 * r, 1.36 * r, 1.28 * r, 0.56 * r)
    else:
        # Plump circle_orb / chirp / pip / balloon_pod / spring_puck
        ctx.new_sub_path()
        ctx.arc(0.0, 0.0, r * 0.96, 0.0, math.tau)
        ctx.close_path()


def _draw_species_details_under(ctx, style: str, r: float, vc: dict[str, Any], lw: float) -> None:
    acc = vc["accent"]
    out = vc["outline"]
    alp = vc["alpha"]
    if style == "buzz":
        # Translucent flutter wings behind bee body
        for sx in (-1.0, 1.0):
            ctx.save()
            ctx.translate(sx * 0.78 * r, -0.22 * r)
            ctx.rotate(sx * -0.35)
            ctx.scale(0.46 * r, 0.28 * r)
            ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(0.92, 0.98, 1.0, 0.78 * alp)
            ctx.fill_preserve()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
    elif style in ("sprout_bot", "capsule_bot"):
        # Little dark wheel feet + brass leaf-sprout antenna matching AI turnaround sheet!
        for sx in (-0.46, 0.46):
            _rounded_rect_path(ctx, (sx - 0.17) * r, 0.76 * r, 0.34 * r, 0.28 * r, 0.12 * r)
            ctx.set_source_rgba(0.20, 0.24, 0.30, alp)
            ctx.fill_preserve()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.85)
            ctx.stroke()
        # Brass base dome + curved stem + green sprout leaf
        ctx.arc(0.0, -0.95 * r, 0.18 * r, math.pi, 0.0)
        ctx.close_path()
        ctx.set_source_rgba(0.90, 0.70, 0.26, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.8)
        ctx.stroke()

        ctx.move_to(0.0, -1.11 * r)
        ctx.curve_to(0.02 * r, -1.30 * r, 0.14 * r, -1.38 * r, 0.24 * r, -1.42 * r)
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.95)
        ctx.stroke()

        ctx.save()
        ctx.translate(0.30 * r, -1.44 * r)
        ctx.rotate(-0.35)
        ctx.new_sub_path()
        ctx.move_to(-0.22 * r, 0.0)
        ctx.curve_to(-0.05 * r, -0.18 * r, 0.18 * r, -0.16 * r, 0.26 * r, 0.0)
        ctx.curve_to(0.18 * r, 0.16 * r, -0.05 * r, 0.18 * r, -0.22 * r, 0.0)
        ctx.close_path()
        ctx.restore()
        ctx.set_source_rgba(0.46, 0.84, 0.36, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.75)
        ctx.stroke()
    elif style == "balloon_pod":
        # Knot + curly string tail underneath
        ctx.move_to(0.0, 0.96 * r)
        ctx.curve_to(-0.14 * r, 1.16 * r, 0.14 * r, 1.28 * r, -0.04 * r, 1.44 * r)
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.75)
        ctx.stroke()


def _draw_species_details_over(ctx, style: str, r: float, vc: dict[str, Any], lw: float) -> None:
    if vc["is_silhouette"]:
        return
    acc = vc["accent"]
    out = vc["outline"]
    alp = vc["alpha"]
    if style == "nori":
        # Crisp dark seaweed belly wrap at bottom
        _rounded_rect_path(ctx, -0.44 * r, 0.36 * r, 0.88 * r, 0.54 * r, 0.12 * r)
        ctx.set_source_rgba(0.14, 0.26, 0.20, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.75)
        ctx.stroke()
    elif style == "chirp":
        # Little head feather tuft + side wing nibs
        ctx.new_sub_path()
        ctx.move_to(-0.06 * r, -0.94 * r)
        ctx.curve_to(-0.18 * r, -1.24 * r, 0.06 * r, -1.28 * r, 0.08 * r, -0.96 * r)
        ctx.curve_to(0.22 * r, -1.20 * r, 0.34 * r, -1.06 * r, 0.16 * r, -0.92 * r)
        ctx.close_path()
        ctx.set_source_rgba(*acc, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.75)
        ctx.stroke()
    elif style == "buzz":
        # Two bold honeybee belly stripes (clipped clean width)
        for sy in (0.34, 0.62):
            _rounded_rect_path(ctx, -0.74 * r, sy * r, 1.48 * r, 0.15 * r, 0.07 * r)
            ctx.set_source_rgba(0.16, 0.14, 0.20, 0.88 * alp)
            ctx.fill()
    elif style == "shroom":
        # Spotted mushroom cap dome on top
        ctx.new_sub_path()
        ctx.move_to(-0.98 * r, -0.10 * r)
        ctx.curve_to(-1.04 * r, -0.84 * r, -0.52 * r, -1.12 * r, 0.0, -1.12 * r)
        ctx.curve_to(0.52 * r, -1.12 * r, 1.04 * r, -0.84 * r, 0.98 * r, -0.10 * r)
        ctx.curve_to(0.45 * r, 0.06 * r, -0.45 * r, 0.06 * r, -0.98 * r, -0.10 * r)
        ctx.close_path()
        ctx.set_source_rgba(*acc, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw)
        ctx.stroke()
        for sx, sy, sr in ((-0.44, -0.52, 0.16), (0.04, -0.74, 0.19), (0.48, -0.46, 0.15)):
            ctx.arc(sx * r, sy * r, sr * r, 0.0, math.tau)
            ctx.set_source_rgba(1.0, 0.98, 0.94, 0.92 * alp)
            ctx.fill()
    elif style == "nutty":
        # Woven acorn beret cap on top
        ctx.new_sub_path()
        ctx.move_to(-0.88 * r, -0.34 * r)
        ctx.curve_to(-0.78 * r, -0.98 * r, 0.78 * r, -0.98 * r, 0.88 * r, -0.34 * r)
        ctx.curve_to(0.35 * r, -0.20 * r, -0.35 * r, -0.20 * r, -0.88 * r, -0.34 * r)
        ctx.close_path()
        ctx.set_source_rgba(*acc, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.9)
        ctx.stroke()
    elif style in ("sprout_bot", "capsule_bot"):
        # Teal ear pods + lower teal diaper trim + dark rounded LED visor screen!
        for sx in (-0.90, 0.90):
            _rounded_rect_path(ctx, (sx - 0.11) * r, -0.44 * r, 0.22 * r, 0.50 * r, 0.10 * r)
            ctx.set_source_rgba(*acc, alp)
            ctx.fill_preserve()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.8)
            ctx.stroke()
        _rounded_rect_path(ctx, -0.58 * r, 0.36 * r, 1.16 * r, 0.46 * r, 0.22 * r)
        ctx.set_source_rgba(*acc, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.75)
        ctx.stroke()
        # Rounded dark visor screen
        _rounded_rect_path(ctx, -0.66 * r, -0.62 * r, 1.32 * r, 0.82 * r, 0.30 * r)
        ctx.set_source_rgba(0.12, 0.17, 0.22, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.85)
        ctx.stroke()
    elif style == "dice_cube":
        # Subtle corner pip dots so dice mechanic reads immediately without obscuring big face!
        for px, py in ((-0.58, -0.58), (0.58, -0.58), (-0.58, 0.58), (0.58, 0.58)):
            ctx.arc(px * r, py * r, 0.10 * r, 0.0, math.tau)
            ctx.set_source_rgba(*acc, 0.85 * alp)
            ctx.fill()


def _draw_face_rig(ctx, style: str, r: float, state: dict[str, Any], vc: dict[str, Any], lw: float) -> None:
    if vc["is_silhouette"]:
        return
    alp = vc["alpha"]
    out = vc["outline"]
    expr = str(state.get("expression", "idle"))
    if float(state.get("impact", 0.0)) > 0.45 and expr in ("idle", "happy"):
        expr = "impact"
    blink = max(0.0, min(1.0, float(state.get("blink", 0.0))))
    if expr in ("blink", "sleepy", "relieved"):
        blink = max(blink, 0.92 if expr != "relieved" else 0.75)

    view = str(state.get("view", "front"))
    if view == "back":
        return

    # View foreshortening shift for 3/4, side, top, bottom views!
    fx, fy = 0.0, (0.18 * r if style == "shroom" else (-0.18 * r if style in ("sprout_bot", "capsule_bot") else 0.0))
    if view in ("three_quarter_l", "side_l"):
        fx -= (0.22 if "three" in view else 0.38) * r
    elif view in ("three_quarter_r", "side_r"):
        fx += (0.22 if "three" in view else 0.38) * r
    elif view == "top":
        fy -= 0.34 * r
    elif view == "bottom":
        fy += 0.32 * r

    vx = float(state.get("vx", 0.0))
    vy = float(state.get("vy", 0.0))
    vmag = math.hypot(vx, vy)
    look_x = (vx / max(1.0, vmag)) * min(1.0, vmag / 12.0) * 0.08 * r
    look_y = (vy / max(1.0, vmag)) * min(1.0, vmag / 12.0) * 0.08 * r
    if expr == "side_eye":
        look_x = 0.11 * r

    is_visor = style in ("sprout_bot", "capsule_bot")
    eye_dx = 0.34 * r if "side_" not in view else 0.18 * r
    eye_y = fy - 0.06 * r
    eye_r = (0.19 if is_visor else 0.22) * r
    # At tiny sizes (<32px diameter -> r < 16), boost eye proportion slightly for instant phone readability!
    if r < 24.0:
        eye_r *= 1.15

    # Rosy cheeks
    for sx in (-1.0, 1.0):
        cx = fx + sx * (eye_dx + 0.08 * r)
        cy = eye_y + 0.24 * r
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(0.14 * r, 0.085 * r)
        ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
        ctx.restore()
        ctx.set_source_rgba(1.0, 0.46, 0.52, (0.85 if is_visor else 0.72) * alp)
        ctx.fill()

    # Eyes across all 20 expressions
    for idx_e, sx in enumerate((-1.0, 1.0)):
        ex = fx + sx * eye_dx
        ey = eye_y

        if blink > 0.65 or expr in ("laughing", "proud"):
            # Happy / sleepy curved arc eyes
            ctx.new_sub_path()
            up_arc = expr in ("laughing", "proud", "victory", "happy_arc")
            if is_visor:
                ctx.set_source_rgba(0.32, 0.94, 1.0, alp)
            else:
                ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(max(1.8, lw * 1.15))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            if expr in ("sleepy", "blink", "relieved") and expr not in ("laughing", "proud"):
                ctx.arc(ex, ey - 0.03 * r, eye_r * 0.78, 0.15 * math.pi, 0.85 * math.pi)
            else:
                ctx.arc(ex, ey + 0.05 * r, eye_r * 0.78, 1.15 * math.pi, 1.85 * math.pi)
            ctx.stroke()
            continue

        if expr == "impact":
            # Classic cartoon > < impact eyes!
            col_e = (0.32, 0.94, 1.0) if is_visor else out
            ctx.set_source_rgba(*col_e, alp)
            ctx.set_line_width(max(1.8, lw * 1.2))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(ex - sx * eye_r * 0.7, ey - eye_r * 0.65)
            ctx.line_to(ex + sx * eye_r * 0.55, ey)
            ctx.line_to(ex - sx * eye_r * 0.7, ey + eye_r * 0.65)
            ctx.stroke()
            continue

        if expr == "heart_eyes":
            _heart_path(ctx, ex, ey, eye_r * 0.95)
            ctx.set_source_rgba(1.0, 0.26, 0.44, alp)
            ctx.fill_preserve()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.65)
            ctx.stroke()
            continue

        if expr in ("star_eyes", "victory") and is_visor:
            _star_path(ctx, ex, ey, eye_r * 0.95, eye_r * 0.42, pts=5)
            ctx.set_source_rgba(1.0, 0.88, 0.24, alp)
            ctx.fill()
            continue

        if expr in ("dizzy", "spiral_eyes"):
            col_e = (0.32, 0.94, 1.0) if is_visor else out
            ctx.set_source_rgba(*col_e, alp)
            ctx.set_line_width(max(1.5, lw * 0.9))
            ctx.new_sub_path()
            for st in range(22):
                a = st * 0.55
                rr = (st / 22.0) * eye_r * 0.95
                px, py = ex + math.cos(a) * rr, ey + math.sin(a) * rr
                if st == 0:
                    ctx.move_to(px, py)
                else:
                    ctx.line_to(px, py)
            ctx.stroke()
            continue

        if is_visor:
            # Glowing cyan LED ring / solid eye inside Sprout Bot visor
            ctx.arc(ex + look_x * 0.6, ey + look_y * 0.6, eye_r * 0.86, 0.0, math.tau)
            if expr in ("shocked", "scared", "mouth_o"):
                ctx.set_source_rgba(0.32, 0.95, 1.0, alp)
                ctx.set_line_width(max(1.8, lw * 1.1))
                ctx.stroke()
            else:
                ctx.set_source_rgba(0.32, 0.95, 1.0, alp)
                ctx.fill()
        elif expr in ("shocked", "scared"):
            # Wide white sclera + pinpoint pupil (matching Gloop top-right shocked reference!)
            ctx.arc(ex, ey, eye_r * 1.06, 0.0, math.tau)
            ctx.set_source_rgba(1.0, 1.0, 1.0, alp)
            ctx.fill_preserve()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.85)
            ctx.stroke()
            ctx.arc(ex + look_x, ey + look_y, eye_r * 0.32, 0.0, math.tau)
            ctx.set_source_rgba(*out, alp)
            ctx.fill()
        else:
            # Big glossy kawaii dark eye with double white specular sparkles (matching Gloop hero!)
            ctx.arc(ex, ey, eye_r, 0.0, math.tau)
            ctx.set_source_rgba(*out, alp)
            ctx.fill()

            if expr in ("star_eyes", "victory"):
                _star_path(ctx, ex + look_x * 0.5, ey + look_y * 0.5, eye_r * 0.68, eye_r * 0.28, pts=4, rot=0.0)
                ctx.set_source_rgba(1.0, 1.0, 1.0, alp)
                ctx.fill()
            else:
                ctx.arc(ex - eye_r * 0.28 + look_x, ey - eye_r * 0.28 + look_y, eye_r * 0.34, 0.0, math.tau)
                ctx.set_source_rgba(1.0, 1.0, 1.0, alp)
                ctx.fill()
                ctx.arc(ex + eye_r * 0.26 + look_x, ey + eye_r * 0.24 + look_y, eye_r * 0.15, 0.0, math.tau)
                ctx.set_source_rgba(1.0, 1.0, 1.0, 0.9 * alp)
                ctx.fill()

        # Expressive brows for determined / sad / worried
        if expr in ("determined", "sad", "worried"):
            ctx.set_source_rgba(*((0.32, 0.95, 1.0) if is_visor else out), alp)
            ctx.set_line_width(max(1.6, lw * 0.95))
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            slope = 0.38 if expr == "determined" else -0.35
            ctx.move_to(ex - eye_r * 0.85, ey - eye_r * (1.25 + sx * slope))
            ctx.line_to(ex + eye_r * 0.85, ey - eye_r * (1.25 - sx * slope))
            ctx.stroke()

    # Mouths / Beak
    my = eye_y + 0.22 * r
    if style == "chirp":
        # Cute orange diamond beak
        ctx.new_sub_path()
        ctx.move_to(fx, my - 0.10 * r)
        ctx.line_to(fx + 0.16 * r, my + 0.02 * r)
        ctx.line_to(fx, my + 0.15 * r)
        ctx.line_to(fx - 0.16 * r, my + 0.02 * r)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.58, 0.14, alp)
        ctx.fill_preserve()
        ctx.set_source_rgba(*out, alp)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
    elif not is_visor:
        if expr in ("shocked", "mouth_o", "scared", "impact"):
            ctx.save()
            ctx.translate(fx, my + 0.04 * r)
            ctx.scale(0.11 * r, 0.15 * r)
            ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(0.88, 0.34, 0.42, alp)
            ctx.fill_preserve()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.75)
            ctx.stroke()
        elif expr in ("happy", "laughing", "victory", "grin", "star_eyes", "heart_eyes"):
            # Open happy D-smile with coral tongue!
            mw = 0.20 * r if expr != "grin" else 0.25 * r
            ctx.new_sub_path()
            ctx.arc(fx, my - 0.02 * r, mw, 0.05 * math.pi, 0.95 * math.pi)
            ctx.close_path()
            ctx.set_source_rgba(0.52, 0.14, 0.20, alp)
            ctx.fill_preserve()
            ctx.save()
            ctx.clip()
            ctx.arc(fx, my + mw * 0.72, mw * 0.72, 0.0, math.tau)
            ctx.set_source_rgba(0.98, 0.48, 0.54, alp)
            ctx.fill()
            ctx.restore()
            ctx.new_sub_path()
            ctx.arc(fx, my - 0.02 * r, mw, 0.05 * math.pi, 0.95 * math.pi)
            ctx.close_path()
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.75)
            ctx.stroke()
        elif expr in ("sad", "worried"):
            ctx.new_sub_path()
            ctx.arc(fx, my + 0.16 * r, 0.15 * r, 1.18 * math.pi, 1.82 * math.pi)
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.85)
            ctx.stroke()
        else:
            ctx.new_sub_path()
            ctx.arc(fx, my - 0.03 * r, 0.15 * r, 0.15 * math.pi, 0.85 * math.pi)
            ctx.set_source_rgba(*out, alp)
            ctx.set_line_width(lw * 0.85)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()


def draw_prop_badge(ctx, prop: str, x: float, y: float, r: float, lw: float) -> None:
    """Draws any of the 20 canonical vector props held/orbiting cleanly beside the character."""
    if not prop:
        return
    ctx.save()
    ctx.translate(x, y)
    pr = r * 0.36
    if prop in ("star",):
        _star_path(ctx, 0.0, 0.0, pr, pr * 0.46, 5)
        ctx.set_source_rgb(1.0, 0.84, 0.18)
    elif prop in ("heart",):
        _heart_path(ctx, 0.0, 0.0, pr * 0.9)
        ctx.set_source_rgb(1.0, 0.30, 0.46)
    elif prop in ("ring", "portal"):
        ctx.arc(0.0, 0.0, pr * 0.88, 0.0, math.tau)
        ctx.set_source_rgb(*( (0.48, 0.34, 0.98) if prop == "portal" else (1.0, 0.78, 0.20) ))
        ctx.set_line_width(pr * 0.38)
        ctx.stroke()
        ctx.arc(0.0, 0.0, pr * 1.05, 0.0, math.tau)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(lw * 0.7)
        ctx.stroke()
        ctx.restore()
        return
    elif prop in ("bubble", "balloon", "egg"):
        ctx.save()
        ctx.scale(0.84 if prop == "egg" else 1.0, 1.12 if prop in ("egg", "balloon") else 1.0)
        ctx.arc(0.0, 0.0, pr * 0.85, 0.0, math.tau)
        ctx.restore()
        col = (0.68, 0.92, 1.0) if prop == "bubble" else ((0.98, 0.36, 0.48) if prop == "balloon" else (0.98, 0.94, 0.84))
        ctx.set_source_rgba(*col, 0.85 if prop == "bubble" else 1.0)
    elif prop in ("sprout", "leaf"):
        ctx.move_to(-pr * 0.7, pr * 0.4)
        ctx.curve_to(-pr * 0.2, -pr * 0.8, pr * 0.6, -pr * 0.7, pr * 0.8, 0.0)
        ctx.curve_to(pr * 0.4, pr * 0.8, -pr * 0.2, pr * 0.7, -pr * 0.7, pr * 0.4)
        ctx.close_path()
        ctx.set_source_rgb(0.42, 0.86, 0.36)
    elif prop in ("gear",):
        _star_path(ctx, 0.0, 0.0, pr * 0.95, pr * 0.68, 8)
        ctx.set_source_rgb(0.76, 0.80, 0.88)
    elif prop in ("magnet",):
        ctx.arc(0.0, 0.0, pr * 0.75, math.pi, 0.0)
        ctx.line_to(pr * 0.75, pr * 0.75)
        ctx.line_to(pr * 0.32, pr * 0.75)
        ctx.line_to(pr * 0.32, 0.0)
        ctx.arc_negative(0.0, 0.0, pr * 0.32, 0.0, math.pi)
        ctx.line_to(-pr * 0.32, pr * 0.75)
        ctx.line_to(-pr * 0.75, pr * 0.75)
        ctx.close_path()
        ctx.set_source_rgb(0.96, 0.26, 0.32)
    elif prop in ("spring",):
        for i in range(4):
            yy = (-0.55 + i * 0.36) * pr
            _rounded_rect_path(ctx, -pr * 0.7, yy, pr * 1.4, pr * 0.22, pr * 0.1)
        ctx.set_source_rgb(0.68, 0.76, 0.86)
    elif prop in ("key",):
        ctx.arc(-pr * 0.35, 0.0, pr * 0.42, 0.0, math.tau)
        _rounded_rect_path(ctx, 0.0, -pr * 0.15, pr * 0.95, pr * 0.30, pr * 0.08)
        ctx.set_source_rgb(0.98, 0.78, 0.22)
    elif prop in ("watering_can", "cup"):
        _rounded_rect_path(ctx, -pr * 0.65, -pr * 0.55, pr * 1.3, pr * 1.25, pr * 0.22)
        ctx.set_source_rgb(0.36, 0.78, 0.96)
    elif prop in ("tooth",):
        _rounded_rect_path(ctx, -pr * 0.65, -pr * 0.72, pr * 1.3, pr * 1.40, pr * 0.36)
        ctx.set_source_rgb(0.98, 0.98, 1.0)
    else:
        # door, book, brick, dice
        _rounded_rect_path(ctx, -pr * 0.72, -pr * 0.72, pr * 1.44, pr * 1.44, pr * 0.22)
        col_map = {
            "door": (0.76, 0.48, 0.26),
            "book": (0.34, 0.56, 0.92),
            "brick": (0.88, 0.38, 0.28),
            "dice": (0.98, 0.96, 0.92),
        }
        ctx.set_source_rgb(*col_map.get(prop, (0.95, 0.78, 0.30)))

    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(max(1.5, lw * 0.75))
    ctx.stroke()
    ctx.restore()


def apply_pose_transform(pose: str) -> tuple[float, float, float, float, float]:
    """Maps any of POSES_20 to (dx_mul, dy_mul, rot_rad, sx, sy)."""
    table = {
        "idle": (0.0, 0.0, 0.0, 1.0, 1.0),
        "squash_soft": (0.0, 0.08, 0.0, 1.14, 0.88),
        "squash_hard": (0.0, 0.18, 0.0, 1.32, 0.72),
        "stretch_fall": (0.0, -0.06, 0.0, 0.82, 1.24),
        "stretch_jump": (0.0, -0.10, 0.0, 0.86, 1.18),
        "lean_l": (-0.06, 0.0, -0.22, 1.02, 0.98),
        "lean_r": (0.06, 0.0, 0.22, 1.02, 0.98),
        "spin": (0.0, 0.0, 0.65, 1.04, 0.96),
        "tumble": (0.0, 0.0, 2.15, 0.96, 1.04),
        "flattened": (0.0, 0.26, 0.0, 1.46, 0.56),
        "inflated": (0.0, -0.04, 0.0, 1.20, 1.20),
        "wobble_l": (-0.04, 0.03, -0.14, 1.08, 0.93),
        "wobble_r": (0.04, 0.03, 0.14, 1.08, 0.93),
        "bounce_apex": (0.0, -0.16, 0.0, 0.94, 1.08),
        "landing": (0.0, 0.14, 0.0, 1.24, 0.78),
        "rolling": (0.04, 0.02, 0.95, 1.0, 1.0),
        "sliding": (0.08, 0.08, -0.18, 1.14, 0.88),
        "stuck": (0.0, 0.04, 0.06, 0.88, 1.12),
        "escaping": (0.06, -0.10, 0.28, 0.85, 1.20),
        "reset": (0.0, 0.0, 0.0, 1.02, 0.98),
    }
    return table.get(pose, (0.0, 0.0, 0.0, 1.0, 1.0))


def apply_view_angle(view: str) -> float:
    angles = {
        "upside_down": math.pi,
        "tilt_15": math.radians(15),
        "tilt_30": math.radians(30),
        "tilt_45": math.radians(45),
        "tilt_90": math.radians(90),
        "roll_01": math.tau * (1 / 8),
        "roll_02": math.tau * (2 / 8),
        "roll_03": math.tau * (3 / 8),
        "roll_04": math.tau * (4 / 8),
        "roll_05": math.tau * (5 / 8),
        "roll_06": math.tau * (6 / 8),
        "roll_07": math.tau * (7 / 8),
    }
    return angles.get(view, 0.0)


def draw_rig_character(
    ctx,
    char_spec: dict[str, Any],
    x: float,
    y: float,
    r: float,
    state: dict[str, Any] | None = None,
) -> None:
    """Master parametric vector character renderer used by both primitive/rig mode and sprite baker."""
    st = state or {}
    pose = str(st.get("pose", "idle"))
    view = str(st.get("view", "front"))
    pdx, pdy, prot, psx, psy = apply_pose_transform(pose)
    vrot = apply_view_angle(view)

    sx = float(st.get("squash_x", 1.0)) * psx
    sy = float(st.get("squash_y", 1.0)) * psy
    ang = float(st.get("angle", 0.0)) + prot + vrot

    base_hex = st.get("color_override") or char_spec.get("primary_color", "#7CF0BD")
    acc_hex = char_spec.get("accent_color", "#FFD447")
    vc = resolve_variant_colors(
        hex_to_rgb(base_hex),
        hex_to_rgb(acc_hex),
        variant=str(st.get("variant", "hero")),
        anomaly=bool(st.get("anomaly", False)),
    )

    style = char_spec.get("body_style", "circle")
    lw = max(2.0, r * 0.095) * vc["outline_mul"]

    ctx.save()
    ctx.translate(x + pdx * r, y + pdy * r)

    # Soft ground / drop shadow when not disabled
    if st.get("shadow", True):
        ctx.save()
        ctx.translate(r * 0.05, r * 0.12)
        ctx.rotate(ang)
        ctx.scale(sx, sy)
        _body_path(ctx, style, r)
        ctx.restore()
        ctx.set_source_rgba(0.06, 0.07, 0.12, 0.20 * vc["alpha"])
        ctx.fill()

    ctx.rotate(ang)
    ctx.scale(sx, sy)

    # Optional outer glow or die-cut white sticker border
    if vc["glow_rgb"] is not None:
        _body_path(ctx, style, r * 1.14)
        ctx.set_source_rgba(*vc["glow_rgb"], 0.28)
        ctx.fill()

    if vc["sticker_border"]:
        _body_path(ctx, style, r)
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.98)
        ctx.set_line_width(lw * 2.7)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()

    _draw_species_details_under(ctx, style, r, vc, lw)

    # Main body cel-shaded radial gradient + inner rim shadow + bold #1A1822 contour
    _body_path(ctx, style, r)
    grad = cairo.RadialGradient(-0.28 * r, -0.34 * r, 0.10 * r, 0.0, 0.08 * r, r * 1.18)
    grad.add_color_stop_rgba(0.0, *vc["hi"], vc["alpha"])
    grad.add_color_stop_rgba(0.55, *vc["fill"], vc["alpha"])
    grad.add_color_stop_rgba(1.0, *vc["shadow"], vc["alpha"])
    ctx.set_source(grad)
    ctx.fill_preserve()

    # Glossy top-left specular bean + dot (matching Gloop reference sheet!)
    if vc["gloss_mul"] > 0.25 and not vc["is_silhouette"]:
        ctx.save()
        ctx.clip()
        ctx.save()
        ctx.translate(-0.34 * r, -0.46 * r)
        ctx.rotate(-0.52)
        ctx.scale(0.24 * r, 0.11 * r)
        ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
        ctx.restore()
        ctx.set_source_rgba(1.0, 1.0, 1.0, min(0.92, 0.56 * vc["gloss_mul"]) * vc["alpha"])
        ctx.fill()

        ctx.arc(-0.12 * r, -0.60 * r, 0.055 * r, 0.0, math.tau)
        ctx.set_source_rgba(1.0, 1.0, 1.0, min(0.92, 0.50 * vc["gloss_mul"]) * vc["alpha"])
        ctx.fill()
        ctx.restore()

    _body_path(ctx, style, r)
    ctx.set_source_rgba(*vc["outline"], vc["alpha"])
    ctx.set_line_width(lw)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke()

    _draw_species_details_over(ctx, style, r, vc, lw)
    _draw_face_rig(ctx, style, r, st, vc, lw)

    prop = str(st.get("prop", ""))
    if prop:
        draw_prop_badge(ctx, prop, 0.82 * r, 0.24 * r, r, lw)

    ctx.restore()


class SpriteCache:
    """Loads pre-baked transparent PNG sprites (if present) for sprite-mode rendering."""

    def __init__(self) -> None:
        self._surfaces: dict[str, Any] = {}

    def get_frame_surface(self, pack_dir: Path, char_id: str, frame_name: str):
        key = f"{pack_dir.name}:{char_id}:{frame_name}"
        if key in self._surfaces:
            return self._surfaces[key]
        p = pack_dir / "sprites" / char_id / "individual" / f"{frame_name}.png"
        if not p.is_file():
            self._surfaces[key] = None
            return None
        surf = cairo.ImageSurface.create_from_png(str(p))
        self._surfaces[key] = surf
        return surf


SPRITE_CACHE = SpriteCache()


def draw_character_with_sprite_or_rig(
    ctx,
    pack_dir: Path,
    char_spec: dict[str, Any],
    x: float,
    y: float,
    r: float,
    state: dict[str, Any] | None = None,
) -> None:
    """
    Uses pre-baked sprite PNG when `state['use_sprites']` is True and a matching sprite frame exists,
    otherwise falls back seamlessly to parametric vector rig drawing (`draw_rig_character`).
    """
    st = state or {}
    if st.get("use_sprites", True):
        expr = str(st.get("expression", "happy"))
        if expr == "idle":
            expr = "happy"
        variant = "wrong_color_anomaly" if st.get("anomaly") else str(st.get("variant", "hero"))
        frame_key = f"var_{variant}" if variant != "hero" else f"expr_{expr}"
        surf = SPRITE_CACHE.get_frame_surface(pack_dir, char_spec["id"], frame_key)
        if surf is not None:
            w, h = surf.get_width(), surf.get_height()
            sx = float(st.get("squash_x", 1.0))
            sy = float(st.get("squash_y", 1.0))
            ang = float(st.get("angle", 0.0))
            is_tall = char_spec.get("body_style") in ("sprout_bot", "capsule_bot", "balloon_pod", "chirp")
            r_ratio = 0.225 if is_tall else 0.285
            scale = (r / (r_ratio * w))
            ctx.save()
            ctx.translate(x, y)
            ctx.rotate(ang)
            ctx.scale(sx * scale, sy * scale)
            ctx.set_source_surface(surf, -w * 0.5, -h * 0.5)
            ctx.paint()
            ctx.restore()
            return

    draw_rig_character(ctx, char_spec, x, y, r, st)


def render_readability_strip(pack_dir: Path, char_spec: dict[str, Any], out_path: Path) -> dict[str, Any]:
    """
    Renders and validates character tiny-readability at 24px, 44px, 64px, 128px, and 512px!
    Fails if contrast or non-empty alpha coverage collapses at 24px or 44px.
    """
    sizes = (24, 44, 64, 128, 512)
    W, H = 1120, 620
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    ctx.set_source_rgb(0.969, 0.941, 0.851)  # #F7F0D9 warm Loop Soup parchment
    ctx.paint()

    metrics = {}
    cursor_x = 36
    for sz in sizes:
        tile = cairo.ImageSurface(cairo.FORMAT_ARGB32, sz, sz)
        tctx = cairo.Context(tile)
        draw_rig_character(tctx, char_spec, sz * 0.5, sz * 0.52, sz * 0.36, {"expression": "happy", "shadow": False})
        tile.flush()
        import numpy as np
        arr = np.frombuffer(tile.get_data(), dtype=np.uint8).reshape((sz, sz, 4))
        alpha_cov = float((arr[:, :, 3] > 32).mean())
        rgb_vis = arr[arr[:, :, 3] > 32][:, :3] if (arr[:, :, 3] > 32).any() else np.zeros((1, 3))
        contrast_std = float(rgb_vis.std())
        metrics[f"{sz}px"] = {
            "alpha_coverage": round(alpha_cov, 4),
            "contrast_std": round(contrast_std, 2),
            "readable": bool(0.18 <= alpha_cov <= 0.92 and contrast_std >= 18.0),
        }

        cy = H * 0.5 - sz * 0.5
        ctx.set_source_surface(tile, cursor_x, cy)
        ctx.paint()
        cursor_x += sz + 42

    surf.flush()
    import numpy as np
    bgra = np.frombuffer(surf.get_data(), dtype=np.uint8).reshape((H, W, 4))
    rgba = bgra[:, :, [2, 1, 0, 3]]
    out_path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(rgba, mode="RGBA").convert("RGB").save(out_path)
    return metrics


def validate_character_pack(pack_dir: Path) -> dict[str, Any]:
    """
    Strict validator for character packs. Raises ValueError on:
    - missing pack.json, characters.py, or characters.js
    - missing draw_character() callable
    - missing required roles or abilities
    - failed tiny-readability at 24px / 44px / 128px / 512px
    """
    pack_json = pack_dir / "pack.json"
    if not pack_json.is_file():
        raise ValueError(f"Missing pack.json in {pack_dir}")
    meta = json.loads(pack_json.read_text(encoding="utf-8"))

    for req_key in ("id", "name", "roles", "abilities", "collider", "restitution", "squash", "mass", "characters"):
        if req_key not in meta:
            raise ValueError(f"pack.json missing required field '{req_key}' in {pack_dir}")

    for role in CANONICAL_ROLES:
        if role not in meta["roles"]:
            raise ValueError(f"Pack '{meta['id']}' missing role mapping for '{role}'")
        cid = meta["roles"][role]
        if cid not in meta["characters"]:
            raise ValueError(f"Role '{role}' points to unknown character '{cid}'")

    missing_ab = [a for a in CANONICAL_ABILITIES if a not in meta["abilities"]]
    if missing_ab:
        raise ValueError(f"Pack '{meta['id']}' missing canonical abilities: {missing_ab}")

    py_file = pack_dir / "characters.py"
    js_file = pack_dir / "characters.js"
    if not py_file.is_file() or not js_file.is_file():
        raise ValueError(f"Pack '{meta['id']}' must include both characters.py and characters.js")

    import importlib.util
    spec = importlib.util.spec_from_file_location(f"pack_{meta['id']}", py_file)
    if spec is None or spec.loader is None:
        raise ValueError(f"Unable to import {py_file}")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, "draw_character", None)):
        raise ValueError(f"{py_file} missing callable draw_character(ctx, x, y, r, state)")

    # Run tiny-readability check at 24px, 44px, 64px, 128px, 512px on hero
    hero_id = meta["roles"]["hero"]
    hero_spec = meta["characters"][hero_id]
    strip_out = pack_dir / "readability_strip.png"
    read_metrics = render_readability_strip(pack_dir, hero_spec, strip_out)
    for sz_key, m in read_metrics.items():
        if not m["readable"]:
            raise ValueError(f"Pack '{meta['id']}' failed tiny readability at {sz_key}: {m}")

    return {"pack_id": meta["id"], "characters": len(meta["characters"]), "readability": read_metrics}
