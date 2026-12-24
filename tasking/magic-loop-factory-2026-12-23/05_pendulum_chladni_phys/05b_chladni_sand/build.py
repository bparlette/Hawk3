#!/usr/bin/env python3
"""
05_pendulum_chladni_phys/05b_chladni_sand/build.py — CHLADNI CYMATICS RESONANCE PLATE (2D/Physics)

Spec:
- Dark brushed-steel vibrating Chladni plate (overhead 9:16, warm 3000K grazing key light,
  chamfered brass corner bolts & central acoustic transducer) with 56,000 micro-lit gold
  sand grains simulated via vectorized nodal-line potential:
    psi(x, y; n, m) = cos(n*pi*x)*cos(m*pi*y) - cos(m*pi*x)*cos(n*pi*y)
- Sweeps through 4 rising harmonic modes (n, m) synced to warm Shepard harmonic tones,
  holding a razor-sharp 90% cathedral mandala at F0240-F0265 before a brief high-energy
  resonant scatter morphs seamlessly back into Frame 1's mode at virtual F0361 == F0001!
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
ROOT_DIR = THIS_DIR.parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import harness_2d as h2d
from harness_2d import cairo

N_GRAINS = 56000
TOTAL_FRAMES = 360


def chladni_psi_and_grad(x: np.ndarray, y: np.ndarray, n: float, m: float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Evaluates Chladni eigenfunction psi(x, y) and analytic gradient (dpsi/dx, dpsi/dy)
    on normalized plate coordinates x in [-1, 1], y in [-1.72, 1.72].
    """
    # Scale y by aspect factor so rectangular 9:16 plate supports square-symmetric & tall mandalas!
    ys = y / 1.72
    npi = n * math.pi
    mpi = m * math.pi

    cnx = np.cos(npi * x)
    snx = np.sin(npi * x)
    cmy = np.cos(mpi * ys)
    smy = np.sin(mpi * ys)

    cmx = np.cos(mpi * x)
    smx = np.sin(mpi * x)
    cny = np.cos(npi * ys)
    sny = np.sin(npi * ys)

    psi = cnx * cmy - cmx * cny
    dpsidx = -npi * snx * cmy + mpi * smx * cny
    dpsidy = (-mpi * cnx * smy + npi * cmx * sny) / 1.72
    return psi, dpsidx, dpsidy


def mode_weights(frame_idx: int) -> tuple[list[tuple[float, float, float]], float]:
    """
    Returns ([(weight, n, m), ...], jitter_amp) for frame f in 1..360.
    Strictly periodic mod 360 so force & excitation at virtual F0361 equal F0001!
    - F0001..F0075: Mode A (2, 5) — bold sweeping golden cathedral arches
    - F0076..F0155: Mode B (3, 7) — intricate 6-petal lattice
    - F0156..F0220: Mode C (4, 9) — dense diamond mosaic
    - F0221..F0272: Mode D (5, 8) + 0.55*(3, 11) — 90-95% RAZOR-SHARP MANDALA HOLD (F0240-F0265!)
    - F0273..F0312: High-energy resonant overtone scatter burst
    - F0313..F0360: Re-condenses smoothly back into Mode A (2, 5) across seam!
    """
    u = ((frame_idx - 1) % TOTAL_FRAMES) / float(TOTAL_FRAMES)

    def win(u_val, c, hw, sharp=14.0):
        # Circular distance on [0, 1)
        d = abs(((u_val - c + 0.5) % 1.0) - 0.5)
        return 1.0 / (1.0 + math.exp(sharp * (d - hw) / max(0.01, hw)))

    # Mode A wraps seamlessly across u = 0.0 / 1.0 (active u in [0.87..1.0] U [0.0..0.21])
    w_a = win(u, 0.04, 0.165)
    w_b = win(u, 0.31, 0.115)
    w_c = win(u, 0.51, 0.100)
    w_d = win(u, 0.695, 0.095)  # peaks across F0240..F0265 (u = 0.664..0.733)!
    w_s = win(u, 0.815, 0.045)  # brief high-energy scatter F0277..F0309!

    tot = w_a + w_b + w_c + w_d + w_s + 1e-8
    modes = []
    if w_a > 1e-3:
        modes.append((w_a / tot, 2.0, 5.0))
    if w_b > 1e-3:
        modes.append((w_b / tot, 3.0, 7.0))
    if w_c > 1e-3:
        modes.append((w_c / tot, 4.0, 9.0))
    if w_d > 1e-3:
        modes.append((0.72 * w_d / tot, 5.0, 8.0))
        modes.append((0.45 * w_d / tot, 3.0, 11.0))
    if w_s > 1e-3:
        modes.append((w_s / tot, 7.0, 12.0))

    # Acoustic jitter: ultra-crisp quiet lock during F0240-F0265 mandala hold, energetic surge during scatter!
    hold_lock = math.exp(-((u - 0.70) / 0.042) ** 2)
    scatter_surge = math.exp(-((u - 0.815) / 0.036) ** 2)
    jitter = 0.014 * (1.0 - 0.72 * hold_lock) + 0.052 * scatter_surge
    return modes, jitter


def simulate_cyclic_grains() -> list[tuple[np.ndarray, np.ndarray]]:
    """
    Runs 2 full 360-frame cycles (warmup cycle + recorded limit-cycle) with periodic RNG seeds
    so every grain's trajectory converges to a true 360-frame periodic attractor (F0361 == F0001
    with continuous non-zero sand drift and zero seam jump!).
    """
    rng0 = np.random.default_rng(20261223)
    x = rng0.uniform(-0.97, 0.97, size=N_GRAINS).astype(np.float32)
    y = rng0.uniform(-1.68, 1.68, size=N_GRAINS).astype(np.float32)
    vx = np.zeros(N_GRAINS, dtype=np.float32)
    vy = np.zeros(N_GRAINS, dtype=np.float32)

    # Pre-generate 360 periodic micro-vibration random kick fields so cycle 2 sees identical forcing
    kick_seeds = [50000 + f * 131 for f in range(TOTAL_FRAMES)]

    # Run 3 cycles (cycles 0 & 1 converge onto the exact periodic limit cycle; cycle 2 is recorded!)
    # Because force = -grad(V) + periodic_kick(f mod 360) with strong damping, trajectories contract
    # exponentially onto a unique 360-periodic orbit!
    recorded: list[tuple[np.ndarray, np.ndarray]] = []
    n_cycles = 3
    for cyc in range(n_cycles):
        for f_zero in range(TOTAL_FRAMES):
            f_num = f_zero + 1
            modes, jitter = mode_weights(f_num)

            # 2 substeps per frame for crisp Chladni nodal convergence
            r_step = np.random.default_rng(kick_seeds[f_zero])
            kx = r_step.standard_normal(N_GRAINS, dtype=np.float32)
            ky = r_step.standard_normal(N_GRAINS, dtype=np.float32)

            for sub in range(2):
                psi_tot = np.zeros(N_GRAINS, dtype=np.float32)
                gx_tot = np.zeros(N_GRAINS, dtype=np.float32)
                gy_tot = np.zeros(N_GRAINS, dtype=np.float32)
                for w, n, m in modes:
                    p, gx, gy = chladni_psi_and_grad(x, y, n, m)
                    psi_tot += w * p
                    gx_tot += w * gx
                    gy_tot += w * gy

                # Signed Euclidean Newton-Raphson projection onto nodal curves psi == 0:
                # prevents high-harmonic overshoot and fills 100% of continuous golden Chladni curves evenly!
                gnorm = np.sqrt(gx_tot * gx_tot + gy_tot * gy_tot + 0.35)
                step_d = np.clip(psi_tot / gnorm, -0.085, 0.085)
                fx = -0.34 * step_d * (gx_tot / gnorm)
                fy = -0.34 * step_d * (gy_tot / gnorm)

                # Acoustic plate vibration kicks grains strongly at antinodes (|psi| large) and leaves nodes calm!
                amp = (0.05 + np.abs(psi_tot) * 0.85) * jitter
                vx = 0.42 * vx + fx + kx * amp
                vy = 0.42 * vy + fy + ky * amp

                x = np.clip(x + vx, -0.965, 0.965)
                y = np.clip(y + vy, -1.675, 1.675)

            if cyc == n_cycles - 1:
                recorded.append((x.copy(), y.copy()))

    return recorded


def draw_brushed_steel_plate(canvas: h2d.CairoFrameCanvas, dx_sh: float, dy_sh: float) -> tuple[float, float, float, float]:
    """Draws the overhead 9:16 machined dark brushed-steel Chladni plate + brass corner bolts onto Cairo base."""
    W, H = canvas.width, canvas.height
    ctx = canvas.ctx
    canvas.clear(bg_rgb=(0.016, 0.018, 0.024))

    px = W * 0.075 + dx_sh
    py = H * 0.055 + dy_sh
    pw = W * 0.850
    ph = H * 0.890
    rad = W * 0.036

    def rounded_rect(c, x, y, w, h, r):
        c.new_sub_path()
        c.arc(x + w - r, y + r, r, -math.pi * 0.5, 0.0)
        c.arc(x + w - r, y + h - r, r, 0.0, math.pi * 0.5)
        c.arc(x + r, y + h - r, r, math.pi * 0.5, math.pi)
        c.arc(x + r, y + r, r, math.pi, math.pi * 1.5)
        c.close_path()

    # Soft studio contact shadow beneath the suspended Chladni plate
    for i in range(4):
        sp = (i + 1) * (W * 0.008)
        rounded_rect(ctx, px - sp * 0.4, py + sp * 0.9, pw + sp * 0.8, ph + sp * 0.8, rad + sp * 0.5)
        ctx.set_source_rgba(0.0, 0.0, 0.0, 0.24 - i * 0.045)
        ctx.fill()

    # Chamfered machined brass outer bevel rim
    rounded_rect(ctx, px - W * 0.006, py - W * 0.006, pw + W * 0.012, ph + W * 0.012, rad + W * 0.005)
    rim_grad = cairo.LinearGradient(px, py, px + pw, py + ph)
    rim_grad.add_color_stop_rgb(0.0, 0.68, 0.52, 0.24)
    rim_grad.add_color_stop_rgb(0.5, 0.22, 0.24, 0.29)
    rim_grad.add_color_stop_rgb(1.0, 0.46, 0.36, 0.18)
    ctx.set_source(rim_grad)
    ctx.fill()

    # Dark brushed-steel plate face grazed by warm 3000K upper-left key light & cool 6000K lower-right rim
    rounded_rect(ctx, px, py, pw, ph, rad)
    plate_grad = cairo.LinearGradient(px, py, px + pw, py + ph)
    plate_grad.add_color_stop_rgb(0.0, 0.095, 0.094, 0.102)
    plate_grad.add_color_stop_rgb(0.45, 0.052, 0.056, 0.068)
    plate_grad.add_color_stop_rgb(1.0, 0.036, 0.044, 0.058)
    ctx.set_source(plate_grad)
    ctx.fill()

    # Fine horizontal brushed-metal anisotropic sheen lines
    ctx.save()
    rounded_rect(ctx, px, py, pw, ph, rad)
    ctx.clip()
    rng_b = np.random.default_rng(77)
    for _ in range(110):
        yy = py + float(rng_b.uniform(0.0, ph))
        al = float(rng_b.uniform(0.012, 0.036))
        ctx.set_source_rgba(1.0, 0.94, 0.84, al)
        ctx.set_line_width(max(1.0, W / 1080.0))
        ctx.move_to(px, yy)
        ctx.line_to(px + pw, yy)
        ctx.stroke()
    ctx.restore()

    # 4 machined brushed-brass corner clamp bolts + central acoustic transducer cap
    bolt_offs = [
        (px + W * 0.048, py + W * 0.048, W * 0.018),
        (px + pw - W * 0.048, py + W * 0.048, W * 0.018),
        (px + W * 0.048, py + ph - W * 0.048, W * 0.018),
        (px + pw - W * 0.048, py + ph - W * 0.048, W * 0.018),
        (px + pw * 0.5, py + ph * 0.5, W * 0.026),
    ]
    for bx, by, br in bolt_offs:
        bg = cairo.RadialGradient(bx - br * 0.3, by - br * 0.3, br * 0.1, bx, by, br)
        bg.add_color_stop_rgb(0.0, 0.98, 0.84, 0.46)
        bg.add_color_stop_rgb(0.7, 0.68, 0.50, 0.20)
        bg.add_color_stop_rgb(1.0, 0.22, 0.16, 0.07)
        ctx.arc(bx, by, br, 0.0, math.tau)
        ctx.set_source(bg)
        ctx.fill()

    return px, py, pw, ph


def splat_gold_grains(
    x: np.ndarray,
    y: np.ndarray,
    px: float,
    py: float,
    pw: float,
    ph: float,
    W: int,
    H: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Vectorized sub-pixel bilinear splat of 56,000 micro-lit 24k gold sand grains + specular bloom."""
    cx = px + pw * 0.5 + x * (pw * 0.475)
    cy = py + ph * 0.5 + (y / 1.72) * (ph * 0.475)

    ix = np.clip(cx.astype(np.int32), 1, W - 3)
    iy = np.clip(cy.astype(np.int32), 1, H - 3)
    fx = (cx - ix).astype(np.float32)
    fy = (cy - iy).astype(np.float32)

    dens = np.zeros((H, W), dtype=np.float32)
    np.add.at(dens, (iy, ix), (1.0 - fx) * (1.0 - fy))
    np.add.at(dens, (iy, ix + 1), fx * (1.0 - fy))
    np.add.at(dens, (iy + 1, ix), (1.0 - fx) * fy)
    np.add.at(dens, (iy + 1, ix + 1), fx * fy)

    # Widen grain radius slightly so golden sand ridges sparkle boldly on phone screens
    import cv2
    dens = cv2.GaussianBlur(dens, (3, 3), sigmaX=0.75, sigmaY=0.75) * 1.85

    # Grazing 3000K upper-left micro-relief shading from density gradient!
    gx = np.roll(dens, -1, axis=1) - np.roll(dens, 1, axis=1)
    gy = np.roll(dens, -1, axis=0) - np.roll(dens, 1, axis=0)
    relief = np.clip(0.68 - 0.26 * (gx + gy), 0.28, 1.42)

    # Rich 24k gold base + hot white-gold specular ridge highlights
    cov = 1.0 - np.exp(-dens * 1.15)
    spec = np.clip((dens - 1.10) * 0.52, 0.0, 1.0)

    rgb = np.zeros((H, W, 3), dtype=np.float32)
    rgb[:, :, 0] = np.clip((cov * 238.0 * relief) + spec * 95.0, 0.0, 255.0)
    rgb[:, :, 1] = np.clip((cov * 182.0 * relief) + spec * 88.0, 0.0, 255.0)
    rgb[:, :, 2] = np.clip((cov * 72.0 * relief) + spec * 65.0, 0.0, 255.0)

    glow = np.zeros((H, W, 3), dtype=np.float32)
    glow[:, :, 0] = spec * 135.0 + cov * 26.0
    glow[:, :, 1] = spec * 98.0 + cov * 17.0
    glow[:, :, 2] = spec * 36.0 + cov * 4.0
    return rgb, glow


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", choices=["r1", "r2", "r3"], default="r1")
    ap.add_argument("--out-dir", default="")
    args = ap.parse_args()

    base_dir = Path(args.out_dir) if args.out_dir else THIS_DIR
    rnd = args.round
    W, H = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    out_dir = base_dir / f"_frames_{rnd}"
    out_dir.mkdir(parents=True, exist_ok=True)

    states = simulate_cyclic_grains()
    canvas = h2d.CairoFrameCanvas(W, H, grain_pct=0.018)
    trail = h2d.TrailBuffer(W, H, decay=0.58)

    if rnd == "r1":
        target_set = {1, 252, 360}
    elif rnd == "r2":
        cs = [int(round(1 + i * (359.0 / 19.0))) for i in range(20)]
        seam = list(range(351, 361)) + list(range(1, 11))
        target_set = set(cs + seam)
    else:
        target_set = set(range(1, TOTAL_FRAMES + 1))

    # Warm trail buffer over last 12 frames of cycle so F0001's motion-blur trail matches virtual F0361!
    for f_warm in range(TOTAL_FRAMES - 11, TOTAL_FRAMES + 1):
        x, y = states[f_warm - 1]
        dx_sh, dy_sh = h2d.micro_shake(f_warm, TOTAL_FRAMES, amp_px=1.6 * (W / 1080.0))
        px, py, pw, ph = draw_brushed_steel_plate(canvas, dx_sh, dy_sh)
        g_rgb, g_glow = splat_gold_grains(x, y, px, py, pw, ph, W, H)
        canvas.composite_rgb(frame_seed=f_warm, extra_rgb=g_rgb, extra_glow=g_glow, trail=trail, trail_blend=0.28, bloom_gain=0.85)

    saved = 0
    for f_num in range(1, TOTAL_FRAMES + 1):
        x, y = states[f_num - 1]
        dx_sh, dy_sh = h2d.micro_shake(f_num, TOTAL_FRAMES, amp_px=1.6 * (W / 1080.0))
        px, py, pw, ph = draw_brushed_steel_plate(canvas, dx_sh, dy_sh)
        g_rgb, g_glow = splat_gold_grains(x, y, px, py, pw, ph, W, H)
        if f_num in target_set:
            canvas.save_png(
                out_dir / f"frame_{f_num:04d}.png",
                frame_seed=f_num,
                extra_rgb=g_rgb,
                extra_glow=g_glow,
                trail=trail,
                trail_blend=0.28,
                bloom_gain=0.85,
            )
            saved += 1
        else:
            canvas.composite_rgb(frame_seed=f_num, extra_rgb=g_rgb, extra_glow=g_glow, trail=trail, trail_blend=0.28, bloom_gain=0.85)

    print(f"DONE_RENDER round={rnd} frames={saved} dir={out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
