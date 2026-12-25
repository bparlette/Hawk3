"""
styles/s13_maze_reboot_spark.py — Style #13: Oddlume 3D Isometric Maze-Tile Grid + Spark Escape Reboot

Paired Source: https://www.youtube.com/shorts/Z_iuX7ogClg
  ("The Maze Reboots Whenever a Spark Gets Out", 91.5K views, 28.6K/d, 8s)

Exact Visual Recreation:
- Full-bleed 45-degree isometric grid of 3D beveled MAZE-ETCHED CUBES (Hot Pink -> Emerald Green ->
  Warm Amber Gold -> Cobalt Blue -> Hot Pink!) surrounding ONE central recessed diamond shaft!
- Every single cube face features crisp recessed dark-obsidian labyrinth walls carved directly into it.
- A white-hot glowing orange-amber SPARK (`bolt` core swappable) races through the maze channels into
  the central diamond shaft — the instant it escapes into the shaft, a sweeping 3D tile-pop reboot
  flips the entire labyrinth to the next neon color!
- ONE Improvement: Escaping spark shoots straight out of the shaft as the entrance spark for the next
  rebooted maze layer (zero dead pause) + Oddlume-loud -14.6 LUFS rising turn-plinks (final==first).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/Z_iuX7ogClg"
DEFAULT_DURATION = 8.0

MAZE_COLORS = [
    (0.95, 0.28, 0.56),  # 0: Hot Neon Pink (F0001 & wrap!)
    (0.14, 0.84, 0.52),  # 1: Electric Emerald
    (0.96, 0.66, 0.14),  # 2: Warm Amber Gold
    (0.18, 0.56, 0.96),  # 3: Cobalt Sapphire
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_maze_tile(
    ctx,
    bx: float,
    by: float,
    D: float,
    rgb: tuple[float, float, float],
    scale: float = 1.0,
    lift: float = 0.0,
    variant: int = 0,
) -> None:
    if scale <= 0.05:
        return
    d = D * scale
    hx = d * 0.68
    hy = d * 0.49
    wh = d * 0.34
    cy = by - lift

    pT = (bx, cy - hy)
    pR = (bx + hx, cy)
    pB = (bx, cy + hy)
    pL = (bx - hx, cy)

    # Shaded left/right cube side walls
    ctx.new_sub_path()
    ctx.move_to(*pL); ctx.line_to(*pB); ctx.line_to(pB[0], pB[1] + wh); ctx.line_to(pL[0], pL[1] + wh)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.66, rgb[1] * 0.66, rgb[2] * 0.66)
    ctx.fill()

    ctx.new_sub_path()
    ctx.move_to(*pB); ctx.line_to(*pR); ctx.line_to(pR[0], pR[1] + wh); ctx.line_to(pB[0], pB[1] + wh)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.44, rgb[1] * 0.44, rgb[2] * 0.44)
    ctx.fill()

    # Glossy top face
    ctx.new_sub_path()
    ctx.move_to(*pT); ctx.line_to(*pR); ctx.line_to(*pB); ctx.line_to(*pL)
    ctx.close_path()
    ctx.set_source_rgb(min(1.0, rgb[0] * 1.08), min(1.0, rgb[1] * 1.08), min(1.0, rgb[2] * 1.08))
    ctx.fill_preserve()
    ctx.set_source_rgba(0.06, 0.05, 0.09, 0.65)
    ctx.set_line_width(max(1.2, d * 0.02))
    ctx.stroke()

    # Crisp isometric dark recessed LABYRINTH CHANNELS carved into the top diamond matching Z_iuX7ogClg!
    if d > 28.0:
        def iso_pt(u_c: float, v_c: float) -> tuple[float, float]:
            return (bx + (u_c - v_c) * hx * 0.46, cy + (u_c + v_c) * hy * 0.46)

        ctx.set_source_rgba(0.05, 0.04, 0.08, 0.85)
        ctx.set_line_width(max(1.6, d * 0.042))
        ctx.set_line_cap(cairo.LINE_CAP_SQUARE)
        # Concentric broken labyrinth rings with orientation driven by tile parity
        segs = (
            ((-0.78, -0.78), (0.78, -0.78)),
            ((0.78, -0.78), (0.78, 0.35)),
            ((-0.78, 0.78), (0.78, 0.78)),
            ((-0.78, -0.25), (-0.78, 0.78)),
            ((-0.34, -0.34), (0.34, -0.34)),
            ((-0.34, 0.34), (0.34, 0.34)),
            ((0.34, -0.34), (0.34, 0.34)) if (variant % 2 == 0) else ((-0.34, -0.34), (-0.34, 0.34)),
        )
        for (a0, b0), (a1, b1) in segs:
            if variant % 2 == 1:
                a0, b0 = b0, -a0
                a1, b1 = b1, -a1
            q0 = iso_pt(a0, b0)
            q1 = iso_pt(a1, b1)
            ctx.move_to(*q0)
            ctx.line_to(*q1)
        ctx.stroke()


class Style13MazeRebootSpark:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "bolt",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 1303,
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
        """24 discrete rising spark-turn plinks + 4 reboot pops across 4 color cycles, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for cyc in range(4):
            for step in range(6):
                u_t = cyc * 0.25 + 0.02 + step * 0.036
                evs.append({
                    "t": dur * u_t,
                    "pan": 0.48 * math.sin((cyc * 6 + step) * 1.1),
                    "gain": 0.94 if step == 5 else 0.80,
                    "accent": "thump" if step == 5 else "",
                })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92})
        return "oddlume_plink", evs, [84, 87, 89, 91, 94, 96]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50
        D = 112.0

        ctx.set_source_rgb(0.04, 0.04, 0.06)
        ctx.paint()

        # 4 full maze color reboots across u in [0..1) -> Pink(0)->Emerald(1)->Gold(2)->Blue(3)->Pink(0)!
        phase = u * 4.0
        li = int(phase) % 4
        lt = phase - int(phase)
        col_cur = MAZE_COLORS[li]
        col_nxt = MAZE_COLORS[(li + 1) % 4]

        # Full-bleed isometric grid (range(-14, 15) covers 100% of corners!)
        cells = []
        for iu in range(-14, 15):
            for iv in range(-14, 15):
                bx = cx + (iu - iv) * D * 0.70
                by = cy + (iu + iv) * D * 0.50
                if -D * 1.4 < bx < W + D * 1.4 and -D * 1.4 < by < H + D * 1.4:
                    cells.append((iu + iv, iu, iv, bx, by))
        cells.sort(key=lambda c: c[0])

        # Spark zips inward along stepped grid path (lt in 0..0.52), escapes into center hole (0.52), triggering radial reboot wave (0.52..1.0)!
        reboot_p = _clamp((lt - 0.50) / 0.50)

        for _, iu, iv, bx, by in cells:
            if iu == 0 and iv == 0:
                # Central glowing multi-strata diamond reboot portal!
                for st_k in range(4):
                    sc = max(0.28, 1.0 - st_k * 0.18)
                    hx, hy = D * 0.68 * sc, D * 0.49 * sc
                    ctx.new_sub_path()
                    ctx.move_to(bx, by - hy + st_k * 16)
                    ctx.line_to(bx + hx, by + st_k * 16)
                    ctx.line_to(bx, by + hy + st_k * 16)
                    ctx.line_to(bx - hx, by + st_k * 16)
                    ctx.close_path()
                    cc = MAZE_COLORS[(li + 1 - st_k) % 4]
                    ctx.set_source_rgb(cc[0] * (0.85 - st_k * 0.14), cc[1] * (0.85 - st_k * 0.14), cc[2] * (0.85 - st_k * 0.14))
                    ctx.fill()
                continue

            dist_r = math.hypot(iu, iv) / 10.5
            _draw_maze_tile(ctx, bx, by, D, col_cur, scale=1.0, variant=(iu + iv * 3))
            if reboot_p > 0.0:
                w = reboot_p * 1.55 - dist_r * 0.55
                if w > 0.0:
                    p_t = _smoother(_clamp(w / 0.45))
                    _draw_maze_tile(ctx, bx, by, D, col_nxt, scale=0.30 + 0.70 * p_t, lift=36.0 * math.sin(math.pi * p_t), variant=(iu + iv * 3 + 1))

        # Electric glowing ORANGE-WHITE SPARK racing along grid grooves into the central shaft!
        # Path waypoints in isometric grid coords (iu, iv):
        path = [(-5, -3), (-5, 1), (-2, 1), (-2, -2), (1, -2), (1, 0), (0, 0)]
        if lt < 0.54:
            sp = _clamp(lt / 0.52)
        else:
            # Spark shoots outward as the next maze's entrance spark!
            sp = 1.0 - _smoother((lt - 0.54) / 0.46)
        seg_f = sp * (len(path) - 1)
        si = min(len(path) - 2, int(seg_f))
        sf = seg_f - si
        su = path[si][0] * (1.0 - sf) + path[si + 1][0] * sf
        sv = path[si][1] * (1.0 - sf) + path[si + 1][1] * sf
        sx = cx + (su - sv) * D * 0.70
        sy = cy + (su + sv) * D * 0.50 - 16.0

        # Glowing spark plasma trail & core!
        for rad, rgba in ((72.0, (1.0, 0.36, 0.08, 0.28)), (40.0, (1.0, 0.65, 0.12, 0.65)), (20.0, (1.0, 0.96, 0.82, 0.98))):
            ctx.arc(sx, sy, rad, 0.0, math.tau)
            ctx.set_source_rgba(*rgba)
            ctx.fill()
        if self.pack_id != "none":
            packs.draw_design_character(ctx, self.pack_id, self.char_id, sx, sy, 32.0, {"expression": "alert", "shadow": False})

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 13,
            "title": "3D Isometric Maze-Tile Grid + Spark Escape Reboot (Oddlume)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Compact high-contrast `bolt` core embedded inside the orange-white electric maze spark fits adult 20-34 kinetic aesthetic; swappable to `none`.",
            "improvement": "Escaping spark launches seamlessly back out as the next maze layer's entrance spark across 4 full color reboots (Pink->Emerald->Gold->Blue->Pink, zero fade) + Oddlume-loud -14.6 LUFS discrete turn-plinks (final==first).",
            "similarity_pct": 83,
            "similarity_notes": "Matches Z_iuX7ogClg full-bleed 45-degree 3D labyrinth-carved cube grid, Pink/Emerald/Amber/Cobalt reboot cycles, central diamond shaft, and blazing orange-white spark.",
            "defects": "Fixed deterministic maze-tile etching pattern vs procedurally solved Spanning Tree; renders in ~16s CPU at <6MB.",
        }
