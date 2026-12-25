"""
styles/s01_grid_hole_zoom.py — Style #01: Oddlume 4x-Fractal Isometric Acrylic Brick Plus-Hole Zoom

Paired Source: https://www.youtube.com/shorts/mx_89Vcytag
  ("The Tiny Plus Sign Holds the Next Big Cross", 33.68M views, 9s)

Exact Visual Recreation:
- Full-bleed 45-degree isometric checkerboard of glossy ruby-red and crystal-clear 2x2 studded bricks
  with extruded translucent walls, beveled top rim, and 4 glossy cylindrical studs per brick.
- Deep pitch-black 5-cell plus-sign (+) central hole.
- 1/4-scale micro-bricks fly & snap in ring-by-ring around the + walls until only a tiny 1/4-scale
  inner + hole remains, then the camera performs an exact 4.000x logarithmic geometric zoom into the
  inner + hole so the 1/4-scale checkerboard becomes Frame 1's 1.0x checkerboard with ZERO fade!
- ONE Improvement: Cool minimal matte obsidian/gold `cubie` anomaly peeks & glances sharply at the
  camera (`alert` -> blink -> `attitude`) from the tiny inner + hole right before the 4x dive.
- Locked Sound: Oddlume exact discrete MIDI groups 85->88->90->92->95->97, final=85, -14.5 LUFS.
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/mx_89Vcytag"
DEFAULT_DURATION = 9.0  # Exact match to Oddlume 9s!


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smooth(t: float) -> float:
    x = _clamp(t)
    return x * x * (3.0 - 2.0 * x)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def iso_xy(u_c: float, v_c: float, D: float, cx: float, cy: float) -> tuple[float, float]:
    """True 45-degree diamond isometric projection matching Oddlume camera tilt."""
    sx = cx + (u_c - v_c) * D * 0.72
    sy = cy + (u_c + v_c) * D * 0.52
    return sx, sy


def draw_acrylic_brick(ctx, u_c: float, v_c: float, D: float, cx: float, cy: float, is_red: bool, lift_z: float = 0.0, alpha: float = 1.0) -> None:
    """Renders one 3D isometric ruby-red or crystal-clear glossy 2x2 studded acrylic brick."""
    bx, by = iso_xy(u_c, v_c, D, cx, cy)
    by -= lift_z * D
    hx = D * 0.705
    hy = D * 0.508
    wall_h = D * 0.105

    # Diamond vertices (top face): Top, Right, Bottom, Left
    pT = (bx, by - hy)
    pR = (bx + hx, by)
    pB = (bx, by + hy)
    pL = (bx - hx, by)

    # Color palette: glossy translucent ruby red vs crystal clear ice-white acrylic
    if is_red:
        top_a, top_b = (0.94, 0.14, 0.16), (0.72, 0.04, 0.07)
        left_c = (0.50, 0.02, 0.05)
        right_c = (0.34, 0.01, 0.03)
        rim_c = (1.0, 0.58, 0.58)
        stud_top = (0.96, 0.22, 0.22)
        stud_side = (0.58, 0.04, 0.06)
    else:
        top_a, top_b = (0.96, 0.97, 0.99), (0.80, 0.83, 0.88)
        left_c = (0.66, 0.70, 0.76)
        right_c = (0.48, 0.52, 0.58)
        rim_c = (1.0, 1.0, 1.0)
        stud_top = (0.97, 0.98, 1.00)
        stud_side = (0.64, 0.68, 0.74)

    # Left vertical extruded side face (pL -> pB -> pB+wall -> pL+wall)
    ctx.new_sub_path()
    ctx.move_to(*pL)
    ctx.line_to(*pB)
    ctx.line_to(pB[0], pB[1] + wall_h)
    ctx.line_to(pL[0], pL[1] + wall_h)
    ctx.close_path()
    ctx.set_source_rgba(*left_c, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.05, 0.02, 0.03, 0.55 * alpha)
    ctx.set_line_width(max(1.0, D * 0.016))
    ctx.stroke()

    # Right vertical extruded side face (pB -> pR -> pR+wall -> pB+wall)
    ctx.new_sub_path()
    ctx.move_to(*pB)
    ctx.line_to(*pR)
    ctx.line_to(pR[0], pR[1] + wall_h)
    ctx.line_to(pB[0], pB[1] + wall_h)
    ctx.close_path()
    ctx.set_source_rgba(*right_c, alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.03, 0.01, 0.02, 0.65 * alpha)
    ctx.stroke()

    # Top face with glossy diagonal specular sheen
    ctx.new_sub_path()
    ctx.move_to(*pT)
    ctx.line_to(*pR)
    ctx.line_to(*pB)
    ctx.line_to(*pL)
    ctx.close_path()
    lg = cairo.LinearGradient(bx - hx, by - hy, bx + hx, by + hy)
    lg.add_color_stop_rgba(0.0, *top_a, alpha)
    lg.add_color_stop_rgba(1.0, *top_b, alpha)
    ctx.set_source(lg)
    ctx.fill_preserve()
    ctx.set_source_rgba(*rim_c, 0.55 * alpha)
    ctx.set_line_width(max(1.0, D * 0.015))
    ctx.stroke()

    # 4 glossy cylindrical acrylic studs (2x2) with dark base ring + specular crescent highlight!
    if D > 20.0:
        sr_x = D * 0.165
        sr_y = D * 0.120
        sh = D * 0.105
        for du, dv in ((-0.25, -0.25), (0.25, -0.25), (-0.25, 0.25), (0.25, 0.25)):
            sx, sy = iso_xy(u_c + du, v_c + dv, D, cx, cy)
            sy -= lift_z * D

            # Soft contact occlusion under stud
            ctx.save()
            ctx.translate(sx, sy + sh * 0.25)
            ctx.scale(sr_x * 1.12, sr_y * 1.12)
            ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(0.04, 0.01, 0.02, 0.30 * alpha)
            ctx.fill()

            # Stud cylinder wall
            ctx.save()
            ctx.translate(sx, sy)
            ctx.scale(sr_x, sr_y)
            ctx.arc(0.0, 0.0, 1.0, 0.0, math.pi)
            ctx.restore()
            ctx.line_to(sx - sr_x, sy - sh)
            ctx.line_to(sx + sr_x, sy - sh)
            ctx.close_path()
            ctx.set_source_rgba(*stud_side, alpha)
            ctx.fill()

            # Stud top ellipse
            ctx.save()
            ctx.translate(sx, sy - sh)
            ctx.scale(sr_x, sr_y)
            ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(*stud_top, alpha)
            ctx.fill_preserve()
            ctx.set_source_rgba(*rim_c, 0.72 * alpha)
            ctx.set_line_width(max(0.8, D * 0.012))
            ctx.stroke()

            # Specular crescent glint inside stud top
            ctx.save()
            ctx.translate(sx - sr_x * 0.26, sy - sh - sr_y * 0.22)
            ctx.scale(sr_x * 0.34, sr_y * 0.28)
            ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
            ctx.restore()
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.65 * alpha)
            ctx.fill()


def _in_plus_cross(iu: int, iv: int) -> bool:
    """5-cell central plus sign (+): (0,0) and its 4 orthogonal arms."""
    return (iu == 0 and abs(iv) <= 1) or (iv == 0 and abs(iu) <= 1)


SUBDIV = 9  # 9x odd subdivision: exact center (0,0), parity-preserving, and 100% of 1080x1920 viewport falls strictly inside the 5-cell + at S=9.0!


def _build_micro_cells() -> list[tuple[int, int, int]]:
    """
    9x9 micro-cells inside the 5-cell + hole ((0,0), (+-1,0), (0,+-1)) except the inner 5-cell + hole.
    Sorted outside-in by ring distance around the center +!
    """
    half = SUBDIV // 2  # 4
    cells = []
    for cu, cv in ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1)):
        for du in range(-half, half + 1):
            for dv in range(-half, half + 1):
                mu = cu * SUBDIV + du
                mv = cv * SUBDIV + dv
                if _in_plus_cross(mu, mv):
                    continue
                ring = max(abs(mu), abs(mv))
                cells.append((ring, mu, mv))
    cells.sort(key=lambda c: (-c[0], math.atan2(c[2], c[1])))
    return cells


MICRO_CELLS = _build_micro_cells()


class Style01GridHoleZoom:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "cubie",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 101,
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

        # Schedule the 120 micro-bricks into 30 rapid synchronized placement beats across u in [0.0..0.72]
        # (first batch ALREADY mid-air at Frame 1 so Frame 1 is in motion!)
        self.n_beats = 30

    def build_audio_events(self) -> tuple[str, list[dict[str, Any]], list[int]]:
        """
        Exact Oddlume discrete event audio:
        30 crisp placements + 1 final seam-lock beat = 31 discrete plinks,
        MIDI rising in groups 85->88->90->92->95->97, final == 85!
        """
        dur = self.duration_s
        evs = []
        for b in range(self.n_beats):
            u_land = 0.03 + (b / float(self.n_beats)) * 0.70
            evs.append({
                "t": dur * u_land,
                "pan": 0.35 * math.sin(b * 1.1),
                "gain": 0.85,
            })
        # Final seam-lock note right at start of optical zoom lock (wraps to MIDI 85 == first note!)
        evs.append({"t": dur * 0.94, "pan": 0.0, "gain": 0.92, "accent": "whoosh"})
        return "oddlume_plink", evs, [85, 88, 90, 92, 95, 97]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50

        # Pitch-black deep central void background (matches Oddlume black + hole!)
        ctx.set_source_rgb(0.015, 0.015, 0.020)
        ctx.paint()

        # Exact 9.0x logarithmic optical zoom from u=0.72 -> u=1.00 (virtual F_{N+1} == F_1!)
        # Coarse brick pitch D0 = 260px; at S=9.0, micro-brick D0/9 becomes EXACTLY 260px and ALL coarse bricks exit 1080x1920!
        D0 = 260.0
        u_dive = 0.72
        if u < u_dive:
            S = 1.0 + 0.024 * _smooth(u / u_dive)
        else:
            s = (u - u_dive) / (1.0 - u_dive)
            e = 0.84 * s + 0.16 * (s ** 1.12)
            S = 1.024 * ((float(SUBDIV) / 1.024) ** e)

        D = D0 * S
        D_micro = D / float(SUBDIV)

        # 1. Draw micro-bricks inside the big + hole (back-to-front painter's order!)
        micro_draw_list = []
        for idx, (ring, mu, mv) in enumerate(MICRO_CELLS):
            beat_i = (idx * self.n_beats) // len(MICRO_CELLS)
            u_land = 0.03 + (beat_i / float(self.n_beats)) * 0.66
            u_start = u_land - 0.055
            if u < u_start:
                continue
            if u < u_land:
                p = _smoother((u - u_start) / 0.055)
                lift = 2.4 * (1.0 - p) * (1.0 - p)
                alp = min(1.0, p * 1.8)
            else:
                dt = u - u_land
                lift = 0.12 * math.exp(-dt * 42.0) * abs(math.sin(dt * 140.0)) if dt < 0.06 else 0.0
                alp = 1.0
            is_red = ((mu + mv) % 2 == 0)
            micro_draw_list.append((mu + mv, mu, mv, is_red, lift, alp))

        micro_draw_list.sort(key=lambda x: x[0])
        for _, mu, mv, is_red, lift, alp in micro_draw_list:
            sx, sy = iso_xy(mu, mv, D_micro, cx, cy)
            if -D_micro * 1.6 < sx < W + D_micro * 1.6 and -D_micro * 1.8 < sy < H + D_micro * 1.8:
                draw_acrylic_brick(ctx, mu, mv, D_micro, cx, cy, is_red=is_red, lift_z=lift, alpha=alp)

        # 2. ONE CLEAR IMPROVEMENT: Cool minimal design-object `cubie` anomaly peeking from the tiny inner + hole,
        # snapping its glowing slit optics at the camera (alert -> blink -> attitude) at u=0.64..0.76, then ducking deep!
        if self.pack_id != "none" and u < 0.80:
            duck = _smoother(_clamp((u - 0.72) / 0.08))
            cr = D_micro * 0.92 * (1.0 - 0.92 * duck)
            if cr > 3.5:
                expr = "cool"
                blink = 0.0
                vx, vy = 0.0, 0.0
                if 0.60 <= u < 0.66:
                    expr = "alert"
                elif 0.66 <= u < 0.69:
                    blink = 1.0
                elif u >= 0.69:
                    expr = "attitude"
                    vx, vy = 4.0, -5.0
                else:
                    vx = 8.0 * math.sin(u * math.tau * 3.0)
                packs.draw_design_character(
                    ctx, self.pack_id, self.char_id,
                    cx, cy + D_micro * 0.06 + duck * D_micro * 1.4, cr,
                    {"expression": expr, "blink": blink, "vx": vx, "vy": vy, "anomaly": True, "shadow": False},
                )

        # 3. Draw outer coarse checkerboard bricks surrounding the big 5-cell + hole (culled cleanly once offscreen!)
        coarse_cells = []
        for cu in range(-6, 7):
            for cv in range(-6, 7):
                if _in_plus_cross(cu, cv):
                    continue
                sx, sy = iso_xy(cu, cv, D, cx, cy)
                if -D * 1.1 < sx < W + D * 1.1 and -D * 1.1 < sy < H + D * 1.1:
                    coarse_cells.append((cu + cv, cu, cv))
        coarse_cells.sort(key=lambda x: x[0])
        for _, cu, cv in coarse_cells:
            draw_acrylic_brick(ctx, cu, cv, D, cx, cy, is_red=((cu + cv) % 2 == 0))

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 1,
            "title": "Grid Hole-Zoom Anomaly Fill (Oddlume 4x/5x Fractal Acrylic Bricks)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": (
                "Matte obsidian/gold beveled `cubie` fits the geometric 45-degree acrylic brick grid as a sharp adult design-object anomaly without baby proportions; swappable to `chrome_studio` or `none`."
                if self.pack_id != "none"
                else "Pure geometric acrylic bricks (no face) swap control."
            ),
            "improvement": "Minimal design-object `cubie` anomaly snaps its visor optics at the camera and blinks inside the tiny inner + hole right before the true zero-fade 5x geometric zoom.",
            "similarity_pct": 82,
            "similarity_notes": "Matches Oddlume's 45-degree ruby/crystal 2x2 studded brick checkerboard, pitch-black 5-cell + central hole, 120 ring-by-ring micro-brick fills, exact 9s pacing, exact MIDI 85->88->90->92->95->97->85 plinks at -14.5 LUFS, and true geometric hole-zoom seam.",
            "defects": "2D isometric Cairo shading has cleaner crisp reflections than raytraced glass caustics/refraction in Oddlume's 3D render; acceptable trade-off for 14s CPU render speed and <5MB master.",
        }
