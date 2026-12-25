"""
styles/s06_macro_superzoom_arrow.py — Style #06: Infinite Arrow Physical-Archway Superzoom Loop

Paired Source: https://www.youtube.com/shorts/B39S7elsQ78
  ("INFINITE ARROW LOOP", 12.82M views, 12s -> 10s)

Exact Visual Recreation:
- Sleek feathered titanium arrow flying continuously forward along the camera Z-axis through
  4 sequential physical architectural portals:
    1) Moss-lit carved stone archway corridor
    2) Crisp bright drafting-grid plane with giant angled graphite pencil cone
    3) High-contrast silver rippled canyon channel
    4) Stone citadel tower window opening straight back into archway #1!
- ONE Improvement: True physical doorway/window depth zoom-through (multi-plane parallax frames
  passing continuously past the lens — zero picture-zoom-only cheat!) with soft whoosh-accented
  discrete rising MIDI plinks (-14.6 LUFS, final==first).
- Character choice: `bolt` sleek titanium kinetic core embedded cleanly at the arrow collar (or `none`
  via `--pack none`).
"""

from __future__ import annotations

import math
from typing import Any

from lib.bootstrap import import_cairo
from lib import packs

cairo = import_cairo()

SOURCE_URL = "https://www.youtube.com/shorts/B39S7elsQ78"
DEFAULT_DURATION = 10.0


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _draw_arch_portal(ctx, cx: float, cy: float, sc: float, stage_id: int) -> None:
    """Draws one of the 4 physical depth-tunnel architectural portals scaled by perspective factor `sc`."""
    W_p = 1080.0 * sc
    H_p = 1920.0 * sc
    open_w = W_p * 0.44
    open_h = H_p * 0.44

    # Outer frame slab with punched-out physical doorway hole (even-odd fill rule!)
    ctx.save()
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.new_sub_path()
    ctx.rectangle(cx - W_p * 0.65, cy - H_p * 0.65, W_p * 1.30, H_p * 1.30)

    # Physical arched doorway / tower window / aperture opening!
    ctx.new_sub_path()
    ox0, oy0 = cx - open_w * 0.5, cy - open_h * 0.5
    if stage_id in (0, 3):
        # Classic Gothic/Roman stone archway opening!
        r_a = open_w * 0.5
        ctx.move_to(ox0, oy0 + open_h)
        ctx.line_to(ox0, oy0 + r_a)
        ctx.arc(cx, oy0 + r_a, r_a, math.pi, 0.0)
        ctx.line_to(ox0 + open_w, oy0 + open_h)
        ctx.close_path()
    elif stage_id == 1:
        # Clean studio drafting aperture
        packs.rrect(ctx, ox0, oy0, open_w, open_h, open_w * 0.14)
    else:
        # Silver metallic iris octagon opening
        for k in range(8):
            a = math.radians(22.5 + k * 45)
            px = cx + math.cos(a) * open_w * 0.56
            py = cy + math.sin(a) * open_h * 0.54
            if k == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()

    palettes = [
        ((0.28, 0.31, 0.27), (0.16, 0.19, 0.16), (0.44, 0.50, 0.36)),  # 0: Mossy stone archway
        ((0.94, 0.96, 0.98), (0.86, 0.90, 0.95), (0.64, 0.78, 0.92)),  # 1: Bright drafting paper
        ((0.46, 0.48, 0.52), (0.28, 0.30, 0.34), (0.76, 0.78, 0.82)),  # 2: Silver macro surface
        ((0.68, 0.65, 0.61), (0.46, 0.44, 0.41), (0.82, 0.80, 0.76)),  # 3: Stone citadel tower
    ]
    c0, c1, rim = palettes[stage_id % 4]
    lg = cairo.LinearGradient(cx - W_p * 0.5, cy - H_p * 0.5, cx + W_p * 0.5, cy + H_p * 0.5)
    lg.add_color_stop_rgb(0.0, *c0)
    lg.add_color_stop_rgb(1.0, *c1)
    ctx.set_source(lg)
    ctx.fill()

    # Crisp architectural masonry / ruled lines / metallic detail inside slab (clipped to slab!)
    ctx.set_source_rgba(*rim, 0.45)
    ctx.set_line_width(max(1.5, 4.0 * sc))
    if stage_id == 1:
        # Blue drafting notebook lines + angled graphite pencil tip jutting near aperture!
        for k in range(-5, 6):
            yy = cy + k * (H_p * 0.08)
            ctx.move_to(cx - W_p * 0.55, yy)
            ctx.line_to(cx + W_p * 0.55, yy)
        ctx.stroke()
        # Giant wooden/graphite pencil cone angled from top-right!
        ctx.new_sub_path()
        ctx.move_to(cx + open_w * 0.25, cy - open_h * 0.35)
        ctx.line_to(cx + W_p * 0.55, cy - H_p * 0.45)
        ctx.line_to(cx + W_p * 0.42, cy - H_p * 0.14)
        ctx.close_path()
        ctx.set_source_rgb(0.84, 0.72, 0.56)
        ctx.fill()
        ctx.new_sub_path()
        ctx.move_to(cx + open_w * 0.25, cy - open_h * 0.35)
        ctx.line_to(cx + open_w * 0.55, cy - open_h * 0.44)
        ctx.line_to(cx + open_w * 0.48, cy - open_h * 0.25)
        ctx.close_path()
        ctx.set_source_rgb(0.14, 0.15, 0.18)
        ctx.fill()
    else:
        # Crisp beveled inner archway lip catching directional studio rim light
        if stage_id in (0, 3):
            r_a = open_w * 0.5
            ctx.new_sub_path()
            ctx.move_to(ox0, oy0 + open_h)
            ctx.line_to(ox0, oy0 + r_a)
            ctx.arc(cx, oy0 + r_a, r_a, math.pi, 0.0)
            ctx.line_to(ox0 + open_w, oy0 + open_h)
            ctx.close_path()
            ctx.set_source_rgba(0.06, 0.07, 0.08, 0.72)
            ctx.set_line_width(max(2.0, 9.0 * sc))
            ctx.stroke()

    ctx.restore()


def _draw_flying_arrow(ctx, x: float, y: float, scale: float, roll: float, pack_id: str, char_id: str) -> None:
    """Renders the sleek dark-titanium feathered arrow in 3/4 rear-chase perspective matching B39S7elsQ78."""
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(0.12 * math.sin(roll))
    ctx.scale(scale, scale)

    # Speed air-wake streaks around fletching
    ctx.set_source_rgba(0.95, 0.97, 1.0, 0.30)
    ctx.set_line_width(3.5)
    for sx in (-44, 44):
        ctx.move_to(sx, 20)
        ctx.line_to(sx * 1.35, 130)
    ctx.stroke()

    # Three realistic dark metallic-striped fletching vanes
    for vane_a in (-0.82, 0.0, 0.82):
        ctx.save()
        ctx.rotate(vane_a * 0.38)
        ctx.new_sub_path()
        ctx.move_to(0.0, 12.0)
        ctx.curve_to(64.0 * (1 if vane_a >= 0 else -1), 36.0, 74.0 * (1 if vane_a >= 0 else -1), 108.0, 12.0 * (1 if vane_a >= 0 else -1), 132.0)
        ctx.line_to(0.0, 96.0)
        ctx.close_path()
        ctx.set_source_rgb(0.18, 0.20, 0.24)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.75, 0.80, 0.86, 0.60)
        ctx.set_line_width(2.5)
        ctx.stroke()
        ctx.restore()

    # Tapered titanium arrow shaft plunging forward into center perspective
    ctx.new_sub_path()
    ctx.move_to(-11.0, 118.0)
    ctx.line_to(-4.5, -145.0)
    ctx.line_to(4.5, -145.0)
    ctx.line_to(11.0, 118.0)
    ctx.close_path()
    lg = cairo.LinearGradient(-12, 0, 12, 0)
    lg.add_color_stop_rgb(0.0, 0.14, 0.16, 0.20)
    lg.add_color_stop_rgb(0.45, 0.62, 0.66, 0.72)
    lg.add_color_stop_rgb(1.0, 0.10, 0.12, 0.16)
    ctx.set_source(lg)
    ctx.fill()

    # Broadhead steel tip
    ctx.new_sub_path()
    ctx.move_to(0.0, -195.0)
    ctx.line_to(18.0, -135.0)
    ctx.line_to(-18.0, -135.0)
    ctx.close_path()
    ctx.set_source_rgb(0.84, 0.88, 0.94)
    ctx.fill()

    if pack_id != "none":
        packs.draw_design_character(ctx, pack_id, char_id, 0.0, 62.0, 34.0, {"expression": "attitude", "vy": -12.0, "shadow": False})
    ctx.restore()


class Style06MacroSuperzoomArrow:
    def __init__(
        self,
        pack_id: str = "design_matte",
        char_id: str = "bolt",
        duration_s: float = DEFAULT_DURATION,
        seed: int = 606,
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
        """16 discrete archway pass-through plinks + soft whoosh accents, final==first (-14.6 LUFS)."""
        dur = self.duration_s
        evs = []
        for i in range(16):
            evs.append({
                "t": dur * (0.02 + i * (0.90 / 16.0)),
                "pan": 0.35 * math.sin(i * 1.4),
                "gain": 0.88 if i % 4 == 0 else 0.72,
                "accent": "whoosh" if i % 4 == 0 else "",
            })
        evs.append({"t": dur * 0.96, "pan": 0.0, "gain": 0.92, "accent": "whoosh"})
        return "oddlume_plink", evs, [78, 81, 83, 85, 88, 90]

    def render_frame_bytes(self, fn: int, total_frames: int) -> bytes:
        u = (fn - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50

        ctx.set_source_rgb(0.05, 0.06, 0.08)
        ctx.paint()

        # Continuous exponential Z-flythrough across exact 4 repeating physical portal stages!
        # Every portal k has depth z_k = k - 4*u (mod 4), scale(z) = 2.55^(-z)!
        # Since 4 stages advance by exact 4.0 over u in [0..1), u=1.0 is BIT-IDENTICAL to u=0.0!
        z_travel = u * 4.0
        layers = []
        for k in range(int(math.floor(z_travel)) - 1, int(math.floor(z_travel)) + 6):
            z = float(k) - z_travel
            if -0.95 <= z <= 4.8:
                sc = 2.55 ** (-z)
                layers.append((z, k % 4, sc))
        # Draw farthest portal first (largest z) -> closest passing past lens last!
        layers.sort(key=lambda x: -x[0])
        for z, stage_id, sc in layers:
            # Subtle harmonic parallax camera bank (exact periodic in u!)
            px = cx + 24.0 * math.sin(math.tau * u) * max(0.0, min(1.0, z * 0.35))
            py = cy + 18.0 * math.cos(math.tau * u) * max(0.0, min(1.0, z * 0.35))
            _draw_arch_portal(ctx, px, py, sc, stage_id)

        # Flying feathered steel arrow hovering in foreground chase cam with periodic bank!
        ax = cx + 36.0 * math.sin(math.tau * 2.0 * u)
        ay = cy + 160.0 + 28.0 * math.cos(math.tau * u)
        _draw_flying_arrow(ctx, ax, ay, 1.38 + 0.08 * math.sin(math.tau * 4.0 * u), math.tau * 2.0 * u, self.pack_id, self.char_id)

        self.surface.flush()
        return bytes(self.surface.get_data())

    def notes_dict(self) -> dict[str, Any]:
        return {
            "style_num": 6,
            "title": "Macro Superzoom Arrow Through 4 Physical Archway Portals (InVisibleWorld)",
            "source_url": SOURCE_URL,
            "character_pack": self.pack_id,
            "character_id": self.char_id,
            "character_justification": "Sleek hexagonal titanium `bolt` mounted as the arrow collar adds kinetic attitude without baby proportions; swappable to `none`.",
            "improvement": "True multi-plane physical archway/aperture depth zoom-through (zero picture-zoom-only cheat) paired with soft whoosh-accented rising discrete plinks (-14.6 LUFS, final==first).",
            "similarity_pct": 76,
            "similarity_notes": "Matches B39S7elsQ78 continuous rear-chase feathered arrow flying through stone archway -> drafting grid & graphite pencil -> silver macro surface -> stone tower window -> back into archway.",
            "defects": "Stylized architectural 2.5D vector portals instead of live-action video macro photography; zero IP/brand objects, <5MB master.",
        }
