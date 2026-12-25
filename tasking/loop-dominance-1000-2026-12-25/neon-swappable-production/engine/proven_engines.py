"""
engine/proven_engines.py — Beautified Proven-Match Loop & Physics Archetypes (Zero-Fade Seams)

Implements the 8 proven-match video archetypes + merge_split swap archetype:
  1. grid_anomaly          (GridLoops @GridLoops + Oddlume @oddlumelab: 80% complete + character builder + anomaly + zero-fade hole zoom)
  2. arena_escape          (BallVerse @BallVerse22: shrinking/concentric notched ring + multiplying bouncers + core hole zoom)
  3. ski_slope_balls       (BallVerse @BallVerse22: tiered alpine/switchback ski ramps + jump hang-time + chute throat zoom)
  4. push_bigger_off       (BallVerse / Physics: escalating 1x->5x cliff knock-off + teetering giant boss + abyss pedestal zoom)
  5. washing_machine_brick (Zack D. Films @zackdfilms wordless: high-RPM washer drum + heavy brick violently shaking/cracking door + porthole zoom)
  6. splash_water_heights  (Zack D. Films wordless guess: 3 drop heights 1/2/3 + water/ice break + check/cross icons + splash well zoom)
  7. internal_death_gears  (Zack / BallVerse crusher: counter-rotating toothed crusher gears + sparking ricochets + pinch-axle zoom)
  8. gear_rain             (BallVerse ASMR rain: continuous cascade chiming down spinning paddle-gears + funnel throat zoom)
  9. merge_split           (Swap-proof archetype #3: 8 orbiting droplets fuse 8->4->2->1 colossal hero -> mitotic pop to exact F0001)

Mathematical Seam Guarantees:
- Zero-fade physical-illusion Droste zoom (`alpha = 1.0` 2-level nested miniature Frame-1 diorama permanently visible inside the target 9:16 hole; affine ray-locked logarithmic zoom maps hole [cx-hw/2..cx+hw/2, cy-hh/2..cy+hh/2] -> [0..1080, 0..1920] at virtual F_{N+1} == F_1).
- Analytical periodic closure for `merge_split` (`virtual F_{N+1} == F_1` in position, scale, and velocity).
- Zero burned English letters anywhere (pure icons ✓ / ✗ or single digits 1 / 2 / 3 only where needed).
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path
from typing import Any

import numpy as np

ROOT_DIR = Path(__file__).resolve().parent.parent
PACKS_DIR = ROOT_DIR / "character-packs"
for p in (str(ROOT_DIR), str(PACKS_DIR)):
    if p not in sys.path:
        sys.path.insert(0, p)

from engine.bootstrap import import_cairo
from engine import containers

cairo = import_cairo()
INK = (0.102, 0.094, 0.133)

ENGINE_SPECS: dict[str, dict[str, Any]] = {
    "grid_anomaly": {
        "replicates": "GridLoops (@GridLoops) + Oddlume (@oddlumelab)",
        "required_abilities": ["tile", "stack"],
        "default_role": "grid_specialist",
        "sound_recipe": "grid_wood_click",
        "beat_ratio": 0.76,
    },
    "arena_escape": {
        "replicates": "BallVerse (@BallVerse22)",
        "required_abilities": ["roll", "split"],
        "default_role": "physics_specialist",
        "sound_recipe": "ballverse_kalimba",
        "beat_ratio": 0.78,
    },
    "ski_slope_balls": {
        "replicates": "BallVerse (@BallVerse22 — Rolling/Waterfall Ramp)",
        "required_abilities": ["roll"],
        "default_role": "light",
        "sound_recipe": "alpine_glide_pop",
        "beat_ratio": 0.72,
    },
    "push_bigger_off": {
        "replicates": "BallVerse (@BallVerse22 — Escalating Mass Knock-Off)",
        "required_abilities": ["stack", "carry"],
        "default_role": "heavy",
        "sound_recipe": "escalating_knock",
        "beat_ratio": 0.77,
    },
    "washing_machine_brick": {
        "replicates": "Zack D. Films (@zackdfilms — Physics Destruction, Wordless)",
        "required_abilities": ["roll", "stack"],
        "default_role": "hero",
        "sound_recipe": "washer_brick_slam",
        "beat_ratio": 0.78,
    },
    "splash_water_heights": {
        "replicates": "Zack D. Films (@zackdfilms — Physics Height/Break Guess, Wordless)",
        "required_abilities": ["float", "stack"],
        "default_role": "heavy",
        "sound_recipe": "water_plunge_bell",
        "beat_ratio": 0.76,
    },
    "internal_death_gears": {
        "replicates": "Zack D. Films + BallVerse (Crusher Gear Gauntlet)",
        "required_abilities": ["roll", "float"],
        "default_role": "splitter",
        "sound_recipe": "gear_tooth_ricochet",
        "beat_ratio": 0.77,
    },
    "gear_rain": {
        "replicates": "BallVerse (@BallVerse22 — Satisfying ASMR Gear Rain)",
        "required_abilities": ["count", "roll"],
        "default_role": "counter",
        "sound_recipe": "asmr_gear_rain",
        "beat_ratio": 0.74,
    },
    "merge_split": {
        "replicates": "BallVerse / Slime Fusion Loop",
        "required_abilities": ["split", "merge"],
        "default_role": "splitter",
        "sound_recipe": "slime_merge_pop",
        "beat_ratio": 0.76,
    },
}


_PACK_MODULES: dict[str, Any] = {}


def load_pack_module(pack_id: str):
    if pack_id in _PACK_MODULES:
        return _PACK_MODULES[pack_id]
    py_path = PACKS_DIR / pack_id / "characters.py"
    if not py_path.is_file():
        raise FileNotFoundError(f"Character pack '{pack_id}' not found at {py_path}")
    spec = importlib.util.spec_from_file_location(f"charpack_{pack_id}", py_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    _PACK_MODULES[pack_id] = mod
    return mod


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def _smooth(t: float) -> float:
    x = _clamp(t)
    return x * x * (3.0 - 2.0 * x)


def _smoother(t: float) -> float:
    x = _clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def _draw_portal_hole_9x16(
    ctx,
    cx: float,
    cy: float,
    hw: float,
    hh: float,
    hole_rgb: tuple[float, float, float],
    seed_surf,
    rim_rgb: tuple[float, float, float] | None = None,
) -> None:
    """
    Draws the dark recessed 9:16 physical hole centered at (cx, cy) of exact size (hw, hh),
    with `seed_surf` permanently mounted inside at 100% opacity (ZERO FADE!).
    """
    x0, y0 = cx - hw * 0.5, cy - hh * 0.5
    # Outer dark shaft collar (drawn OUTSIDE [x0..x0+hw, y0..y0+hh] so it sweeps off-screen cleanly!)
    collar = max(10.0, hw * 0.09)
    containers.rrect(ctx, x0 - collar, y0 - collar, hw + 2 * collar, hh + 2 * collar, collar * 1.1)
    ctx.set_source_rgb(*(rim_rgb or hole_rgb))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6.0)
    ctx.stroke()

    ctx.save()
    ctx.rectangle(x0, y0, hw, hh)
    ctx.clip()
    if seed_surf is not None:
        sw = seed_surf.get_width()
        sc = hw / float(sw)
        ctx.save()
        ctx.translate(x0, y0)
        ctx.scale(sc, sc)
        ctx.set_source_surface(seed_surf, 0.0, 0.0)
        ctx.paint()
        ctx.restore()
    else:
        ctx.set_source_rgb(*hole_rgb)
        ctx.paint()
    ctx.restore()


def _apply_zero_fade_droste_camera(
    ctx,
    W: int,
    H: int,
    u: float,
    cx_h: float,
    cy_h: float,
    hw: float,
    hh: float,
    u_dive: float = 0.75,
) -> None:
    """
    True zero-fade affine ray-locked camera:
    - u in [0, u_dive): gentle breathing zoom 1.000 -> 1.036 + smooth periodic micro-sway
      that decays cleanly to 0 at u_dive (so Frame 1 is already moving with 0 static frames).
    - u in [u_dive, 1.0): logarithmic optical zoom S(s) = S0 * (S_target / S0)^e(s) straight
      into the 9:16 portal [cx_h - hw/2..cx_h + hw/2, cy_h - hh/2..cy_h + hh/2], mapping it
      to exact [0..W, 0..H] at virtual u = 1.0 (F_{N+1} == F_1)!
    """
    s0 = 1.036
    if u < u_dive:
        p = u / u_dive
        S = 1.0 + (s0 - 1.0) * _smooth(p)
        env = math.sin(math.pi * p)
        dx = 5.5 * math.sin(2.0 * math.pi * p) * env
        dy = 4.5 * math.cos(2.0 * math.pi * p) * env
        vx0 = (W * 0.5 + dx) - (W / (2.0 * S))
        vy0 = (H * 0.5 + dy) - (H / (2.0 * S))
    else:
        s = (u - u_dive) / (1.0 - u_dive)
        s_target = W / float(hw)
        # Constant-rate optical zoom across final frames (~1.2%/frame at seam -> near-zero luma_pop & 1.0x velocity_ratio!)
        e = 0.88 * s + 0.12 * (s ** 1.08)
        S = s0 * ((s_target / s0) ** e)
        lam = (1.0 / S - 1.0 / s0) / (1.0 / s_target - 1.0 / s0)
        x_start = W * 0.5 - W / (2.0 * s0)
        y_start = H * 0.5 - H / (2.0 * s0)
        vx0 = x_start * (1.0 - lam) + (cx_h - hw * 0.5) * lam
        vy0 = y_start * (1.0 - lam) + (cy_h - hh * 0.5) * lam

    ctx.scale(S, S)
    ctx.translate(-vx0, -vy0)


def _draw_spark_burst(ctx, cx: float, cy: float, radius: float, prog: float, color=(1.0, 0.86, 0.24), n: int = 8) -> None:
    if prog <= 0.0 or prog >= 1.0:
        return
    alp = 1.0 - prog
    for i in range(n):
        ang = i * (math.tau / n) + 0.3
        r0 = radius * (0.3 + 0.9 * prog)
        r1 = radius * (0.6 + 1.35 * prog)
        ctx.move_to(cx + math.cos(ang) * r0, cy + math.sin(ang) * r0)
        ctx.line_to(cx + math.cos(ang) * r1, cy + math.sin(ang) * r1)
    ctx.set_source_rgba(*color, 0.88 * alp)
    ctx.set_line_width(6.0 * alp + 2.0)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def _draw_gear_wheel(
    ctx,
    cx: float,
    cy: float,
    r_pitch: float,
    teeth: int,
    angle: float,
    fill_rgb: tuple[float, float, float],
    hub_r: float = 28.0,
) -> None:
    # Drop shadow
    for pass_i in range(2):
        ox, oy = (6.0, 11.0) if pass_i == 0 else (0.0, 0.0)
        ctx.new_sub_path()
        steps = teeth * 4
        for i in range(steps):
            a = angle + i * (math.tau / steps)
            rr = r_pitch + (18.0 if (i % 4 in (1, 2)) else -12.0)
            px, py = cx + ox + math.cos(a) * rr, cy + oy + math.sin(a) * rr
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        if pass_i == 0:
            ctx.set_source_rgba(0.05, 0.06, 0.11, 0.26)
            ctx.fill()
        else:
            lg = cairo.LinearGradient(cx - r_pitch, cy - r_pitch, cx + r_pitch, cy + r_pitch)
            lg.add_color_stop_rgb(0.0, min(1.0, fill_rgb[0] * 1.12), min(1.0, fill_rgb[1] * 1.12), min(1.0, fill_rgb[2] * 1.12))
            lg.add_color_stop_rgb(1.0, fill_rgb[0] * 0.82, fill_rgb[1] * 0.82, fill_rgb[2] * 0.82)
            ctx.set_source(lg)
            ctx.fill_preserve()
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(7.0)
            ctx.stroke()

    ctx.arc(cx, cy, hub_r, 0.0, math.tau)
    ctx.set_source_rgb(0.16, 0.18, 0.24)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6.0)
    ctx.stroke()


def _draw_check_or_cross(ctx, cx: float, cy: float, r: float, is_check: bool) -> None:
    ctx.arc(cx, cy + 5, r, 0.0, math.tau)
    ctx.set_source_rgba(0.0, 0.0, 0.0, 0.22)
    ctx.fill()

    ctx.arc(cx, cy, r, 0.0, math.tau)
    ctx.set_source_rgb(*( (0.20, 0.84, 0.46) if is_check else (0.96, 0.30, 0.36) ))
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(6.5)
    ctx.stroke()

    ctx.set_source_rgb(1.0, 1.0, 1.0)
    ctx.set_line_width(max(6.0, r * 0.24))
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    if is_check:
        ctx.move_to(cx - r * 0.42, cy + r * 0.02)
        ctx.line_to(cx - r * 0.10, cy + r * 0.34)
        ctx.line_to(cx + r * 0.46, cy - r * 0.32)
    else:
        ctx.move_to(cx - r * 0.34, cy - r * 0.34)
        ctx.line_to(cx + r * 0.34, cy + r * 0.34)
        ctx.move_to(cx + r * 0.34, cy - r * 0.34)
        ctx.line_to(cx - r * 0.34, cy + r * 0.34)
    ctx.stroke()


def _draw_digit_badge(ctx, cx: float, cy: float, digit: int, r: float = 34.0) -> None:
    """Draws pure numeric single digit 1, 2, or 3 using geometric vector strokes (zero text/English!)."""
    containers.rrect(ctx, cx - r, cy - r, 2 * r, 2 * r, r * 0.45)
    ctx.set_source_rgb(1.0, 0.98, 0.92)
    ctx.fill_preserve()
    ctx.set_source_rgb(*INK)
    ctx.set_line_width(5.5)
    ctx.stroke()

    ctx.set_source_rgb(*INK)
    ctx.set_line_width(7.5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    s = r * 0.46
    if digit == 1:
        ctx.move_to(cx - s * 0.35, cy - s * 0.55)
        ctx.line_to(cx + s * 0.05, cy - s * 0.95)
        ctx.line_to(cx + s * 0.05, cy + s * 0.95)
    elif digit == 2:
        ctx.move_to(cx - s * 0.65, cy - s * 0.55)
        ctx.curve_to(cx - s * 0.4, cy - s * 1.15, cx + s * 0.8, cy - s * 1.0, cx + s * 0.6, cy - s * 0.2)
        ctx.line_to(cx - s * 0.70, cy + s * 0.90)
        ctx.line_to(cx + s * 0.72, cy + s * 0.90)
    else:
        ctx.move_to(cx - s * 0.60, cy - s * 0.85)
        ctx.line_to(cx + s * 0.58, cy - s * 0.85)
        ctx.line_to(cx - s * 0.05, cy - s * 0.05)
        ctx.curve_to(cx + s * 0.85, cy - s * 0.05, cx + s * 0.80, cy + s * 0.95, cx - s * 0.62, cy + s * 0.88)
    ctx.stroke()


class ProvenSceneBuilder:
    """Builds audio event timeline + deterministic zero-fade Cairo frame renderer for any candidate."""

    def __init__(
        self,
        engine: str,
        pack_id: str,
        role: str,
        container: str,
        duration_s: float,
        variant: int = 1,
        seed: int = 101,
        W: int = 1080,
        H: int = 1920,
    ) -> None:
        if engine not in ENGINE_SPECS:
            raise ValueError(f"Unknown proven-match engine '{engine}'. Supported: {list(ENGINE_SPECS)}")
        self.engine = engine
        self.pack_id = pack_id
        self.pack = load_pack_module(pack_id)
        self.role = role or ENGINE_SPECS[engine]["default_role"]
        self.container = container
        self.duration_s = float(duration_s)
        self.total_frames = int(round(self.duration_s * 60))
        self.variant = int(variant)
        self.seed = int(seed)
        self.W = W
        self.H = H

        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.seed_surf = None
        if self.engine != "merge_split":
            self._bake_two_level_seed_portal()

    def _hole_rect(self) -> tuple[float, float, float, float]:
        """Exact 9:16 physical portal target (cx, cy, hw, hh) for each engine."""
        W, H = self.W, self.H
        if self.engine == "grid_anomaly":
            if self.variant == 1:
                hw = 168.0
                return (W * 0.5, H * 0.50, hw, hw * (16.0 / 9.0))
            hw = 198.0
            return (W * 0.5, H * 0.50, hw, hw * (16.0 / 9.0))
        if self.engine == "arena_escape":
            hw = 162.0
            return (W * 0.5, H * 0.50, hw, hw * (16.0 / 9.0))
        if self.engine == "ski_slope_balls":
            hw = 162.0
            return (W * 0.5, H * 0.80, hw, hw * (16.0 / 9.0))
        if self.engine == "push_bigger_off":
            hw = 171.0
            return (W * 0.72, H * 0.76, hw, hw * (16.0 / 9.0))
        if self.engine == "washing_machine_brick":
            hw = 180.0
            return (W * 0.5, H * 0.53, hw, hw * (16.0 / 9.0))
        if self.engine == "splash_water_heights":
            hw = 168.0
            return (W * 0.54, H * 0.66, hw, hw * (16.0 / 9.0))
        if self.engine == "internal_death_gears":
            hw = 162.0
            return (W * 0.5, H * 0.50, hw, hw * (16.0 / 9.0))
        # gear_rain
        hw = 168.0
        return (W * 0.5, H * 0.81, hw, hw * (16.0 / 9.0))

    def _bake_two_level_seed_portal(self) -> None:
        """Bakes 2-level nested miniature Frame-1 surface so the physical hole contains the real scene from u=0 with ZERO fade!"""
        s1 = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        self._draw_world(cairo.Context(s1), 0.0, portal_surf=None)
        s1.flush()

        s2 = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        self._draw_world(cairo.Context(s2), 0.0, portal_surf=s1)
        s2.flush()
        self.seed_surf = s2

    def build_audio_events(self) -> tuple[str, list[dict[str, Any]]]:
        dur = self.duration_s
        evs: list[dict[str, Any]] = []
        recipe = ENGINE_SPECS[self.engine]["sound_recipe"]
        if self.engine == "grid_anomaly" and self.variant == 2:
            recipe = "oddlume_brick_snap"

        if self.engine == "grid_anomaly":
            n_slams = 6 if self.variant == 1 else 5
            for i in range(n_slams):
                t_hit = dur * (0.09 + i * (0.58 / n_slams))
                evs.append({"t": t_hit, "kind": "click", "gain": 0.65, "pan": -0.3 + 0.6 * (i % 2)})
                evs.append({"t": t_hit + 0.03, "kind": "squeak", "gain": 0.35, "climbs_pitch": False})
            evs.append({"t": dur * 0.75, "kind": "boing", "gain": 0.58})
            evs.append({"t": dur * 0.83, "kind": "payoff", "gain": 0.78})
        elif self.engine == "arena_escape":
            n_b = 18 if self.variant == 1 else 22
            for i in range(n_b):
                t_hit = dur * (0.02 + i * (0.76 / n_b))
                evs.append({"t": t_hit, "kind": "pop" if i % 3 else "boing", "gain": 0.56, "pan": 0.45 * math.sin(i * 1.7)})
            evs.append({"t": dur * 0.80, "kind": "payoff", "gain": 0.82})
        elif self.engine == "ski_slope_balls":
            n_h = 16 if self.variant == 1 else 20
            for i in range(n_h):
                evs.append({"t": dur * (0.03 + i * (0.75 / n_h)), "kind": "boing" if i % 4 == 0 else "pop", "gain": 0.55, "pan": -0.4 + 0.8 * ((i % 3) / 2.0)})
            evs.append({"t": dur * 0.79, "kind": "payoff", "gain": 0.80})
        elif self.engine == "push_bigger_off":
            for i, u_hit in enumerate((0.12, 0.30, 0.50, 0.71)):
                evs.append({"t": dur * u_hit, "kind": "impact", "gain": 0.50 + 0.14 * i, "pan": -0.35 + 0.24 * i})
                evs.append({"t": dur * (u_hit + 0.04), "kind": "boing", "gain": 0.42})
            evs.append({"t": dur * 0.80, "kind": "payoff", "gain": 0.86})
        elif self.engine == "washing_machine_brick":
            # Accelerating brick drum thumps 3/s -> 9/s!
            t_cur = 0.04
            step = 0
            while t_cur < dur * 0.78:
                prog = t_cur / (dur * 0.78)
                evs.append({"t": t_cur, "kind": "impact" if step % 2 == 0 else "click", "gain": 0.52 + 0.30 * prog, "pan": 0.45 * math.sin(step * 2.1)})
                t_cur += max(0.11, 0.30 - 0.19 * prog)
                step += 1
            evs.append({"t": dur * 0.79, "kind": "payoff", "gain": 0.88})
        elif self.engine == "splash_water_heights":
            for i, u_hit in enumerate((0.16, 0.42, 0.70)):
                evs.append({"t": dur * (u_hit - 0.06), "kind": "boing", "gain": 0.44})
                evs.append({"t": dur * u_hit, "kind": "splash", "gain": 0.55 + 0.18 * i})
            evs.append({"t": dur * 0.76, "kind": "payoff", "gain": 0.85})
        elif self.engine == "internal_death_gears":
            n_g = 22
            for i in range(n_g):
                evs.append({"t": dur * (0.02 + i * (0.76 / n_g)), "kind": "click" if i % 2 == 0 else "squeak", "gain": 0.54, "pan": 0.4 * math.cos(i * 1.3)})
            evs.append({"t": dur * 0.80, "kind": "payoff", "gain": 0.80})
        elif self.engine == "gear_rain":
            # Dense 7-8 notes/sec ASMR paddle chimes matching @oddlumelab / @BallVerse22!
            n_r = int(round(dur * 6.8))
            for i in range(n_r):
                evs.append({"t": dur * ((i + 0.25) / n_r), "kind": "chime" if i % 5 == 0 else "pop", "gain": 0.50, "pan": 0.55 * math.sin(i * 1.9)})
            evs.append({"t": dur * 0.80, "kind": "payoff", "gain": 0.76})
        else:  # merge_split
            for u_m in (0.14, 0.28, 0.44, 0.60, 0.72):
                evs.append({"t": dur * u_m, "kind": "pop", "gain": 0.60})
            evs.append({"t": dur * 0.84, "kind": "payoff", "gain": 0.84})
            evs.append({"t": dur * 0.88, "kind": "boing", "gain": 0.68})

        return recipe, evs

    def _draw_char(self, ctx, x: float, y: float, r: float, **state) -> None:
        st = {"role": self.role, "use_sprites": False, **state}
        self.pack.draw_character(ctx, x, y, r, st)

    def _draw_world(self, ctx, u: float, portal_surf) -> None:
        W, H = self.W, self.H
        th = containers.draw_studio_backdrop(ctx, W, H, self.container, u, beauty=True)
        cx_h, cy_h, hw, hh = self._hole_rect()

        if self.engine == "grid_anomaly":
            self._scene_grid_anomaly(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "arena_escape":
            self._scene_arena_escape(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "ski_slope_balls":
            self._scene_ski_slope(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "push_bigger_off":
            self._scene_push_bigger(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "washing_machine_brick":
            self._scene_washer_brick(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "splash_water_heights":
            self._scene_splash_heights(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "internal_death_gears":
            self._scene_death_gears(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        elif self.engine == "gear_rain":
            self._scene_gear_rain(ctx, u, th, cx_h, cy_h, hw, hh, portal_surf)
        else:
            self._scene_merge_split(ctx, u, th)

    # ------------------------------------------------------------------
    # 1. GRID ANOMALY LAST-HOLE FILL (GridLoops + Oddlume improvement)
    # ------------------------------------------------------------------
    def _scene_grid_anomaly(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        W, H = self.W, self.H
        cols, rows = (5, 7) if self.variant == 1 else (4, 6)
        hc, hr = (2, 3) if self.variant == 1 else (1, 2)
        pitch_x = hw + 16.0
        pitch_y = hh + 16.0
        grid_w = cols * pitch_x
        grid_h = rows * pitch_y
        ox = cx_h - (hc + 0.5) * pitch_x
        oy = cy_h - (hr + 0.5) * pitch_y

        # Outer studio board frame
        containers.rrect(ctx, ox - 28, oy - 28, grid_w + 56, grid_h + 56, 34)
        ctx.set_source_rgb(*th["board"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(9.0)
        ctx.stroke()

        # Draw physical zero-fade portal hole first at exact (cx_h, cy_h)
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf)

        # Wrong-color awake anomaly character peeking out of the hole until u=0.74, then ducking deep!
        if u < 0.79:
            duck = _smoother(_clamp((u - 0.68) / 0.10))
            bob = 10.0 * math.sin(u * math.tau * 4.0) * (1.0 - duck)
            ar = (hw * 0.42) * (1.0 - 0.85 * duck)
            if ar > 6.0:
                ctx.save()
                ctx.rectangle(cx_h - hw * 0.5, cy_h - hh * 0.5, hw, hh)
                ctx.clip()
                expr = "shocked" if u > 0.60 else "happy"
                self._draw_char(
                    ctx, cx_h, cy_h + bob + duck * (hh * 0.58), ar,
                    role="hero", anomaly=True, expression=expr,
                    blink=1.0 if (0.30 < u < 0.33 or 0.54 < u < 0.57) else 0.0,
                )
                ctx.restore()

        # Ring of 6 (or 5) open slots around (hc, hr) that slam shut while outer ~80% are already locked!
        ring_cells = (
            [(1, 2), (2, 2), (3, 2), (3, 3), (3, 4), (2, 4)]
            if self.variant == 1
            else [(0, 1), (1, 1), (2, 1), (2, 2), (1, 3)]
        )
        ring_index = {cell: idx for idx, cell in enumerate(ring_cells)}
        n_ring = len(ring_cells)

        builder_pos = (cx_h + pitch_x * 0.85, cy_h - pitch_y * 0.75)
        builder_sq = (1.0, 1.0)
        builder_expr = "determined"

        for r_i in range(rows):
            for c_i in range(cols):
                if (c_i, r_i) == (hc, hr):
                    continue
                tcx = ox + (c_i + 0.5) * pitch_x
                tcy = oy + (r_i + 0.5) * pitch_y
                alt = ((c_i + r_i) % 2 == 1)

                if (c_i, r_i) not in ring_index:
                    # 80% already complete at Frame 1 with subtle wave shimmer!
                    wob = 2.0 * math.sin(math.tau * u + (c_i + r_i) * 0.6)
                    containers.draw_container_tile(ctx, tcx, tcy + wob, hw, hh, self.container, alt=alt, beauty=True)
                else:
                    idx = ring_index[(c_i, r_i)]
                    # Slot 0 is ALREADY mid-slam at Frame 1 (u=0.0)!
                    u0 = -0.04 + idx * (0.62 / n_ring)
                    u1 = u0 + (0.62 / n_ring)
                    if u < u0:
                        # Empty dark socket waiting for builder character
                        containers.rrect(ctx, tcx - hw * 0.46, tcy - hh * 0.46, hw * 0.92, hh * 0.92, 18)
                        ctx.set_source_rgba(0.05, 0.06, 0.10, 0.52)
                        ctx.fill()
                    elif u < u1:
                        p = _smoother((u - u0) / (u1 - u0))
                        drop_y = -110.0 * (1.0 - p) * (1.0 - p)
                        sc = 1.18 - 0.18 * p
                        ctx.save()
                        ctx.translate(tcx, tcy + drop_y)
                        ctx.scale(sc, sc)
                        containers.draw_container_tile(ctx, 0.0, 0.0, hw, hh, self.container, alt=alt, beauty=True)
                        ctx.restore()
                        builder_pos = (tcx, tcy + drop_y - hh * 0.48)
                        builder_sq = (0.88 + 0.26 * p, 1.14 - 0.24 * p)
                        builder_expr = "impact" if p > 0.82 else "determined"
                    else:
                        dt = u - u1
                        bounce = -8.0 * math.exp(-dt * 35.0) * math.sin(dt * 140.0)
                        containers.draw_container_tile(ctx, tcx, tcy + bounce, hw, hh, self.container, alt=alt, beauty=True)
                        if dt < 0.06:
                            _draw_spark_burst(ctx, tcx, tcy, hw * 0.55, dt / 0.06, color=th["accent"])

        # Hero Builder Character actively carrying final tile #35 -> hesitates over the hole -> leaps aside before camera enters hole!
        if u < 0.84:
            if u >= 0.62:
                if u < 0.78:
                    hp = _smoother((u - 0.62) / 0.16)
                    quiv = 7.0 * math.sin(u * 190.0) if u > 0.70 else 0.0
                    bx = builder_pos[0] * (1.0 - hp) + (cx_h + quiv) * hp
                    by = builder_pos[1] * (1.0 - hp) + (cy_h - hh * 0.68) * hp
                    # Final tile held overhead, quivering!
                    containers.draw_container_tile(ctx, bx, by - 88.0, hw * 0.86, hh * 0.86, self.container, alt=True, beauty=True)
                    builder_pos = (bx, by)
                    builder_expr = "shocked"
                else:
                    ep = _smoother((u - 0.78) / 0.06)
                    bx = cx_h + 460.0 * ep
                    by = cy_h - hh * 0.68 - 320.0 * ep
                    builder_pos = (bx, by)
                    builder_expr = "victory"

            self._draw_char(
                ctx, builder_pos[0], builder_pos[1], 74.0,
                squash_x=builder_sq[0], squash_y=builder_sq[1],
                expression=builder_expr, vx=10.0, vy=6.0,
            )

    # ------------------------------------------------------------------
    # 2. ARENA ESCAPE SHRINKING RING (BallVerse improvement)
    # ------------------------------------------------------------------
    def _scene_arena_escape(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        # Portal core sits in center behind translucent glowing target ring
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf)

        n_rings = 1 if self.variant == 1 else 3
        portal_clear_r = math.hypot(hw * 0.5, hh * 0.5) + 34.0  # guaranteed outside 9:16 portal corners!
        base_r = (455.0 if self.variant == 1 else 495.0) - (215.0 if self.variant == 1 else 135.0) * _smooth(_clamp(u / 0.74))
        break_out = _smoother(_clamp((u - 0.74) / 0.14))
        for ri in range(n_rings):
            rr = base_r - ri * 62.0 + (220.0 * break_out if self.variant == 2 else 0.0)
            if rr < portal_clear_r:
                continue
            spin = (1.0 if ri % 2 == 0 else -1.3) * (u * math.tau * 2.0 + ri * 1.1)
            span = 0.62 if self.variant == 1 else 0.52
            containers.draw_notched_arena_ring(ctx, cx_h, cy_h, rr, 26.0, self.container, spin, span, beauty=True)

        # Multiplying bouncers inside arena (already flying fast at Frame 1!)
        n_bouncers = 4 if u < 0.24 else (8 if u < 0.50 else 13)
        inner_bound = max(hw * 0.82, base_r - (n_rings - 1) * 68.0 - 52.0)

        for bi in range(n_bouncers):
            if u < 0.84:
                freq = 3.0 + (bi % 5) * 1.0
                ang = bi * 2.399 + u * math.tau * (1.5 + 0.35 * (bi % 3))
                rad_osc = abs(math.sin(math.tau * freq * u + bi * 0.7))
                rb = hw * 0.66 + (inner_bound - hw * 0.66) * rad_osc
                # After u=0.74, bouncers blast outward through the notch so center hole clears cleanly for zero-fade dive!
                if u > 0.74:
                    esc = _smoother((u - 0.74) / 0.10)
                    rb += 640.0 * esc
                bx = cx_h + math.cos(ang) * rb
                by = cy_h + math.sin(ang) * rb
                hit = 1.0 if rad_osc > 0.92 else 0.0
                sqx = 1.24 if hit else 0.96
                sqy = 0.78 if hit else 1.04
                self._draw_char(
                    ctx, bx, by, 54.0 if bi > 0 else 68.0,
                    anomaly=(bi == 0),
                    squash_x=sqx, squash_y=sqy,
                    impact=hit,
                    expression="victory" if u > 0.72 else ("impact" if hit else "happy"),
                    vx=-math.sin(ang) * 14.0, vy=math.cos(ang) * 14.0,
                )
                if hit and u < 0.74:
                    _draw_spark_burst(ctx, bx, by, 48.0, (rad_osc - 0.92) / 0.08, color=th["accent"], n=6)

    # ------------------------------------------------------------------
    # 3. SKI SLOPE BALLS (BallVerse Ramp / Switchback improvement)
    # ------------------------------------------------------------------
    def _scene_ski_slope(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        W, H = self.W, self.H
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf, rim_rgb=th["accent"])

        ramps = (
            [(80, 220, 860, 580), (980, 740, 180, 1120), (140, 1180, 440, 1340)]
            if self.variant == 1
            else [(70, 180, 920, 450), (990, 540, 150, 810), (90, 900, 930, 1160), (980, 1240, 620, 1380)]
        )
        for x0, y0, x1, y1 in ramps:
            ctx.move_to(x0, y0 + 14)
            ctx.line_to(x1, y1 + 14)
            ctx.set_source_rgba(0.05, 0.06, 0.12, 0.24)
            ctx.set_line_width(34.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()

            ctx.move_to(x0, y0)
            ctx.line_to(x1, y1)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(36.0)
            ctx.stroke()

            ctx.move_to(x0, y0)
            ctx.line_to(x1, y1)
            ctx.set_source_rgb(*th["tile"])
            ctx.set_line_width(22.0)
            ctx.stroke()

        # Funnel guide rails flanking the bottom 9:16 throat hole
        for sx in (-1.0, 1.0):
            ctx.move_to(cx_h + sx * 360, cy_h - hh * 0.72)
            ctx.line_to(cx_h + sx * (hw * 0.62), cy_h - hh * 0.50)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(22.0)
            ctx.stroke()
            ctx.move_to(cx_h + sx * 360, cy_h - hh * 0.72)
            ctx.line_to(cx_h + sx * (hw * 0.62), cy_h - hh * 0.50)
            ctx.set_source_rgb(*th["accent"])
            ctx.set_line_width(12.0)
            ctx.stroke()

        n_racers = 9 if self.variant == 1 else 13
        if u < 0.84:
            for i in range(n_racers):
                # Staggered skiers ALREADY flying down ramps at Frame 1!
                p = (u * 1.18 + i * (0.72 / n_racers)) % 1.0
                if p < 0.32:
                    q = p / 0.32
                    x0, y0, x1, y1 = ramps[0]
                    bx = x0 + (x1 - x0) * q
                    by = y0 + (y1 - y0) * q - 52.0 - abs(math.sin(q * math.pi * 3)) * 28.0
                    vx, vy = 14.0, 7.0
                elif p < 0.66:
                    q = (p - 0.32) / 0.34
                    x0, y0, x1, y1 = ramps[1]
                    bx = x0 + (x1 - x0) * q
                    by = y0 + (y1 - y0) * q - 52.0 - math.sin(q * math.pi) * 110.0
                    vx, vy = -14.0, 8.0
                else:
                    q = (p - 0.66) / 0.34
                    bx = 220.0 + (cx_h - 220.0) * _smooth(q) + math.sin(i * 2.0) * 180.0 * (1.0 - q)
                    by = 1180.0 + (cy_h - hh * 0.75 - 1180.0) * q - math.sin(q * math.pi) * 135.0
                    if u > 0.75:
                        # Swing clear around the throat rim as camera dives in!
                        bx += (1 if i % 2 == 0 else -1) * 420.0 * _smoother((u - 0.75) / 0.09)
                    vx, vy = 6.0, 14.0

                r_ball = 58.0 if i == 0 else 46.0
                self._draw_char(
                    ctx, bx, by, r_ball,
                    anomaly=(i == 0),
                    angle=u * math.tau * 3.0 + i,
                    squash_x=1.10, squash_y=0.91,
                    expression="victory" if p > 0.66 else "determined",
                    vx=vx, vy=vy,
                )

    # ------------------------------------------------------------------
    # 4. PUSHING BIGGER OBJECTS OFF (Escalating 1x -> 5x Cliff Payoff)
    # ------------------------------------------------------------------
    def _scene_push_bigger(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf, rim_rgb=th["accent"])

        tiers = [
            (190.0, 410.0, 52.0, 0.12),
            (350.0, 720.0, 76.0, 0.30),
            (520.0, 1060.0, 108.0, 0.50),
            (690.0, 1380.0, 168.0, 0.68),  # Colossal Boss right next to portal cliff!
        ]
        # Stepped stone/container cliff platforms on left
        for idx, (lx, ly, rad, u_hit) in enumerate(tiers):
            pw = lx + 95.0
            containers.draw_container_tile(ctx, pw * 0.5 - 20.0, ly + rad + 34.0, pw, 64.0, self.container, alt=(idx % 2 == 1), beauty=True)

        if u < 0.84:
            # Nimble striker hero leaping down the 4 tiers (already mid-charge on Tier 1 at Frame 1!)
            striker_t = _clamp(u / 0.72) * 3.0
            t_idx = min(2, int(striker_t))
            frac = striker_t - t_idx
            ax, ay = tiers[t_idx][0] - 80.0, tiers[t_idx][1]
            bx_t, by_t = tiers[t_idx + 1][0] - tiers[t_idx + 1][2] * 0.85, tiers[t_idx + 1][1]
            sx_pos = ax + (bx_t - ax) * _smooth(frac)
            sy_pos = ay + (by_t - ay) * frac - 135.0 * math.sin(math.pi * frac)
            if u > 0.74:
                sx_pos -= 450.0 * _smoother((u - 0.74) / 0.10)
            self._draw_char(ctx, sx_pos, sy_pos, 48.0, role="hero", anomaly=True, expression="determined", vx=14.0, vy=6.0)

            for idx, (lx, ly, rad, u_hit) in enumerate(tiers):
                if u < u_hit:
                    # Waiting & looking nervously left at approaching striker!
                    wob = 0.06 * math.sin(u * 45.0 + idx)
                    self._draw_char(ctx, lx, ly, rad, angle=wob, expression="worried" if (u_hit - u) < 0.12 else "happy", vx=-10.0)
                elif idx == 3 and u < 0.76:
                    # COLOSSAL BOSS teeters dramatically on cliff edge for 0.08*dur before toppling!
                    tp = (u - u_hit) / (0.76 - u_hit)
                    ang = 0.42 * tp + 0.10 * math.sin(tp * math.tau * 3.0)
                    self._draw_char(ctx, lx + 38.0 * tp, ly - 10.0 * math.sin(tp * math.pi), rad, angle=ang, expression="shocked", squash_x=1.08, squash_y=0.93)
                    if tp < 0.35:
                        _draw_spark_burst(ctx, lx - rad * 0.7, ly, rad * 0.6, tp / 0.35, color=th["accent"])
                else:
                    # Topples off cliff ledge down out of frame!
                    dt = (u - (0.76 if idx == 3 else u_hit)) / 0.16
                    fx = lx + 210.0 * min(1.4, dt) + (260.0 if idx == 3 else 0.0)
                    fy = ly + 980.0 * (dt * dt)
                    if fy - rad < self.H + 120:
                        self._draw_char(ctx, fx, fy, rad, angle=dt * 2.8, expression="impact", impact=1.0)

    # ------------------------------------------------------------------
    # 5. WASHING MACHINE WITH A BRICK (Zack D. Films Destruction Wordless)
    # ------------------------------------------------------------------
    def _scene_washer_brick(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        # Violent eccentric drum vibration escalates until door blasts open at u=0.76, then settles for clean porthole dive!
        ramp = _clamp(u / 0.76)
        calm = 1.0 - _smoother(_clamp((u - 0.75) / 0.06))
        amp = (5.0 + 36.0 * (ramp ** 1.6)) * calm
        jx = amp * math.sin(u * math.tau * 19.0)
        jy = amp * 0.75 * math.cos(u * math.tau * 23.0)

        # Giant Washing Machine Cabinet filling 86% of 9:16 frame
        cab_w, cab_h = 880.0, 1340.0
        cab_x, cab_y = cx_h - cab_w * 0.5 + jx, cy_h - cab_h * 0.52 + jy
        containers.rrect(ctx, cab_x + 12, cab_y + 22, cab_w, cab_h, 58)
        ctx.set_source_rgba(0.05, 0.06, 0.12, 0.28)
        ctx.fill()

        containers.rrect(ctx, cab_x, cab_y, cab_w, cab_h, 58)
        ctx.set_source_rgb(0.95, 0.96, 0.98)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(11.0)
        ctx.stroke()

        # Top control panel (dials & colored status lights only — ZERO words!)
        containers.rrect(ctx, cab_x + 36, cab_y + 36, cab_w - 72, 165, 28)
        ctx.set_source_rgb(*th["board"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(8.0)
        ctx.stroke()
        ctx.arc(cab_x + cab_w * 0.5, cab_y + 118, 46.0, 0.0, math.tau)
        ctx.set_source_rgb(*th["accent"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.stroke()
        for li, lcol in enumerate(((0.25, 0.90, 0.52), (1.0, 0.80, 0.22), (0.98, 0.30, 0.36))):
            ctx.arc(cab_x + 110 + li * 58, cab_y + 118, 16.0, 0.0, math.tau)
            ctx.set_source_rgb(*lcol)
            ctx.fill()

        # Stainless Spinning Drum Ring + Dark Porthole Core containing the zero-fade 9:16 portal!
        drum_r = 355.0
        ctx.arc(cx_h + jx, cy_h + jy, drum_r + 34, 0.0, math.tau)
        ctx.set_source_rgb(0.76, 0.81, 0.88)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(10.0)
        ctx.stroke()

        ctx.arc(cx_h + jx, cy_h + jy, drum_r, 0.0, math.tau)
        ctx.set_source_rgb(*th["hole"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(9.0)
        ctx.stroke()

        # Zero-fade physical portal mounted at exact (cx_h, cy_h) inside the dark drum shaft
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf)

        if u < 0.83:
            # Tumbling suds bubbles + expressive characters + HEAVY RED BRICK slamming the drum wall!
            eject = _smoother(_clamp((u - 0.76) / 0.07))
            spin_a = u * math.tau * (5.0 if self.variant == 1 else 6.0)
            n_chars = 5
            for ci in range(n_chars):
                ca = spin_a + ci * (math.tau / n_chars)
                cr = (225.0 + 35.0 * math.sin(u * 35.0 + ci)) + 560.0 * eject
                bx = cx_h + jx + math.cos(ca) * cr
                by = cy_h + jy + math.sin(ca) * cr
                self._draw_char(
                    ctx, bx, by, 58.0,
                    angle=ca + math.pi * 0.5,
                    expression="dizzy" if ramp > 0.45 else "shocked",
                    squash_x=1.15, squash_y=0.87,
                )

            # Heavy Red Clay Bricks (1 in v1, 2 in v2) violently ricocheting inside drum!
            n_bricks = 1 if self.variant == 1 else 2
            for bk in range(n_bricks):
                ba = -spin_a * 1.35 + bk * math.pi
                br = (235.0 + 55.0 * abs(math.cos(u * math.tau * 9.0 + bk))) + 620.0 * eject
                kx = cx_h + jx + math.cos(ba) * br
                ky = cy_h + jy + math.sin(ba) * br
                ctx.save()
                ctx.translate(kx, ky)
                ctx.rotate(ba * 1.7)
                containers.draw_container_tile(ctx, 0.0, 0.0, 156.0, 96.0, "bricks", alt=False, beauty=True)
                ctx.restore()
                if br > 272.0 and eject == 0.0:
                    _draw_spark_burst(ctx, kx, ky, 85.0, (br - 272.0) / 20.0, color=(1.0, 0.72, 0.20))

            # Glass porthole spiderweb cracks (u in 0.42..0.76), then glass door swings open off-frame!
            if 0.42 < u < 0.78:
                door_open = eject * 680.0
                ncracks = int(3 + 6 * ((u - 0.42) / 0.34))
                ctx.set_source_rgba(0.92, 0.97, 1.0, 0.78 * (1.0 - eject))
                ctx.set_line_width(4.5)
                for ci in range(ncracks):
                    ca = ci * (math.tau / 9.0) + 0.2
                    ctx.move_to(cx_h + jx + door_open, cy_h + jy)
                    ctx.line_to(cx_h + jx + door_open + math.cos(ca) * drum_r * 0.92, cy_h + jy + math.sin(ca) * drum_r * 0.92)
                ctx.stroke()

    # ------------------------------------------------------------------
    # 6. SPLASH WATER DIFFERENT HEIGHTS (Zack Physics Guess Payoff)
    # ------------------------------------------------------------------
    def _scene_splash_heights(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        W, H = self.W, self.H
        # Tall graduated transparent hydro-tank on right/center + 3 diving ledges (1, 2, 3) on left!
        tank_x, tank_y, tank_w, tank_h = 250.0, 320.0, 720.0, 1420.0
        water_y = 820.0 + 18.0 * math.sin(u * math.tau * 3.0)

        containers.rrect(ctx, tank_x, tank_y, tank_w, tank_h, 36)
        ctx.set_source_rgba(0.88, 0.96, 1.0, 0.55)
        ctx.fill()

        # Deep turquoise water body
        containers.rrect(ctx, tank_x + 10, water_y, tank_w - 20, tank_y + tank_h - water_y - 10, 28)
        wg = cairo.LinearGradient(0, water_y, 0, tank_y + tank_h)
        wg.add_color_stop_rgba(0.0, 0.24, 0.80, 0.94, 0.86)
        wg.add_color_stop_rgba(1.0, 0.08, 0.36, 0.58, 0.96)
        ctx.set_source(wg)
        ctx.fill()

        # Target depth dashed threshold line near bottom of tank!
        target_y = 1520.0
        ctx.set_source_rgb(1.0, 0.84, 0.22)
        ctx.set_line_width(7.0)
        ctx.move_to(tank_x + 24, target_y)
        ctx.line_to(tank_x + tank_w - 24, target_y)
        ctx.stroke()

        # Zero-fade physical portal well centered inside the water column at (cx_h, cy_h)!
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, (0.06, 0.22, 0.36), portal_surf, rim_rgb=(0.14, 0.56, 0.74))

        # Tank glass bold border
        containers.rrect(ctx, tank_x, tank_y, tank_w, tank_h, 36)
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(10.0)
        ctx.stroke()

        # 3 Diving platforms with pure numeric 1, 2, 3 badges (zero English words!)
        ledges = [(640.0, 1, 0.16, 1080.0, False, 52.0), (430.0, 2, 0.42, 1310.0, False, 72.0), (190.0, 3, 0.68, 1565.0, True, 108.0)]
        for ly, dig, u_splash, max_depth, wins, rad in ledges:
            containers.draw_container_tile(ctx, 145.0, ly + 36.0, 210.0, 48.0, self.container, beauty=True)
            _draw_digit_badge(ctx, 72.0, ly - 24.0, dig, r=30.0)

            if u < 0.83:
                u_jump = u_splash - 0.14
                drop_x = cx_h + (dig - 2) * 165.0
                if dig == 3:
                    drop_x = cx_h  # Mega diver plunges straight toward portal then rebounds up-right with ✓!
                if u < u_jump:
                    self._draw_char(ctx, 180.0, ly - rad * 0.8, rad, anomaly=wins, expression="determined", vx=8.0)
                elif u < u_splash:
                    q = (u - u_jump) / 0.14
                    bx = 180.0 + (drop_x - 180.0) * _smooth(q)
                    by = (ly - rad * 0.8) + (water_y - (ly - rad * 0.8)) * (q * q) - 70.0 * math.sin(math.pi * q)
                    self._draw_char(ctx, bx, by, rad, anomaly=wins, squash_x=0.84, squash_y=1.22, expression="determined", vy=14.0)
                else:
                    q = _clamp((u - u_splash) / 0.14)
                    # Plunge down to max_depth then buoyant bob back out of portal zone!
                    plunge = math.sin(math.pi * min(1.0, q * 1.15))
                    by = water_y + (max_depth - water_y) * plunge - (260.0 * _smoother(_clamp((u - 0.75) / 0.08)) if wins else 0.0)
                    bx = drop_x + (390.0 * _smoother(_clamp((u - 0.75) / 0.08)) if wins else 0.0)
                    self._draw_char(
                        ctx, bx, by, rad,
                        anomaly=wins,
                        expression="victory" if wins else "sad",
                        squash_x=1.18 if q < 0.25 else 1.0,
                        squash_y=0.84 if q < 0.25 else 1.0,
                    )
                    # Splash crown droplets + crisp ✓ / ✗ verdict badge!
                    if q < 0.65:
                        sp_h = (130.0 + 180.0 * dig) * math.sin(math.pi * (q / 0.65))
                        for di in range(-3, 4):
                            if di == 0:
                                continue
                            dx = drop_x + di * (34.0 + 22.0 * q)
                            dy = water_y - sp_h * (1.0 - 0.18 * abs(di))
                            ctx.arc(dx, dy, 12.0 + 4.0 * dig, 0.0, math.tau)
                            ctx.set_source_rgba(0.68, 0.95, 1.0, 0.90)
                            ctx.fill_preserve()
                            ctx.set_source_rgb(*INK)
                            ctx.set_line_width(3.5)
                            ctx.stroke()
                    if u < 0.80:
                        _draw_check_or_cross(ctx, drop_x + (140.0 if wins else 0.0), water_y - 95.0, 44.0, is_check=wins)

    # ------------------------------------------------------------------
    # 7. INTERNAL DEATH GEARS (Crusher Gauntlet -> Axle Portal Zoom)
    # ------------------------------------------------------------------
    def _scene_death_gears(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        # Giant cutaway industrial crusher housing
        containers.rrect(ctx, 56, 150, self.W - 112, self.H - 300, 48)
        ctx.set_source_rgb(*th["board"])
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(11.0)
        ctx.stroke()

        gears = (
            [(220.0, 560.0, 235.0, 12, 1.0), (860.0, 560.0, 235.0, 12, -1.0),
             (210.0, 1360.0, 235.0, 12, -1.0), (870.0, 1360.0, 235.0, 12, 1.0)]
            if self.variant == 1
            else [(540.0, 340.0, 210.0, 10, 1.0), (200.0, 960.0, 215.0, 10, -1.0),
                  (880.0, 960.0, 215.0, 10, 1.0), (540.0, 1580.0, 210.0, 10, -1.0)]
        )
        for gx, gy, gr, nt, sgn in gears:
            _draw_gear_wheel(ctx, gx, gy, gr, nt, sgn * u * math.tau * 2.0, th["tile"])

        # Central safe axle portal (zero-fade!)
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf, rim_rgb=th["accent"])

        if u < 0.84:
            n_dodgers = 10
            for i in range(n_dodgers):
                a = i * (math.tau / n_dodgers) + u * math.tau * 1.6
                rad = 265.0 + 95.0 * math.sin(u * math.tau * 4.0 + i * 1.3)
                if u > 0.74:
                    rad += 520.0 * _smoother((u - 0.74) / 0.10)
                bx = cx_h + math.cos(a) * rad
                by = cy_h + math.sin(a) * rad * 1.38
                near_tooth = abs(math.sin(u * math.tau * 4.0 + i * 1.3)) > 0.86
                self._draw_char(
                    ctx, bx, by, 52.0 if i > 0 else 66.0,
                    anomaly=(i == 0),
                    impact=1.0 if near_tooth else 0.0,
                    squash_x=1.20 if near_tooth else 0.96,
                    squash_y=0.82 if near_tooth else 1.04,
                    expression="impact" if near_tooth else "determined",
                    vx=-math.sin(a) * 12.0, vy=math.cos(a) * 12.0,
                )
                if near_tooth and u < 0.74:
                    _draw_spark_burst(ctx, bx, by, 46.0, 0.45, color=th["accent"], n=6)

    # ------------------------------------------------------------------
    # 8. GEAR RAIN (BallVerse Satisfying ASMR Cascade -> Collector Zoom)
    # ------------------------------------------------------------------
    def _scene_gear_rain(self, ctx, u: float, th, cx_h, cy_h, hw, hh, portal_surf) -> None:
        _draw_portal_hole_9x16(ctx, cx_h, cy_h, hw, hh, th["hole"], portal_surf, rim_rgb=th["accent"])

        paddles = (
            [(300, 390, 130, 8, 1), (780, 520, 130, 8, -1), (340, 820, 140, 9, 1),
             (750, 980, 140, 9, -1), (540, 1230, 125, 8, 1)]
            if self.variant == 1
            else [(260, 340, 115, 8, 1), (820, 340, 115, 8, -1), (540, 620, 130, 9, 1),
                  (250, 910, 120, 8, -1), (830, 910, 120, 8, 1), (360, 1210, 110, 7, 1), (720, 1210, 110, 7, -1)]
        )
        for gx, gy, gr, nt, sgn in paddles:
            _draw_gear_wheel(ctx, gx, gy, gr, nt, sgn * u * math.tau * 2.0, th["tile"], hub_r=22.0)

        # Collector funnel walls leading into bottom 9:16 hole
        for sx in (-1.0, 1.0):
            ctx.move_to(cx_h + sx * 420, 1360)
            ctx.line_to(cx_h + sx * (hw * 0.62), cy_h - hh * 0.50)
            ctx.set_source_rgb(*INK)
            ctx.set_line_width(20.0)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.stroke()

        if u < 0.84:
            n_drops = 24 if self.variant == 1 else 32
            spread_out = _smoother(_clamp((u - 0.74) / 0.10))
            for i in range(n_drops):
                p = (u * 1.35 + i / float(n_drops)) % 1.0
                lane_x = 180.0 + ((i * 137) % 720)
                bx = lane_x + 75.0 * math.sin(p * math.tau * 2.5 + i)
                # Converge toward funnel, then part around hole rim during dive!
                conv = _smooth(_clamp((p - 0.65) / 0.35))
                bx = bx * (1.0 - 0.55 * conv) + cx_h * (0.55 * conv)
                bx += (1 if i % 2 == 0 else -1) * 440.0 * spread_out
                by = 90.0 + p * (cy_h - hh * 0.60 - 90.0)
                bounce = abs(math.sin(p * math.pi * 5.0)) < 0.16
                self._draw_char(
                    ctx, bx, by, 40.0 if i > 0 else 56.0,
                    anomaly=(i == 0),
                    squash_x=1.18 if bounce else 0.94,
                    squash_y=0.84 if bounce else 1.06,
                    expression="happy" if not bounce else "impact",
                    vy=12.0,
                )

    # ------------------------------------------------------------------
    # 9. MERGE / SPLIT (Analytical Periodic Seam — Swap Proof #3)
    # ------------------------------------------------------------------
    def _scene_merge_split(self, ctx, u: float, th) -> None:
        W, H = self.W, self.H
        cx, cy = W * 0.5, H * 0.50

        # Circular containment arena
        ctx.arc(cx, cy, 445.0, 0.0, math.tau)
        ctx.set_source_rgba(*th["board"], 0.22)
        ctx.fill_preserve()
        ctx.set_source_rgb(*INK)
        ctx.set_line_width(12.0)
        ctx.stroke()

        # Exact C^1-continuous periodic orbit + pairwise fusion 8 -> 4 -> 2 -> 1 HUGE hero -> mitotic split back to exact u=0!
        # Fusion envelope f_merge(u): 0 at u=0.0, rises smoothly to 1.0 at u=0.72..0.82, snaps back smoothly to 0.0 at u=1.0
        # with f_merge(0) == f_merge(1) == 0 and f_merge'(0) == f_merge'(1) == 0!
        if u < 0.76:
            fm = _smoother(u / 0.72)
        elif u < 0.84:
            fm = 1.0
        else:
            fm = 1.0 - _smoother((u - 0.84) / 0.16)

        orbit_r = 305.0 * (1.0 - fm)
        base_ang = u * math.tau * 2.0  # exact 2 full revolutions per cycle -> continuous non-zero velocity at u=0 & u=1!

        if fm > 0.94:
            # Colossal merged hero filling screen center, quivering before mitotic pop!
            pulse = 1.0 + 0.08 * math.sin((u - 0.74) * math.tau * 12.0)
            self._draw_char(
                ctx, cx, cy, 225.0 * pulse,
                role="hero",
                squash_x=pulse, squash_y=2.0 - pulse,
                expression="shocked" if u > 0.80 else "victory",
            )
        else:
            for i in range(8):
                # Pairwise angular clustering as fm climbs!
                pair_center = (i // 2) * (math.tau / 4.0)
                indiv_ang = i * (math.tau / 8.0)
                ang = base_ang + indiv_ang * (1.0 - 0.65 * fm) + pair_center * (0.65 * fm)
                bx = cx + math.cos(ang) * orbit_r
                by = cy + math.sin(ang) * orbit_r * 1.18
                rad = 64.0 + 110.0 * (fm ** 1.6)
                self._draw_char(
                    ctx, bx, by, rad,
                    anomaly=(i == 0),
                    squash_x=1.06, squash_y=0.95,
                    expression="happy" if fm < 0.6 else "determined",
                    vx=-math.sin(ang) * 14.0, vy=math.cos(ang) * 14.0,
                )

    def render_frame_bytes(self, frame_num: int, total_frames: int) -> bytes:
        u = (frame_num - 1) / float(total_frames)
        ctx = cairo.Context(self.surface)
        ctx.save()
        if self.engine != "merge_split":
            cx_h, cy_h, hw, hh = self._hole_rect()
            _apply_zero_fade_droste_camera(ctx, self.W, self.H, u, cx_h, cy_h, hw, hh, u_dive=0.75)
        self._draw_world(ctx, u, portal_surf=self.seed_surf)
        ctx.restore()
        self.surface.flush()
        return bytes(self.surface.get_data())

    def render_hero_thumbnail_rgb(self) -> np.ndarray:
        """
        Renders a 1080x1920 wordless thumbnail featuring the scene PLUS a HUGE foreground hero
        character (diameter ~520px, zero text, zero clipped edges) so mobile CTR pops immediately!
        """
        tsurf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        ctx = cairo.Context(tsurf)
        u_beat = ENGINE_SPECS[self.engine]["beat_ratio"] * 0.85
        self._draw_world(ctx, u_beat, portal_surf=self.seed_surf)

        # Subtle lower radial spotlight + HUGE foreground hero reaction character (no words!)
        rg = cairo.RadialGradient(self.W * 0.50, self.H * 0.72, 40.0, self.W * 0.50, self.H * 0.72, 420.0)
        rg.add_color_stop_rgba(0.0, 1.0, 0.98, 0.88, 0.55)
        rg.add_color_stop_rgba(1.0, 1.0, 0.98, 0.88, 0.0)
        ctx.set_source(rg)
        ctx.paint()

        self._draw_char(
            ctx, self.W * 0.50, self.H * 0.73, 235.0,
            role="hero",
            expression="shocked" if self.engine in ("washing_machine_brick", "push_bigger_off", "internal_death_gears") else "victory",
            squash_x=1.04, squash_y=0.97,
            vx=8.0, vy=-4.0,
        )
        tsurf.flush()
        bgra = np.frombuffer(tsurf.get_data(), dtype=np.uint8).reshape((self.H, self.W, 4))
        return bgra[:, :, 2::-1].copy()
