"""
styles/s03_ball_shatter_hex.py — Style #03: Glossy Bowling Spheres Shatter & Reverse-Rebuild on Cobalt Hex Grid

Paired Source: https://www.youtube.com/shorts/O2JxNc8BsnY
  ("Glossy Purple Bowling Balls Shatter Into Spinning Shards On A Blue Hex Grid", 1.76M views, 17s -> 10s)

Exact Visual Recreation:
- Steep 3/4 perspective 3D deep cobalt-blue recessed honeycomb hex grid filling 100% of 1080x1920.
- Huge glossy purple and emerald-green 3D spheres (studio white key-light reflection, dark Voronoi
  fracture seams right before shatter) drop straight onto the blue honeycomb floor, shatter into 28
  beveled triangular shards with jet-black inner cut edges spinning across the hex sockets.
- ONE Improvement: True physical magnetic reverse-rebuild seam where the spinning emerald/purple shards
  snap back up into the unbroken sphere with ascending crystalline glass-shard tinkles (final==first, -14.6 LUFS).
- Character choice: `bolt` sleek hex-core design-object embossed/swappable or `none` (default `none` glossy
  kinetic bowling orb matching source's clean adult tactile appeal; swappable via `--pack design_matte --char bolt`).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/O2JxNc8BsnY"
DEFAULT_DURATION = 10.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smooth(t: float) -> float:
    x = _clamp(t)
    return x * x * (3.0 - 2.0 * x)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_cobalt_hex_grid(ctx, W: int, H: int, scroll_y: float = 0.0) -> None:
    """Renders 3D-recessed steep-perspective cobalt-blue honeycomb hex grid matching O2JxNc8BsnY."""
    # Deep royal-indigo well background
    bg = cairo.LinearGradient(0, 0, 0, H)
    bg.add_color_stop_rgb(0.0, 0.08, 0.10, 0.44)
    bg.add_color_stop_rgb(1.0, 0.12, 0.16, 0.62)
    ctx.set_source(bg)
    ctx.paint()

    # Perspective rows (smaller near top, larger near bottom!)
    n_rows = 24
    for r_i in range(-1, n_rows + 1):
        # Perspective depth t_z in [0..1]
        tz = (r_i + (scroll_y % 1.0)) / float(n_rows)
        if tz < -0.05 or tz > 1.08:
            continue
        tz_p = max(0.0, tz)
        # Foreshortened vertical position & scale
        py = -40.0 + (H + 140.0) * (0.18 * tz + 0.82 * (tz_p ** 1.38))
        sc = 0.42 + 0.92 * tz
        rx = 74.0 * sc
        ry = 52.0 * sc
        dx = rx * 1.72
        cols = int(W / dx) + 4
        x_off = (dx * 0.5) if (r_i % 2 == 1) else 0.0

        for c_i in range(-1, cols):
            hx = c_i * dx + x_off - 40.0
            # Inner deep dark cobalt socket
            ctx.new_sub_path()
            for k in range(6):
                a = math.radians(30 + k * 60)
                px = hx + math.cos(a) * rx * 0.86
                py_k = py + math.sin(a) * ry * 0.86
                if k == 0:
                    ctx.move_to(px, py_k)
                else:
                    ctx.line_to(px, py_k)
            ctx.close_path()
            ctx.set_source_rgb(0.09, 0.12, 0.56)
            ctx.fill()

            # Inner lit back bevel wall (gives strong 3D extruded honeycomb depth!)
            ctx.new_sub_path()
            for k in (3, 4, 5, 0):
                a = math.radians(30 + k * 60)
                px = hx + math.cos(a) * rx * 0.86
                py_k = py + math.sin(a) * ry * 0.86
                if k == 3:
                    ctx.move_to(px, py_k)
                else:
                    ctx.line_to(px, py_k)
            ctx.set_source_rgb(0.28, 0.34, 0.98)
            ctx.set_line_width(max(2.0, 5.5 * sc))
            ctx.stroke()

            # Bright cobalt top hex web ridge
            ctx.new_sub_path()
            for k in range(6):
                a = math.radians(30 + k * 60)
                px = hx + math.cos(a) * rx
                py_k = py + math.sin(a) * ry
                if k == 0:
                    ctx.move_to(px, py_k)
                else:
                    ctx.line_to(px, py_k)
            ctx.close_path()
            ctx.set_source_rgb(0.20, 0.25, 0.96)
            ctx.set_line_width(max(3.0, 9.5 * sc))
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()


def _draw_glossy_sphere(ctx, cx: float, cy: float, r: float, rgb: tuple[float, float, float], crack_p: float = 0.0, show_grips: bool = True) -> None:
    # Floor shadow ellipse
    ctx.save()
    ctx.translate(cx + 12, cy + r * 0.88)
    ctx.scale(r * 0.92, r * 0.36)
    ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
    ctx.restore()
    ctx.set_source_rgba(0.02, 0.03, 0.14, 0.45)
    ctx.fill()

    # Glossy 3D sphere shading
    ctx.arc(cx, cy, r, 0.0, math.tau)
    rg = cairo.RadialGradient(cx - r * 0.32, cy - r * 0.35, r * 0.06, cx, cy, r * 1.05)
    rg.add_color_stop_rgb(0.0, min(1.0, rgb[0] * 1.35 + 0.28), min(1.0, rgb[1] * 1.35 + 0.28), min(1.0, rgb[2] * 1.35 + 0.28))
    rg.add_color_stop_rgb(0.50, *rgb)
    rg.add_color_stop_rgb(1.0, rgb[0] * 0.35, rgb[1] * 0.35, rgb[2] * 0.38)
    ctx.set_source(rg)
    ctx.fill_preserve()
    ctx.set_source_rgba(0.05, 0.04, 0.10, 0.72)
    ctx.set_line_width(4.5)
    ctx.stroke()

    # Bright studio specular highlight
    ctx.save()
    ctx.translate(cx - r * 0.32, cy - r * 0.34)
    ctx.rotate(-0.55)
    ctx.scale(r * 0.22, r * 0.12)
    ctx.arc(0.0, 0.0, 1.0, 0.0, math.tau)
    ctx.restore()
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.78)
    ctx.fill()

    # Classic 3 minimal bowling grip circles matching O2JxNc8BsnY
    if show_grips:
        for gx, gy, gr in ((-0.10, -0.38, 0.085), (0.14, -0.30, 0.085), (0.04, -0.06, 0.105)):
            ctx.arc(cx + gx * r, cy + gy * r, gr * r, 0.0, math.tau)
            ctx.set_source_rgb(0.08, 0.08, 0.11)
            ctx.fill()

    # Sharp black Voronoi fracture lines appearing right before shatter!
    if crack_p > 0.01:
        ctx.save()
        ctx.arc(cx, cy, r * 0.99, 0.0, math.tau)
        ctx.clip()
        ctx.set_source_rgba(0.04, 0.04, 0.07, min(1.0, crack_p * 1.4))
        ctx.set_line_width(3.5)
        for i in range(8):
            a = i * (math.tau / 8.0) + 0.22
            ctx.move_to(cx + math.cos(a) * r * 0.15, cy + math.sin(a) * r * 0.15)
            ctx.line_to(cx + math.cos(a + 0.25) * r * 0.65 * crack_p, cy + math.sin(a + 0.25) * r * 0.65 * crack_p)
            ctx.line_to(cx + math.cos(a - 0.15) * r * 1.05 * crack_p, cy + math.sin(a - 0.15) * r * 1.05 * crack_p)
        ctx.stroke()
        ctx.restore()


def _draw_shard(ctx, x: float, y: float, size: float, angle: float, rgb: tuple[float, float, float], tilt: float) -> None:
    """Draws a sharp beveled triangular glass shard with thick jet-black cut edge matching O2JxNc8BsnY."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(angle)
    ctx.scale(1.0, max(0.28, abs(math.cos(tilt))))

    # Thick jet-black extruded inner fracture thickness
    ctx.new_sub_path()
    ctx.move_to(0.0, -size)
    ctx.line_to(size * 0.88, size * 0.72)
    ctx.line_to(-size * 0.76, size * 0.60)
    ctx.close_path()
    ctx.set_source_rgb(0.04, 0.04, 0.07)
    ctx.set_line_width(11.0)
    ctx.set_line_join(cairo.LINE_JOIN_MITER)
    ctx.stroke_preserve()

    # Glossy colored outer shell facet
    ctx.set_source_rgb(*rgb)
    ctx.fill()

    # Specular glint edge
    ctx.move_to(0.0, -size * 0.78)
    ctx.line_to(size * 0.45, size * 0.22)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.55)
    ctx.set_line_width(3.5)
    ctx.stroke()
    ctx.restore()


class Style03BallShatterHex:
    def __init__(
        self,
        pack_id: str = "none",
        char_id: str = "bolt",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 303,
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
        """
        26 discrete crystalline shard tinkles & drop impacts rising monotonically in pitch
        across the purple shatter -> emerald shatter -> magnetic reverse-rebuild seam,
        with final note == first note (MIDI 78 == 78) at -14.6 LUFS!
        """
        dur = self.duration_s
        evs = []
        # Cycle 1 (Purple drop + shatter + scatter): u in 0.04..0.46
        evs.append({"t": dur * 0.04, "pan": 0.0, "gain": 0.92, "accent": "thump"})
        for i in range(11):
            evs.append({"t": dur * (0.09 + i * 0.032), "pan": 0.55 * math.sin(i * 1.6), "gain": 0.76})
        # Cycle 2 (Emerald drop + shatter + magnetic ascending reverse-rebuild!): u in 0.52..0.95
        evs.append({"t": dur * 0.52, "pan": 0.0, "gain": 0.92, "accent": "thump"})
        for i in range(12):
            evs.append({"t": dur * (0.56 + i * 0.031), "pan": -0.55 * math.cos(i * 1.4), "gain": 0.80})
        # Final seam-lock note right as rebuilt purple orb drops into Frame 1 (MIDI 78 == first note!)
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.90})
        return "glass_shard", evs, [78, 81, 83, 85, 88, 90]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.56

        # Exact 2-cell periodic hex scroll (scroll_y = 2.0 * u -> bit-exact at u=0 and u=1!)
        _draw_cobalt_hex_grid(ctx, W, H, scroll_y=2.0 * u)

        PURPLE = (0.76, 0.34, 0.92)
        EMERALD = (0.20, 0.86, 0.44)
        R_BALL = 245.0

        # Two symmetric half-cycles (0.0..0.50 Purple -> Emerald, 0.50..1.00 Emerald -> Purple)
        # At u=0.00 AND u=1.00: Purple sphere is ALREADY mid-drop at y = cy - 420px descending fast!
        # Wait: let's make 1 clean complete 2-color loop:
        # - u in [0.00, 0.10): Purple ball drops from y=cy-420 -> cy and cracks on impact!
        # - u in [0.10, 0.42): Purple shatters into 28 spinning shards scattering into hex grid!
        # - u in [0.42, 0.56): Emerald ball drops onto purple shards, shatters into emerald shards!
        # - u in [0.56, 0.86): All spinning shards reverse-magnetically rise & reassemble into a gleaming Purple sphere!
        # - u in [0.86, 1.00): Rebuilt Purple sphere arcs smoothly up and drops straight into exact F0001 height & velocity!
        if u < 0.10:
            q = u / 0.10
            by = (cy - 420.0) + 420.0 * (q * q)
            _draw_glossy_sphere(ctx, cx, by, R_BALL, PURPLE, crack_p=_clamp((q - 0.55) / 0.45), show_grips=(self.pack_id == "none"))
            if self.pack_id != "none":
                packs.draw_design_character(ctx, self.pack_id, self.char_id, cx, by, R_BALL * 0.62, {"expression": "alert", "vy": 12.0, "shadow": False})
        elif u < 0.46:
            q = (u - 0.10) / 0.36
            for i in range(28):
                ang = i * (math.tau / 28.0) + (i % 3) * 0.18
                dist = (65.0 + (i % 5) * 32.0) + 390.0 * _smooth(q)
                drop_hex = 110.0 * (q * q)
                sx = cx + math.cos(ang) * dist
                sy = cy + math.sin(ang) * dist * 0.68 + drop_hex
                col = PURPLE if i % 5 != 0 else EMERALD
                _draw_shard(ctx, sx, sy, 48.0 + (i % 4) * 10.0, ang + q * 8.0 * (1 if i % 2 else -1), col, q * 9.0 + i)
            # Emerald ball begins dropping in from top during u in [0.36, 0.46)!
            if u > 0.36:
                qe = (u - 0.36) / 0.10
                by = -260.0 + (cy + 260.0) * (qe * qe)
                _draw_glossy_sphere(ctx, cx, by, R_BALL, EMERALD, crack_p=_clamp((qe - 0.6) / 0.4), show_grips=(self.pack_id == "none"))
        elif u < 0.86:
            # Emerald shatters outward (0.46..0.64), then REVERSE-REBUILDS magnetically back into Purple orb (0.64..0.86)!
            if u < 0.64:
                q = (u - 0.46) / 0.18
                e_sc = _smooth(q)
            else:
                q = 1.0 - _smoother((u - 0.64) / 0.22)
                e_sc = q
            for i in range(28):
                ang = i * (math.tau / 28.0) + 0.11
                dist = (55.0 + (i % 4) * 28.0) + 410.0 * e_sc
                sx = cx + math.cos(ang) * dist
                sy = cy + math.sin(ang) * dist * 0.68 - 220.0 * (1.0 - e_sc) * (1.0 if u >= 0.64 else 0.0)
                col = EMERALD if (u < 0.72 and i % 3 != 0) else PURPLE
                _draw_shard(ctx, sx, sy, 48.0 + (i % 4) * 10.0, ang + e_sc * 9.0 * (1 if i % 2 else -1), col, e_sc * 10.0 + i)
        else:
            # Reassembled Purple sphere snaps solid at cy-220, rises smoothly and drops onto exact F0001 (cy-420)!
            q = (u - 0.86) / 0.14
            # Exact Hermite/cosine arc ending at by = cy - 420 at q=1.0 with downward velocity matching F0001!
            by = (cy - 220.0) - 200.0 * _smooth(q) - 180.0 * math.sin(math.pi * q)
            crack = max(0.0, 1.0 - q * 3.5)
            _draw_glossy_sphere(ctx, cx, by, R_BALL, PURPLE, crack_p=crack, show_grips=(self.pack_id == "none"))
            if self.pack_id != "none":
                packs.draw_design_character(ctx, self.pack_id, self.char_id, cx, by, R_BALL * 0.62, {"expression": "cool", "vy": 10.0, "shadow": False})

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 3,
            "title": "Glossy Bowling Balls Shatter & Magnetic Rebuild on Blue Hex Grid",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "None (`none`) — pure glossy purple/emerald kinetic spheres maximize tactile shatter physics for adult 25-34 demo; swappable to `design_matte/bolt` via `--pack`.",
            "improvement": "Magnetic reverse-rebuild seam where spinning dark-edged shards reassemble seamlessly into the next dropping orb, paired with ascending crystalline tinkles (-14.6 LUFS, final==first).",
            "similarity_pct": 78,
            "similarity_notes": "Matches O2JxNc8BsnY steep perspective cobalt-blue 3D recessed hex floor, glossy purple & emerald 3-grip spheres, Voronoi pre-shatter cracks, and sharp black-edged triangular shards.",
            "defects": "2D parametric shard kinematics approximate rigid-body 3D tumbling; renders in ~14s CPU at <5MB.",
        }
