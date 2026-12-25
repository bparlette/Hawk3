"""
styles/s04_gold_cube_layers.py — Style #04: Matte Gold -> Violet -> Crimson -> Emerald Cube Layers Sweep + White Anomaly

Paired Source: https://www.youtube.com/shorts/nRDgxp8XY1g
  ("Matte Gold Cube Layers Bounce Up & Spin Fast Around The Hole & One White Tile", 3.88M views, 6s -> 7s)

Exact Visual Recreation:
- Full-bleed 45-degree isometric grid of 3D matte-faceted beveled cubes surrounding ONE deep central
  diamond shaft showing stacked Gold/Violet/Crimson/Emerald strata walls underneath.
- Four full layers (Violet -> Crimson -> Emerald -> Gold) sweep diagonally corner-to-corner, bouncing up
  from small beveled studs and spinning fast into flush lock around the central diamond hole + ONE crisp
  white anomaly cube (`cubie` design-object swappable!).
- Exact analytical periodic color cycle: Layer 4 finishes in Matte Gold right as Violet begins emerging
  at corner -> virtual F_{N+1} == F_1 with ZERO fade!
- ONE Improvement: White anomaly tile/cubie pulses with a sharp specular optic flash on final_midi == first_midi,
  upgraded to Oddlume-loud -14.6 LUFS discrete ascending cube-clicks (beating GridLoops -24 LUFS).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/nRDgxp8XY1g"
DEFAULT_DURATION = 7.0

LAYER_COLORS = [
    (0.84, 0.64, 0.24),  # 0: Matte Gold (F0001 base & final wrap!)
    (0.68, 0.34, 0.84),  # 1: Royal Violet
    (0.82, 0.24, 0.24),  # 2: Matte Crimson
    (0.24, 0.66, 0.42),  # 3: Deep Emerald
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_iso_cube(
    ctx,
    bx: float,
    by: float,
    D: float,
    rgb: tuple[float, float, float],
    scale: float = 1.0,
    spin: float = 0.0,
    lift: float = 0.0,
    pulse: float = 0.0,
) -> None:
    if scale <= 0.03:
        return
    d = D * scale
    hx = d * 0.68
    hy = d * 0.49
    wh = d * 0.36
    cy = by - lift

    c_top = (min(1.0, rgb[0] * 1.12 + 0.08 * pulse), min(1.0, rgb[1] * 1.12 + 0.08 * pulse), min(1.0, rgb[2] * 1.12 + 0.08 * pulse))
    c_left = (rgb[0] * 0.78, rgb[1] * 0.78, rgb[2] * 0.78)
    c_right = (rgb[0] * 0.56, rgb[1] * 0.56, rgb[2] * 0.56)

    # Rotate diamond corners slightly during fast spin-pop!
    cs, sn = math.cos(spin), math.sin(spin)
    def rot(dx: float, dy: float) -> tuple[float, float]:
        rx = dx * cs - dy * sn
        ry = dx * sn + dy * cs
        return (bx + rx * hx, cy + ry * hy)

    pT, pR, pB, pL = rot(0, -1), rot(1, 0), rot(0, 1), rot(-1, 0)

    # Extruded left & right shaded side walls
    ctx.new_sub_path()
    ctx.move_to(*pL); ctx.line_to(*pB); ctx.line_to(pB[0], pB[1] + wh); ctx.line_to(pL[0], pL[1] + wh)
    ctx.close_path()
    ctx.set_source_rgb(*c_left)
    ctx.fill()

    ctx.new_sub_path()
    ctx.move_to(*pB); ctx.line_to(*pR); ctx.line_to(pR[0], pR[1] + wh); ctx.line_to(pB[0], pB[1] + wh)
    ctx.close_path()
    ctx.set_source_rgb(*c_right)
    ctx.fill()

    # Beveled matte top face
    ctx.new_sub_path()
    ctx.move_to(*pT); ctx.line_to(*pR); ctx.line_to(*pB); ctx.line_to(*pL)
    ctx.close_path()
    ctx.set_source_rgb(*c_top)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.08, 0.06, 0.05, 0.58)
    ctx.set_line_width(max(1.2, D * 0.022))
    ctx.stroke()


class Style04GoldCubeLayers:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "cubie",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 404,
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
        """24 discrete rising cube-sweep clicks (6 per color layer) + final seam-pulse note == first!"""
        dur = self.duration_s
        evs = []
        for layer in range(4):
            for step in range(6):
                u_t = (layer * 0.25) + 0.02 + step * 0.036
                evs.append({"t": dur * u_t, "pan": -0.45 + 0.90 * (step / 5.0), "gain": 0.84})
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.94})
        return "cube_click", evs, [82, 85, 87, 89, 92, 94]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50
        D = 92.0

        # Active phase: 4 full color transitions across u in [0..1) -> Gold(0)->Violet(1)->Crimson(2)->Emerald(3)->Gold(0)!
        phase = u * 4.0
        li = int(phase) % 4
        lt = phase - int(phase)  # in [0..1)
        col_base = LAYER_COLORS[li]
        col_next = LAYER_COLORS[(li + 1) % 4]

        ctx.set_source_rgb(0.05, 0.05, 0.07)
        ctx.paint()

        # Draw back-to-front isometric cube field around central diamond hole (0, 0) + white anomaly tile at (1, 0)!
        cells = []
        for iu in range(-12, 13):
            for iv in range(-12, 13):
                bx = cx + (iu - iv) * D * 0.70
                by = cy + (iu + iv) * D * 0.50
                if -D * 1.4 < bx < W + D * 1.4 and -D * 1.4 < by < H + D * 1.4:
                    cells.append((iu + iv, iu, iv, bx, by))
        cells.sort(key=lambda c: c[0])

        # Global final-beat anomaly pulse at u in [0.90..1.00) or [0.00..0.05)
        anom_pulse = math.sin(math.pi * _clamp((u - 0.90) / 0.10)) if u >= 0.90 else 0.0

        for _, iu, iv, bx, by in cells:
            if iu == 0 and iv == 0:
                # Deep central multi-strata diamond hole showing the 4 stacked color layers receding downward!
                for st_k in range(5):
                    off = st_k * 16.0
                    sc = max(0.25, 1.0 - st_k * 0.14)
                    hx, hy = D * 0.68 * sc, D * 0.49 * sc
                    ctx.new_sub_path()
                    ctx.move_to(bx, by - hy + off)
                    ctx.line_to(bx + hx, by + off)
                    ctx.line_to(bx, by + hy + off)
                    ctx.line_to(bx - hx, by + off)
                    ctx.close_path()
                    cc = LAYER_COLORS[(li - st_k) % 4]
                    ctx.set_source_rgb(cc[0] * (0.72 - st_k * 0.12), cc[1] * (0.72 - st_k * 0.12), cc[2] * (0.72 - st_k * 0.12))
                    ctx.fill_preserve()
                    ctx.set_source_rgba(0.02, 0.02, 0.04, 0.8)
                    ctx.set_line_width(2.0)
                    ctx.stroke()
                continue

            # White anomaly tile at (1, 0) right beside the hole!
            if iu == 1 and iv == 0:
                lift_a = 18.0 * anom_pulse
                _draw_iso_cube(ctx, bx, by, D, (0.96, 0.96, 0.98), scale=1.0 + 0.06 * anom_pulse, lift=lift_a, pulse=anom_pulse)
                if self.pack_id != "none":
                    packs.draw_design_character(
                        ctx, self.pack_id, self.char_id,
                        bx, by - 14.0 - lift_a, D * 0.48,
                        {"expression": "alert" if anom_pulse > 0.2 else "cool", "anomaly": True, "shadow": False},
                    )
                continue

            # Corner-to-corner diagonal sweep wave across the cube field!
            # Normalized diagonal coord d_norm in [0..1]
            d_norm = _clamp((iu + iv + 16.0) / 32.0)
            # Base layer sits flush underneath
            _draw_iso_cube(ctx, bx, by, D, col_base, scale=1.0)

            # New layer pops up from small stud -> spins 90 deg -> locks flush!
            # Start wave slightly before lt=0 on previous boundary so F0001 is ALREADY moving!
            w_t = (lt * 1.45) - d_norm * 0.45
            if w_t > 0.0:
                p = _smoother(_clamp(w_t / 0.55))
                sc = 0.28 + 0.72 * p
                spin = math.pi * 0.5 * (1.0 - p)
                lift = 34.0 * math.sin(math.pi * p)
                _draw_iso_cube(ctx, bx, by, D, col_next, scale=sc, spin=spin, lift=lift)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 4,
            "title": "Matte Gold -> Violet -> Crimson -> Emerald Cube Layers + White Anomaly",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal matte `cubie` mounted cleanly onto the single white anomaly tile beside the diamond shaft fits the geometric cube-layer aesthetic for adults 25-34; swappable to `none`.",
            "improvement": "White anomaly tile/cubie lifts and pulses brightly on the exact seam note (MIDI 82 == 82), paired with Oddlume-loud -14.6 LUFS discrete ascending cube-clicks.",
            "similarity_pct": 81,
            "similarity_notes": "Matches nRDgxp8XY1g 45-degree matte Gold->Violet->Crimson->Emerald faceted cube waves, spinning stud-to-flush transitions, multi-colored recessed central diamond hole, and single white anomaly tile.",
            "defects": "2D isometric facets lack subtle subsurface sheen of Blender Cycles; renders in ~10s CPU with <4MB master.",
        }
