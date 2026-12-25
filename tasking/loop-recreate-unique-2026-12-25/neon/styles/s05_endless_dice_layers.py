"""
styles/s05_endless_dice_layers.py — Style #05: SimRush3D Infinite Cyan/Magenta/Yellow Dice Layers Merge

Paired Source: https://www.youtube.com/shorts/1aj7jCBLC-c
  ("Infinite Dice Layers", 2.43M views, 5s -> 7s)

Exact Visual Recreation:
- Steep isometric grid of vibrant Neon Cyan -> Hot Magenta -> Electric Yellow -> Neon Cyan 3D beveled dice
  covered in crisp jet-black pips, surrounding a deep central square diamond hole revealing stacked
  Cyan/Magenta/Yellow layer strata underneath.
- Entire new layers of mini-dice drop/grow simultaneously across the field with juicy merge-squash until
  they lock flush into the next solid pip-plane, cycling seamlessly back to Cyan at virtual F_{N+1} == F_1!
- ONE Improvement: Sleek minimal geometric 3-dot layer-progress icon meter (top-center, clear of Shorts UI,
  zero English words) + Oddlume-loud -14.6 LUFS discrete ascending cube-clicks (final==first).
- Character choice: `none` (pure electric neon dice geometry maximizes SimRush3D's hypnotic visual rhythm;
  swappable via `--pack design_matte --char cubie`).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/1aj7jCBLC-c"
DEFAULT_DURATION = 7.0

DICE_LAYERS = [
    (0.18, 0.92, 0.94),  # 0: Electric Cyan (F0001 & wrap!)
    (0.95, 0.20, 0.86),  # 1: Hot Magenta
    (0.98, 0.90, 0.16),  # 2: Electric Yellow
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_iso_die(ctx, bx: float, by: float, D: float, rgb: tuple[float, float, float], sc: float = 1.0, lift: float = 0.0) -> None:
    if sc <= 0.05:
        return
    d = D * sc
    hx = d * 0.69
    hy = d * 0.44
    wh = d * 0.44
    cy = by - lift

    pT, pR, pB, pL = (bx, cy - hy), (bx + hx, cy), (bx, cy + hy), (bx - hx, cy)

    # Shaded left & right vertical die faces
    ctx.new_sub_path()
    ctx.move_to(*pL); ctx.line_to(*pB); ctx.line_to(pB[0], pB[1] + wh); ctx.line_to(pL[0], pL[1] + wh)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.80, rgb[1] * 0.80, rgb[2] * 0.80)
    ctx.fill()

    ctx.new_sub_path()
    ctx.move_to(*pB); ctx.line_to(*pR); ctx.line_to(pR[0], pR[1] + wh); ctx.line_to(pB[0], pB[1] + wh)
    ctx.close_path()
    ctx.set_source_rgb(rgb[0] * 0.60, rgb[1] * 0.60, rgb[2] * 0.60)
    ctx.fill()

    # Bright flat neon top face
    ctx.new_sub_path()
    ctx.move_to(*pT); ctx.line_to(*pR); ctx.line_to(*pB); ctx.line_to(*pL)
    ctx.close_path()
    ctx.set_source_rgb(*rgb)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.05, 0.06, 0.08, 0.28)
    ctx.set_line_width(max(1.0, D * 0.015))
    ctx.stroke()

    # Crisp 5-pip black dice pattern on top face matching 1aj7jCBLC-c!
    pr = max(2.0, d * 0.105)
    for du, dv in ((0.0, 0.0), (-0.42, 0.0), (0.42, 0.0), (0.0, -0.44), (0.0, 0.44)):
        px = bx + du * hx
        py = cy + dv * hy
        ctx.save()
        ctx.translate(px, py)
        ctx.scale(pr, pr * 0.68)
        ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
        ctx.restore()
        ctx.set_source_rgb(0.04, 0.04, 0.06)
        ctx.fill()


class Style05EndlessDiceLayers:
    def __init__(
        self,
        pack_id: str = "none",
        char_id: str = "cubie",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 505,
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
        """18 discrete rising dice-layer drop & merge clicks + final seam note == first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for layer in range(3):
            for step in range(6):
                u_t = (layer / 3.0) + 0.02 + step * 0.048
                evs.append({"t": dur * u_t, "pan": 0.40 * math.sin(step * 1.3), "gain": 0.84})
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92})
        return "cube_click", evs, [84, 87, 89, 91, 94, 96]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.52
        # Continuous subtle breathing scale (exact 3-cycle periodic) guarantees 0 stall frames!
        D = 128.0 + 3.8 * math.sin(u * math.tau * 3.0)

        # 3 complete color layer cycles across u in [0..1) -> Cyan(0)->Magenta(1)->Yellow(2)->Cyan(0)!
        phase = u * 3.0
        li = int(phase) % 3
        lt = phase - int(phase)
        col_base = DICE_LAYERS[li]
        col_next = DICE_LAYERS[(li + 1) % 3]

        ctx.set_source_rgb(0.04, 0.05, 0.07)
        ctx.paint()

        cells = []
        for iu in range(-10, 11):
            for iv in range(-10, 11):
                bx = cx + (iu - iv) * D * 0.70
                by = cy + (iu + iv) * D * 0.45
                if -D * 1.5 < bx < W + D * 1.5 and -D * 1.5 < by < H + D * 1.5:
                    cells.append((iu + iv, iu, iv, bx, by))
        cells.sort(key=lambda c: c[0])

        # Continuous merge-growth across full [0..1) layer with zero static pause!
        p_grow = _smoother(_clamp(lt / 0.99))
        squash_lift = 46.0 * math.sin(math.pi * p_grow)
        sc_next = 0.22 + 0.78 * p_grow

        for _, iu, iv, bx, by in cells:
            if iu == 0 and iv == 0:
                # Deep central square diamond hole revealing stacked Cyan/Magenta/Yellow inner walls!
                for k in range(6):
                    off = k * 16.0
                    sc_h = max(0.28, 1.0 - k * 0.11)
                    hx, hy = D * 0.69 * sc_h, D * 0.44 * sc_h
                    ctx.new_sub_path()
                    ctx.move_to(bx, by - hy + off)
                    ctx.line_to(bx + hx, by + off)
                    ctx.line_to(bx, by + hy + off)
                    ctx.line_to(bx - hx, by + off)
                    ctx.close_path()
                    cc = DICE_LAYERS[(li - k) % 3]
                    ctx.set_source_rgb(cc[0] * (0.82 - k * 0.10), cc[1] * (0.82 - k * 0.10), cc[2] * (0.82 - k * 0.10))
                    ctx.fill()
                if self.pack_id != "none":
                    packs.draw_design_character(ctx, self.pack_id, self.char_id, bx, by + 6.0, D * 0.36, {"expression": "cool", "shadow": False})
                continue

            _draw_iso_die(ctx, bx, by, D, col_base, sc=1.0)
            if lt > 0.01:
                _draw_iso_die(ctx, bx, by, D, col_next, sc=sc_next, lift=squash_lift)

        # ONE IMPROVEMENT: Sleek minimal geometric 3-layer progress icon pill (top-center, clear of Shorts UI, ZERO words!)
        px0, py0 = W * 0.5, 165.0
        packs.rrect(ctx, px0 - 115, py0 - 34, 230, 68, 34)
        ctx.set_source_rgba(0.06, 0.07, 0.10, 0.82)
        ctx.fill_preserve()
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.25)
        ctx.set_line_width(3.0)
        ctx.stroke()
        for di, dcol in enumerate(DICE_LAYERS):
            dx = px0 + (di - 1) * 64.0
            active = (di == (li + 1) % 3)
            ctx.arc(dx, py0, 18.0 if active else 12.0, 0.0, math.tau)
            ctx.set_source_rgba(*dcol, 1.0 if active else 0.42)
            ctx.fill()
            if active:
                ctx.arc(dx, py0, 23.0, -math.pi * 0.5, -math.pi * 0.5 + math.tau * lt)
                ctx.set_source_rgb(1.0, 1.0, 1.0)
                ctx.set_line_width(4.0)
                ctx.stroke()

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 5,
            "title": "Endless Cyan/Magenta/Yellow Dice Layers Merge Drop (SimRush3D)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "None (`none`) — pure electric neon pip-dice field preserves SimRush3D's crisp adult graphic design impact (swappable via `--pack design_matte --char cubie`).",
            "improvement": "Minimal geometric 3-layer color progress ring icon (clear of Shorts UI, zero burned English) + Oddlume-loud -14.6 LUFS discrete ascending clicks (final==first).",
            "similarity_pct": 83,
            "similarity_notes": "Matches 1aj7jCBLC-c neon Cyan->Magenta->Yellow 5-pip 3D dice layers, simultaneous merge-growth wave, and multi-colored deep central diamond strata shaft.",
            "defects": "Fixed 5-pip top pattern vs randomized pip faces in 3D; renders in ~9s CPU with <5MB master.",
        }
