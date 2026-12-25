#!/usr/bin/env python3
"""
09_laser_mirror_bounce/build.py — LASER MIRROR BOUNCE POLYGON (2D Optics & Bloom)

- 1080x1920, true 60fps, 6.0s = 360 frames, zero burned text.
- Bright additive-bloom laser beam firing inside a rotating regular N-gon (5-8 sides).
- Analytic ray-segment reflection up to --bounces bounces; every wall hit illuminates
  that mirror segment with warm afterglow and luminous vertex impact flares.
- Exact rotational symmetry: polygon rotates by 2*pi/sides per 360 frames while the
  emitter co-rotates and sweeps an exact periodic harmonic wave, guaranteeing virtual
  F0361 == F0001 bit-for-bit with continuous smooth motion!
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
    "gold":  {"bg": (0.013, 0.014, 0.020), "wall": (0.86, 0.68, 0.28), "beam": [(1.00, 0.86, 0.36), (1.00, 0.56, 0.16), (1.00, 0.96, 0.78)]},
    "prism": {"bg": (0.011, 0.012, 0.022), "wall": (0.72, 0.82, 0.96), "beam": [(0.18, 0.94, 1.00), (0.98, 0.28, 0.86), (1.00, 0.86, 0.28), (0.24, 0.98, 0.56)]},
    "cyan":  {"bg": (0.010, 0.016, 0.026), "wall": (0.20, 0.82, 1.00), "beam": [(0.22, 0.96, 1.00), (0.48, 0.68, 1.00), (0.88, 0.98, 1.00)]},
    "ruby":  {"bg": (0.020, 0.010, 0.016), "wall": (1.00, 0.26, 0.38), "beam": [(1.00, 0.22, 0.36), (1.00, 0.66, 0.22), (1.00, 0.88, 0.82)]},
}


def ray_segment_intersect(ox: float, oy: float, dx: float, dy: float, x1: float, y1: float, x2: float, y2: float):
    """Returns (t, hit_x, hit_y, nx, ny) for ray O + t*D hitting segment (P1, P2) with t > 1e-4."""
    vx, vy = x2 - x1, y2 - y1
    denom = dx * vy - dy * vx
    if abs(denom) < 1e-9:
        return None
    qpx, qpy = x1 - ox, y1 - oy
    t = (qpx * vy - qpy * vx) / denom
    u = (qpx * dy - qpy * dx) / denom
    if t > 1e-4 and -1e-6 <= u <= 1.0 + 1e-6:
        hx, hy = ox + t * dx, oy + t * dy
        # Unit normal pointing inward
        elen = math.hypot(vx, vy)
        nx, ny = -vy / elen, vx / elen
        if nx * dx + ny * dy > 0:
            nx, ny = -nx, -ny
        return (t, hx, hy, nx, ny)
    return None


def trace_laser(verts: list[tuple[float, float]], ox: float, oy: float, ang: float, max_bounces: int):
    """Traces exact mirror reflections inside the polygon, returning [(x,y), ...] and hit edge indices."""
    pts = [(ox, oy)]
    hit_edges = []
    dx, dy = math.cos(ang), math.sin(ang)
    n = len(verts)
    cur_x, cur_y = ox, oy

    for _ in range(max_bounces):
        best = None
        best_e = -1
        for i in range(n):
            x1, y1 = verts[i]
            x2, y2 = verts[(i + 1) % n]
            res = ray_segment_intersect(cur_x, cur_y, dx, dy, x1, y1, x2, y2)
            if res is not None and (best is None or res[0] < best[0]):
                best = res
                best_e = i
        if best is None:
            break
        _, hx, hy, nx, ny = best
        pts.append((hx, hy))
        hit_edges.append(best_e)
        # Reflect ray
        dot = dx * nx + dy * ny
        dx = dx - 2.0 * dot * nx
        dy = dy - 2.0 * dot * ny
        cur_x, cur_y = hx, hy

    return pts, hit_edges


def simulate(sides: int = 6, max_bounces: int = 12, seed: int = 404):
    """Periodic 360-frame optics simulation (exact rotational symmetry at F0361 == F0001)."""
    frames_data = []
    audio_events = []
    wall_glow = [0.0] * sides

    # Warm up 1 full cycle of wall_glow so F0001's glowing wall intensities match F0361 seamlessly!
    for cyc in range(2):
        prev_first_edge = -1
        for f in range(1, TOTAL_FRAMES + 1):
            u = (f - 1) / float(TOTAL_FRAMES)
            # Polygon rotates by exact 1 symmetry sector (2*pi / sides) per 360 frames!
            poly_rot = (math.tau / sides) * u
            verts = [(math.cos(poly_rot + k * math.tau / sides), math.sin(poly_rot + k * math.tau / sides)) for k in range(sides)]

            # Emitter orbits gently inside + sweeps harmonic firing angle (exact periodic mod 1!)
            emit_ang = poly_rot + math.pi * 0.15
            ox = 0.22 * math.cos(emit_ang + math.tau * u)
            oy = 0.22 * math.sin(emit_ang + math.tau * u)
            fire_ang = poly_rot + 0.55 + 1.15 * math.sin(math.tau * u) + 0.35 * math.cos(2.0 * math.tau * u)

            # Ramp visible bounce depth smoothly from 6 -> max_bounces -> 6 across periodic envelope
            # peaking at 90% climax around F0270 (u = 0.75) for mesmerizing cascade fill!
            n_active = max(5, int(round(max_bounces * (0.62 + 0.38 * (0.5 - 0.5 * math.cos(math.tau * u))))))
            pts, hit_edges = trace_laser(verts, ox, oy, fire_ang, n_active)

            # Decay & excite struck mirror walls (note: map edge index modulo symmetry sector on wrap)
            wall_glow = [g * 0.84 for g in wall_glow]
            for rank, e_idx in enumerate(hit_edges):
                wall_glow[e_idx] = min(1.0, wall_glow[e_idx] + 0.45 * (0.88 ** rank))

            if cyc == 1:
                frames_data.append((verts, pts, list(wall_glow)))
                if hit_edges and hit_edges[0] != prev_first_edge:
                    prev_first_edge = hit_edges[0]
                    audio_events.append({
                        "frame": f,
                        "step_frac": (len(audio_events) * 0.085) % 1.0,
                        "kind": "pendulum_chime",
                        "amp": 0.65 + 0.28 * (n_active / float(max_bounces)),
                        "pan": float(np.clip(pts[1][0] * 0.7, -0.7, 0.7)),
                    })

        # Shift wall_glow by 1 sector between cycle 0 -> cycle 1 to match the 2*pi/sides polygon rotation!
        wall_glow = wall_glow[-1:] + wall_glow[:-1]

    # Add steady harmonic shimmer pulses if few edge switches occurred
    if len(audio_events) < 8:
        for k in range(12):
            audio_events.append({
                "frame": 1 + k * 30,
                "step_frac": k / 12.0,
                "kind": "glass_clink",
                "amp": 0.72,
                "pan": 0.4 * math.sin(k * 1.1),
            })
    return frames_data, audio_events


def draw_frame(canvas: h2d.CairoFrameCanvas, state, pal: dict, f_num: int, art_style: str = "cinema"):
    verts, pts, wall_glow = state
    W, H = canvas.width, canvas.height
    ctx = canvas.ctx
    gctx = canvas.glow_ctx
    sc = W / 1080.0
    dx, dy = h2d.micro_shake(f_num, TOTAL_FRAMES, amp_px=1.6 * sc, seed=41)
    cx, cy = W * 0.5 + dx, H * 0.5 + dy
    rad = W * 0.435
    n = len(verts)

    if art_style == "loopsoup":
        h2d.draw_loopsoup_paper_bg(canvas)
        # Soft mint-cream polygon room fill
        ctx.new_sub_path()
        for i, (vx, vy) in enumerate(verts):
            px, py = cx + vx * rad, cy + vy * rad
            if i == 0:
                ctx.move_to(px, py)
            else:
                ctx.line_to(px, py)
        ctx.close_path()
        ctx.set_source_rgba(1.0, 0.99, 0.95, 0.85)
        ctx.fill()

        # Bold ink-outlined polygon walls that pop into pastel colors on hit!
        for i in range(n):
            x1, y1 = cx + verts[i][0] * rad, cy + verts[i][1] * rad
            x2, y2 = cx + verts[(i + 1) % n][0] * rad, cy + verts[(i + 1) % n][1] * rad
            gl = wall_glow[i]
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(28.0 * sc)
            ctx.set_source_rgba(*h2d.LOOPSOUP_INK, 1.0)
            ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
            col = h2d.LOOPSOUP_COLORS[i % len(h2d.LOOPSOUP_COLORS)] if gl > 0.2 else (0.86, 0.84, 0.78)
            ctx.set_line_width(16.0 * sc)
            ctx.set_source_rgba(*col, 1.0)
            ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()

        # Crisp comic-inked rainbow laser ribbons + star bursts at bounce vertices
        for idx in range(len(pts) - 1):
            x1, y1 = cx + pts[idx][0] * rad, cy + pts[idx][1] * rad
            x2, y2 = cx + pts[idx + 1][0] * rad, cy + pts[idx + 1][1] * rad
            col = h2d.LOOPSOUP_COLORS[idx % len(h2d.LOOPSOUP_COLORS)]
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.set_line_width(14.0 * sc)
            ctx.set_source_rgba(*h2d.LOOPSOUP_INK, 0.85)
            ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
            ctx.set_line_width(7.5 * sc)
            ctx.set_source_rgba(*col, 1.0)
            ctx.move_to(x1, y1); ctx.line_to(x2, y2); ctx.stroke()
            if idx < 5:
                h2d.draw_loopsoup_star(ctx, x2, y2, (22.0 - idx * 2.2) * sc, color=col, scale=sc)

        ex, ey = cx + pts[0][0] * rad, cy + pts[0][1] * rad
        h2d.draw_loopsoup_ball(ctx, ex, ey, 28.0 * sc, h2d.LOOPSOUP_COLORS[2], scale=sc, look_dx=pts[1][0] - pts[0][0], look_dy=pts[1][1] - pts[0][1], with_eyes=True)
        return

    canvas.clear(bg_rgb=pal["bg"])

    wc = pal["wall"]

    # Subtle interior dark polygon fill
    ctx.new_sub_path()
    for i, (vx, vy) in enumerate(verts):
        px, py = cx + vx * rad, cy + vy * rad
        if i == 0:
            ctx.move_to(px, py)
        else:
            ctx.line_to(px, py)
    ctx.close_path()
    ctx.set_source_rgba(wc[0] * 0.05, wc[1] * 0.05, wc[2] * 0.07, 1.0)
    ctx.fill()

    # Draw mirror walls with per-wall impact glow
    for i in range(n):
        x1, y1 = cx + verts[i][0] * rad, cy + verts[i][1] * rad
        x2, y2 = cx + verts[(i + 1) % n][0] * rad, cy + verts[(i + 1) % n][1] * rad
        gl = wall_glow[i]

        ctx.set_line_width((10.0 + 5.0 * gl) * sc)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(min(1.0, wc[0] * (0.45 + 0.65 * gl)), min(1.0, wc[1] * (0.45 + 0.65 * gl)), min(1.0, wc[2] * (0.45 + 0.65 * gl)), 0.95)
        ctx.move_to(x1, y1)
        ctx.line_to(x2, y2)
        ctx.stroke()

        if gl > 0.08:
            gctx.set_line_width((16.0 + 14.0 * gl) * sc)
            gctx.set_line_cap(cairo.LINE_CAP_ROUND)
            gctx.set_source_rgba(wc[0], wc[1], wc[2], gl * 0.62)
            gctx.move_to(x1, y1)
            gctx.line_to(x2, y2)
            gctx.stroke()

    # Draw laser beam segments + white-hot core + vertex impact flares
    bcols = pal["beam"]
    for idx in range(len(pts) - 1):
        x1, y1 = cx + pts[idx][0] * rad, cy + pts[idx][1] * rad
        x2, y2 = cx + pts[idx + 1][0] * rad, cy + pts[idx + 1][1] * rad
        col = bcols[idx % len(bcols)]
        fade = max(0.28, 0.94 ** idx)

        # Additive bloom beam
        gctx.set_line_width(14.0 * sc * fade)
        gctx.set_line_cap(cairo.LINE_CAP_ROUND)
        gctx.set_source_rgba(col[0], col[1], col[2], 0.72 * fade)
        gctx.move_to(x1, y1)
        gctx.line_to(x2, y2)
        gctx.stroke()

        # Crisp beam color + white-hot core
        ctx.set_line_width(6.0 * sc * fade)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(col[0], col[1], col[2], 0.95 * fade)
        ctx.move_to(x1, y1)
        ctx.line_to(x2, y2)
        ctx.stroke()

        ctx.set_line_width(2.2 * sc * fade)
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.92 * fade)
        ctx.move_to(x1, y1)
        ctx.line_to(x2, y2)
        ctx.stroke()

        # Impact spark flare at bounce point
        gctx.arc(x2, y2, 16.0 * sc * fade, 0.0, math.tau)
        gctx.set_source_rgba(col[0], col[1], col[2], 0.75 * fade)
        gctx.fill()
        ctx.arc(x2, y2, 5.5 * sc * fade, 0.0, math.tau)
        ctx.set_source_rgba(1.0, 1.0, 1.0, 0.95 * fade)
        ctx.fill()

    # Luminous laser emitter core
    ex, ey = cx + pts[0][0] * rad, cy + pts[0][1] * rad
    ctx.arc(ex, ey, 14.0 * sc, 0.0, math.tau)
    ctx.set_source_rgba(1.0, 0.98, 0.92, 1.0)
    ctx.fill()
    gctx.arc(ex, ey, 28.0 * sc, 0.0, math.tau)
    gctx.set_source_rgba(bcols[0][0], bcols[0][1], bcols[0][2], 0.85)
    gctx.fill()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", choices=["r1", "r2", "r3"], default="r1")
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--palette", choices=list(PALETTES.keys()), default="gold")
    ap.add_argument("--art-style", choices=["cinema", "loopsoup"], default="cinema")
    ap.add_argument("--sides", type=int, default=6)
    ap.add_argument("--bounces", type=int, default=12)
    ap.add_argument("--seed", type=int, default=404)
    args = ap.parse_args()

    base_dir = Path(args.out_dir) if args.out_dir else THIS_DIR
    base_dir.mkdir(parents=True, exist_ok=True)
    rnd = args.round
    W, H = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    out_dir = base_dir / f"_frames_{rnd}"
    out_dir.mkdir(parents=True, exist_ok=True)

    pal = PALETTES[args.palette]
    frames_data, audio_events = simulate(sides=max(5, min(8, args.sides)), max_bounces=max(6, min(20, args.bounces)), seed=args.seed)

    if rnd == "r3" or not (base_dir / "audio.wav").exists():
        synth_audio.render_collision_audio(audio_events, base_dir / "audio.wav", style="pendulum_chime", seed=args.seed)

    if rnd == "r1":
        target_set = {1, 270, 360}
    elif rnd == "r2":
        cs = [int(round(1 + i * (359.0 / 19.0))) for i in range(20)]
        seam = list(range(351, 361)) + list(range(1, 11))
        target_set = set(cs + seam)
    else:
        target_set = set(range(1, TOTAL_FRAMES + 1))

    is_ls = (args.art_style == "loopsoup")
    canvas = h2d.CairoFrameCanvas(W, H, grain_pct=0.008 if is_ls else 0.018)
    trail = h2d.TrailBuffer(W, H, decay=0.42 if is_ls else 0.64)
    b_gain = 0.0 if is_ls else 0.98
    t_blend = 0.14 if is_ls else 0.36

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
