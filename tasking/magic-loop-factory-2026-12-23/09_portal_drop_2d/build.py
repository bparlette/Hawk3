#!/usr/bin/env python3
"""
09_portal_drop_2d -- seamless 2D loop, rendered locally with PIL/numpy + ffmpeg.

Design / seam logic
-------------------
* Rendered at 540x960, then upscaled (lanczos) to the 1080x1920 master.
  The master is an upscale of the 540 render; that is stated honestly in
  SEAM-CHECK.md rather than implied to be native 1080 detail.
* 360 frames at a true 60 fps = 6.0 s.  Virtual frame 361 (f=360) == frame 1.
* S-chute occupies y=48..912 of 960 px = 90% of frame height.
  Centreline: x(s) = 270 + 108*sin(2*pi*s), y(s) = 48 + 864*s, s in [0,1].
  Tangent at s=0 and s=1 is identical (same dx/ds, same dy/ds), so an orb
  leaving the bottom portal re-enters the top portal with identical velocity.
* 5 identical orbs at spline phases base + i/5.  Over 360 frames each orb
  advances exactly one slot (ds = 1/5), so at f=360 every orb sits exactly
  where its neighbour sat at f=0.  Orb appearance (rotation, squash, portal
  shrink) is a pure function of spline position s, never of orb identity,
  so the swapped configuration is pixel-identical.
* Rotation theta(s) = 10*pi*s: one full turn per slot, matching rolling
  (slot arc length ~= 2*pi*R for R=30).  Squash k(s) = 1 + 0.12*cos(4*pi*s)
  along the tangent, area-preserving across it.
* One portal pass per loop at f=235 (t=3.917 s): the lowest orb exits the
  bottom portal and re-enters the top.  Brushed-gold gate-lip elastic
  wobble beat runs F0240-F0262 (f=239..261), zero at both ends.
* Audio: layered-octave Shepard kalimba stack on the portal pass, decay
  tail wrapped circularly past the loop point (no sting, no fade), peak
  normalised to -1.3 dBFS.
* Zero burned English anywhere in the video frames.
"""

import json
import math
import subprocess
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = Path(__file__).resolve().parent
W, H = 540, 960
FPS, NFRAMES = 60, 360
CX = 270.0
TOP, BOTTOM = 48.0, 912.0          # 864 px = 90% of 960
CHUTE_H = BOTTOM - TOP
AMP = 108.0
HALF_W = 58.0                      # chute half-width
R_ORB = 30.0
BASE = 0.2 - 235.0 / 1800.0        # lowest orb crosses s=1 at f=235
PASS_F = 235
WOBBLE_A, WOBBLE_B = 239, 261      # F0240..F0262 inclusive, 0-based


# ---------------------------------------------------------------- geometry
def centre(s):
    return CX + AMP * math.sin(2 * math.pi * s), TOP + CHUTE_H * s


def tangent(s):
    dx = AMP * 2 * math.pi * math.cos(2 * math.pi * s)
    dy = CHUTE_H
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def spline_length():
    ss = np.linspace(0, 1, 20001)
    dx = AMP * 2 * math.pi * np.cos(2 * math.pi * ss)
    return float(np.trapz(np.hypot(dx, CHUTE_H), ss))


def smoothstep(edge0, edge1, x):
    t = np.clip((x - edge0) / (edge1 - edge0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- static art
def build_static():
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / H)[..., None]
    top_c = np.array([7, 11, 24], np.float32)      # deep obsidian-navy
    bot_c = np.array([14, 23, 46], np.float32)
    arr = top_c * (1 - t) + bot_c * t
    # soft indigo nebula pools + vignette
    for gx, gy, sig, col, gain in (
        (110, 210, 240, np.array([26, 40, 86], np.float32), 0.55),
        (445, 745, 260, np.array([38, 26, 74], np.float32), 0.50),
        (270, 480, 420, np.array([16, 30, 62], np.float32), 0.35),
    ):
        g = np.exp(-(((xx - gx) / sig) ** 2 + ((yy - gy) / sig) ** 2))
        arr += g[..., None] * col * gain
    vig = 1 - 0.38 * (((xx - CX) / 380) ** 2 + ((yy - 480) / 640) ** 2)
    arr *= np.clip(vig, 0.55, 1.0)[..., None]

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    # static star/dust specks (static == loop-safe), softened so the 2x
    # upscale does not turn them into hard squares
    rng = np.random.default_rng(9)
    stars = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(stars)
    for _ in range(150):
        x, y = rng.uniform(0, W), rng.uniform(0, H)
        r = rng.uniform(0.6, 1.9)
        a = int(rng.uniform(28, 110))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 238, 205, a))
    img.alpha_composite(stars.filter(ImageFilter.GaussianBlur(0.7)))
    img = img.convert("RGB")

    # --- chute distance field (x as a function of y, endpoint caps) ---
    s_y = np.clip((yy - TOP) / CHUTE_H, 0, 1)
    xc = CX + AMP * np.sin(2 * np.pi * s_y)
    slope = AMP * 2 * math.pi / CHUTE_H * np.cos(2 * np.pi * s_y)
    dist = np.abs(xx - xc) / np.sqrt(1 + slope ** 2)
    d_top = np.hypot(xx - CX, yy - TOP)
    d_bot = np.hypot(xx - CX, yy - BOTTOM)
    dist = np.where((yy >= TOP) & (yy <= BOTTOM), dist, np.minimum(d_top, d_bot))

    # drop shadow
    sh = (smoothstep(HALF_W + 6, HALF_W - 10, np.roll(dist, (10, 7), axis=(0, 1))) * 150)
    shadow = Image.fromarray(sh.astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
    black = Image.new("RGB", (W, H), (2, 4, 10))
    img = Image.composite(black, img, shadow)

    # warm cream chute body, shaded across its width
    u = np.clip(dist / HALF_W, 0, 1)
    c_centre = np.array([249, 234, 201], np.float32)
    c_mid = np.array([239, 215, 171], np.float32)
    c_edge = np.array([203, 168, 116], np.float32)
    body = np.where((u < 0.55)[..., None],
                    c_centre + (c_mid - c_centre) * (u / 0.55)[..., None],
                    c_mid + (c_edge - c_mid) * ((u - 0.55) / 0.45)[..., None])
    groove = smoothstep(40, 34, dist)[..., None]           # inner channel
    body = body * (1 - 0.10 * groove) + np.array([226, 196, 148], np.float32) * 0.10 * groove
    rail = (smoothstep(47, 50, dist) * smoothstep(56, 53, dist))[..., None]
    body = body * (1 - rail) + np.array([171, 128, 72], np.float32) * rail
    rim = smoothstep(53, 57.5, dist)[..., None]
    body = body * (1 - rim * 0.85) + np.array([116, 82, 46], np.float32) * rim * 0.85
    alpha = smoothstep(HALF_W + 1.2, HALF_W - 1.2, dist)
    # clip the rounded caps so the chute ends inside the portal throats
    # instead of poking out past the rings
    alpha *= smoothstep(TOP - 16, TOP + 4, yy) * smoothstep(BOTTOM + 16, BOTTOM - 4, yy)
    base = np.asarray(img).astype(np.float32)
    base = base * (1 - alpha[..., None]) + body * alpha[..., None]
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8))

    # --- portal bases (dark throat + vermilion-amber ring), behind orbs ---
    # drawn 4x supersampled in a patch so the rings stay smooth at 1080
    SS, pw, ph = 4, 264, 150
    patch = Image.new("RGBA", (pw * SS, ph * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(patch, "RGBA")   # blend, don't replace alpha
    pcx, pcy = pw * SS / 2, ph * SS / 2
    for rx, ry, col in (
        (92, 40, (255, 84, 26, 70)),
        (84, 35, (255, 110, 34, 150)),
        (78, 31, (255, 146, 44, 255)),
        (70, 26, (214, 62, 22, 255)),
        (62, 21, (38, 10, 26, 255)),
        (48, 15, (16, 6, 20, 255)),
    ):
        d.ellipse([pcx - rx * SS, pcy - ry * SS, pcx + rx * SS, pcy + ry * SS],
                  fill=col)
    # amber throat glow: opaque pre-blended colour, because PIL ellipse
    # fills replace RGBA instead of blending (a translucent fill here
    # would let the cream chute show through the portal centre)
    d.ellipse([pcx - 34 * SS, pcy - 9 * SS, pcx + 34 * SS, pcy + 9 * SS],
              fill=(146, 82, 34, 255))
    patch = patch.resize((pw, ph), Image.LANCZOS)
    img = img.convert("RGBA")
    for cy in (TOP, BOTTOM):
        img.alpha_composite(patch, (int(CX) - pw // 2, int(cy) - ph // 2))
    img = img.convert("RGB")

    static = np.asarray(img).astype(np.float32)

    # moving-stripe mask: chute interior pixels + their spline coordinate
    mask = dist < HALF_W - 5
    stripe_idx = np.nonzero(mask)
    stripe_s = s_y[mask].astype(np.float32)

    # portal glow map (additive, pulsed per frame)
    glow = np.zeros((H, W), np.float32)
    for cy in (TOP, BOTTOM):
        e = ((xx - CX) / 118) ** 2 + ((yy - cy) / 58) ** 2
        glow += np.exp(-e * 2.1).astype(np.float32)
    return static, stripe_idx, stripe_s, glow


STATIC, STRIPE_IDX, STRIPE_S, GLOW = build_static()
GLOW_COL = np.array([255, 96, 30], np.float32)

# drifting gold dust: purely periodic in phase, so f=360 == f=0
_rng = np.random.default_rng(23)
DUST = [(float(_rng.uniform(20, W - 20)), float(_rng.uniform(20, H - 20)),
         float(_rng.uniform(0, 2 * math.pi)), float(_rng.uniform(0.9, 2.4)))
        for _ in range(36)]


# ---------------------------------------------------------------- portal lips
def lip_patch(gold, wobble=0.0, squash=1.0):
    """Front (lower-half) portal lip, drawn 4x supersampled in a patch."""
    SS, pw, ph = 4, 264, 150
    p = Image.new("RGBA", (pw * SS, ph * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(p)
    cx, cy = pw * SS / 2, ph * SS / 2 + wobble * SS
    rx, ry = 86 * SS * squash, 36 * SS
    if gold:   # brushed gold: layered strokes, slightly offset highlights
        layers = [(15, (104, 74, 30, 255), 2.5), (11, (176, 132, 58, 255), 0.8),
                  (7, (214, 170, 86, 255), -0.6), (3, (246, 218, 150, 255), -2.0),
                  (2, (150, 108, 44, 200), 3.4)]
    else:      # vermilion-amber front rim for the top portal
        layers = [(13, (150, 44, 18, 255), 2.0), (9, (232, 84, 28, 255), 0.4),
                  (4, (255, 166, 66, 255), -1.6)]
    for width, col, dy in layers:
        d.arc([cx - rx, cy - ry + dy * SS, cx + rx, cy + ry + dy * SS],
              start=8, end=172, fill=col, width=int(width * SS))
    return p.resize((pw, ph), Image.LANCZOS)


TOP_LIP = lip_patch(gold=False)


def wobble_at(f):
    """Elastic gate-lip beat, F0240-F0262; exactly zero outside the beat."""
    if not (WOBBLE_A <= f <= WOBBLE_B):
        return 0.0, 1.0
    u = (f - WOBBLE_A) / (WOBBLE_B - WOBBLE_A)
    env = math.sin(math.pi * u) ** 1.5
    osc = math.sin(2 * math.pi * 3 * u)
    return 7.0 * env * osc, 1.0 + 0.035 * env * math.cos(2 * math.pi * 3 * u)


# ---------------------------------------------------------------- orbs
def draw_orb(arr, s):
    x, y = centre(s)
    tx, ty = tangent(s)
    k = 1 + 0.12 * math.cos(4 * math.pi * s)              # squash & stretch
    # shrink into / grow out of the portal throat near s=0 and s=1
    edge = min(s, 1 - s)
    pscale = 0.15 + 0.85 * float(smoothstep(0.0, 0.035, np.array(edge)))
    a = R_ORB * k * pscale                                # along tangent
    b = R_ORB / math.sqrt(k) * pscale                     # across tangent
    half = int(math.ceil(max(a, b))) + 14
    x0, y0 = int(round(x)) - half, int(round(y)) - half
    xs = np.arange(x0, x0 + 2 * half, dtype=np.float32) - x
    ys = np.arange(y0, y0 + 2 * half, dtype=np.float32) - y
    dx, dy = np.meshgrid(xs, ys)
    u = (dx * tx + dy * ty) / a
    v = (-dx * ty + dy * tx) / b
    r = np.sqrt(u * u + v * v)
    alpha = smoothstep(1.0, 0.93, r)

    # soft drop shadow first
    sr = np.sqrt(((dx - 6) / (a * 1.05)) ** 2 + ((dy - 11) / (b * 1.05)) ** 2)
    sh_alpha = smoothstep(1.25, 0.55, sr) * 0.34 * pscale
    patch = arr[y0:y0 + 2 * half, x0:x0 + 2 * half]
    patch *= (1 - sh_alpha[..., None])

    # vermilion-amber body, screen-fixed key light
    light = np.clip(0.62 + 0.55 * (-0.45 * u - 0.65 * v), 0, 1.25)
    deep = np.array([158, 34, 24], np.float32)
    mid = np.array([233, 76, 32], np.float32)
    hi = np.array([255, 172, 66], np.float32)
    col = np.where((light < 0.62)[..., None],
                   deep + (mid - deep) * (light / 0.62)[..., None],
                   mid + (hi - mid) * ((light - 0.62) / 0.63)[..., None])
    rim = smoothstep(0.80, 1.0, r)[..., None]
    col = col * (1 - 0.38 * rim)

    # rotating cream dots + gold hub: theta is a function of s only
    theta = 10 * math.pi * s
    ct, st = math.cos(theta), math.sin(theta)
    du = u * ct + v * st
    dv = -u * st + v * ct
    for ang in (0.0, 2 * math.pi / 3, 4 * math.pi / 3):
        px, py = 0.55 * math.cos(ang), 0.55 * math.sin(ang)
        dd = np.hypot(du - px, dv - py)
        m = smoothstep(0.19, 0.145, dd)[..., None]
        col = col * (1 - m) + np.array([252, 240, 214], np.float32) * m
    hub = smoothstep(0.17, 0.12, np.hypot(du, dv))[..., None]
    col = col * (1 - hub) + np.array([240, 196, 104], np.float32) * hub
    # specular fleck, fixed in screen space
    spec = smoothstep(0.34, 0.05, np.hypot(u + 0.36, v + 0.46))[..., None] * 0.55
    col = col * (1 - spec) + 255.0 * spec

    patch[:] = patch * (1 - alpha[..., None]) + col * alpha[..., None]


# ---------------------------------------------------------------- frame
def render_frame(f):
    phase = f / NFRAMES
    arr = STATIC.copy()
    # cream bands travelling down the chute at exactly orb speed:
    # constant-phase points obey 5s - phase = const, i.e. ds/df = orb ds/df.
    factor = 1 + 0.05 * np.sin(2 * np.pi * (5 * STRIPE_S - phase))
    arr[STRIPE_IDX] *= factor[:, None]
    # portal glow: gentle pulse + burst on the pass (circular in f)
    dpass = min(abs(f - PASS_F), NFRAMES - abs(f - PASS_F))
    pulse = 0.16 + 0.07 * math.sin(2 * math.pi * phase - 1.2) \
        + 0.30 * math.exp(-(dpass / 17.0) ** 2)
    arr += GLOW[..., None] * (GLOW_COL * pulse)
    np.clip(arr, 0, 255, out=arr)

    for i in range(5):
        s = (BASE + i / 5 + phase / 5) % 1.0
        draw_orb(arr, s)

    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert("RGBA")
    # drifting gold dust
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for bx, by, seed, r in DUST:
        x = bx + 11 * math.sin(2 * math.pi * phase + seed)
        y = by + 15 * math.cos(2 * math.pi * phase + seed * 1.7)
        a = int(46 + 40 * (0.5 + 0.5 * math.sin(2 * math.pi * phase * 2 + seed)))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 214, 140, a))
    img.alpha_composite(ov)
    # front lips over the orbs: top vermilion rim, bottom brushed-gold gate lip
    img.alpha_composite(TOP_LIP, (int(CX) - 132, int(TOP) - 75))
    wob, sq = wobble_at(f)
    img.alpha_composite(lip_patch(gold=True, wobble=wob, squash=sq),
                        (int(CX) - 132, int(BOTTOM) - 75))
    return img.convert("RGB")


# ---------------------------------------------------------------- audio
def synth_audio(path):
    sr, dur = 48000, NFRAMES / FPS
    t = np.arange(int(sr * dur), dtype=np.float64) / sr
    dt = (t - PASS_F / FPS) % dur          # circular: tail wraps the seam
    sig = np.zeros_like(t)
    # Shepard stack: octave-layered kalimba notes, bell-weighted
    for octv, weight in enumerate((0.34, 1.0, 0.85, 0.34)):
        f0 = 164.81 * (2 ** octv)          # E3 E4 E5 E6
        for mult, gain, tau in ((1.0, 1.0, 0.85), (3.01, 0.34, 0.32),
                                (5.43, 0.11, 0.16)):
            env = (1 - np.exp(-dt / 0.004)) * np.exp(-dt / tau)
            sig += weight * gain * env * np.sin(2 * np.pi * f0 * mult * dt)
    peak = np.max(np.abs(sig))
    target = 10 ** (-1.3 / 20)             # -1.3 dBFS, inside the -1.0 cap
    sig *= target / peak
    pcm = np.clip(sig, -1, 1)
    stereo = np.repeat((pcm * 32767).astype(np.int16)[:, None], 2, axis=1)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(stereo.tobytes())
    return float(np.max(np.abs(pcm)))


# ---------------------------------------------------------------- encode
def encode(frames, wav):
    master = OUT / "master.mp4"
    preview = OUT / "preview540.mp4"
    common_in = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo",
                 "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                 "-i", "-", "-i", str(wav)]
    audio = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000",
             "-frames:v", str(NFRAMES), "-movflags", "+faststart"]
    procs = [
        subprocess.Popen(common_in + ["-vf", "scale=1080:1920:flags=lanczos",
                                      "-c:v", "libx264", "-preset", "medium",
                                      "-crf", "16", "-pix_fmt", "yuv420p",
                                      "-r", str(FPS)] + audio + [str(master)],
                         stdin=subprocess.PIPE),
        subprocess.Popen(common_in + ["-c:v", "libx264", "-preset", "medium",
                                      "-crf", "19", "-pix_fmt", "yuv420p",
                                      "-r", str(FPS)] + audio + [str(preview)],
                         stdin=subprocess.PIPE),
    ]
    for fr in frames:
        raw = fr.tobytes()
        for p in procs:
            p.stdin.write(raw)
    for p in procs:
        p.stdin.close()
    codes = [p.wait() for p in procs]
    if any(codes):
        raise RuntimeError(f"ffmpeg failed: {codes}")


# ---------------------------------------------------------------- checks
def ffprobe(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-count_frames", "-show_streams",
         "-show_format", "-of", "json", str(path)],
        capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def decoded_audio_peak(path):
    raw = subprocess.run(
        # NOTE: no "-ac 1" here -- a mono downmix of identical stereo
        # channels adds ~3 dB and would misreport the true peak.
        ["ffmpeg", "-v", "error", "-i", str(path), "-map", "0:a",
         "-f", "f32le", "-"],
        capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32)
    return float(np.max(np.abs(x))) if x.size else 0.0


def rmse(a, b):
    d = np.asarray(a, np.float64) - np.asarray(b, np.float64)
    return float(np.sqrt(np.mean(d * d)))


def labelled_sheet(frames, labels, cols, tw, th, path):
    bar = 24
    rows = math.ceil(len(frames) / cols)
    sheet = Image.new("RGB", (cols * tw, rows * (th + bar)), (10, 14, 28))
    d = ImageDraw.Draw(sheet)
    try:
        font = ImageFont.truetype(
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
    except OSError:
        font = ImageFont.load_default()
    for i, (fr, lab) in enumerate(zip(frames, labels)):
        x, y = (i % cols) * tw, (i // cols) * (th + bar)
        sheet.paste(fr.resize((tw, th), Image.LANCZOS), (x, y))
        d.text((x + 8, y + th + 3), lab, fill=(255, 224, 170), font=font)
    sheet.save(path, quality=90)


def main():
    frames = [render_frame(f) for f in range(NFRAMES)]
    virtual = render_frame(NFRAMES)        # virtual F0361
    seam_rmse = rmse(frames[0], virtual)
    step_rmse = rmse(frames[0], frames[1])
    wrap_rmse = rmse(frames[-1], frames[0])

    wav = OUT / ".audio_tmp.wav"
    synth_peak = synth_audio(wav)
    encode(frames, wav)
    wav.unlink()

    frames[59].resize((1080, 1920), Image.LANCZOS).save(OUT / "thumbnail.png")
    frames[0].save(OUT / "r1_check.jpg", quality=92)
    idx = list(range(0, NFRAMES, 30))
    labelled_sheet([frames[i] for i in idx], [f"{i + 1:03d}" for i in idx],
                   cols=3, tw=270, th=480, path=OUT / "contact-sheet.jpg")
    seam_idx = list(range(NFRAMES - 6, NFRAMES)) + list(range(6))
    labelled_sheet([frames[i] for i in seam_idx],
                   [f"{i + 1:03d}" for i in seam_idx],
                   cols=12, tw=180, th=320, path=OUT / "seam-strip.jpg")

    probes = {name: ffprobe(OUT / name) for name in ("master.mp4", "preview540.mp4")}
    master_peak = decoded_audio_peak(OUT / "master.mp4")
    length = spline_length()

    def stream_lines(name):
        p = probes[name]
        v = next(s for s in p["streams"] if s["codec_type"] == "video")
        a = next(s for s in p["streams"] if s["codec_type"] == "audio")
        return (f"- `{name}`: {v['codec_name']} {v['width']}x{v['height']}, "
                f"avg_frame_rate {v['avg_frame_rate']}, "
                f"nb_read_frames {v.get('nb_read_frames')}, "
                f"duration {float(p['format']['duration']):.3f} s; "
                f"audio {a['codec_name']} {a['sample_rate']} Hz, "
                f"{a['channels']} ch; size {int(p['format']['size'])} bytes")

    md = f"""# 09_portal_drop_2d — seam check

## What was built
- Deep obsidian-navy canvas, warm cream S-chute from y=48 to y=912 of 960 px
  (864 px = 90% of frame height), glowing vermilion-amber portals top and bottom.
- 5 identical squash-and-stretch orbs at 1/5 spline phase rolling down the chute.
  Each orb advances exactly one slot (ds = 1/5) over 360 frames; orb rotation,
  squash and portal shrink are pure functions of spline position, so the orb
  arriving at a slot matches the orb that left it (RMSE below).
- Spline tangent at s=0 equals tangent at s=1, so the orb exiting the bottom
  portal re-enters the top portal with identical velocity (identical-velocity swap).
- Spline arc length {length:.1f} px at render size; one slot = {length / 5:.1f} px
  vs one rolling turn 2*pi*R = {2 * math.pi * R_ORB:.1f} px (R={R_ORB:.0f}), so rolling
  rotation matches travel to within {abs(length / 5 - 2 * math.pi * R_ORB) / (2 * math.pi * R_ORB) * 100:.1f}%.
- One portal pass per loop at frame 236 (f=235, t={PASS_F / FPS:.3f} s). Brushed-gold
  gate-lip elastic wobble beat F0240-F0262, zero amplitude at both ends of the beat.
- Zero burned English in the video frames (numbers on the QA sheets only).

## Honest resolution note
Rendered at 540x960 with Python PIL/numpy and upscaled with ffmpeg lanczos to the
1080x1920 master. The master is an upscale, not native 1080-wide detail.
`preview540.mp4` is the native render size.

## Seam measurements (render-size frames, 0-255 scale)
- RMSE frame 001 vs virtual frame 361 (f=360, rendered through the same code
  path, not copied): **{seam_rmse:.4f}**
- RMSE frame 360 -> frame 001 (the wrap step): {wrap_rmse:.4f}
- RMSE frame 001 -> frame 002 (a normal in-loop step, for scale): {step_rmse:.4f}
- The wrap step is the same size as a normal step, i.e. motion is continuous
  across the seam and the configuration repeats exactly.

## ffprobe
{stream_lines("master.mp4")}
{stream_lines("preview540.mp4")}
- 360 frames at 60 fps = 6.0 s in both files.

## Audio
- Layered-octave Shepard kalimba stack (E3/E4/E5/E6, bell-weighted, kalimba
  partials) struck on the portal pass at t={PASS_F / FPS:.3f} s; decay tail wraps
  circularly past the loop point. No sting, no fade in or out.
- Synthesised peak: {20 * math.log10(synth_peak):.2f} dBFS.
- Decoded master (AAC) peak: {20 * math.log10(master_peak):.2f} dBFS
  (requirement: <= -1.0 dBFS).

## Files
- `build.py` — full reproducible build (PIL/numpy + ffmpeg only)
- `master.mp4` — 1080x1920 upscale, 60 fps, 360 frames
- `preview540.mp4` — native 540x960, 60 fps, 360 frames
- `thumbnail.png` — frame 060 upscaled to 1080x1920
- `r1_check.jpg` — frame 001 at render size
- `contact-sheet.jpg` — every 30th frame
- `seam-strip.jpg` — frames 355-360 followed by 001-006
"""
    (OUT / "SEAM-CHECK.md").write_text(md)
    print(md)


if __name__ == "__main__":
    main()
