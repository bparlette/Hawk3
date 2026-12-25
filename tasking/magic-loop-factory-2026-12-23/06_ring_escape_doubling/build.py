#!/usr/bin/env python3
"""
06_ring_escape_doubling/build.py — ROTATING RING ESCAPE (DOUBLING BALLS, 2D Physics)

- 1080x1920, true 60fps, 6.0s = 360 frames, zero burned text.
- Rotating notched metallic ring (exact integer revolutions per 360f).
- Specular glowing balls bounce inside under gravity; each escape through the spinning
  notch triggers a ring flash, Shepard pitch climb, and spawns 2 new balls inside
  (1 -> 2 -> 4 -> 8 -> up to --max-balls).
- Seamless loop (F0312..F0361): luminous central vortex glides all balls smoothly back
  into the exact F0001 hero sphere position & velocity at virtual F0361 == F0001.
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
import numpy as np

THIS_DIR = Path(__file__).resolve().parent
ROOT_DIR = THIS_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import harness_2d as h2d
from harness_2d import cairo
import synth_audio

TOTAL_FRAMES = 360

PALETTES = {
    "gold":    {"bg": (0.015, 0.017, 0.024), "ring": (0.98, 0.78, 0.28), "accent": (1.00, 0.90, 0.55), "balls": [(1.00, 0.78, 0.24), (1.00, 0.54, 0.16), (0.98, 0.92, 0.72), (0.96, 0.36, 0.22)]},
    "cyber":   {"bg": (0.012, 0.015, 0.028), "ring": (0.20, 0.88, 1.00), "accent": (0.95, 0.32, 0.92), "balls": [(0.18, 0.92, 1.00), (0.96, 0.26, 0.84), (0.48, 0.98, 0.72), (0.62, 0.42, 1.00)]},
    "ruby":    {"bg": (0.020, 0.012, 0.018), "ring": (1.00, 0.22, 0.34), "accent": (1.00, 0.76, 0.32), "balls": [(1.00, 0.22, 0.34), (1.00, 0.62, 0.18), (1.00, 0.88, 0.78), (0.90, 0.14, 0.52)]},
    "emerald": {"bg": (0.011, 0.022, 0.018), "ring": (0.16, 0.92, 0.54), "accent": (0.88, 0.98, 0.45), "balls": [(0.16, 0.94, 0.54), (0.14, 0.82, 0.96), (0.92, 0.96, 0.42), (0.84, 1.00, 0.88)]},
}


def angle_in_gap(ang: float, gap_center: float, gap_half: float) -> bool:
    d = (ang - gap_center + math.pi) % math.tau - math.pi
    return abs(d) < gap_half


def simulate(max_balls: int = 16, ring_speed: float = 1.0, seed: int = 101):
    """Deterministic 360-frame simulation in normalized coords (cx=0, cy=0, ring_r=1.0)."""
    rng = np.random.default_rng(seed)
    rev_count = max(1, int(round(ring_speed * 2)))  # exact integer revolutions in 360f!
    gap_half = math.radians(24.0)
    ball_r = 0.078
    grav = 0.00165
    dt = 1.0

    # Initial hero sphere state at F0001 (mid-motion so zero seam stall!)
    init_x, init_y = -0.18, -0.34
    init_vx, init_vy = 0.038, -0.022

    # Active balls: list of dicts {x, y, vx, vy, col_i, escaped, alpha}
    balls = [{"x": init_x, "y": init_y, "vx": init_vx, "vy": init_vy, "col_i": 0, "escaped": False, "flash": 0.0}]
    frames_data = []
    audio_events = []
    ring_flash = 0.0
    bounce_count = 0

    for f in range(1, TOTAL_FRAMES + 1):
        u = (f - 1) / float(TOTAL_FRAMES)
        gap_ang = -math.pi * 0.25 + math.tau * rev_count * u

        if f <= 308:
            new_spawns = []
            for b in balls:
                b["vy"] += grav * dt
                b["x"] += b["vx"] * dt
                b["y"] += b["vy"] * dt
                b["flash"] = max(0.0, b["flash"] - 0.10)

                dist = math.hypot(b["x"], b["y"])
                if not b["escaped"] and dist + ball_r >= 1.0:
                    ang = math.atan2(b["y"], b["x"])
                    if angle_in_gap(ang, gap_ang, gap_half):
                        b["escaped"] = True
                        b["vx"] *= 1.18
                        b["vy"] *= 1.18
                        ring_flash = 1.0
                        bounce_count += 1
                        audio_events.append({
                            "frame": f,
                            "step_frac": (bounce_count * 0.075) % 1.0,
                            "kind": "glass_clink",
                            "amp": 0.92,
                            "pan": float(np.clip(b["x"], -0.7, 0.7)),
                        })
                        # Double! Spawn 2 energetic spheres near center if under cap
                        for s_i in range(2):
                            if len(balls) + len(new_spawns) < max_balls:
                                th = float(rng.uniform(-math.pi, math.pi))
                                spd = float(rng.uniform(0.032, 0.052))
                                new_spawns.append({
                                    "x": float(rng.uniform(-0.14, 0.14)),
                                    "y": float(rng.uniform(-0.22, 0.08)),
                                    "vx": spd * math.cos(th),
                                    "vy": spd * math.sin(th) - 0.015,
                                    "col_i": (len(balls) + len(new_spawns)) % 4,
                                    "escaped": False,
                                    "flash": 1.0,
                                })
                    else:
                        # Crisp elastic bounce off rotating ring interior
                        nx = b["x"] / max(1e-6, dist)
                        ny = b["y"] / max(1e-6, dist)
                        b["x"] = nx * (1.0 - ball_r)
                        b["y"] = ny * (1.0 - ball_r)
                        vn = b["vx"] * nx + b["vy"] * ny
                        if vn > 0:
                            # Restitution > 1.0 slightly keeps energy lively and hypnotic
                            b["vx"] -= 2.02 * vn * nx
                            b["vy"] -= 2.02 * vn * ny
                            # Cap max speed
                            spd = math.hypot(b["vx"], b["vy"])
                            if spd > 0.078:
                                b["vx"] *= 0.078 / spd
                                b["vy"] *= 0.078 / spd
                            b["flash"] = 0.85
                            ring_flash = max(ring_flash, 0.45)
                            bounce_count += 1
                            if len(audio_events) < 64:
                                audio_events.append({
                                    "frame": f,
                                    "step_frac": (bounce_count * 0.055) % 1.0,
                                    "kind": "kalimba_pop",
                                    "amp": 0.62 + 0.25 * min(1.0, spd / 0.07),
                                    "pan": float(np.clip(b["x"] * 0.65, -0.7, 0.7)),
                                })

            balls.extend(new_spawns)
            # Keep escaped balls bounded off-screen cleanly
            balls = [b for b in balls if math.hypot(b["x"], b["y"]) < 2.35]
            if not balls:
                balls.append({"x": init_x, "y": init_y, "vx": init_vx, "vy": init_vy, "col_i": 0, "escaped": False, "flash": 0.0})

            if f == 308:
                # Snapshot positions/velocities at F0308 for exact smooth vortex convergence to F0361!
                snap = [(b["x"], b["y"], b["vx"], b["vy"], b["col_i"]) for b in balls]
        else:
            # F0309..F0360 -> virtual F0361 exact Hermite convergence onto hero ball (init_x, init_y, init_vx, init_vy)!
            T = float(TOTAL_FRAMES + 1 - 308)  # 53 frames
            s = (f - 308) / T
            # Cubic Hermite basis h00, h10, h01, h11
            s2 = s * s
            s3 = s2 * s
            h00 = 2 * s3 - 3 * s2 + 1
            h10 = s3 - 2 * s2 + s
            h01 = -2 * s3 + 3 * s2
            h11 = s3 - s2
            ring_flash = max(0.0, ring_flash * 0.90)

            converged = []
            for idx, (sx, sy, svx, svy, col_i) in enumerate(snap):
                # Subtle spiral swirl during convergence that vanishes at s=0 and s=1
                swirl = 0.28 * math.sin(math.pi * s) * (1.0 - s) * ((idx % 3) - 1)
                cx = h00 * sx + h10 * (svx * T) + h01 * init_x + h11 * (init_vx * T) + swirl * 0.35
                cy = h00 * sy + h10 * (svy * T) + h01 * init_y + h11 * (init_vy * T) - swirl * 0.25
                alpha = 1.0 if idx == 0 else max(0.0, 1.0 - max(0.0, (s - 0.55) / 0.40))
                if alpha > 0.01:
                    converged.append({"x": cx, "y": cy, "vx": init_vx, "vy": init_vy, "col_i": 0 if idx == 0 else col_i, "escaped": False, "flash": 0.35 * (1.0 - s), "alpha": alpha})
            balls = converged

        ring_flash = max(0.0, ring_flash - 0.06)
        snap_frame = [(b["x"], b["y"], b["col_i"], b.get("flash", 0.0), b.get("alpha", 1.0), b.get("vx", 0.0), b.get("vy", 0.0)) for b in balls]
        frames_data.append((gap_ang, ring_flash, snap_frame))

    if not audio_events:
        audio_events.append({"frame": 20, "step_frac": 0.2, "kind": "kalimba_pop", "amp": 0.8, "pan": 0.0})
    return frames_data, audio_events


def draw_frame(canvas: h2d.CairoFrameCanvas, gap_ang: float, ring_flash: float, balls_snap, pal: dict, f_num: int, art_style: str = "cinema"):
    W, H = canvas.width, canvas.height
    ctx = canvas.ctx
    gctx = canvas.glow_ctx
    scale = W / 1080.0
    dx, dy = h2d.micro_shake(f_num, TOTAL_FRAMES, amp_px=2.2 * scale, seed=11)
    cx, cy = W * 0.5 + dx, H * 0.5 + dy
    ring_r = W * 0.405
    gap_half = math.radians(24.0)
    a0 = gap_ang + gap_half
    a1 = gap_ang + math.tau - gap_half
    ball_px = 0.078 * ring_r

    if art_style == "loopsoup":
        h2d.draw_loopsoup_paper_bg(canvas)
        # Bold comic-inked rotating notched ring (outer ink + pastel mint fill + inner ink)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(38.0 * scale)
        ctx.arc(cx, cy, ring_r, a0, a1)
        ctx.set_source_rgba(*h2d.LOOPSOUP_INK, 1.0)
        ctx.stroke()

        ctx.set_line_width(24.0 * scale)
        ctx.arc(cx, cy, ring_r, a0, a1)
        rc = h2d.LOOPSOUP_COLORS[0] if ring_flash < 0.4 else h2d.LOOPSOUP_COLORS[2]
        ctx.set_source_rgba(*rc, 1.0)
        ctx.stroke()

        # White comic highlight arc along ring
        ctx.set_line_width(6.0 * scale)
        ctx.arc(cx, cy, ring_r - 5.0 * scale, a0 + 0.06, a1 - 0.06)
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.65)
        ctx.stroke()

        if ring_flash > 0.25:
            h2d.draw_loopsoup_star(ctx, cx + math.cos(gap_ang) * ring_r, cy + math.sin(gap_ang) * ring_r, 34.0 * scale * ring_flash, scale=scale, alpha=ring_flash)

        for bx, by, col_i, bflash, alpha, bvx, bvy in balls_snap:
            px, py = cx + bx * ring_r, cy + by * ring_r
            col = h2d.LOOPSOUP_COLORS[(col_i + 1) % len(h2d.LOOPSOUP_COLORS)]
            h2d.draw_loopsoup_ball(ctx, px, py, ball_px * 1.08, col, scale=scale, look_dx=bvx, look_dy=bvy, alpha=alpha, with_eyes=True)
        return

    canvas.clear(bg_rgb=pal["bg"])

    # Subtle dark radial ambient backdrop glow behind the ring
    bg_g = cairo.RadialGradient(cx, cy, ring_r * 0.1, cx, cy, ring_r * 1.35)
    rc = pal["ring"]
    bg_g.add_color_stop_rgba(0.0, rc[0] * 0.12, rc[1] * 0.12, rc[2] * 0.15, 1.0)
    bg_g.add_color_stop_rgba(1.0, pal["bg"][0], pal["bg"][1], pal["bg"][2], 1.0)
    ctx.set_source(bg_g)
    ctx.rectangle(0, 0, W, H)
    ctx.fill()

    # Base ring body
    ctx.set_line_width(22.0 * scale)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.arc(cx, cy, ring_r, a0, a1)
    boost = 1.0 + 0.35 * ring_flash
    ctx.set_source_rgba(min(1.0, rc[0] * boost), min(1.0, rc[1] * boost), min(1.0, rc[2] * boost), 0.96)
    ctx.stroke()

    # Crisp inner white-gold specular bevel on ring
    ctx.set_line_width(5.5 * scale)
    ctx.arc(cx, cy, ring_r - 5.0 * scale, a0, a1)
    ctx.set_source_rgba(1.0, 0.98, 0.92, 0.65 + 0.30 * ring_flash)
    ctx.stroke()

    # Additive bloom halo for ring
    gctx.set_line_width((24.0 + 14.0 * ring_flash) * scale)
    gctx.set_line_cap(cairo.LINE_CAP_ROUND)
    gctx.arc(cx, cy, ring_r, a0, a1)
    gctx.set_source_rgba(rc[0], rc[1], rc[2], 0.42 + 0.40 * ring_flash)
    gctx.stroke()

    # Draw glossy 3D-shaded spheres + additive bloom
    for bx, by, col_i, bflash, alpha, _bvx, _bvy in balls_snap:
        px = cx + bx * ring_r
        py = cy + by * ring_r
        col = pal["balls"][col_i % len(pal["balls"])]

        # 3D radial specular sphere shading
        sg = cairo.RadialGradient(px - ball_px * 0.34, py - ball_px * 0.34, ball_px * 0.08, px, py, ball_px)
        sg.add_color_stop_rgba(0.0, 1.0, 0.99, 0.96, alpha)
        sg.add_color_stop_rgba(0.35, min(1.0, col[0] * 1.15), min(1.0, col[1] * 1.15), min(1.0, col[2] * 1.15), alpha)
        sg.add_color_stop_rgba(0.85, col[0] * 0.55, col[1] * 0.55, col[2] * 0.55, alpha)
        sg.add_color_stop_rgba(1.0, col[0] * 0.22, col[1] * 0.22, col[2] * 0.22, alpha)
        ctx.arc(px, py, ball_px, 0.0, math.tau)
        ctx.set_source(sg)
        ctx.fill()

        # Glow layer
        gctx.arc(px, py, ball_px * (1.15 + 0.45 * bflash), 0.0, math.tau)
        gctx.set_source_rgba(col[0], col[1], col[2], alpha * (0.45 + 0.45 * bflash))
        gctx.fill()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", choices=["r1", "r2", "r3"], default="r1")
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--palette", choices=list(PALETTES.keys()), default="gold")
    ap.add_argument("--art-style", choices=["cinema", "loopsoup"], default="cinema")
    ap.add_argument("--max-balls", type=int, default=16)
    ap.add_argument("--ring-speed", type=float, default=1.0)
    ap.add_argument("--seed", type=int, default=101)
    args = ap.parse_args()

    base_dir = Path(args.out_dir) if args.out_dir else THIS_DIR
    base_dir.mkdir(parents=True, exist_ok=True)
    rnd = args.round
    W, H = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    out_dir = base_dir / f"_frames_{rnd}"
    out_dir.mkdir(parents=True, exist_ok=True)

    pal = PALETTES[args.palette]
    frames_data, audio_events = simulate(max_balls=args.max_balls, ring_speed=args.ring_speed, seed=args.seed)

    if rnd == "r3" or not (base_dir / "audio.wav").exists():
        synth_audio.render_collision_audio(audio_events, base_dir / "audio.wav", style="kalimba_pop", seed=args.seed)

    if rnd == "r1":
        target_set = {1, 288, 360}
    elif rnd == "r2":
        cs = [int(round(1 + i * (359.0 / 19.0))) for i in range(20)]
        seam = list(range(351, 361)) + list(range(1, 11))
        target_set = set(cs + seam)
    else:
        target_set = set(range(1, TOTAL_FRAMES + 1))

    is_ls = (args.art_style == "loopsoup")
    canvas = h2d.CairoFrameCanvas(W, H, grain_pct=0.008 if is_ls else 0.018)
    trail = h2d.TrailBuffer(W, H, decay=0.45 if is_ls else 0.60)
    b_gain = 0.0 if is_ls else 0.90
    t_blend = 0.16 if is_ls else 0.32

    # Warm trail buffer across F0349..F0360 so F0001 matches virtual F0361 seamlessly!
    for fw in range(TOTAL_FRAMES - 11, TOTAL_FRAMES + 1):
        gap_ang, rf, bsnap = frames_data[fw - 1]
        draw_frame(canvas, gap_ang, rf, bsnap, pal, fw, art_style=args.art_style)
        canvas.composite_rgb(frame_seed=fw, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)

    saved = 0
    for fn in range(1, TOTAL_FRAMES + 1):
        gap_ang, rf, bsnap = frames_data[fn - 1]
        draw_frame(canvas, gap_ang, rf, bsnap, pal, fn, art_style=args.art_style)
        if fn in target_set:
            canvas.save_png(out_dir / f"frame_{fn:04d}.png", frame_seed=fn, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)
            saved += 1
        else:
            canvas.composite_rgb(frame_seed=fn, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)

    print(f"DONE_RENDER round={rnd} frames={saved} events={len(audio_events)} dir={out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
