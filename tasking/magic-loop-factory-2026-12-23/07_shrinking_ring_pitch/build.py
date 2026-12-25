#!/usr/bin/env python3
"""
07_shrinking_ring_pitch/build.py — SHRINKING RING PITCH CLIMBER (2D Physics)

- 1080x1920, true 60fps, 6.0s = 360 frames, zero burned text.
- 1 glowing specular orb trapped inside a shrinking luxury metallic ring.
- Every wall bounce triggers an expanding radial shockwave ripple and rises 1 Shepard
  semitone (marimba_hop / kalimba_pop) as bounces accelerate faster and faster.
- 90-95% Beat (F0318): Ring shrinks tight around the orb -> luminous burst expands
  smoothly over F0320..F0361 into the exact F0001 outer ring radius while the orb
  settles into its exact F0001 position & velocity at virtual F0361 == F0001!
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
    "cyan":    {"bg": (0.011, 0.016, 0.026), "ring": (0.18, 0.90, 1.00), "orb": (1.00, 0.86, 0.36), "pulse": (0.86, 0.32, 1.00)},
    "gold":    {"bg": (0.017, 0.015, 0.012), "ring": (0.98, 0.76, 0.24), "orb": (1.00, 0.96, 0.82), "pulse": (1.00, 0.46, 0.16)},
    "ruby":    {"bg": (0.022, 0.011, 0.016), "ring": (1.00, 0.24, 0.38), "orb": (1.00, 0.84, 0.42), "pulse": (1.00, 0.52, 0.72)},
    "emerald": {"bg": (0.010, 0.022, 0.016), "ring": (0.16, 0.94, 0.56), "orb": (0.96, 0.98, 0.52), "pulse": (0.20, 0.86, 0.98)},
    "cyber":   {"bg": (0.014, 0.012, 0.028), "ring": (0.94, 0.24, 0.86), "orb": (0.22, 0.96, 1.00), "pulse": (1.00, 0.84, 0.28)},
}


def smooth(t: float) -> float:
    x = max(0.0, min(1.0, t))
    return x * x * (3.0 - 2.0 * x)


def simulate(bounces_target: int = 18, seed: int = 202):
    """Simulates shrinking-ring bounces F0001..F0318 + seamless burst-expansion reset F0319..F0361."""
    r_start = 1.00
    r_min = 0.22
    orb_r = 0.092

    # Initial orb state at F0001 (active diagonal velocity)
    init_x, init_y = -0.24, -0.18
    init_vx, init_vy = 0.056, 0.044

    x, y, vx, vy = init_x, init_y, init_vx, init_vy
    ring_r = r_start
    shrink_per_hit = (r_start - r_min) / float(max(8, bounces_target))
    ripples = []  # [r, alpha]
    audio_events = []
    frames_data = []
    hit_idx = 0
    burst_r = 0.0

    for f in range(1, TOTAL_FRAMES + 1):
        # Update expanding ripples
        ripples = [[rr + 0.026, al * 0.88] for rr, al in ripples if al > 0.03]

        if f <= 318:
            # Steady gentle squeeze + sharper shrink on each wall bounce
            u_sq = (f - 1) / 317.0
            ring_r = max(r_min, min(ring_r, r_start - (r_start - r_min) * (u_sq ** 1.18)))

            vy += 0.0012  # subtle gravity arc
            x += vx
            y += vy
            dist = math.hypot(x, y)
            limit = max(orb_r + 0.02, ring_r - orb_r)

            if dist >= limit:
                nx = x / max(1e-6, dist)
                ny = y / max(1e-6, dist)
                x = nx * limit
                y = ny * limit
                vn = vx * nx + vy * ny
                if vn > 0:
                    vx -= 2.0 * vn * nx
                    vy -= 2.0 * vn * ny
                    # Slight tangential spin & speed climb as ring tightens
                    spd = math.hypot(vx, vy)
                    want_spd = min(0.115, 0.068 + 0.044 * u_sq)
                    if spd > 1e-6:
                        vx *= want_spd / spd
                        vy *= want_spd / spd
                    # Rotate velocity slightly so trajectory never locks into a boring 1D line
                    ang_nudge = 0.14
                    cv, sv = math.cos(ang_nudge), math.sin(ang_nudge)
                    vx, vy = vx * cv - vy * sv, vx * sv + vy * cv

                    hit_idx += 1
                    ring_r = max(r_min, ring_r - shrink_per_hit * 0.45)
                    ripples.append([ring_r, 0.95])
                    audio_events.append({
                        "frame": f,
                        "step_frac": (hit_idx / float(max(12, bounces_target))) % 1.0,
                        "kind": "marimba_hop",
                        "amp": 0.65 + 0.30 * u_sq,
                        "pan": float(np.clip(x * 0.75, -0.75, 0.75)),
                    })

            if f == 318:
                snap_x, snap_y, snap_vx, snap_vy, snap_r = x, y, vx, vy, ring_r
                ripples.append([ring_r, 1.0])
                audio_events.append({"frame": 319, "step_frac": 0.98, "kind": "glass_clink", "amp": 1.0, "pan": 0.0})
            burst_alpha = 0.0
        else:
            # F0319..F0360 -> virtual F0361 exact Hermite return for both ring_r and orb (x, y, vx, vy)!
            T = float(TOTAL_FRAMES + 1 - 318)  # 43 frames
            s = (f - 318) / T
            s2 = s * s
            s3 = s2 * s
            h00 = 2 * s3 - 3 * s2 + 1
            h10 = s3 - 2 * s2 + s
            h01 = -2 * s3 + 3 * s2
            h11 = s3 - s2

            # Ring bursts smoothly outward from snap_r back to r_start (with tiny elastic overshoot!)
            ring_r = snap_r + (r_start - snap_r) * smooth(s) + 0.045 * math.sin(math.pi * s) * (1.0 - s)
            x = h00 * snap_x + h10 * (snap_vx * T) + h01 * init_x + h11 * (init_vx * T)
            y = h00 * snap_y + h10 * (snap_vy * T) + h01 * init_y + h11 * (init_vy * T)
            burst_r = snap_r + 1.35 * s
            burst_alpha = max(0.0, (1.0 - s) ** 1.4)

        frames_data.append((x, y, ring_r, [(rr, al) for rr, al in ripples], burst_r, burst_alpha))

    return frames_data, audio_events


def draw_frame(canvas: h2d.CairoFrameCanvas, state, pal: dict, f_num: int, art_style: str = "cinema"):
    x, y, ring_r, ripples, burst_r, burst_alpha = state
    W, H = canvas.width, canvas.height
    ctx = canvas.ctx
    gctx = canvas.glow_ctx
    scale = W / 1080.0
    dx, dy = h2d.micro_shake(f_num, TOTAL_FRAMES, amp_px=2.0 * scale, seed=23)
    cx, cy = W * 0.5 + dx, H * 0.5 + dy
    base_r = W * 0.42
    rr_px = ring_r * base_r
    px, py = cx + x * base_r, cy + y * base_r
    orb_px = 0.092 * base_r

    if art_style == "loopsoup":
        h2d.draw_loopsoup_paper_bg(canvas)
        for rr, al in ripples:
            ctx.set_line_width(7.0 * scale)
            ctx.arc(cx, cy, rr * base_r, 0.0, math.tau)
            ctx.set_source_rgba(*h2d.LOOPSOUP_COLORS[1], al * 0.55)
            ctx.stroke()
        if burst_alpha > 0.01:
            ctx.set_line_width(14.0 * scale)
            ctx.arc(cx, cy, burst_r * base_r, 0.0, math.tau)
            ctx.set_source_rgba(*h2d.LOOPSOUP_COLORS[2], burst_alpha * 0.75)
            ctx.stroke()
        # Bold comic-inked shrinking ring
        ctx.set_line_width(34.0 * scale)
        ctx.arc(cx, cy, rr_px, 0.0, math.tau)
        ctx.set_source_rgba(*h2d.LOOPSOUP_INK, 1.0)
        ctx.stroke()
        ctx.set_line_width(20.0 * scale)
        ctx.arc(cx, cy, rr_px, 0.0, math.tau)
        ctx.set_source_rgba(*h2d.LOOPSOUP_COLORS[5], 1.0)
        ctx.stroke()
        h2d.draw_loopsoup_ball(ctx, px, py, orb_px * 1.12, h2d.LOOPSOUP_COLORS[2], scale=scale, look_dx=-x, look_dy=-y, with_eyes=True)
        return

    canvas.clear(bg_rgb=pal["bg"])

    rc = pal["ring"]
    oc = pal["orb"]
    pc = pal["pulse"]

    # Ambient concentric radar ticks for depth & scale reading
    for k in (0.35, 0.65, 1.0):
        ctx.set_line_width(1.5 * scale)
        ctx.arc(cx, cy, base_r * k, 0.0, math.tau)
        ctx.set_source_rgba(rc[0], rc[1], rc[2], 0.07)
        ctx.stroke()

    # Expanding shockwave ripples from each bounce
    for rr, al in ripples:
        ctx.set_line_width(4.0 * scale)
        ctx.arc(cx, cy, rr * base_r, 0.0, math.tau)
        ctx.set_source_rgba(pc[0], pc[1], pc[2], al * 0.42)
        ctx.stroke()
        gctx.set_line_width(9.0 * scale)
        gctx.arc(cx, cy, rr * base_r, 0.0, math.tau)
        gctx.set_source_rgba(pc[0], pc[1], pc[2], al * 0.55)
        gctx.stroke()

    # Payoff burst ring during F0319..F0360
    if burst_alpha > 0.01:
        gctx.set_line_width(18.0 * scale)
        gctx.arc(cx, cy, burst_r * base_r, 0.0, math.tau)
        gctx.set_source_rgba(oc[0], oc[1], oc[2], burst_alpha * 0.65)
        gctx.stroke()

    # Main shrinking metallic ring
    rr_px = ring_r * base_r
    ctx.set_line_width(18.0 * scale)
    ctx.arc(cx, cy, rr_px, 0.0, math.tau)
    ctx.set_source_rgba(rc[0], rc[1], rc[2], 0.96)
    ctx.stroke()

    ctx.set_line_width(4.5 * scale)
    ctx.arc(cx, cy, rr_px - 4.0 * scale, 0.0, math.tau)
    ctx.set_source_rgba(1.0, 0.99, 0.95, 0.72)
    ctx.stroke()

    gctx.set_line_width(24.0 * scale)
    gctx.arc(cx, cy, rr_px, 0.0, math.tau)
    gctx.set_source_rgba(rc[0], rc[1], rc[2], 0.50)
    gctx.stroke()

    # Hero glowing 3D specular orb
    px = cx + x * base_r
    py = cy + y * base_r
    orb_px = 0.092 * base_r
    sg = cairo.RadialGradient(px - orb_px * 0.32, py - orb_px * 0.32, orb_px * 0.08, px, py, orb_px)
    sg.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 1.0)
    sg.add_color_stop_rgba(0.42, oc[0], oc[1], oc[2], 1.0)
    sg.add_color_stop_rgba(1.0, oc[0] * 0.35, oc[1] * 0.35, oc[2] * 0.35, 1.0)
    ctx.arc(px, py, orb_px, 0.0, math.tau)
    ctx.set_source(sg)
    ctx.fill()

    gctx.arc(px, py, orb_px * 1.45, 0.0, math.tau)
    gctx.set_source_rgba(oc[0], oc[1], oc[2], 0.75)
    gctx.fill()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", choices=["r1", "r2", "r3"], default="r1")
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--palette", choices=list(PALETTES.keys()), default="cyan")
    ap.add_argument("--art-style", choices=["cinema", "loopsoup"], default="cinema")
    ap.add_argument("--bounces", type=int, default=18)
    ap.add_argument("--seed", type=int, default=202)
    args = ap.parse_args()

    base_dir = Path(args.out_dir) if args.out_dir else THIS_DIR
    base_dir.mkdir(parents=True, exist_ok=True)
    rnd = args.round
    W, H = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    out_dir = base_dir / f"_frames_{rnd}"
    out_dir.mkdir(parents=True, exist_ok=True)

    pal = PALETTES[args.palette]
    frames_data, audio_events = simulate(bounces_target=args.bounces, seed=args.seed)

    if rnd == "r3" or not (base_dir / "audio.wav").exists():
        synth_audio.render_collision_audio(audio_events, base_dir / "audio.wav", style="marimba_hop", seed=args.seed)

    if rnd == "r1":
        target_set = {1, 318, 360}
    elif rnd == "r2":
        cs = [int(round(1 + i * (359.0 / 19.0))) for i in range(20)]
        seam = list(range(351, 361)) + list(range(1, 11))
        target_set = set(cs + seam)
    else:
        target_set = set(range(1, TOTAL_FRAMES + 1))

    is_ls = (args.art_style == "loopsoup")
    canvas = h2d.CairoFrameCanvas(W, H, grain_pct=0.008 if is_ls else 0.018)
    trail = h2d.TrailBuffer(W, H, decay=0.45 if is_ls else 0.62)
    b_gain = 0.0 if is_ls else 0.95
    t_blend = 0.16 if is_ls else 0.34

    for fw in range(TOTAL_FRAMES - 11, TOTAL_FRAMES + 1):
        draw_frame(canvas, frames_data[fw - 1], pal, fw, art_style=args.art_style)
        canvas.composite_rgb(frame_seed=fw, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)

    saved = 0
    for fn in range(1, TOTAL_FRAMES + 1):
        draw_frame(canvas, frames_data[fn - 1], pal, fn, art_style=args.art_style)
        if fn in target_set:
            canvas.save_png(out_dir / f"frame_{fn:04d}.png", frame_seed=fn, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)
            saved += 1
        else:
            canvas.composite_rgb(frame_seed=fn, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)

    print(f"DONE_RENDER round={rnd} frames={saved} events={len(audio_events)} dir={out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
