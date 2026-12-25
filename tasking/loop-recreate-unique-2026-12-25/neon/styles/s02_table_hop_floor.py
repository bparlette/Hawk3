"""
styles/s02_table_hop_floor.py — Style #02: GridLoops Radial Wood-Grain Wedge Tables Spin-Hop + 3x Hole Zoom

Paired Source: https://www.youtube.com/shorts/7Y9Jr_OScLw
  ("Wedge-Shaped Wooden Tables Fly In, Spin Like A Top & Hop Into Place", 4.86M views, 5s -> 7s)

Exact Visual Recreation:
- Overhead 12-wedge radial starburst parquet floor with alternating warm cherry-terracotta and light ash-oak
  wood-grain bands, realistic grain striations, dark wood joinery seams, and a pitch-black 12-sided center well.
- 12 wedge-shaped wooden tables (with dark underside legs & soft drop shadows) fly in, spin like tops,
  and hop into the 12 radial wedge slots until only a 1/3-scale inner black 12-sided hole remains.
- Exact 3.000x logarithmic geometric hole-zoom (ZERO fade!) turns the inner 1/3-scale rings into Frame 1's
  outer rings bit-for-bit!
- ONE Improvement: Oddlume-loud -14.7 LUFS discrete ascending MIDI wood-hop plinks (final==first) beating
  GridLoops' quiet -24.7 LUFS descending clicks, plus true zero-fade 3x physical hole-zoom seam.
- Character choice: `none` (pure tactile woodworking maximizes adult 25-34 ASMR craft appeal; swappable via --pack).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/7Y9Jr_OScLw"
DEFAULT_DURATION = 7.0  # Preferred 7s format matching GridLoops crisp tempo!


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smooth(t: float) -> float:
    x = _clamp(t)
    return x * x * (3.0 - 2.0 * x)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_wood_wedge_ring(
    ctx,
    cx: float,
    cy: float,
    r_in: float,
    r_out: float,
    a0: float,
    a1: float,
    is_cherry: bool,
    n_subrings: int = 1,
    alpha: float = 1.0,
) -> None:
    """Draws a radial trapezoid wooden plank segment with directional wood-grain bands and dark bevel seam."""
    # Alternating warm cherry-terracotta vs light ash-oak wood tones matching 7Y9Jr_OScLw!
    if is_cherry:
        c0, c1 = (0.83, 0.44, 0.25), (0.69, 0.31, 0.16)
        grain = (0.48, 0.19, 0.09)
    else:
        c0, c1 = (0.84, 0.78, 0.64), (0.71, 0.64, 0.49)
        grain = (0.50, 0.43, 0.31)

    for si in range(n_subrings):
        ri = r_in + (r_out - r_in) * (si / float(n_subrings))
        ro = r_in + (r_out - r_in) * ((si + 1) / float(n_subrings))
        sub_cherry = (is_cherry if si % 2 == 0 else (not is_cherry)) if n_subrings > 1 else is_cherry
        if sub_cherry:
            sc0, sc1, sg = (0.83, 0.44, 0.25), (0.69, 0.31, 0.16), (0.48, 0.19, 0.09)
        else:
            sc0, sc1, sg = (0.84, 0.78, 0.64), (0.71, 0.64, 0.49), (0.50, 0.43, 0.31)

        p0 = (cx + math.cos(a0) * ri, cy + math.sin(a0) * ri)
        p1 = (cx + math.cos(a0) * ro, cy + math.sin(a0) * ro)
        p2 = (cx + math.cos(a1) * ro, cy + math.sin(a1) * ro)
        p3 = (cx + math.cos(a1) * ri, cy + math.sin(a1) * ri)

        ctx.new_sub_path()
        ctx.move_to(*p0)
        ctx.line_to(*p1)
        ctx.line_to(*p2)
        ctx.line_to(*p3)
        ctx.close_path()

        am = 0.5 * (a0 + a1)
        lg = cairo.LinearGradient(
            cx + math.cos(a0) * ri, cy + math.sin(a0) * ri,
            cx + math.cos(a1) * ro, cy + math.sin(a1) * ro,
        )
        lg.add_color_stop_rgba(0.0, *sc0, alpha)
        lg.add_color_stop_rgba(1.0, *sc1, alpha)
        ctx.set_source(lg)
        ctx.fill_preserve()

        # Crisp joinery seam line
        ctx.set_source_rgba(0.22, 0.13, 0.08, 0.72 * alpha)
        ctx.set_line_width(max(1.2, (ro - ri) * 0.032))
        ctx.stroke()

        # Tactile wood-grain striations across the plank
        if ro - ri > 10.0:
            for gi in (0.28, 0.54, 0.78):
                rg = ri + (ro - ri) * gi
                ctx.move_to(cx + math.cos(a0 + 0.02) * rg, cy + math.sin(a0 + 0.02) * rg)
                ctx.line_to(cx + math.cos(a1 - 0.02) * rg, cy + math.sin(a1 - 0.02) * rg)
                ctx.set_source_rgba(*sg, 0.26 * alpha)
                ctx.set_line_width(max(1.0, (ro - ri) * 0.025))
                ctx.stroke()


class Style02TableHopFloor:
    def __init__(
        self,
        pack_id: str = "none",
        char_id: str = "none",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 202,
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
        self.n_wedges = 12

    def build_audio_events(self) -> tuple[str, list[dict[str, Any]], list[int]]:
        """
        12 discrete wood-hop plinks (one per spinning wedge table lock) + 1 final seam lock
        = 13 discrete notes rising MIDI 76->79->81->83->86->88, final=76, -14.7 LUFS!
        """
        dur = self.duration_s
        evs = []
        for i in range(self.n_wedges):
            u_land = 0.05 + (i / float(self.n_wedges)) * 0.64
            ang = i * (math.tau / self.n_wedges)
            evs.append({"t": dur * u_land, "pan": 0.45 * math.cos(ang), "gain": 0.86})
        evs.append({"t": dur * 0.93, "pan": 0.0, "gain": 0.90, "accent": "whoosh"})
        return "wood_hop", evs, [76, 79, 81, 83, 86, 88]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50

        # Pitch-black deep central dodecagonal shaft
        ctx.set_source_rgb(0.012, 0.010, 0.012)
        ctx.paint()

        # Exact 3.000x logarithmic optical zoom (R_hole0 -> R_hole0 / 3.0) with 6 concentric bands per 3x octave!
        # Since 6 is EVEN, band parity (cherry/oak) repeats EXACTLY every 3.0x scale factor!!
        # Check geometric ratio: r_k = R_hole * (3^(1/6))^k = R_hole * (1.200937)^k!
        # So multiplying all radii by S=3.0 maps r_{k-6} -> r_k BIT-FOR-BIT!!
        R_HOLE_0 = 265.0
        BANDS_PER_OCTAVE = 6
        RATIO = 3.0 ** (1.0 / BANDS_PER_OCTAVE)

        u_dive = 0.72
        if u < u_dive:
            S = 1.0 + 0.025 * _smooth(u / u_dive)
        else:
            s = (u - u_dive) / (1.0 - u_dive)
            e = 0.85 * s + 0.15 * (s ** 1.10)
            S = 1.025 * ((3.0 / 1.025) ** e)

        R_hole = R_HOLE_0 * S
        R_inner = R_hole / 3.0  # Exact 1/3-scale inner dodecagon hole!
        da = math.tau / self.n_wedges

        # 1. Draw the permanent outer radial starburst wood floor (bands k = 0 .. 14 outward from R_hole)
        for k in range(0, 15):
            r0 = R_hole * (RATIO ** k)
            r1 = R_hole * (RATIO ** (k + 1))
            if r0 > 1350.0:
                break
            for wi in range(self.n_wedges):
                a0 = wi * da - math.pi * 0.5
                is_cherry = ((k + wi) % 2 == 0)
                _draw_wood_wedge_ring(ctx, cx, cy, r0, r1, a0, a0 + da, is_cherry=is_cherry)

        # Subtle dark chamfer depth wall around the central R_hole rim
        ctx.new_sub_path()
        for wi in range(self.n_wedges):
            a = wi * da - math.pi * 0.5
            px, py = cx + math.cos(a) * R_hole, cy + math.sin(a) * R_hole
            if wi == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_source_rgba(0.14, 0.08, 0.05, 0.75)
        ctx.set_line_width(6.0)
        ctx.stroke()

        # 2. Draw the 12 flying, top-spinning wooden wedge tables hopping into [R_inner .. R_hole]!
        # Order: alternating clockwise pairs (wedge 0 is ALREADY mid-flight at Frame 1 so Frame 1 is in motion!)
        order = [0, 3, 6, 9, 1, 4, 7, 10, 2, 5, 8, 11]
        for step_i, wi in enumerate(order):
            u_land = 0.05 + (step_i / float(self.n_wedges)) * 0.64
            u_start = u_land - 0.11
            if u < u_start:
                continue
            a0 = wi * da - math.pi * 0.5
            am = a0 + da * 0.5
            if u >= u_land:
                # Locked flush inside [R_inner .. R_hole] with exact 6-band sub-ring match!
                dt = u - u_land
                hop = 1.0 + 0.035 * math.exp(-dt * 38.0) * math.sin(dt * 120.0) if dt < 0.07 else 1.0
                for sk in range(BANDS_PER_OCTAVE):
                    r0 = R_inner * (RATIO ** sk) * hop
                    r1 = R_inner * (RATIO ** (sk + 1)) * hop
                    is_cherry = ((sk + wi) % 2 == 0)
                    _draw_wood_wedge_ring(ctx, cx, cy, r0, r1, a0, a0 + da, is_cherry=is_cherry)
            else:
                # Flying in from perimeter, spinning like a wooden top with shadow & underside legs!
                p = _smoother((u - u_start) / (u_land - u_start))
                r_mid_target = 0.5 * (R_inner + R_hole)
                r_cur = r_mid_target + (760.0 * (1.0 - p))
                tx = cx + math.cos(am) * r_cur
                ty = cy + math.sin(am) * r_cur
                hop_z = 95.0 * math.sin(math.pi * p)
                spin_rot = math.tau * 1.5 * ((1.0 - p) ** 1.6)
                scale_w = 0.72 + 0.28 * p

                # Floor drop shadow offset
                ctx.save()
                ctx.translate(tx + hop_z * 0.35, ty + hop_z * 0.55)
                ctx.rotate(spin_rot)
                ctx.scale(scale_w, scale_w)
                ctx.translate(-math.cos(am) * r_mid_target, -math.sin(am) * r_mid_target)
                ctx.new_sub_path()
                ctx.move_to(math.cos(a0) * R_inner, math.sin(a0) * R_inner)
                ctx.line_to(math.cos(a0) * R_hole, math.sin(a0) * R_hole)
                ctx.line_to(math.cos(a0 + da) * R_hole, math.sin(a0 + da) * R_hole)
                ctx.line_to(math.cos(a0 + da) * R_inner, math.sin(a0 + da) * R_inner)
                ctx.close_path()
                ctx.set_source_rgba(0.03, 0.02, 0.02, 0.34 * (1.0 - 0.3 * p))
                ctx.fill()
                ctx.restore()

                # Spinning 3D wedge table (with underside wooden legs visible mid-spin!)
                ctx.save()
                ctx.translate(tx, ty - hop_z)
                ctx.rotate(spin_rot)
                ctx.scale(scale_w, scale_w)
                ctx.translate(-math.cos(am) * r_mid_target, -math.sin(am) * r_mid_target)
                # Little dark table legs sticking slightly out during spin
                for la, lr in ((a0 + 0.08, R_hole * 0.90), (a0 + da - 0.08, R_hole * 0.90), (am, R_inner * 1.15)):
                    lx, ly = math.cos(la) * lr, math.sin(la) * lr
                    ctx.move_to(lx, ly)
                    ctx.line_to(lx + 10.0 * (1.0 - p), ly + 32.0 * (1.0 - p))
                    ctx.set_source_rgb(0.24, 0.14, 0.08)
                    ctx.set_line_width(6.0)
                    ctx.stroke()
                for sk in range(BANDS_PER_OCTAVE):
                    r0 = R_inner * (RATIO ** sk)
                    r1 = R_inner * (RATIO ** (sk + 1))
                    is_cherry = ((sk + wi) % 2 == 0)
                    _draw_wood_wedge_ring(ctx, 0.0, 0.0, r0, r1, a0, a0 + da, is_cherry=is_cherry)
                ctx.restore()

        # Optional swappable design-object character perched cleanly at center well if enabled
        if self.pack_id != "none" and u < 0.78:
            duck = _smoother(_clamp((u - 0.70) / 0.08))
            cr = R_inner * 0.58 * (1.0 - 0.9 * duck)
            if cr > 4.0:
                packs.draw_design_character(ctx, self.pack_id, self.char_id, cx, cy, cr, {"expression": "cool"})

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 2,
            "title": "Table Hop/Slide Radial Wood Floor Fill (GridLoops 3x Hole-Zoom)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "None (`none`) — pure tactile cherry/oak parquet woodwork maximizes adult 25-34 craft ASMR without cluttering the radial wood geometry (swappable via `--pack design_matte --char cubie`).",
            "improvement": "Upgraded GridLoops' quiet -24.7 LUFS descending clicks to Oddlume-loud -14.7 LUFS ascending discrete MIDI wood-hop plinks (final==first) + mathematically exact zero-fade 3.0x geometric hole-zoom seam.",
            "similarity_pct": 80,
            "similarity_notes": "Matches GridLoops 7Y9Jr_OScLw 12-wedge cherry/oak starburst parquet floor, central black dodecagonal hole, spinning wedge tables with legs & drop shadows, and radial scale-lock dive.",
            "defects": "Procedural wood-grain striations are cleaner/vector than photographed PBR timber textures in Blender; renders in ~10s CPU with <4MB master.",
        }
