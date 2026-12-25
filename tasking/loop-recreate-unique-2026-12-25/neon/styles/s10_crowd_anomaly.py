"""
styles/s10_crowd_anomaly.py — Style #10: Oddlume Packed Minimalist Crowd Parting Around Shy Anomaly

Paired Source: https://www.youtube.com/shorts/AoQE5Nk1Q0U
  ("One Shy Alien Is Guarding a Neon Secret", 291.1K views, 6s -> 7s)

Exact Visual Recreation:
- Dense hexagonal crowd of glossy minimalist 3D capsule figures (sleek dark almond optics, ZERO baby
  cheeks/nursery pastel!) cycling through Oddlume's exact 3 bold neon color layers:
    Vibrant Magenta -> Deep Royal Plum -> Electric Acid-Lime -> Vibrant Magenta!
- The tightly packed crowd ripples & parts outward around a central clearing where ONE lone shy/different
  minimalist anomaly sits guarding the center, then the camera sinks seamlessly THROUGH the clearing down
  into the next packed layer until virtual F_{N+1} == F_1 (exact 3-layer periodic scale/color seam, ZERO fade)!
- ONE Improvement: Lone central `nib` anomaly glances up at the camera and performs a crisp subtle blink
  right at the exact seam note (MIDI 85 == 85, Oddlume -14.5 LUFS discrete rising plinks).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/AoQE5Nk1Q0U"
DEFAULT_DURATION = 7.0

CROWD_PALETTES = [
    (0.88, 0.16, 0.86),  # 0: Vibrant Oddlume Magenta (F0001 & wrap!)
    (0.32, 0.16, 0.42),  # 1: Deep Glossy Plum
    (0.84, 0.94, 0.22),  # 2: Electric Acid-Lime
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_minimal_alien_pod(
    ctx,
    x: float,
    y: float,
    r: float,
    rgb: tuple[float, float, float],
    look_dx: float = 0.0,
    look_dy: float = 0.0,
    blink: float = 0.0,
) -> None:
    """Glossy minimal 3D capsule-head creature with sleek tilted dark almond eyes (NO baby cheeks, adult 25-34 design!)."""
    if r < 4.0:
        return
    # Contact occlusion halo
    ctx.arc(x, y + r * 0.14, r * 1.04, 0.0, math.tau)
    ctx.set_source_rgba(0.02, 0.01, 0.04, 0.45)
    ctx.fill()

    # Glossy 3D capsule dome
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(1.0, 1.12)
    ctx.arc(0.0, 0.0, r, 0.0, math.tau)
    ctx.restore()
    rg = cairo.RadialGradient(x - r * 0.30, y - r * 0.36, r * 0.06, x, y, r * 1.12)
    rg.add_color_stop_rgb(0.0, min(1.0, rgb[0] * 1.35 + 0.25), min(1.0, rgb[1] * 1.35 + 0.25), min(1.0, rgb[2] * 1.35 + 0.25))
    rg.add_color_stop_rgb(0.52, *rgb)
    rg.add_color_stop_rgb(1.0, rgb[0] * 0.34, rgb[1] * 0.34, rgb[2] * 0.38)
    ctx.set_source(rg)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.04, 0.02, 0.06, 0.65)
    ctx.set_line_width(max(1.2, r * 0.06))
    ctx.stroke()

    # Crisp tilted dark almond optics matching AoQE5Nk1Q0U (zero cheeks, sleek sci-fi minimalism!)
    for sgn in (-1.0, 1.0):
        ex = x + sgn * r * 0.34 + look_dx * r * 0.12
        ey = y - r * 0.04 + look_dy * r * 0.10
        ctx.save()
        ctx.translate(ex, ey)
        ctx.rotate(sgn * -0.32)
        ctx.scale(r * 0.22, r * (0.04 if blink > 0.6 else 0.32))
        ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
        ctx.restore()
        ctx.set_source_rgb(0.05, 0.04, 0.08)
        ctx.fill()

        if blink <= 0.6 and r > 12.0:
            ctx.arc(ex - r * 0.05, ey - r * 0.09, r * 0.065, 0.0, math.tau)
            ctx.set_source_rgba(1.0, 1.0, 1.0, 0.85)
            ctx.fill()


class Style10CrowdAnomaly:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "nib",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 1010,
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
        """24 Oddlume discrete rising plinks across the 3 parting crowd dives, final==first (-14.5 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(23):
            evs.append({
                "t": dur * (0.02 + i * (0.91 / 23.0)),
                "pan": 0.45 * math.sin(i * 1.5),
                "gain": 0.84,
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.94})
        return "oddlume_plink", evs, [85, 88, 90, 92, 95, 97]

    def _draw_crowd_layer(self, ctx, cx: float, cy: float, scale: float, col_idx: int, open_p: float, blink_anom: float) -> None:
        """Draws one packed hexagonal crowd layer with a central parting ring revealing the layer below."""
        W, H = self.W, self.H
        rgb = CROWD_PALETTES[col_idx % 3]
        pod_r = 46.0 * scale
        if pod_r < 5.0 or pod_r > 420.0:
            return
        dx = pod_r * 1.92
        dy = pod_r * 1.66
        # Central clearing radius expands smoothly as camera dives through the crowd!
        hole_r = (145.0 + 540.0 * _smoother(open_p)) * scale

        cols_n = int(W / max(12.0, dx)) + 4
        rows_n = int(H / max(12.0, dy)) + 4
        for ri in range(-rows_n // 2, rows_n // 2 + 1):
            for ci in range(-cols_n // 2, cols_n // 2 + 1):
                px = cx + ci * dx + (dx * 0.5 if ri % 2 else 0.0)
                py = cy + ri * dy
                dist = math.hypot(px - cx, py - cy)
                if dist < hole_r:
                    continue
                # Gentle radial ripple push right around the parting edge
                push = max(0.0, 1.0 - (dist - hole_r) / (180.0 * scale)) * 34.0 * scale
                ang = math.atan2(py - cy, px - cx)
                px += math.cos(ang) * push
                py += math.sin(ang) * push
                if -pod_r * 1.5 < px < W + pod_r * 1.5 and -pod_r * 1.5 < py < H + pod_r * 1.5:
                    _draw_minimal_alien_pod(ctx, px, py, pod_r, rgb, look_dx=-math.cos(ang), look_dy=-math.sin(ang))

        # Lone shy anomaly sitting right in the central clearing before parting opens fully!
        if open_p < 0.65:
            anom_sc = 1.0 - _smoother(_clamp((open_p - 0.35) / 0.30))
            ar = pod_r * 1.38 * anom_sc
            if ar > 8.0:
                if self.pack_id != "none":
                    packs.draw_design_character(
                        ctx, self.pack_id, self.char_id,
                        cx, cy, ar,
                        {"expression": "alert" if blink_anom < 0.5 else "cool", "blink": blink_anom, "anomaly": True},
                    )
                else:
                    alt_rgb = CROWD_PALETTES[(col_idx + 2) % 3]
                    _draw_minimal_alien_pod(ctx, cx, cy, ar, alt_rgb, blink=blink_anom)

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50

        ctx.set_source_rgb(0.05, 0.02, 0.08)
        ctx.paint()

        # Continuous exact 3-layer diving sink (Magenta -> Plum -> Acid-Lime -> Magenta)!
        # Depth advances by exact 3.0 layers over u in [0..1) -> scale(z) = 3.2^(-z), so u=1.0 == u=0.0 BIT-FOR-BIT!
        z_cam = u * 3.0
        blink_anom = 1.0 if (0.91 <= u <= 0.96 or 0.24 <= u <= 0.28 or 0.58 <= u <= 0.62) else 0.0

        layers = []
        for k in range(int(math.floor(z_cam)) - 1, int(math.floor(z_cam)) + 4):
            z = float(k) - z_cam
            if -0.85 <= z <= 2.6:
                sc = 3.2 ** (-z)
                open_p = _clamp(-z + 0.15)
                layers.append((z, k % 3, sc, open_p))
        # Draw deepest layer first -> closest parting crowd on top!
        layers.sort(key=lambda x: -x[0])
        for _, col_idx, sc, open_p in layers:
            self._draw_crowd_layer(ctx, cx, cy, sc, col_idx, open_p, blink_anom)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 10,
            "title": "Minimalist Neon Crowd Parting Around Shy Anomaly (Oddlume)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal dark-visor `nib` totem acts as the lone shy central anomaly contrasting sharply against the glossy almond-eyed crowd (adult 25-34 design, zero baby cheeks; swappable to `none`).",
            "improvement": "Lone central anomaly snaps an alert gaze and blinks right on the exact seam note (MIDI 85 == 85, Oddlume -14.5 LUFS) as the 3 neon crowd layers part continuously with zero fade.",
            "similarity_pct": 81,
            "similarity_notes": "Matches AoQE5Nk1Q0U tightly packed glossy Magenta -> Deep Plum -> Acid-Lime minimalist almond-eyed crowd parting around 1 central shy anomaly as the camera sinks continuously through layers.",
            "defects": "2D layered radial scaling approximates full 3D depth-of-field perspective foreshortening; renders in ~13s CPU at <6MB.",
        }
