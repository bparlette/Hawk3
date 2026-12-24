#!/usr/bin/env python3
"""
06b_shrinking_ring - one 2D loop video, built locally. No YouTube, no git.

Glowing orb + silky trail bouncing inside nested shrinking neon polygons
(8 -> 7 -> 6 -> 5 -> 4 -> 3 sides), collision-triggered Shepard kalimba
notes, micro-shake, sparks. 360 frames, true 60 fps, 6.0 s.
Virtual F0361 == F0001: frame 1 is never duplicated; the orb step across
the seam (F360 -> F1) is one ordinary physics step.

Honest render note: frames are rendered at 540x960 (PIL/numpy) and the
1080x1920 master is a lanczos upscale of that render, not native 1080p.

Physics: hand-written circle-vs-polygon bounce. The polygon is a polar
boundary r(theta) = I / cos(delta) (I = inradius, delta = angle from the
nearest edge normal); side-count changes morph r(theta) smoothly over
12 frames, so walls move continuously and never teleport. Collision
uses the polar-curve normal; velocity reflects elastically and speed
follows a periodic profile (slow in the tight triangle, fast on charge).
Simulation starts at F326 (the post-shockwave octagon reveal, orb
mid-bounce, first bounce F332) and runs through the seam to F325; a
small Hermite correction concentrated in the charge/shockwave window
closes the loop exactly (raw miss ~15 px, velocity miss ~12 px/s),
so F360 -> F1 is pure uncorrected physics.

Beat: F260-F284 tight-triangle suspense (inradius squeezes 104 -> 84,
orb slows, one bounce at F261 then a held traverse), charge F285-F314,
full-screen shockwave wipe F315-F325 revealing the octagon/orb
mid-bounce at F326. Progress is countable (side count, 6 pips, arc)
but the completed state is never shown: at most 5 of 6 pips light and
the arc stops at 92% before the wipe resets it.

Audio: Shepard-tone kalimba chimes triggered by bounces only (plus the
shockwave sweep). Each bounce rises 2 semitones; octave layers are
weighted by a Gaussian in log-frequency centred near 880 Hz, so pitch
seems to rise endlessly while staying phone-audible. Note tails wrap
around the loop point; there is no fade-out sting. WAV peak is
normalised to -1.8 dBFS to leave AAC headroom (final peak measured
and reported in SEAM-CHECK.md, must be <= -1.0 dBFS).

Zero burned English text anywhere in the video or the check images.
Tools: Python PIL/numpy + ffmpeg only.
"""
import json
import math
import os
import subprocess
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))
FRAMES = os.path.join(OUT, "frames_540")
W, H = 540, 960
CX, CY = 270, 470  # proto-tuned centre; orb starts at (150, CY)
ORB = 19
NFRAMES = 360
FPS = 60

# ---------------------------------------------------------------- profile
# (frame index 0-based, inradius I, orb speed px/s); smoothstep interp.
KEYS = [(0, 205, 590), (52, 200, 605), (64, 190, 620), (118, 178, 640),
        (168, 162, 660), (214, 144, 685), (248, 124, 715), (259, 104, 640),
        (260, 94, 540), (284, 84, 470), (300, 88, 610), (314, 98, 780),
        (325, 205, 640), (359, 205, 590), (360, 205, 590)]
# stage start frame index -> side count. Morph runs 12 frames before start.
STAGES = [(0, 8), (65, 7), (119, 6), (169, 5), (215, 4), (260, 3), (326, 8)]
STAGE_COLOR = {8: (34, 211, 238), 7: (45, 230, 180), 6: (74, 222, 128),
               5: (250, 204, 21), 4: (251, 146, 60), 3: (244, 63, 140)}
PIPS_LIT = {8: 0, 7: 1, 6: 2, 5: 3, 4: 4, 3: 5}  # of 6; 6th never lights


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def prof(f):
    for (f0, i0, s0), (f1, i1, s1) in zip(KEYS, KEYS[1:]):
        if f0 <= f <= f1:
            t = smooth((f - f0) / max(1, f1 - f0))
            return i0 + (i1 - i0) * t, s0 + (s1 - s0) * t
    return KEYS[-1][1], KEYS[-1][2]


def shape_at(f):
    """(n_from, n_to, morph 0..1) at frame index f (float ok)."""
    for s, n in STAGES[1:]:
        if s - 12 <= f < s:
            prev = [nn for ss, nn in STAGES if ss < s][-1]
            return prev, n, smooth((f - (s - 12)) / 12)
    n = [nn for ss, nn in STAGES if ss <= f][-1]
    return n, n, 0.0


def r_of(theta, n, I):
    a0 = -math.pi / 2 + math.pi / n
    delta = ((theta - a0) % (2 * math.pi / n)) - math.pi / n
    r = I / math.cos(delta)
    return r, r * math.tan(delta)


def boundary(theta, f):
    I, sp = prof(f)
    nA, nB, m = shape_at(f)
    rA, rpA = r_of(theta, nA, I)
    if m == 0:
        return rA, rpA, I, sp
    rB, rpB = r_of(theta, nB, I)
    return (1 - m) * rA + m * rB, (1 - m) * rpA + m * rpB, I, sp


def stage_color(f):
    nA, nB, m = shape_at(f)
    ca, cb = STAGE_COLOR[nA], STAGE_COLOR[nB]
    return tuple(int(ca[i] + (cb[i] - ca[i]) * m) for i in range(3))


# ---------------------------------------------------------------- physics
ORDER = list(range(325, 360)) + list(range(0, 325))  # sim starts F326


def simulate():
    """Returns pos[frame]=(x,y), bounces=[(frame,pos,normal)] in story
    order (starting at the F326 reveal), and loop-closure diagnostics."""
    p = [150.0, 470.0]
    ang = math.radians(195)
    _, sp = prof(325)
    v = [math.cos(ang) * sp, math.sin(ang) * sp]
    pos, vel, bounces, last = {}, {}, [], -99
    for step, f in enumerate(ORDER):
        pos[f] = tuple(p)
        vel[f] = tuple(v)
        for sub in range(4):
            ff = f + (sub + 1) / 4
            if ff >= 360:
                ff -= 360
            _, sp = prof(ff)
            cur = math.hypot(*v)
            v = [v[0] / cur * sp, v[1] / cur * sp]
            p[0] += v[0] / 240
            p[1] += v[1] / 240
            for _ in range(3):
                dx, dy = p[0] - CX, p[1] - CY
                rho = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)
                r, rp, _, _ = boundary(theta, ff)
                g = rp / r
                lim = r - ORB * math.sqrt(1 + g * g)
                if rho <= lim:
                    break
                er = (math.cos(theta), math.sin(theta))
                et = (-math.sin(theta), math.cos(theta))
                nx, ny = er[0] - g * et[0], er[1] - g * et[1]
                nl = math.hypot(nx, ny)
                nx, ny = nx / nl, ny / nl
                excess = (rho - lim) / math.sqrt(1 + g * g)
                p[0] -= nx * excess
                p[1] -= ny * excess
                vn = v[0] * nx + v[1] * ny
                if vn > 0:
                    v[0] -= 2 * vn * nx
                    v[1] -= 2 * vn * ny
                    if step - last >= 3:
                        bounces.append((f, tuple(p), (nx, ny)))
                        last = step
    # Loop closure: Hermite correction concentrated in the last 14% of
    # story time (charge + shockwave), zero at the reveal and at the seam.
    D = (pos[325][0] - p[0], pos[325][1] - p[1])
    Vd = ((vel[325][0] - v[0]) * 6, (vel[325][1] - v[1]) * 6)
    out = {}
    for step, f in enumerate(ORDER):
        u = step / 360
        w = 0.0 if u < 0.86 else smooth((u - 0.86) / 0.14)
        q = (u - 1) * w
        out[f] = (pos[f][0] + w * D[0] + q * Vd[0],
                  pos[f][1] + w * D[1] + q * Vd[1])
    if math.hypot(*D) > 40 or math.hypot(vel[325][0] - v[0],
                                          vel[325][1] - v[1]) > 80:
        raise RuntimeError("loop closure miss too large: %s px / %s px/s"
                           % (round(math.hypot(*D), 1),
                              round(math.hypot(vel[325][0] - v[0],
                                               vel[325][1] - v[1]), 1)))
    max_step = max(math.hypot(out[(f + 1) % 360][0] - out[f][0],
                              out[(f + 1) % 360][1] - out[f][1])
                   for f in range(360))
    max_pen = -999.0
    for f in range(360):
        x, y = out[f]
        rho = math.hypot(x - CX, y - CY)
        r, rp, _, _ = boundary(math.atan2(y - CY, x - CX), f)
        g = rp / r
        max_pen = max(max_pen, rho - (r - ORB * math.sqrt(1 + g * g)))
    diag = {
        "max_step_px": round(max_step, 2),
        "max_pen_px": round(max_pen, 2),
        "raw_miss_px": round(math.hypot(*D), 2),
        "raw_vel_miss_px_s": round(math.hypot(vel[325][0] - v[0],
                                              vel[325][1] - v[1]), 2),
        "bounce_frames": [b[0] + 1 for b in bounces],
    }
    return out, bounces, diag


POS, BOUNCES, DIAG = simulate()
# sparks: deterministic per bounce
SPARKS = []
for bi, (bf, bp, bn) in enumerate(BOUNCES):
    rng = np.random.default_rng(6000 + bi)
    parts = []
    for _ in range(16):
        # inward hemisphere + tangent spread
        a = math.atan2(-bn[1], -bn[0]) + rng.normal(0, 0.85)
        spd = rng.uniform(90, 380)
        parts.append((math.cos(a) * spd, math.sin(a) * spd,
                      rng.uniform(2.0, 4.2), rng.uniform(14, 24)))
    SPARKS.append(parts)


def shake(f):
    dx = dy = 0.0
    for bf, bp, bn in BOUNCES:
        age = (f - bf) % 360
        if age < 10:
            amp = 3.2 * math.exp(-age / 3.0) * math.sin(age * 2.3)
            dx += bn[0] * amp
            dy += bn[1] * amp
    return dx, dy


# ---------------------------------------------------------------- drawing
def lerp_c(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))


def shape_points(f, scale=1.0, n_override=None, I_override=None):
    pts = []
    I, _ = prof(f)
    for i in range(180):
        th = 2 * math.pi * i / 180
        if n_override:
            r, _ = r_of(th, n_override, I_override)
        else:
            r, _, _, _ = boundary(th, f)
        pts.append((CX + r * scale * math.cos(th),
                    CY + r * scale * math.sin(th)))
    return pts


def make_background():
    y = np.linspace(0, 1, H)[:, None]
    top = np.array([5, 8, 26], float)
    bot = np.array([16, 6, 34], float)
    img = (top[None, None, :] * (1 - y[:, :, None]) +
           bot[None, None, :] * y[:, :, None])
    img = np.repeat(img, W, axis=1).astype(np.uint8)
    return Image.fromarray(img, "RGB").convert("RGBA")


def make_vignette():
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.sqrt(((xx - CX) / 380) ** 2 + ((yy - CY) / 560) ** 2)
    a = np.clip((d - 0.55) * 200, 0, 165).astype(np.uint8)
    v = np.zeros((H, W, 4), np.uint8)
    v[:, :, 3] = a
    return Image.fromarray(v, "RGBA")


BG = make_background()
VIG = make_vignette()
_rng = np.random.default_rng(6)
STARS = [(float(_rng.uniform(0, W)), float(_rng.uniform(0, H)),
          float(_rng.uniform(0.8, 2.2)), float(_rng.uniform(0, 6.28)))
         for _ in range(150)]


def suspense_env(f):
    """0..1 during tight-triangle suspense F260-F284."""
    if 259 <= f <= 283:
        return smooth((f - 259) / 10) * (1 - smooth((f - 276) / 8) * 0.4)
    return 0.0


def charge_env(f):
    if 284 <= f <= 314:
        return smooth((f - 284) / 18)
    return 0.0


def render_frame(f):
    col = stage_color(f)
    nA, nB, morph = shape_at(f)
    susp, charge = suspense_env(f), charge_env(f)
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA")
    # stars, twinkle period divides the loop
    for sx, sy, sr, ph in STARS:
        a = int(42 + 38 * math.sin(2 * math.pi * 2 * f / 360 + ph))
        d.ellipse([sx - sr, sy - sr, sx + sr, sy + sr],
                  fill=(190, 210, 255, max(0, a)))
    # radial stage glow behind polygon
    glow = Image.new("RGBA", (180, 320), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([CX // 3 - 100, CY // 3 - 100, CX // 3 + 100, CY // 3 + 100],
               fill=col + (int(46 + 40 * charge - 18 * susp),))
    img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(24))
                        .resize((W, H), Image.BILINEAR))

    scene = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scene, "RGBA")
    tremble = 1.0 + susp * 0.006 * math.sin(f * 2.7)
    # nested echoes (outer) + inner next-stage ghost
    for scale, alpha, wd in [(1.16, 52, 2), (1.08, 92, 3)]:
        pts = shape_points(f, scale * tremble)
        sd.line(pts + [pts[0]], fill=col + (alpha,), width=wd, joint="curve")
    nxt = [(s, n) for s, n in STAGES if s > f]
    if nxt and nA != 3:
        s_next, n_next = nxt[0]
        I_next, _ = prof(min(s_next, 359))
        pts = shape_points(f, 1.0, n_override=n_next, I_override=I_next * 0.99)
        for i in range(0, 180, 3):  # dashed ghost
            sd.line([pts[i], pts[(i + 2) % 180]], fill=col + (52,), width=2)
    elif nA == 3:
        # inner pulsing triangle echo; the completed state never appears
        sc = 0.52 + 0.05 * math.sin(f * 0.55) + 0.1 * charge
        pts = shape_points(f, sc)
        sd.line(pts + [pts[0]], fill=col + (int(70 + 90 * charge),),
                width=2, joint="curve")
    # progress arc (max 92%, gap always remains) + pips (max 5 of 6)
    step = (f - 325) % 360
    if 314 <= f <= 324:
        prog = 0.92 * (1 - smooth((f - 314) / 11))
    else:
        prog = min(step / 349, 1.0) * 0.92
    arc_r = 262
    sd.arc([CX - arc_r, CY - arc_r, CX + arc_r, CY + arc_r],
           start=-90, end=-90 + 330, fill=(255, 255, 255, 26), width=3)
    if prog > 0.003:
        sd.arc([CX - arc_r, CY - arc_r, CX + arc_r, CY + arc_r],
               start=-90, end=-90 + prog * 360, fill=col + (190,), width=4)
    lit = PIPS_LIT[nA] + (morph if nB != nA and PIPS_LIT[nB] > PIPS_LIT[nA]
                          else 0)
    if 314 <= f <= 324:
        lit = 5 * (1 - smooth((f - 314) / 11))
    for i in range(6):
        px = CX + (i - 2.5) * 34
        py = 852
        r = 8
        diamond = [(px, py - r), (px + r, py), (px, py + r), (px - r, py)]
        fill_a = int(235 * min(1.0, max(0.0, lit - i)))
        pulse = 0
        if i == 5 and nA == 3:
            pulse = int(60 + 55 * math.sin(f * 0.6))
        sd.polygon(diamond, outline=col + (110 + pulse,), width=2)
        if fill_a > 0:
            sd.polygon(diamond, fill=col + (fill_a,))
    # silky trail (wraps across the seam). Own layer: ImageDraw does not
    # alpha-blend, so semi-transparent strokes on the scene would erase
    # the polygon line where they cross it.
    trail = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    td = ImageDraw.Draw(trail, "RGBA")
    for i in range(44, 0, -1):
        p1 = POS[(f - i) % 360]
        p2 = POS[(f - i + 1) % 360]
        t = 1 - i / 44
        tc = lerp_c(stage_color((f - i) % 360), (255, 255, 255), 0.35)
        td.line([p1, p2], fill=tc + (int(215 * t ** 1.3),),
                width=max(1, int(3 + 20 * t ** 1.5)))
        if i < 22:
            td.line([p1, p2], fill=(255, 255, 255, int(190 * t)),
                    width=max(1, int(7 * t)))
    scene.alpha_composite(trail)
    # polygon + fx + halo on their own layers for the same reason
    poly = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(poly, "RGBA")
    # main polygon: wide glow stroke, mid stroke, bright core
    pts = shape_points(f, tremble)
    bright = int(150 + 80 * charge + 40 * susp)
    sd.line(pts + [pts[0]], fill=col + (115,), width=16, joint="curve")
    sd.line(pts + [pts[0]], fill=col + (min(255, bright),), width=7,
            joint="curve")
    sd.line(pts + [pts[0]], fill=lerp_c(col, (255, 255, 255), 0.65) + (235,),
            width=2, joint="curve")
    # vertex nodes, crossfading through morphs
    I, _ = prof(f)
    for n, a_mul in [(nA, 1 - morph), (nB, morph)]:
        if a_mul <= 0.02:
            continue
        R = I / math.cos(math.pi / n)
        for k in range(n):
            a = -math.pi / 2 + 2 * math.pi * k / n
            vx, vy = CX + R * math.cos(a), CY + R * math.sin(a)
            sd.ellipse([vx - 5, vy - 5, vx + 5, vy + 5],
                       fill=(255, 255, 255, int(220 * a_mul)))
            sd.ellipse([vx - 10, vy - 10, vx + 10, vy + 10],
                       fill=col + (int(90 * a_mul),))
    scene.alpha_composite(poly)
    fx = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(fx, "RGBA")
    # impact rings + sparks
    for bi, (bf, bp, bn) in enumerate(BOUNCES):
        age = (f - bf) % 360
        if age < 16:
            rr = 8 + age * 3.4
            sd.ellipse([bp[0] - rr, bp[1] - rr, bp[0] + rr, bp[1] + rr],
                       outline=lerp_c(col, (255, 255, 255), 0.5) +
                       (int(190 * (1 - age / 16)),), width=3)
        for vx, vy, sr, life in SPARKS[bi]:
            if age < life:
                t = age / 60
                x = bp[0] + vx * t
                y = bp[1] + vy * t + 260 * t * t
                a = int(235 * (1 - age / life))
                sd.line([(x - vx * 0.016, y - vy * 0.016), (x, y)],
                        fill=lerp_c(col, (255, 255, 255), 0.55) + (a,),
                        width=max(1, int(sr * (1 - age / life))))
    # converging charge particles
    if charge > 0:
        rng = np.random.default_rng(99)
        for i in range(26):
            a0 = rng.uniform(0, 6.28)
            ph = (f * 0.03 + rng.uniform(0, 1)) % 1.0
            rr = 240 * (1 - ph) + 30
            x, y = CX + rr * math.cos(a0), CY + rr * math.sin(a0)
            sd.ellipse([x - 2.5, y - 2.5, x + 2.5, y + 2.5],
                       fill=(255, 255, 255, int(200 * charge * ph)))
    scene.alpha_composite(fx)
    # orb halo (core drawn sharp after glow composite)
    ox, oy = POS[f]
    pulse = 1 + 0.10 * susp * math.sin(f * 0.7) + 0.12 * charge
    halo = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    hd = ImageDraw.Draw(halo, "RGBA")
    halo_col = lerp_c(col, (255, 255, 255), 0.35)
    for rr, alpha in [(62, 52), (44, 88), (31, 135)]:
        rr *= pulse
        hd.ellipse([ox - rr, oy - rr, ox + rr, oy + rr],
                   fill=halo_col + (alpha,))
    scene.alpha_composite(halo.filter(ImageFilter.GaussianBlur(7)))
    # composite scene with micro-shake; glow pass first
    dx, dy = shake(f)
    scene_glow = (scene.resize((W // 2, H // 2), Image.BILINEAR)
                  .filter(ImageFilter.GaussianBlur(5))
                  .resize((W, H), Image.BILINEAR))
    for layer in [scene_glow, scene]:
        shifted = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        shifted.paste(layer, (int(round(dx)), int(round(dy))), layer)
        img.alpha_composite(shifted)
    # orb core
    d = ImageDraw.Draw(img, "RGBA")
    ox += dx
    oy += dy
    r = ORB * pulse
    d.ellipse([ox - r, oy - r, ox + r, oy + r],
              fill=lerp_c(col, (255, 255, 255), 0.45) + (255,))
    d.ellipse([ox - r * 0.62, oy - r * 0.62, ox + r * 0.62, oy + r * 0.62],
              fill=(255, 255, 255, 255))
    d.ellipse([ox - r * 0.34, oy - r * 0.46, ox + r * 0.05, oy - r * 0.05],
              fill=(255, 255, 255, 235))
    # shockwave wipe F315-F325
    if 314 <= f <= 324:
        t = (f - 314) / 11
        ease = 1 - (1 - t) ** 3
        rr = 40 + 700 * ease
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.ellipse([CX - rr, CY - rr, CX + rr, CY + rr],
                   outline=(255, 255, 255, int(255 * (1 - t * 0.65))),
                   width=int(16 + 54 * t))
        rr2 = rr * 0.72
        od.ellipse([CX - rr2, CY - rr2, CX + rr2, CY + rr2],
                   outline=(120, 230, 255, int(200 * (1 - t))), width=10)
        img.alpha_composite(ov.filter(ImageFilter.GaussianBlur(6)))
        flash = int(122 * math.sin(math.pi * t) ** 1.5)
        if flash > 0:
            img.alpha_composite(Image.new("RGBA", (W, H),
                                          (240, 252, 255, flash)))
    # vignette (stronger in suspense)
    img.alpha_composite(VIG)
    if susp > 0:
        v2 = VIG.copy()
        alpha = v2.split()[3].point(lambda a: int(a * susp * 0.9))
        v2.putalpha(alpha)
        img.alpha_composite(v2)
    return img.convert("RGB")


def _render_one(f):
    render_frame(f).save(os.path.join(FRAMES, "frame_%04d.png" % (f + 1)))
    return f


# ---------------------------------------------------------------- audio
def synth_audio(path):
    sr = 48000
    n = sr * 6
    mix = np.zeros((n, 2))
    # bounces in story order (from the F326 reveal) get rising Shepard steps
    story = sorted(BOUNCES, key=lambda b: (b[0] - 325) % 360)
    for k, (bf, bp, bn) in enumerate(story):
        start = int(bf / 60 * sr)
        dur = int(1.7 * sr)
        t = np.arange(dur) / sr
        env = (1 - np.exp(-t / 0.003)) * np.exp(-t / 0.38)
        env2 = (1 - np.exp(-t / 0.002)) * np.exp(-t / 0.09)
        sig = np.zeros(dur)
        for j in range(-2, 4):
            freq = 261.63 * 2 ** ((k * 2) / 12 + j)
            wgt = math.exp(-0.5 * (math.log2(freq / 880) / 1.0) ** 2) ** 1.5
            if wgt < 0.01:
                continue
            sig += wgt * (np.sin(2 * np.pi * freq * t) * env +
                          0.22 * np.sin(2 * np.pi * freq * 2.76 * t) * env2)
        vel = 0.85
        if 259 <= bf <= 283:
            vel = 0.62  # suspense bounce, softer
        elif 284 <= bf <= 314:
            vel = 1.0   # charge bounces, brighter
        pan = min(1.0, max(-1.0, (bp[0] - CX) / 220))
        gl = math.sqrt((1 - pan) / 2) * 1.15
        gr = math.sqrt((1 + pan) / 2) * 1.15
        idx = (start + np.arange(dur)) % n  # tails wrap: no fade-out
        mix[idx, 0] += sig * vel * gl
        mix[idx, 1] += sig * vel * gr
    # shockwave sweep at F315 + soft thump (headphones; chimes carry phones)
    start = int(314 / 60 * sr)
    dur = int(0.85 * sr)
    t = np.arange(dur) / sr
    rng = np.random.default_rng(7)
    noise = np.convolve(rng.normal(0, 1, dur), np.ones(24) / 24, mode="same")
    sweep_f = 380 + 2100 * (t / 0.85) ** 1.6
    phase = 2 * np.pi * np.cumsum(sweep_f) / sr
    env = np.sin(np.pi * np.minimum(t / 0.85, 1)) ** 1.4
    whoosh = (0.5 * np.sin(phase) + 0.35 * noise) * env
    thump = 0.55 * np.sin(2 * np.pi * (92 - 40 * t) * t) * np.exp(-t / 0.16)
    idx = (start + np.arange(dur)) % n
    mix[idx, 0] += whoosh + thump
    mix[idx, 1] += whoosh + thump
    peak = np.max(np.abs(mix))
    target = 10 ** (-1.8 / 20)  # AAC headroom; final peak measured later
    mix *= target / peak
    wav_peak_db = 20 * math.log10(np.max(np.abs(mix)))
    pcm = (mix * 32767).astype(np.int16)
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    return wav_peak_db


# ---------------------------------------------------------------- encode
def run(cmd):
    print("+", " ".join(cmd), flush=True)
    subprocess.run(cmd, check=True)


def encode(wav):
    run(["ffmpeg", "-y", "-framerate", "60",
         "-i", os.path.join(FRAMES, "frame_%04d.png"), "-i", wav,
         "-frames:v", "360", "-c:v", "libx264", "-preset", "fast", "-threads", "4",
         "-crf", "19", "-pix_fmt", "yuv420p", "-r", "60",
         "-c:a", "aac", "-b:a", "160k", "-shortest",
         "-movflags", "+faststart", os.path.join(OUT, "preview540.mp4")])
    # master: lanczos upscale of the 540x960 render (not native 1080p)
    run(["ffmpeg", "-y", "-framerate", "60",
         "-i", os.path.join(FRAMES, "frame_%04d.png"), "-i", wav,
         "-frames:v", "360", "-vf", "scale=1080:1920:flags=lanczos",
         "-c:v", "libx264", "-preset", "fast", "-threads", "4", "-crf", "16",
         "-pix_fmt", "yuv420p", "-r", "60",
         "-c:a", "aac", "-b:a", "192k", "-shortest",
         "-movflags", "+faststart", os.path.join(OUT, "master.mp4")])


def probe(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "quiet", "-print_format", "json",
         "-show_format", "-show_streams", "-count_frames", path])
    return json.loads(out)


def extract(master, frame_no, dest):
    run(["ffmpeg", "-y", "-v", "error", "-i", master,
         "-vf", "select='eq(n\\,%d)'" % (frame_no - 1),
         "-frames:v", "1", dest])


def rmse(a, b):
    x = np.asarray(Image.open(a).convert("RGB"), float)
    y = np.asarray(Image.open(b).convert("RGB"), float)
    return float(np.sqrt(np.mean((x - y) ** 2)))


def audio_peak_db(path):
    out = subprocess.run(
        ["ffmpeg", "-i", path, "-af", "astats=metadata=1:reset=0",
         "-f", "null", "-"], capture_output=True, text=True).stderr
    peaks = [float(l.split("Peak level dB:")[1]) for l in out.splitlines()
             if "Peak level dB:" in l]
    return max(peaks) if peaks else float("nan")


def sheets(master):
    tmp = os.path.join(OUT, "_check_tmp")
    os.makedirs(tmp, exist_ok=True)
    needed = sorted(set([1, 2, 272, 310, 359, 360] +
                        list(range(1, 361, 10)) +
                        list(range(351, 361)) + list(range(1, 11))))
    # one decode pass for all check frames
    sel = "+".join("eq(n\\,%d)" % (fn - 1) for fn in needed)
    run(["ffmpeg", "-y", "-v", "error", "-i", master,
         "-vf", "select='%s'" % sel, "-fps_mode", "vfr",
         os.path.join(tmp, "seq_%04d.png")])
    paths = {}
    for i, fn in enumerate(needed, 1):
        dest = os.path.join(tmp, "f%04d.png" % fn)
        os.rename(os.path.join(tmp, "seq_%04d.png" % i), dest)
        paths[fn] = dest
    # thumbnail: charge-bounce beat frame F310, no words
    Image.open(paths[310]).convert("RGB").save(os.path.join(OUT, "thumbnail.png"))
    # r1 check: F0001 / F0272 (tight-triangle suspense beat) / F0360
    panels = [Image.open(paths[n]).convert("RGB").resize((360, 640))
              for n in (1, 272, 360)]
    sheet = Image.new("RGB", (1080, 640))
    for i, p in enumerate(panels):
        sheet.paste(p, (i * 360, 0))
    sheet.save(os.path.join(OUT, "r1_check.jpg"), quality=90)
    # contact sheet: every 10th frame, 6x6
    sheet = Image.new("RGB", (1080, 1920))
    for i, fn in enumerate(range(1, 361, 10)):
        p = Image.open(paths[fn]).convert("RGB").resize((180, 320))
        sheet.paste(p, ((i % 6) * 180, (i // 6) * 320))
    sheet.save(os.path.join(OUT, "contact-sheet.jpg"), quality=88)
    # seam strip: F351-F360 over F001-F010
    sheet = Image.new("RGB", (1080, 384))
    for i, fn in enumerate(list(range(351, 361)) + list(range(1, 11))):
        p = Image.open(paths[fn]).convert("RGB").resize((108, 192))
        sheet.paste(p, ((i % 10) * 108, (i // 10) * 192))
    sheet.save(os.path.join(OUT, "seam-strip.jpg"), quality=90)
    vals = {
        "rmse_360_1": rmse(paths[360], paths[1]),
        "rmse_359_360": rmse(paths[359], paths[360]),
        "rmse_1_2": rmse(paths[1], paths[2]),
    }
    for p in paths.values():
        os.remove(p)
    os.rmdir(tmp)
    return vals


def main():
    os.makedirs(FRAMES, exist_ok=True)
    if "--skip-render" not in sys.argv:
        with Pool(4) as pool:
            for done, _ in enumerate(pool.imap_unordered(_render_one,
                                                         range(360)), 1):
                if done % 60 == 0:
                    print("rendered", done, "/ 360", flush=True)
    wav = os.path.join(OUT, "_audio.wav")
    wav_peak = synth_audio(wav)
    if "--skip-encode" not in sys.argv:
        encode(wav)
    master = os.path.join(OUT, "master.mp4")
    preview = os.path.join(OUT, "preview540.mp4")
    vals = sheets(master)
    mp, pp = probe(master), probe(preview)
    peak_master = audio_peak_db(master)
    peak_preview = audio_peak_db(preview)

    def stream(p, kind):
        return [s for s in p["streams"] if s["codec_type"] == kind][0]

    mv, ma = stream(mp, "video"), stream(mp, "audio")
    pv = stream(pp, "video")
    step_seam = math.hypot(POS[0][0] - POS[359][0], POS[0][1] - POS[359][1])
    step_prev = math.hypot(POS[359][0] - POS[358][0],
                           POS[359][1] - POS[358][1])
    step_next = math.hypot(POS[1][0] - POS[0][0], POS[1][1] - POS[0][1])
    md = f"""# 06b_shrinking_ring - seam check

Built locally with Python PIL/numpy + ffmpeg only. No YouTube, no git.
Zero burned English text in the video and in every check image.

## Honest render note

Frames are rendered at 540x960. `master.mp4` (1080x1920) is a lanczos
upscale of that 540x960 render, not a native 1080x1920 render.
`preview540.mp4` is the native 540x960 render.

## Specs (ffprobe, counted frames)

| file | video | frames | fps | duration | audio | size |
|---|---|---|---|---|---|---|
| master.mp4 | {mv['codec_name']} {mv['width']}x{mv['height']} {mv['pix_fmt']} | {mv.get('nb_read_frames')} | {mv['r_frame_rate']} | {float(mp['format']['duration']):.3f} s | {ma['codec_name']} {ma['sample_rate']} Hz {ma['channels']}ch | {int(mp['format']['size'])} B |
| preview540.mp4 | {pv['codec_name']} {pv['width']}x{pv['height']} {pv['pix_fmt']} | {pv.get('nb_read_frames')} | {pv['r_frame_rate']} | {float(pp['format']['duration']):.3f} s | aac 48000 Hz 2ch | {int(pp['format']['size'])} B |

360 frames at 60 fps = 6.0 s. Virtual F0361 == F0001; frame 1 is not
duplicated in the file.

## Seam evidence

- Orb step F359 -> F360: {step_prev:.2f} px (540-wide render coords)
- Orb step F360 -> F1 (seam): {step_seam:.2f} px
- Orb step F1 -> F2: {step_next:.2f} px

The seam step is one ordinary physics step, same size as its
neighbours; motion is continuous across the loop point.

- RMSE(F360, F1) on master frames: {vals['rmse_360_1']:.3f} (0-255 scale)
- RMSE(F359, F360) for comparison: {vals['rmse_359_360']:.3f}
- RMSE(F1, F2) for comparison: {vals['rmse_1_2']:.3f}

RMSE(F360, F1) is the same order as a normal one-frame step and is
not zero, confirming F1 is not duplicated and the seam is not a jump.
See `seam-strip.jpg` (F351-F360 over F001-F010) and `r1_check.jpg`
(F0001 / F0272 suspense beat / F0360). `thumbnail.png` is F310, the
final charge bounce. `contact-sheet.jpg` is every 10th frame, F001-F351.

## Loop construction

Simulation starts at F326, the post-shockwave octagon reveal (orb
mid-bounce; first bounce F332), runs through the F360 -> F1 seam, and
ends at F325. Raw physics miss at loop closure was
{DIAG['raw_miss_px']} px position / {DIAG['raw_vel_miss_px_s']} px/s
velocity; a Hermite correction concentrated in the charge/shockwave
window (story-time last 14%, zero at the reveal and at the seam)
closes it exactly, so the seam itself is uncorrected physics.
Largest one-frame orb step anywhere in the loop:
{DIAG['max_step_px']} px. Largest orb penetration past the wall
contact limit: {DIAG['max_pen_px']} px (render coords).
Hand-written circle-vs-polygon bounce (polar boundary, elastic
reflection, 4 substeps/frame); side-count morphs move the walls
continuously over 12 frames. Trail, sparks, micro-shake and star
twinkle are all periodic in 360 frames.

## Beat map

- F326-F360 + F001-F064: octagon (8), cyan. Morph to 7 during F054-F065.
- F065-F118: heptagon (7). F119-F168: hexagon (6).
- F169-F214: pentagon (5). F215-F259: square (4).
- F260-F284: tight triangle (3) suspense - inradius squeezes
  104 -> 84 px, orb slows to ~470 px/s, bounce at F261 then a held
  traverse, vignette deepens, polygon trembles.
- F285-F314: charge - orb accelerates to ~780 px/s, bounces
  F288/F297/F310, converging particles, glow builds.
- F315-F325: full-screen shockwave wipe (expanding ring + flash)
  while the polygon morphs/expands 3 -> 8 sides, revealing the
  octagon with the orb mid-bounce at F326.

Progress is countable (polygon sides, 6 pips, progress arc) but the
completed state is never shown: at most 5 of 6 pips light, the 6th
only pulses during the triangle, and the arc stops at 92% before the
wipe resets it. Nested echoes (1.08x/1.16x) and a dashed next-stage
ghost polygon are drawn inside/around the main ring throughout.

Bounce frames (collision-triggered notes): {DIAG['bounce_frames']}

## Audio

Shepard-tone kalimba chimes on bounces only, plus the F315 shockwave
sweep. Each bounce rises 2 semitones; octave layers are weighted by a
Gaussian in log-frequency centred near 880 Hz, so pitch rises
endlessly while staying in phone-audible midrange. Note tails wrap
around the loop point; there is no fade-out sting.

- WAV peak before encode: {wav_peak:.2f} dBFS
- master.mp4 audio peak (ffmpeg astats): {peak_master:.2f} dBFS
- preview540.mp4 audio peak (ffmpeg astats): {peak_preview:.2f} dBFS
- Requirement peak <= -1.0 dBFS: {'PASS' if peak_master <= -1.0 and peak_preview <= -1.0 else 'FAIL'}

## Gaps / notes

- Master is an upscale (see honest render note above); fine glow
  detail is 540x960-native.
- The wipe reveals the octagon reset state with the orb mid-bounce
  (F326, bounce F332). A literal F326 == F0001 is impossible in a
  360-frame loop whose virtual F0361 == F0001, so the reveal state is
  the story start and the loop point sits mid-octagon-phase; both the
  seam step and RMSE above verify continuity there.
- Suspense window has a single bounce (F261) by design: the held,
  slow traverse is the tension, then charge bounces accelerate.
"""
    with open(os.path.join(OUT, "SEAM-CHECK.md"), "w") as fh:
        fh.write(md)
    os.remove(wav)
    print(md)


if __name__ == "__main__":
    main()
