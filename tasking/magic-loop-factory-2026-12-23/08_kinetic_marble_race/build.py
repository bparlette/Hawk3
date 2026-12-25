#!/usr/bin/env python3
"""
08_kinetic_marble_race/build.py — KINETIC METALLIC MARBLE RACE (2D Pymunk Physics)

- 1080x1920, true 60fps, 6.0s = 360 frames, zero burned text.
- 5-8 distinct metallic jewel marbles racing down a dark-obsidian brushed-brass peg
  & rotating-paddle obstacle gauntlet simulated with pymunk rigid-body physics.
- Photo-finish win across the glowing finish laser at ~F0308, followed by a sleek
  upward magnetic-lift wrap (F0312..F0361) returning every marble smoothly to its exact
  F0001 starting gate position & downward velocity at virtual F0361 == F0001!
"""

from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path
import numpy as np
import pymunk

THIS_DIR = Path(__file__).resolve().parent
ROOT_DIR = THIS_DIR.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

import harness_2d as h2d
from harness_2d import cairo
import synth_audio

TOTAL_FRAMES = 360

PALETTES = {
    "jewel":    {"bg": (0.014, 0.016, 0.022), "peg": (0.90, 0.72, 0.32), "line": (1.00, 0.82, 0.34), "marbles": [(1.00, 0.78, 0.22), (0.98, 0.20, 0.32), (0.14, 0.88, 0.48), (0.18, 0.76, 1.00), (0.86, 0.32, 0.98), (0.96, 0.94, 0.86), (1.00, 0.48, 0.16), (0.28, 0.96, 0.88)]},
    "neon":     {"bg": (0.010, 0.012, 0.024), "peg": (0.24, 0.84, 1.00), "line": (0.96, 0.26, 0.84), "marbles": [(0.16, 0.96, 1.00), (1.00, 0.20, 0.76), (0.52, 1.00, 0.28), (1.00, 0.86, 0.18), (0.68, 0.32, 1.00), (1.00, 0.44, 0.24), (0.94, 0.96, 1.00), (0.24, 0.98, 0.68)]},
    "metallic": {"bg": (0.016, 0.017, 0.020), "peg": (0.76, 0.80, 0.86), "line": (0.98, 0.76, 0.30), "marbles": [(0.98, 0.78, 0.28), (0.88, 0.92, 0.98), (0.86, 0.48, 0.28), (0.48, 0.56, 0.68), (0.96, 0.62, 0.54), (0.64, 0.86, 0.76), (0.78, 0.68, 0.92), (0.94, 0.86, 0.64)]},
    "sunset":   {"bg": (0.022, 0.013, 0.020), "peg": (1.00, 0.62, 0.28), "line": (1.00, 0.88, 0.42), "marbles": [(1.00, 0.30, 0.26), (1.00, 0.64, 0.18), (1.00, 0.88, 0.34), (0.94, 0.24, 0.58), (0.62, 0.28, 0.92), (1.00, 0.74, 0.62), (0.28, 0.72, 0.96), (0.98, 0.94, 0.84)]},
}


def build_layout(W_sim: float = 1080.0, H_sim: float = 1920.0):
    pegs = []
    # 7 staggered rows of machined brass pegs in the middle gauntlet
    rows_y = [390, 560, 730, 900, 1080, 1260, 1440]
    for r_i, ry in enumerate(rows_y):
        n_cols = 5 if (r_i % 2 == 0) else 4
        span = 760.0 if (r_i % 2 == 0) else 610.0
        for c_i in range(n_cols):
            px = W_sim * 0.5 - span * 0.5 + c_i * (span / max(1, n_cols - 1))
            pegs.append((px, float(ry), 22.0))
    # 3 rotating kinematic spinner bars (exact integer revolutions per 360f!)
    spinners = [
        (W_sim * 0.32, 815.0, 118.0, +2),
        (W_sim * 0.68, 815.0, 118.0, -2),
        (W_sim * 0.50, 1170.0, 138.0, +2),
    ]
    return pegs, spinners


def simulate(ball_count: int = 6, seed: int = 303):
    W_sim, H_sim = 1080.0, 1920.0
    pegs, spinners = build_layout(W_sim, H_sim)
    rng = np.random.default_rng(seed)

    space = pymunk.Space()
    space.gravity = (0.0, 920.0)
    space.damping = 0.996

    # Side walls + subtle funnel walls near finish line
    walls = [
        ((72, 60), (72, 1860)),
        ((W_sim - 72, 60), (W_sim - 72, 1860)),
        ((72, 1520), (310, 1740)),
        ((W_sim - 72, 1520), (W_sim - 310, 1740)),
        ((72, 1850), (W_sim - 72, 1850)),
    ]
    for a, b in walls:
        seg = pymunk.Segment(space.static_body, a, b, 10.0)
        seg.elasticity = 0.72
        seg.friction = 0.15
        space.add(seg)

    for px, py, pr in pegs:
        c = pymunk.Circle(space.static_body, pr, (px, py))
        c.elasticity = 0.84
        c.friction = 0.08
        c.collision_type = 2
        space.add(c)

    spin_bodies = []
    for sx, sy, slen, revs in spinners:
        kb = pymunk.Body(body_type=pymunk.Body.KINEMATIC)
        kb.position = (sx, sy)
        bar = pymunk.Segment(kb, (-slen, 0), (slen, 0), 12.0)
        bar.elasticity = 0.88
        bar.friction = 0.10
        bar.collision_type = 2
        space.add(kb, bar)
        spin_bodies.append((kb, sx, sy, slen, revs))

    # Starting gate positions at F0001 (marbles already moving downward cleanly!)
    ball_r = 32.0
    init_states = []
    bodies = []
    span = min(740.0, ball_count * 110.0)
    for i in range(ball_count):
        ix = W_sim * 0.5 - span * 0.5 + i * (span / max(1, ball_count - 1)) + float(rng.uniform(-14, 14))
        iy = 185.0 + float(rng.uniform(-18, 18))
        ivx = float(rng.uniform(-45, 45))
        ivy = 165.0 + float(rng.uniform(-15, 25))
        init_states.append((ix, iy, ivx, ivy))

        b = pymunk.Body(1.0, pymunk.moment_for_circle(1.0, 0, ball_r))
        b.position = (ix, iy)
        b.velocity = (ivx, ivy)
        sh = pymunk.Circle(b, ball_r)
        sh.elasticity = 0.82
        sh.friction = 0.08
        sh.collision_type = 1
        space.add(b, sh)
        bodies.append(b)

    audio_events = []
    cur_frame = [1]

    def on_hit(arbiter, _space, _data):
        if len(audio_events) < 72 and cur_frame[0] <= 312:
            imp = arbiter.total_impulse.length
            if imp > 90.0:
                pt = arbiter.contact_point_set.points[0].point_a if arbiter.contact_point_set.points else (540.0, 960.0)
                audio_events.append({
                    "frame": cur_frame[0],
                    "step_frac": (len(audio_events) * 0.06) % 1.0,
                    "kind": "ivory_click",
                    "amp": min(0.95, 0.45 + imp / 800.0),
                    "pan": float(np.clip((pt[0] - 540.0) / 540.0, -0.75, 0.75)),
                })
        return True

    space.on_collision(1, 2, post_solve=on_hit)

    frames_data = []
    winner_flash = 0.0
    winner_idx = 0
    finish_y = 1680.0
    snap = None

    for f in range(1, TOTAL_FRAMES + 1):
        cur_frame[0] = f
        u = (f - 1) / float(TOTAL_FRAMES)

        spin_angles = []
        for kb, sx, sy, slen, revs in spin_bodies:
            ang = math.tau * revs * u
            kb.angle = ang
            kb.angular_velocity = math.tau * revs / 6.0
            spin_angles.append((sx, sy, slen, ang))

        if f <= 310:
            # 4 substeps per 1/60s frame for rock-solid zero-tunneling pymunk physics
            for _ in range(4):
                space.step(1.0 / 240.0)
            m_pos = []
            for idx, b in enumerate(bodies):
                bx, by = float(b.position.x), float(b.position.y)
                if by >= finish_y and winner_flash == 0.0:
                    winner_flash = 1.0
                    winner_idx = idx
                    audio_events.append({"frame": f, "step_frac": 0.95, "kind": "glass_clink", "amp": 1.0, "pan": 0.0})
                m_pos.append((bx, by, idx))
            if f == 310:
                snap = [(float(b.position.x), float(b.position.y), float(b.velocity.x) / 60.0, float(b.velocity.y) / 60.0) for b in bodies]
        else:
            # F0311..F0360 -> virtual F0361 exact Hermite magnetic lift return to starting gate!
            T = float(TOTAL_FRAMES + 1 - 310)  # 51 frames
            s = (f - 310) / T
            s2 = s * s
            s3 = s2 * s
            h00 = 2 * s3 - 3 * s2 + 1
            h10 = s3 - 2 * s2 + s
            h01 = -2 * s3 + 3 * s2
            h11 = s3 - s2

            m_pos = []
            for idx, (sx, sy, svx, svy) in enumerate(snap):
                ix, iy, ivx, ivy = init_states[idx]
                ivx_f, ivy_f = ivx / 60.0, ivy / 60.0
                # Sweep cleanly around outer magnetic lift lanes so return feels intentional & hypnotic
                bx = h00 * sx + h10 * (svx * T) + h01 * ix + h11 * (ivx_f * T)
                by = h00 * sy + h10 * (svy * T) + h01 * iy + h11 * (ivy_f * T)
                m_pos.append((bx, by, idx))

        winner_flash = max(0.0, winner_flash - 0.04)
        frames_data.append((m_pos, spin_angles, winner_flash, winner_idx))

    if not audio_events:
        audio_events.append({"frame": 25, "step_frac": 0.2, "kind": "ivory_click", "amp": 0.8, "pan": 0.0})
    return pegs, frames_data, audio_events


def draw_frame(canvas: h2d.CairoFrameCanvas, pegs, state, pal: dict, f_num: int, art_style: str = "cinema"):
    m_pos, spin_angles, winner_flash, winner_idx = state
    W, H = canvas.width, canvas.height
    ctx = canvas.ctx
    gctx = canvas.glow_ctx
    sc = W / 1080.0
    dx, dy = h2d.micro_shake(f_num, TOTAL_FRAMES, amp_px=1.8 * sc, seed=31)

    if art_style == "loopsoup":
        h2d.draw_loopsoup_paper_bg(canvas)
        # Bold ink rails
        ctx.set_line_width(12.0 * sc)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(*h2d.LOOPSOUP_INK, 1.0)
        for (x0, y0), (x1, y1) in [((72, 60), (72, 1860)), ((1008, 60), (1008, 1860)), ((72, 1520), (310, 1740)), ((1008, 1520), (770, 1740))]:
            ctx.move_to(x0 * sc + dx, y0 * sc + dy)
            ctx.line_to(x1 * sc + dx, y1 * sc + dy)
            ctx.stroke()
        # Checkered/coral finish ribbon
        fy = 1680.0 * sc + dy
        ctx.set_line_width(14.0 * sc)
        ctx.set_source_rgba(*h2d.LOOPSOUP_COLORS[6], 1.0)
        ctx.move_to(245 * sc + dx, fy)
        ctx.line_to(835 * sc + dx, fy)
        ctx.stroke()
        # Ink-outlined pastel pegs
        for px, py, pr in pegs:
            h2d.draw_loopsoup_ball(ctx, px * sc + dx, py * sc + dy, pr * sc, (0.94, 0.78, 0.42), scale=sc, with_eyes=False)
        # Ink-outlined rotating spinner paddles
        for sx, sy, slen, ang in spin_angles:
            cx_s, cy_s = sx * sc + dx, sy * sc + dy
            ex, ey = slen * sc * math.cos(ang), slen * sc * math.sin(ang)
            ctx.set_line_width(30.0 * sc)
            ctx.set_source_rgba(*h2d.LOOPSOUP_INK, 1.0)
            ctx.move_to(cx_s - ex, cy_s - ey)
            ctx.line_to(cx_s + ex, cy_s + ey)
            ctx.stroke()
            ctx.set_line_width(18.0 * sc)
            ctx.set_source_rgba(*h2d.LOOPSOUP_COLORS[4], 1.0)
            ctx.move_to(cx_s - ex, cy_s - ey)
            ctx.line_to(cx_s + ex, cy_s + ey)
            ctx.stroke()
        # Cute racing cartoon-eyed Boggs marbles!
        mr = 34.0 * sc
        for bx, by, idx in m_pos:
            mx, my = bx * sc + dx, by * sc + dy
            col = h2d.LOOPSOUP_COLORS[idx % len(h2d.LOOPSOUP_COLORS)]
            h2d.draw_loopsoup_ball(ctx, mx, my, mr, col, scale=sc, look_dx=0.0, look_dy=1.0, with_eyes=True)
            if idx == winner_idx and winner_flash > 0.15:
                h2d.draw_loopsoup_star(ctx, mx, my - mr * 1.4, 28.0 * sc * winner_flash, scale=sc, alpha=winner_flash)
        return

    canvas.clear(bg_rgb=pal["bg"])

    # Sleek vertical track rails & funnel guides
    pc = pal["peg"]
    lc = pal["line"]
    ctx.set_line_width(8.0 * sc)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_source_rgba(pc[0] * 0.45, pc[1] * 0.45, pc[2] * 0.45, 0.85)
    for (x0, y0), (x1, y1) in [
        ((72, 60), (72, 1860)),
        ((1008, 60), (1008, 1860)),
        ((72, 1520), (310, 1740)),
        ((1008, 1520), (770, 1740)),
    ]:
        ctx.move_to(x0 * sc + dx, y0 * sc + dy)
        ctx.line_to(x1 * sc + dx, y1 * sc + dy)
        ctx.stroke()

    # Glowing horizontal finish laser beam at y = 1680
    fy = 1680.0 * sc + dy
    ctx.set_line_width(5.0 * sc)
    ctx.set_source_rgba(lc[0], lc[1], lc[2], 0.85 + 0.15 * winner_flash)
    ctx.move_to(245 * sc + dx, fy)
    ctx.line_to(835 * sc + dx, fy)
    ctx.stroke()
    gctx.set_line_width((14.0 + 18.0 * winner_flash) * sc)
    gctx.set_source_rgba(lc[0], lc[1], lc[2], 0.48 + 0.45 * winner_flash)
    gctx.move_to(245 * sc + dx, fy)
    gctx.line_to(835 * sc + dx, fy)
    gctx.stroke()

    # Brushed-brass pegs with 3D metallic radial shading
    for px, py, pr in pegs:
        gx, gy, gr = px * sc + dx, py * sc + dy, pr * sc
        pg = cairo.RadialGradient(gx - gr * 0.3, gy - gr * 0.3, gr * 0.1, gx, gy, gr)
        pg.add_color_stop_rgba(0.0, 1.0, 0.96, 0.84, 1.0)
        pg.add_color_stop_rgba(0.65, pc[0], pc[1], pc[2], 1.0)
        pg.add_color_stop_rgba(1.0, pc[0] * 0.25, pc[1] * 0.25, pc[2] * 0.25, 1.0)
        ctx.arc(gx, gy, gr, 0.0, math.tau)
        ctx.set_source(pg)
        ctx.fill()

    # Rotating brushed-brass spinner paddles
    for sx, sy, slen, ang in spin_angles:
        cx_s, cy_s = sx * sc + dx, sy * sc + dy
        ex, ey = slen * sc * math.cos(ang), slen * sc * math.sin(ang)
        ctx.set_line_width(20.0 * sc)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_source_rgba(pc[0], pc[1], pc[2], 0.95)
        ctx.move_to(cx_s - ex, cy_s - ey)
        ctx.line_to(cx_s + ex, cy_s + ey)
        ctx.stroke()
        ctx.set_line_width(5.0 * sc)
        ctx.set_source_rgba(1.0, 0.98, 0.90, 0.72)
        ctx.move_to(cx_s - ex * 0.9, cy_s - ey * 0.9)
        ctx.line_to(cx_s + ex * 0.9, cy_s + ey * 0.9)
        ctx.stroke()

    # Racing metallic jewel marbles
    mr = 32.0 * sc
    for bx, by, idx in m_pos:
        mx, my = bx * sc + dx, by * sc + dy
        col = pal["marbles"][idx % len(pal["marbles"])]
        mg = cairo.RadialGradient(mx - mr * 0.35, my - mr * 0.35, mr * 0.08, mx, my, mr)
        mg.add_color_stop_rgba(0.0, 1.0, 1.0, 1.0, 1.0)
        mg.add_color_stop_rgba(0.38, col[0], col[1], col[2], 1.0)
        mg.add_color_stop_rgba(0.88, col[0] * 0.45, col[1] * 0.45, col[2] * 0.45, 1.0)
        mg.add_color_stop_rgba(1.0, col[0] * 0.18, col[1] * 0.18, col[2] * 0.18, 1.0)
        ctx.arc(mx, my, mr, 0.0, math.tau)
        ctx.set_source(mg)
        ctx.fill()

        glow_r = mr * (1.65 if (idx == winner_idx and winner_flash > 0.1) else 1.25)
        gctx.arc(mx, my, glow_r, 0.0, math.tau)
        gctx.set_source_rgba(col[0], col[1], col[2], 0.55 + 0.40 * (winner_flash if idx == winner_idx else 0.0))
        gctx.fill()


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--round", choices=["r1", "r2", "r3"], default="r1")
    ap.add_argument("--out-dir", default="")
    ap.add_argument("--palette", choices=list(PALETTES.keys()), default="jewel")
    ap.add_argument("--art-style", choices=["cinema", "loopsoup"], default="cinema")
    ap.add_argument("--ball-count", type=int, default=6)
    ap.add_argument("--seed", type=int, default=303)
    args = ap.parse_args()

    base_dir = Path(args.out_dir) if args.out_dir else THIS_DIR
    base_dir.mkdir(parents=True, exist_ok=True)
    rnd = args.round
    W, H = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    out_dir = base_dir / f"_frames_{rnd}"
    out_dir.mkdir(parents=True, exist_ok=True)

    pal = PALETTES[args.palette]
    pegs, frames_data, audio_events = simulate(ball_count=max(5, min(8, args.ball_count)), seed=args.seed)

    if rnd == "r3" or not (base_dir / "audio.wav").exists():
        synth_audio.render_collision_audio(audio_events, base_dir / "audio.wav", style="ivory_click", seed=args.seed)

    if rnd == "r1":
        target_set = {1, 308, 360}
    elif rnd == "r2":
        cs = [int(round(1 + i * (359.0 / 19.0))) for i in range(20)]
        seam = list(range(351, 361)) + list(range(1, 11))
        target_set = set(cs + seam)
    else:
        target_set = set(range(1, TOTAL_FRAMES + 1))

    is_ls = (args.art_style == "loopsoup")
    canvas = h2d.CairoFrameCanvas(W, H, grain_pct=0.008 if is_ls else 0.018)
    trail = h2d.TrailBuffer(W, H, decay=0.42 if is_ls else 0.56)
    b_gain = 0.0 if is_ls else 0.88
    t_blend = 0.14 if is_ls else 0.30

    for fw in range(TOTAL_FRAMES - 11, TOTAL_FRAMES + 1):
        draw_frame(canvas, pegs, frames_data[fw - 1], pal, fw, art_style=args.art_style)
        canvas.composite_rgb(frame_seed=fw, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)

    saved = 0
    for fn in range(1, TOTAL_FRAMES + 1):
        draw_frame(canvas, pegs, frames_data[fn - 1], pal, fn, art_style=args.art_style)
        if fn in target_set:
            canvas.save_png(out_dir / f"frame_{fn:04d}.png", frame_seed=fn, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)
            saved += 1
        else:
            canvas.composite_rgb(frame_seed=fn, trail=trail, trail_blend=t_blend, bloom_gain=b_gain)

    print(f"DONE_RENDER round={rnd} frames={saved} events={len(audio_events)} dir={out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
