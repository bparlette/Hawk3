"""
harness_2d.py — Cinema-Grade Shared 2D / Mathematical Physics Renderer
(`pycairo` + `numpy` + OpenCV Gaussian Bloom, Motion-Blur Trail Buffer,
1.8% Organic Film Grain, Periodic Micro-Camera Shake, Crisp PNG Export).

Used by Carbon's `05b_chladni_sand` and ready for Neon's Prompt-2 2D/pymunk builds.
"""

from __future__ import annotations

import math
import os
from pathlib import Path
try:
    import cairo
except ImportError:
    if Path("/opt/homebrew/lib/libcairo.2.dylib").exists():
        os.environ.setdefault("DYLD_FALLBACK_LIBRARY_PATH", "/opt/homebrew/lib")
    import cairocffi as cairo
    cairo.install_as_pycairo()
import cv2
import numpy as np
from PIL import Image

TOTAL_FRAMES = 360
FPS = 60


def micro_shake(frame: int, total_frames: int = TOTAL_FRAMES, amp_px: float = 3.2, seed: int = 7) -> tuple[float, float]:
    """Exact integer-harmonic micro-camera shake so virtual F0361 == F0001 with continuous velocity."""
    u = ((frame - 1) % total_frames) / float(total_frames)
    tau = 2.0 * math.pi
    dx = amp_px * (0.60 * math.sin(3 * tau * u + seed) + 0.40 * math.cos(7 * tau * u + seed * 1.7))
    dy = amp_px * (0.55 * math.cos(4 * tau * u + seed * 0.9) + 0.45 * math.sin(9 * tau * u + seed * 2.3))
    return dx, dy


class TrailBuffer:
    """Exponential motion-blur accumulation buffer (float32 RGB in [0..255])."""

    def __init__(self, width: int = 1080, height: int = 1920, decay: float = 0.65):
        self.width = int(width)
        self.height = int(height)
        self.decay = float(decay)
        self.accum = np.zeros((self.height, self.width, 3), dtype=np.float32)

    def reset(self):
        self.accum.fill(0.0)

    def step(self, rgb_float: np.ndarray, blend: float = 0.42) -> np.ndarray:
        self.accum = self.accum * self.decay + rgb_float * (1.0 - self.decay)
        return np.clip(rgb_float * (1.0 - blend) + self.accum * blend, 0.0, 255.0)


class CairoFrameCanvas:
    """Dual-surface pycairo canvas (base + additive bloom layer) with 1.8% organic film grain."""

    def __init__(self, width: int = 1080, height: int = 1920, grain_pct: float = 0.018):
        self.width = int(width)
        self.height = int(height)
        self.grain_pct = float(grain_pct)
        self.base_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.width, self.height)
        self.glow_surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.width, self.height)
        self.ctx = cairo.Context(self.base_surf)
        self.glow_ctx = cairo.Context(self.glow_surf)

    def clear(self, bg_rgb=(0.03, 0.035, 0.045)):
        self.ctx.identity_matrix()
        self.ctx.set_operator(cairo.OPERATOR_SOURCE)
        self.ctx.set_source_rgba(bg_rgb[0], bg_rgb[1], bg_rgb[2], 1.0)
        self.ctx.paint()
        self.ctx.set_operator(cairo.OPERATOR_OVER)

        self.glow_ctx.identity_matrix()
        self.glow_ctx.set_operator(cairo.OPERATOR_CLEAR)
        self.glow_ctx.paint()
        self.glow_ctx.set_operator(cairo.OPERATOR_ADD)

    def _surface_to_rgb(self, surf: cairo.ImageSurface) -> np.ndarray:
        surf.flush()
        buf = np.frombuffer(memoryview(surf.get_data()), dtype=np.uint8).reshape((self.height, self.width, 4))
        # Cairo ARGB32 on little-endian macOS/x64 stores BGRA in memory
        return buf[:, :, [2, 1, 0]].astype(np.float32)

    def composite_rgb(
        self,
        frame_seed: int = 1,
        bloom_sigma: tuple[float, float] = (10.0, 32.0),
        bloom_gain: float = 0.95,
        extra_rgb: np.ndarray | None = None,
        extra_glow: np.ndarray | None = None,
        trail: TrailBuffer | None = None,
        trail_blend: float = 0.35,
    ) -> np.ndarray:
        rgb = self._surface_to_rgb(self.base_surf)
        if extra_rgb is not None:
            rgb = np.clip(rgb + extra_rgb, 0.0, 255.0)

        glow = self._surface_to_rgb(self.glow_surf)
        if extra_glow is not None:
            glow = glow + extra_glow

        if float(np.max(glow)) > 0.5 and bloom_gain > 0.0:
            scale = self.width / 1080.0
            s1 = max(1.2, bloom_sigma[0] * scale)
            s2 = max(2.5, bloom_sigma[1] * scale)
            b1 = cv2.GaussianBlur(glow, (0, 0), sigmaX=s1, sigmaY=s1)
            b2 = cv2.GaussianBlur(glow, (0, 0), sigmaX=s2, sigmaY=s2)
            rgb = rgb + (0.65 * b1 + 0.55 * b2) * bloom_gain

        if trail is not None:
            rgb = trail.step(rgb, blend=trail_blend)

        # Subtle radial studio vignette
        yy = np.linspace(-1.0, 1.0, self.height, dtype=np.float32)[:, None]
        xx = np.linspace(-1.0, 1.0, self.width, dtype=np.float32)[None, :]
        vig = 1.0 - 0.22 * np.clip(xx * xx * 0.8 + yy * yy * 0.7, 0.0, 1.4)
        rgb *= vig[:, :, None]

        # 1.8% organic film grain (deterministic per frame)
        if self.grain_pct > 0.0:
            rng = np.random.default_rng(10007 + int(frame_seed) * 7919)
            grain = rng.normal(0.0, 255.0 * self.grain_pct, size=(self.height, self.width, 1)).astype(np.float32)
            rgb = rgb + grain

        return np.clip(rgb, 0.0, 255.0).astype(np.uint8)

    def save_png(self, out_path: str | Path, frame_seed: int = 1, **kwargs) -> np.ndarray:
        arr = self.composite_rgb(frame_seed=frame_seed, **kwargs)
        out = Path(out_path)
        out.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(arr, mode="RGB").save(out)
        return arr


# ---------------------------------------------------------------------------
# Loop Soup Cartoon Art Style Helpers (from bparlette/loop-soup cast/rig)
# Warm parchment backdrop, #1A1822 bold ink outlines, pastel-pop cel fills,
# white comic highlight crescents, velocity-tracking cartoon eyes, ink stars.
# ---------------------------------------------------------------------------

LOOPSOUP_INK = (26 / 255.0, 24 / 255.0, 34 / 255.0)
LOOPSOUP_BG = (247 / 255.0, 240 / 255.0, 217 / 255.0)       # warm cream parchment
LOOPSOUP_BG_DOT = (232 / 255.0, 222 / 255.0, 194 / 255.0)   # subtle wallpaper dots
LOOPSOUP_COLORS = [
    (0.52, 0.90, 0.88),  # Boggs mint-teal
    (0.98, 0.64, 0.72),  # Wife bubblegum pink
    (0.99, 0.84, 0.32),  # Kid sunny yellow
    (0.72, 0.62, 0.94),  # Boss soft lavender
    (0.98, 0.64, 0.28),  # Cat tangerine orange
    (0.48, 0.78, 0.96),  # Sky blue
    (0.94, 0.36, 0.42),  # Coral red
    (0.54, 0.86, 0.56),  # Mint leaf green
]


def draw_loopsoup_paper_bg(canvas: CairoFrameCanvas):
    """Warm parchment cartoon backdrop with subtle halftone wallpaper dots (zero dark void)."""
    W, H = canvas.width, canvas.height
    ctx = canvas.ctx
    canvas.clear(bg_rgb=LOOPSOUP_BG)

    # Soft warm radial vignette at paper edges
    bg_g = cairo.RadialGradient(W * 0.5, H * 0.48, W * 0.15, W * 0.5, H * 0.5, H * 0.68)
    bg_g.add_color_stop_rgba(0.0, 1.00, 0.98, 0.92, 0.45)
    bg_g.add_color_stop_rgba(1.0, 0.86, 0.80, 0.66, 0.35)
    ctx.set_source(bg_g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Subtle comic wallpaper polka dots
    sc = W / 1080.0
    step = int(round(68 * sc))
    dot_r = 3.2 * sc
    ctx.set_source_rgba(*LOOPSOUP_BG_DOT, 0.85)
    for row, y in enumerate(range(step // 2, H, step)):
        x_off = (step // 2) if (row % 2) else 0
        for x in range(x_off, W, step):
            ctx.arc(x, y, dot_r, 0.0, math.tau)
            ctx.fill()


def draw_loopsoup_ball(
    ctx,
    px: float,
    py: float,
    r: float,
    color: tuple[float, float, float],
    scale: float = 1.0,
    look_dx: float = 0.0,
    look_dy: float = 0.0,
    alpha: float = 1.0,
    with_eyes: bool = True,
):
    """Bold-inked 2-tone cel-shaded Loop Soup ball with white highlight and optional cartoon eyes."""
    if alpha <= 0.02:
        return
    # Soft drop shadow offset
    ctx.arc(px + 5.0 * scale, py + 7.0 * scale, r, 0.0, math.tau)
    ctx.set_source_rgba(*LOOPSOUP_INK, 0.16 * alpha)
    ctx.fill()

    # Main pastel cel fill
    ctx.arc(px, py, r, 0.0, math.tau)
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)
    ctx.fill()

    # Crisp bottom-right cel shadow crescent (clipped inside ball)
    ctx.save()
    ctx.arc(px, py, r, 0.0, math.tau)
    ctx.clip()
    ctx.arc(px - r * 0.22, py - r * 0.22, r * 1.02, 0.0, math.tau)
    ctx.set_source_rgba(min(1.0, color[0] * 1.12), min(1.0, color[1] * 1.12), min(1.0, color[2] * 1.12), 0.35 * alpha)
    ctx.fill()
    # White comic shine oval upper-left
    ctx.arc(px - r * 0.34, py - r * 0.36, r * 0.20, 0.0, math.tau)
    ctx.set_source_rgba(1.0, 1.0, 1.0, 0.72 * alpha)
    ctx.fill()
    ctx.restore()

    # Bold #1A1822 comic ink outline
    ctx.set_line_width(max(2.5, 6.5 * scale))
    ctx.arc(px, py, r, 0.0, math.tau)
    ctx.set_source_rgba(*LOOPSOUP_INK, alpha)
    ctx.stroke()

    if with_eyes and r >= 14.0 * scale:
        # Cute Boggs-style googly cartoon eyes tracking motion direction!
        lm = math.hypot(look_dx, look_dy)
        lx = (look_dx / lm) if lm > 1e-5 else 0.0
        ly = (look_dy / lm) if lm > 1e-5 else 0.0
        eye_r = r * 0.28
        sep = r * 0.31
        ey = py - r * 0.06
        for sgn in (-1.0, 1.0):
            ex = px + sgn * sep
            ctx.arc(ex, ey, eye_r, 0.0, math.tau)
            ctx.set_source_rgba(1.0, 1.0, 1.0, alpha)
            ctx.fill()
            ctx.set_line_width(max(1.8, 3.6 * scale))
            ctx.arc(ex, ey, eye_r, 0.0, math.tau)
            ctx.set_source_rgba(*LOOPSOUP_INK, alpha)
            ctx.stroke()
            # Pupil tracking velocity
            ctx.arc(ex + lx * eye_r * 0.36, ey + ly * eye_r * 0.36, eye_r * 0.44, 0.0, math.tau)
            ctx.set_source_rgba(*LOOPSOUP_INK, alpha)
            ctx.fill()


def draw_loopsoup_star(ctx, x: float, y: float, r: float, color=(1.0, 0.84, 0.32), scale: float = 1.0, alpha: float = 1.0):
    """5-point comic star with bold #1A1822 ink outline."""
    if r <= 2.0 or alpha <= 0.02:
        return
    ctx.new_sub_path()
    for i in range(10):
        ang = -math.pi * 0.5 + i * math.pi / 5.0
        rr = r if (i % 2 == 0) else r * 0.46
        px, py = x + rr * math.cos(ang), y + rr * math.sin(ang)
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    ctx.set_source_rgba(color[0], color[1], color[2], alpha)
    ctx.fill_preserve()
    ctx.set_line_width(max(2.0, 4.5 * scale))
    ctx.set_source_rgba(*LOOPSOUP_INK, alpha)
    ctx.stroke()
