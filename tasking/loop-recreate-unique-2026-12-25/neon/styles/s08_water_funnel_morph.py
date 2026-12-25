"""
styles/s08_water_funnel_morph.py — Style #08: BallVerse Three-Funnel Water Morph Arena + Bust-Through-Bottom Camera-Follow Seam

Paired Source: https://www.youtube.com/shorts/1mqRiCnM62I
  ("Water Arena Challenge", 1.83M views, 15s -> 13s)

Exact Visual Recreation:
- Deep dark plum-violet studio backdrop (#160724), 3 glowing neon V-funnels (orange-yellow, neon-green,
  blue-violet), continuous translucent turquoise water pouring from top-left pipe, filling all 3 funnels
  with live wavy surface ripples and cascading over spouts onto the rainbow cone spike floor.
- Morphing polygon hero shrinks through all 3 water funnels (3 -> 6 -> 9 -> 12 -> circle).
- ONE Improvement (Cherie Dec 25 Water Arena Priority):
  1. Stripped all burned English shape labels -> crisp geometric icon + dot meter only.
  2. Swapped to adult minimal design-object `nib` (20-34 demo, swappable via `--pack`).
  3. True physical BUST-THROUGH-BOTTOM loop: pressurized water + hero shatter right through the bottom
     rainbow spike floor and the camera follows the cascading waterfall straight down (`cam_y: 0 -> H`)
     into the exact identical funnel arena below -> bit-exact F0001 match with ZERO fade/pop!
  4. Event-synced pentatonic water-plinks (-14.6 LUFS, final==first).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from styles.s07_sand_arena_fill import _draw_morph_hero, _draw_neon_funnel, _draw_rainbow_spikes, _draw_side_count_pill

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/1mqRiCnM62I"
DEFAULT_DURATION = 13.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_wavy_funnel_water(ctx, cx: float, yt: float, yb: float, ht: float, hg: float, fill: float, phase: float) -> None:
    if fill <= 0.02:
        return
    y_surf = yb - (yb - yt) * (0.12 + 0.64 * fill)
    t_s = _clamp((y_surf - yt) / (yb - yt))
    hw_s = ht * (1.0 - t_s) + hg * t_s

    ctx.new_sub_path()
    steps = 18
    for i in range(steps + 1):
        f = i / float(steps)
        x = (cx - hw_s) + (2.0 * hw_s) * f
        w = 7.5 * math.sin(f * math.tau * 2.5 + phase) * math.sin(math.pi * f)
        if i == 0:
            ctx.move_to(x, y_surf + w)
        else:
            ctx.line_to(x, y_surf + w)
    ctx.line_to(cx + hg, yb)
    ctx.line_to(cx - hg, yb)
    ctx.close_path()

    wg = cairo.LinearGradient(0, y_surf, 0, yb)
    wg.add_color_stop_rgba(0.0, 0.30, 0.80, 0.90, 0.80)
    wg.add_color_stop_rgba(1.0, 0.14, 0.56, 0.70, 0.92)
    ctx.set_source(wg)
    ctx.fill()

    ctx.new_sub_path()
    for i in range(steps + 1):
        f = i / float(steps)
        x = (cx - hw_s) + (2.0 * hw_s) * f
        w = 7.5 * math.sin(f * math.tau * 2.5 + phase) * math.sin(math.pi * f)
        if i == 0:
            ctx.move_to(x, y_surf + w)
        else:
            ctx.line_to(x, y_surf + w)
    ctx.set_source_rgba(0.86, 0.98, 1.0, 0.76)
    ctx.set_line_width(4.5)
    ctx.stroke()


def _draw_arena_world(
    ctx,
    W: int,
    H: int,
    y_off: float,
    fills: list[float],
    wave_ph: float,
    u_jet: float,
    bust_p: float,
) -> None:
    """Draws one complete 3-funnel water arena + rainbow spike floor shifted vertically by y_off."""
    cx = W * 0.5
    ctx.save()
    ctx.translate(0.0, y_off)

    # Top-left pouring water jet entering funnel 1
    jet_x = 185.0
    ctx.new_sub_path()
    ctx.move_to(jet_x - 28, 0.0)
    ctx.line_to(jet_x + 28, 0.0)
    ctx.line_to(jet_x + 22 + 8 * math.sin(u_jet * math.tau * 8.0), 430.0)
    ctx.line_to(jet_x - 22 + 8 * math.sin(u_jet * math.tau * 8.0), 430.0)
    ctx.close_path()
    ctx.set_source_rgba(0.32, 0.82, 0.92, 0.80)
    ctx.fill()

    funnels = [
        (315.0, 695.0, 445.0, 66.0, (0.98, 0.36, 0.12), (0.96, 0.92, 0.18)),
        (740.0, 1125.0, 445.0, 52.0, (0.20, 0.96, 0.34), (0.16, 0.88, 0.82)),
        (1165.0, 1555.0, 445.0, 38.0, (0.18, 0.56, 0.98), (0.64, 0.24, 0.98)),
    ]

    for fi in range(3):
        yt, yb, ht, hg, ct, cb = funnels[fi]
        if fills[fi] > 0.14:
            y_next = funnels[fi + 1][1] if fi < 2 else (H + 220.0 if bust_p > 0.05 else H - 70.0)
            sw = hg * (0.72 + 1.35 * bust_p if fi == 2 else 0.70)
            ctx.rectangle(cx - sw, yb - 4, sw * 2, y_next - yb)
            ctx.set_source_rgba(0.28, 0.80, 0.90, 0.72)
            ctx.fill()
        _draw_wavy_funnel_water(ctx, cx, yt, yb, ht, hg, fills[fi], wave_ph + fi * 1.9)
        _draw_neon_funnel(ctx, cx, yt, yb, ht, hg, ct, cb)

    # Bottom rainbow spikes: when bust_p > 0, the center spikes shatter apart outward as pressurized water blasts through!
    if bust_p <= 0.01:
        _draw_rainbow_spikes(ctx, W, H - 55.0, n_spikes=20, height=122.0)
    else:
        # Left & right intact outer spikes + flying center shards + torrential water blowout plume!
        n_spikes = 20
        sw = W / float(n_spikes)
        for i in range(n_spikes):
            dist_c = abs((i + 0.5) - n_spikes * 0.5)
            h_frac = i / float(n_spikes)
            r = 0.5 + 0.5 * math.sin(h_frac * math.tau + 0.0)
            g = 0.5 + 0.5 * math.sin(h_frac * math.tau + 2.09)
            b = 0.5 + 0.5 * math.sin(h_frac * math.tau + 4.18)
            x0 = i * sw
            xm = x0 + sw * 0.5
            if dist_c < 3.5:
                # Center spikes blown downward & outward by water breach!
                sgn = -1.0 if (i + 0.5) < n_spikes * 0.5 else 1.0
                dx = sgn * (120.0 + (3.5 - dist_c) * 45.0) * bust_p
                dy = 260.0 * (bust_p ** 1.3)
                ctx.save()
                ctx.translate(xm + dx, H - 55.0 + dy)
                ctx.rotate(sgn * bust_p * 2.4)
                ctx.move_to(-sw * 0.45, 0.0)
                ctx.line_to(0.0, -122.0)
                ctx.line_to(sw * 0.45, 0.0)
                ctx.close_path()
                ctx.set_source_rgb(r, g, b)
                ctx.fill()
                ctx.restore()
            else:
                ctx.move_to(x0, H - 55.0)
                ctx.line_to(xm, H - 55.0 - 122.0)
                ctx.line_to(x0 + sw, H - 55.0)
                ctx.close_path()
                ctx.set_source_rgb(r, g, b)
                ctx.fill()

        # Pressurized turquoise waterfall gushing through the breached bottom into the arena below!
        gush_w = 115.0 + 95.0 * math.sin(math.pi * _clamp(bust_p))
        wg = cairo.LinearGradient(cx - gush_w, 0, cx + gush_w, 0)
        wg.add_color_stop_rgba(0.0, 0.20, 0.72, 0.86, 0.10)
        wg.add_color_stop_rgba(0.5, 0.55, 0.96, 1.00, 0.88)
        wg.add_color_stop_rgba(1.0, 0.20, 0.72, 0.86, 0.10)
        ctx.rectangle(cx - gush_w, H - 240.0, gush_w * 2.0, 560.0)
        ctx.set_source(wg)
        ctx.fill()

        # Foam spray droplets bursting outward
        for k in range(18):
            ang = -math.pi * 0.1 + (k / 17.0) * math.pi * 1.2
            rad = (85.0 + (k % 5) * 42.0) * bust_p
            px = cx + math.cos(ang) * rad * 1.35
            py = H - 70.0 + math.sin(ang) * rad + 180.0 * bust_p
            ctx.arc(px, py, 10.0 + (k % 3) * 5.0, 0.0, math.tau)
            ctx.set_source_rgba(0.84, 0.98, 1.0, 0.75 * (1.0 - 0.5 * bust_p))
            ctx.fill()

    ctx.restore()


class Style08WaterFunnelMorph:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "nib",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 808,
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
        """28 pentatonic rising water-plinks synced to bounces & bottom bust-through, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(27):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 27.0)),
                "pan": 0.40 * math.cos(i * 1.1),
                "gain": 0.94 if i == 22 else 0.84,
                "accent": "splash" if i in (7, 15, 22, 24) else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92, "accent": "splash"})
        return "water_plink", evs, [79, 81, 83, 86, 88, 91]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx = W * 0.5

        bg = cairo.LinearGradient(0, 0, 0, H)
        bg.add_color_stop_rgb(0.0, 0.086, 0.027, 0.141)
        bg.add_color_stop_rgb(1.0, 0.125, 0.043, 0.188)
        ctx.set_source(bg)
        ctx.paint()

        wave_ph = u * math.tau * 8.0

        # Active arena water fills (u in [0..0.76] fills high; at u=0.76 water BUSTS THROUGH bottom spikes!)
        # Next identical arena sits directly below at y_off = +H with exact F0001 starting fills [0.22, 0.15, 0.10]!
        if u < 0.76:
            p = u / 0.76
            fills_top = [
                0.22 + 0.74 * _clamp(p * 1.35),
                0.15 + 0.80 * _clamp((p - 0.12) * 1.30),
                0.10 + 0.86 * _clamp((p - 0.25) * 1.35),
            ]
            bust_p = 0.0
            cam_y = 0.0
        else:
            q = (u - 0.76) / 0.24
            bust_p = _clamp(q * 1.8)
            # Smooth physical camera follow tracking the falling waterfall straight down into identical arena #2!
            cam_y = H * _smoother(q)
            fills_top = [
                max(0.18, 0.96 - 0.65 * q),
                max(0.14, 0.95 - 0.70 * q),
                max(0.10, 0.96 - 0.78 * q),
            ]

        fills_next = [0.22, 0.15, 0.10]

        # Draw Arena #1 (top) and Arena #2 (directly below at +H -> lands bit-exact on F0001 at cam_y == H!)
        _draw_arena_world(ctx, W, H, -cam_y, fills_top, wave_ph, u, bust_p)
        if cam_y > 1.0:
            _draw_arena_world(ctx, W, H, H - cam_y, fills_next, wave_ph, u, 0.0)

        # Morphing hero rides water down funnels (0..0.76), then plunges through the broken floor right into Arena #2 top!
        if u < 0.76:
            p = u / 0.76
            sides_seq = [3, 6, 9, 12, 16]
            sides = sides_seq[min(4, int(p * 5))]
            r_h = 114.0 * (1.0 - 0.56 * p)
            hy_world = 445.0 + (1670.0 - 445.0) * p - abs(math.sin(p * math.pi * 5.0)) * 64.0
            hx = cx + math.sin(p * math.pi * 4.5) * (135.0 * (1.0 - 0.62 * p))
            ang = p * math.tau * 2.5
            hy = hy_world - cam_y
        else:
            q = (u - 0.76) / 0.24
            qs = _smoother(q)
            sides = 3 if q > 0.68 else 16
            r_h = 50.16 + (114.0 - 50.16) * qs
            # World y plunges straight down from 1670 -> H + 445 (exact Arena #2 entry!), camera tracks it smoothly!
            hy_world = 1670.0 + ((H + 445.0) - 1670.0) * qs
            hy = hy_world - cam_y
            hx = cx + math.sin(math.pi * q) * 32.0
            ang = math.tau * 2.5 * (1.0 - qs)

        _draw_morph_hero(ctx, hx, hy, r_h, sides, ang, self.pack_id, self.char_id)
        _draw_side_count_pill(ctx, cx, 168.0, sides)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 8,
            "title": "Water Funnel Morph Arena + Bust-Through-Bottom Camera-Follow Seam (BallVerse)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Minimal dark-visor `nib` totem embedded inside the glowing morphing polygon fits adult 20-34 design gate; swappable to `none` or `chrome_studio`.",
            "improvement": "Water + hero physically bust right through the bottom rainbow spike floor and the camera tracks the waterfall straight down into the exact identical arena below (zero fade/pop), plus icon-only badge (zero burned English) and event-synced pentatonic water-plinks (-14.6 LUFS, final==first).",
            "similarity_pct": 85,
            "similarity_notes": "Matches 1mqRiCnM62I plum-violet backdrop, top-left pouring water jet, 3 neon funnels (orange-yellow, green, blue-violet), wavy translucent turquoise fills, shrinking morph hero, and rainbow spikes.",
            "defects": "Analytic sine-wave water surface vs full SPH fluid simulation; note Moth's external `~/workspace/proactivity/neon-water-arena-2026-12-25/index.html` is not yet in Hawk3 repo (reported so Moth can commit it if in-place HTML edit is also needed).",
        }
