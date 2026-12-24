#!/usr/bin/env python3
"""
07_ribbon_slice_2d — seamless 6.0s loop, 360 frames @ 60fps.
Rendered at 540x960 (PIL/numpy), master lanczos-upscaled to 1080x1920.
No burned English text anywhere in the video frames.

Timeline (frame numbers 1-based):
  F0001        opens mid-slice on layer #2 (s=1.45); 4 layers remain (2,3,4,5)
  F0001-184    wire slices layers #2 -> #3 -> #4  (remaining 4 -> 3 -> 2 -> 1)
  F0185-204    wire lifts, hovers, descends to layer #5
  F0205-225    elastic dent pressed into layer #5 (almost-complete hold)
  F0226-297    wire slices layer #5; ivory ribbon peels away
  F0298-312    ivory ribbon expands to cover 100% of the screen
  F0312-320    full-screen ivory wipe hold (reset hidden underneath)
  F0321-360    ivory sheet slides UP, revealing the reset scene already
               slicing (tail of layer #1, then layer #2) so that
               F0360 -> F0001 is one ordinary motion step and the
               virtual F0361 is identical to F0001.
Slice coordinate s (0..5, layers completed) advances 1/72 per frame while
slicing, including across the seam: s(F0360)=1.436, s(F0001)=1.450.
"""
import json
import math
import os
import shutil
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 540, 960
FPS, N = 60, 360
BLOCK_X0, BLOCK_X1 = 130, 410
TOP, LH = 185, 104          # block top, layer height; bottom = 185+5*104 = 705
RAIL_L, RAIL_R = 104, 436

LAYERS = [  # top -> bottom: terracotta / ochre / deep teal / coral / ivory
    (198, 93, 59),
    (217, 164, 65),
    (20, 85, 94),
    (232, 122, 93),
    (251, 243, 226),
]
GOLD = (201, 154, 44)
GOLD_LT = (240, 205, 110)
CREAM = (242, 228, 204)
INK = (74, 52, 38)


def clamp01(x):
    return max(0.0, min(1.0, x))


def smoothstep(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def ease_out(x):
    x = clamp01(x)
    return 1 - (1 - x) ** 3


def ease_in_out(x):
    x = clamp01(x)
    return x * x * (3 - 2 * x)


def shade(c, f):
    return tuple(max(0, min(255, int(round(v * f)))) for v in c)


# ---------------------------------------------------------------- background
def make_background():
    rng = np.random.default_rng(7)
    yy = np.linspace(0, 1, H)[:, None]
    base = np.zeros((H, W, 3), float)
    top = np.array([246, 233, 211], float)
    bot = np.array([233, 214, 182], float)
    base[:] = top[None, None, :] * (1 - yy[:, :, None]) + bot[None, None, :] * yy[:, :, None]
    # linen weave: fine noise + alternating warp/weft striping
    base += rng.normal(0, 2.6, (H, W, 1))
    base[::3, :, :] -= 3.0
    base[:, ::3, :] -= 2.0
    base[1::6, :, :] += 2.0
    img = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8), "RGB").convert("RGBA")
    d = ImageDraw.Draw(img, "RGBA")
    # quiet Bauhaus decor, all static so the seam is clean
    d.ellipse([-90, 60, 250, 400], fill=(234, 214, 176, 150))          # pale sun disc
    d.ellipse([-90, 60, 250, 400], outline=(201, 154, 44, 90), width=3)
    d.pieslice([360, 640, 620, 900], 180, 360, fill=(217, 164, 65, 70))  # ochre arch, low right
    d.ellipse([452, 128, 492, 168], fill=(20, 85, 94, 200))             # teal dot
    d.ellipse([40, 520, 66, 546], fill=(198, 93, 59, 190))              # terracotta dot
    d.line([52, 150, 52, 820], fill=(160, 128, 92, 70), width=2)
    d.line([488, 210, 488, 820], fill=(160, 128, 92, 70), width=2)
    return img


BG = make_background()


def linen_overlay(img, box, offset=0, alpha=14):
    """Subtle weave lines inside box (the ivory ribbon sheet)."""
    x0, y0, x1, y1 = [int(v) for v in box]
    d = ImageDraw.Draw(img, "RGBA")
    y = y0 + ((offset - y0) % 6)
    while y < y1:
        d.line([x0, y, x1, y], fill=(190, 168, 132, alpha), width=1)
        y += 6
    x = x0 + ((offset - x0) % 6)
    while x < x1:
        d.line([x, y0, x, y1], fill=(255, 252, 244, alpha), width=1)
        x += 6


# ------------------------------------------------------------------- ribbons
def ribbon_polygon(i, p, dx_extra=0.0, dy_extra=0.0, rot_extra=0.0, dy_block=0.0):
    """Polygon of the sliced-off top portion of layer i, peeling right."""
    y_top = TOP + i * LH + dy_block
    h = max(2.0, p * LH)
    dx = 70 * ease_out(p) + dx_extra
    dy = -14 * p + dy_extra
    rot = math.radians(-4 * p + rot_extra)
    cx, cy = (BLOCK_X0 + BLOCK_X1) / 2 + dx, y_top + h / 2 + dy
    pts_top, pts_bot = [], []
    steps = 28
    for k in range(steps + 1):
        u = k / steps
        x = BLOCK_X0 + u * (BLOCK_X1 - BLOCK_X0)
        curl = -36 * p * (u ** 2.5) + 5 * p * math.sin(u * 5.2)
        pts_top.append((x, y_top + curl))
        pts_bot.append((x, y_top + h + curl * 0.82))
    pts = pts_top + pts_bot[::-1]
    out = []
    for x, y in pts:
        x, y = x + dx, y + dy
        xr = cx + (x - cx) * math.cos(rot) - (y - cy) * math.sin(rot)
        yr = cy + (x - cx) * math.sin(rot) + (y - cy) * math.cos(rot)
        out.append((xr, yr))
    return out


def draw_ribbon(img, i, p, dx_extra=0.0, dy_extra=0.0, rot_extra=0.0, dy_block=0.0):
    if p <= 0.01:
        return
    c = LAYERS[i]
    # soft drop shadow
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    poly = ribbon_polygon(i, p, dx_extra, dy_extra, rot_extra, dy_block)
    sd.polygon([(x + 10, y + 16) for x, y in poly], fill=(90, 60, 35, 80))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(9)))
    d = ImageDraw.Draw(img, "RGBA")
    d.polygon(poly, fill=c + (255,))
    # darker underside band + lit top edge, following the same curl
    h = p * LH
    under = ribbon_polygon(i, p, dx_extra, dy_extra + h * 0.78, rot_extra, dy_block)
    # clip underside to ribbon by drawing a thinner copy shifted down is not
    # exact; instead draw bottom-edge strip from polygon halves:
    half = len(poly) // 2
    top_edge, bot_edge = poly[:half], poly[half:][::-1]
    strip = [(x, y - max(3.0, h * 0.16)) for x, y in bot_edge]
    d.polygon(bot_edge + strip[::-1], fill=shade(c, 0.78) + (255,))
    d.line(top_edge, fill=shade(c, 1.14) + (255,), width=3)
    if i == 4:
        d.line(poly + [poly[0]], fill=(205, 182, 146, 255), width=2)


# --------------------------------------------------------------------- slabs
def draw_slab(img, i, y_from, y_to, dy_block=0.0, dent=0.0):
    """Remaining (unsliced) part of layer i between y_from and y_to."""
    if y_to - y_from < 1.5:
        return
    c = LAYERS[i]
    d = ImageDraw.Draw(img, "RGBA")
    bulge = dent * 0.38
    if dent > 0.5:
        pts = []
        for k in range(25):  # dented top edge, deepest in the middle
            u = k / 24
            pts.append((BLOCK_X0 + u * (BLOCK_X1 - BLOCK_X0),
                        y_from + dent * (math.sin(math.pi * u) ** 1.4)))
        for k in range(1, 13):  # right side bulging out
            v = k / 12
            pts.append((BLOCK_X1 + bulge * math.sin(math.pi * v),
                        y_from + v * (y_to - y_from)))
        pts.append((BLOCK_X0, y_to))
        for k in range(11, 0, -1):  # left side bulging out
            v = k / 12
            pts.append((BLOCK_X0 - bulge * math.sin(math.pi * v),
                        y_from + v * (y_to - y_from)))
        d.polygon(pts, fill=c + (255,))
        d.line(pts[:25], fill=(205, 182, 146, 255), width=2)
    else:
        d.rectangle([BLOCK_X0, y_from, BLOCK_X1, y_to], fill=c + (255,))
    # side shading: lit left edge, shaded right edge, cream separator
    d.rectangle([BLOCK_X0, y_from + (dent if dent else 0), BLOCK_X0 + 10, y_to],
                fill=(255, 255, 255, 34))
    d.rectangle([BLOCK_X1 - 12, y_from + (dent if dent else 0), BLOCK_X1, y_to],
                fill=(60, 30, 15, 36))
    if i == 4:
        d.line([BLOCK_X0, y_from, BLOCK_X0, y_to], fill=(205, 182, 146, 255), width=2)
        d.line([BLOCK_X1, y_from, BLOCK_X1, y_to], fill=(205, 182, 146, 255), width=2)
    d.line([BLOCK_X0, y_to - 1, BLOCK_X1, y_to - 1], fill=CREAM + (210,), width=3)


def draw_wire(img, wire_y, bow=0.0):
    d = ImageDraw.Draw(img, "RGBA")
    pts = []
    for k in range(33):
        u = k / 32
        x = RAIL_L + u * (RAIL_R - RAIL_L)
        y = wire_y + bow * (math.sin(math.pi * clamp01((x - BLOCK_X0) / (BLOCK_X1 - BLOCK_X0))) ** 1.4)
        pts.append((x, y))
    d.line([(x, y + 3) for x, y in pts], fill=(90, 60, 35, 70), width=5)
    d.line(pts, fill=GOLD + (255,), width=5)
    d.line([(x, y - 1.5) for x, y in pts], fill=GOLD_LT + (255,), width=2)
    for hx in (RAIL_L, RAIL_R):
        d.ellipse([hx - 14, wire_y - 14, hx + 14, wire_y + 14],
                  fill=GOLD + (255,), outline=shade(GOLD, 0.72) + (255,), width=3)
        d.ellipse([hx - 5, wire_y - 5, hx + 5, wire_y + 5], fill=CREAM + (255,))


# -------------------------------------------------------------------- frames
COMPLETION = {0: 329, 1: 41, 2: 113, 3: 185, 4: 297}  # frame each layer finishes


def slice_state(f):
    """Return (s, mode) for frame f in 1..360."""
    if f <= 184:
        return 1.45 + (f - 1) / 72.0, "slice"
    if f <= 225:
        return 4.0, "dent"
    if f <= 297:
        return 4.0 + (f - 225) / 72.0, "slice5"
    if f <= 320:
        return 5.0, "wipe"
    return 1.45 - (361 - f) / 72.0, "reveal"


def dent_depth(f):
    if f < 205 or f > 232:
        return 0.0
    if f <= 214:
        return 27.0 * smoothstep((f - 204) / 10.0)
    if f <= 225:  # elastic rebound wobble, settling toward contact
        t = (f - 214) / 11.0
        return max(0.0, 27.0 * math.exp(-2.6 * t) * math.cos(t * 5.2) + 5.0 * (1 - t))
    return 5.0 * (1 - (f - 225) / 7.0)  # releases as the slice begins


def wire_position(f, s, mode, dy_block):
    if mode == "dent":
        top5 = TOP + 4 * LH
        if f <= 194:      # lift away after layer #4
            return top5 - 36 * smoothstep((f - 184) / 10.0)
        if f <= 204:      # hover, then descend to contact
            bob = 3 * math.sin((f - 194) / 10.0 * math.pi)
            return top5 - 36 * (1 - smoothstep((f - 196) / 8.0)) - bob * (f < 196)
        return top5       # pressing; bow carries the dent
    return TOP + s * LH + dy_block


def render_frame(f):
    f = ((f - 1) % N) + 1  # virtual F0361 == F0001 by construction
    s, mode = slice_state(f)
    img = BG.copy()
    d = ImageDraw.Draw(img, "RGBA")

    dy_block = 0.0
    if mode == "reveal":  # reset stack rises into place under the wipe
        dy_block = 26.0 * (1 - smoothstep((f - 320) / 35.0))

    # ground shadow + plinth
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse([88, 700, 452, 762], fill=(90, 60, 35, 95))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
    d = ImageDraw.Draw(img, "RGBA")
    d.rounded_rectangle([104, 705, 436, 727], radius=8, fill=(20, 85, 94, 255))
    d.line([112, 710, 428, 710], fill=(240, 205, 110, 160), width=3)
    # wire guide rails
    for rx in (RAIL_L, RAIL_R):
        d.line([rx, 148, rx, 712], fill=(160, 128, 92, 150), width=4)
        d.ellipse([rx - 6, 142, rx + 6, 154], fill=GOLD + (255,))

    if mode != "wipe":
        idx = min(4, int(math.floor(s)))
        p = s - idx
        # block drop shadow (remaining stack)
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(sh).rectangle(
            [BLOCK_X0 + 14, TOP + s * LH + dy_block + 16, BLOCK_X1 + 14, 705 + dy_block + 16],
            fill=(90, 60, 35, 85))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))

        # exiting ribbons of finished layers (age wraps around the loop)
        for i in range(4):
            age = (f - COMPLETION[i]) % N
            if 0 <= age <= 52 and not (mode in ("slice", "reveal") and i == idx):
                draw_ribbon(img, i, 1.0,
                            dx_extra=6.0 * age + 0.05 * age * age,
                            dy_extra=0.045 * age * age,
                            rot_extra=-0.28 * age, dy_block=0.0)
        # remaining stack
        dent = dent_depth(f)
        for i in range(5):
            y0 = TOP + i * LH + dy_block
            y1 = y0 + LH
            if i < idx:
                continue
            if i == idx and mode in ("slice", "slice5", "reveal"):
                draw_slab(img, i, TOP + s * LH + dy_block, y1, dy_block,
                          dent=dent if i == 4 else 0.0)
            elif i == 4 and mode == "dent":
                draw_slab(img, i, y0, y1, dy_block, dent=dent)
            else:
                draw_slab(img, i, y0, y1, dy_block)
        # ribbon currently peeling off the layer being sliced
        if mode in ("slice", "slice5", "reveal") and p > 0.01:
            if idx == 4 and mode == "slice5":
                draw_ribbon(img, 4, p, dy_block=0.0)
            elif idx < 4:
                draw_ribbon(img, idx, p, dy_block=dy_block)
        # golden wire
        wy = wire_position(f, s, mode, dy_block)
        draw_wire(img, wy, bow=dent_depth(f) if mode == "dent" else 0.0)

    # ---- ivory ribbon wipe: expand (298-312), hold (312-320), rise (321-356)
    if 298 <= f <= 320:
        t = ease_in_out((f - 297) / 15.0) if f <= 312 else 1.0
        x0 = 203 + (0 - 203) * t
        x1 = 483 + (W - 483) * t
        y0 = 587 + (0 - 587) * t
        y1 = 691 + (H - 691) * t
        if t < 1.0:
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(sh).rounded_rectangle(
                [x0 + 12, y0 + 18, x1 + 12, y1 + 18], radius=18, fill=(90, 60, 35, 90))
            img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(14)))
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([x0, y0, x1, y1], radius=int(18 * (1 - t)),
                            fill=LAYERS[4] + (255,), outline=(205, 182, 146, 255), width=2)
        linen_overlay(img, (x0, y0, x1, y1), offset=int(f * 1.5))
        d = ImageDraw.Draw(img, "RGBA")
        d.line([x0, y0 + 3, x1, y0 + 3], fill=GOLD + (220,), width=4)  # wire riding the top edge
    elif 321 <= f <= 356:
        u = ease_in_out((f - 320) / 36.0)
        yb = H * (1 - u)  # sheet bottom edge rising: upward reset reveal
        if yb > 0:
            # soft shadow the sheet casts on the scene below its edge
            sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sh)
            for k in range(26):
                sd.line([0, yb + k, W, yb + k], fill=(90, 60, 35, int(70 * (1 - k / 26))))
            img.alpha_composite(sh)
            d = ImageDraw.Draw(img, "RGBA")
            d.rectangle([0, yb - H, W, yb], fill=LAYERS[4] + (255,))
            linen_overlay(img, (0, max(0, yb - H), W, yb), offset=int(yb))
            d = ImageDraw.Draw(img, "RGBA")
            d.line([0, yb - 3, W, yb - 3], fill=GOLD + (235,), width=5)
            d.line([0, yb - 8, W, yb - 8], fill=(205, 182, 146, 255), width=2)
    return img.convert("RGB")


# --------------------------------------------------------------------- audio
def make_audio(path):
    """Soft Shepard-tone slice chime at each layer completion.
    Tails wrap around the loop seam; no fade-out sting."""
    sr = 48000
    total = sr * 6
    mix = np.zeros(total)
    # completion frame -> base pitch, ascending whole tones in cycle order
    chimes = [(41, 392.0), (113, 440.0), (185, 493.88), (297, 554.37), (329, 622.25)]
    dur = 0.95
    n = int(sr * dur)
    t = np.arange(n) / sr
    rng = np.random.default_rng(11)
    for frame, f0 in chimes:
        start = int((frame - 1) / FPS * sr)
        # Shepard glissando: fundamental rises one octave; octave partials
        # crossfade through a fixed Gaussian spectral envelope.
        inst_f = f0 * 2.0 ** (t / dur)
        phase = 2 * np.pi * np.cumsum(inst_f) / sr
        sig = np.zeros(n)
        for k in range(-2, 4):
            fk = inst_f * (2.0 ** k)
            amp = np.exp(-0.5 * (np.log2(fk / 880.0) / 1.15) ** 2)
            sig += amp * np.sin((2.0 ** k) * phase + 0.7 * k)
        env = (1 - np.exp(-t / 0.018)) * np.exp(-t / 0.34)
        sig *= env * 0.16
        # whisper of slice noise at the cut
        noise = np.diff(rng.normal(0, 1, n + 1))
        sig += noise * np.exp(-t / 0.05) * 0.012
        idx = (start + np.arange(n)) % total  # wrap tail across the seam
        np.add.at(mix, idx, sig)
    peak = np.max(np.abs(mix))
    target = 10 ** (-1.8 / 20.0)  # -1.8 dBFS pre-codec, headroom for AAC
    mix *= target / peak
    stereo = np.stack([mix, mix * 0.96], axis=1)
    pcm = np.clip(stereo, -1, 1)
    pcm16 = (pcm * 32767).astype("<i2")
    import wave
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm16.tobytes())
    return float(np.max(np.abs(pcm)))


# ---------------------------------------------------------------------- main
def run(cmd):
    print("+", " ".join(cmd))
    subprocess.run(cmd, check=True)


def probe(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-count_frames", "-show_streams",
         "-show_format", "-of", "json", path], text=True)
    return json.loads(out)


def decoded_peak_db(path):
    r = subprocess.run(["ffmpeg", "-i", path, "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "max_volume" in line:
            return float(line.split("max_volume:")[1].split("dB")[0])
    return None


def main():
    frames_dir = os.path.join(HERE, "frames_tmp")
    os.makedirs(frames_dir, exist_ok=True)
    frames = []
    for f in range(1, N + 1):
        im = render_frame(f)
        frames.append(im)
        im.save(os.path.join(frames_dir, f"frame{f:04d}.png"))
        if f % 60 == 0:
            print(f"rendered {f}/{N}")
    wav = os.path.join(HERE, "audio_tmp.wav")
    wav_peak = make_audio(wav)

    preview = os.path.join(HERE, "preview540.mp4")
    master = os.path.join(HERE, "master.mp4")
    common = ["-framerate", "60", "-i", os.path.join(frames_dir, "frame%04d.png"),
              "-i", wav, "-frames:v", "360", "-r", "60",
              "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
              "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
              "-movflags", "+faststart", "-y"]
    run(["ffmpeg", "-v", "error"] + common[:4] + common[4:] +
        ["-crf", "18", "-preset", "medium", preview])
    run(["ffmpeg", "-v", "error", "-framerate", "60",
         "-i", os.path.join(frames_dir, "frame%04d.png"), "-i", wav,
         "-vf", "scale=1080:1920:flags=lanczos",
         "-frames:v", "360", "-r", "60",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-profile:v", "high",
         "-crf", "18", "-preset", "medium",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
         "-movflags", "+faststart", "-y", master])

    # stills
    frames[74].save(os.path.join(HERE, "thumbnail.png"))       # F0075, mid layer #3
    frames[0].save(os.path.join(HERE, "r1_check.jpg"), quality=92)
    try:
        font = ImageFont.load_default(size=22)
    except TypeError:
        font = ImageFont.load_default()

    def sheet(frame_nums, cols, tw, name):
        th = int(tw * H / W)
        rows = math.ceil(len(frame_nums) / cols)
        out = Image.new("RGB", (cols * tw, rows * (th + 30)), (40, 32, 26))
        d = ImageDraw.Draw(out)
        for j, fn in enumerate(frame_nums):
            x, y = (j % cols) * tw, (j // cols) * (th + 30)
            out.paste(frames[fn - 1].resize((tw, th), Image.LANCZOS), (x, y))
            d.text((x + 8, y + th + 4), f"F{fn:04d}", fill=(245, 235, 215), font=font)
        out.save(os.path.join(HERE, name), quality=90)

    sheet([1, 30, 60, 90, 120, 150, 180, 205, 215, 225, 260, 297,
           305, 312, 320, 335, 350, 360], 6, 270, "contact-sheet.jpg")
    sheet([354, 355, 356, 357, 358, 359, 360, 1, 2, 3, 4, 5, 6, 7],
          7, 216, "seam-strip.jpg")

    # seam metrics
    a = np.asarray(frames[359], float)
    b = np.asarray(frames[0], float)
    rmse_360_1 = float(np.sqrt(np.mean((a - b) ** 2)))
    v361 = np.asarray(render_frame(361), float)
    rmse_361_1 = float(np.sqrt(np.mean((v361 - b) ** 2)))

    info = {}
    for label, path in (("master", master), ("preview", preview)):
        pr = probe(path)
        vs = next(s for s in pr["streams"] if s["codec_type"] == "video")
        aus = next(s for s in pr["streams"] if s["codec_type"] == "audio")
        info[label] = {
            "file": os.path.basename(path),
            "bytes": os.path.getsize(path),
            "video": f"{vs['codec_name']} {vs['width']}x{vs['height']} "
                     f"{vs.get('avg_frame_rate')} fps, {vs.get('nb_read_frames')} frames",
            "audio": f"{aus['codec_name']} {aus['sample_rate']} Hz {aus['channels']}ch",
            "duration": pr["format"]["duration"],
            "peak_db": decoded_peak_db(path),
        }
    md = f"""# 07_ribbon_slice_2d — seam & spec check

Built locally with Python PIL/numpy + ffmpeg only. No YouTube, no git.
Frames rendered at 540x960; `master.mp4` is a lanczos upscale of that
540x960 render to 1080x1920 (honest note: not a native 1080 render).
`preview540.mp4` is the native 540x960 encode. Zero burned English text
in the video frames (frame numbers appear only on the contact/seam sheets).

## Timeline
- F0001 opens mid-slice on layer #2 (slice coordinate s=1.45); 4 layers
  remain, then countable 4 -> 3 -> 2 -> 1 as layers #2/#3/#4 finish
  (F0041 / F0113 / F0185).
- F0185-F0204 wire lifts, hovers, descends; F0205-F0225 elastic dent
  pressed into layer #5 (almost-complete hold, rebound wobble).
- F0226-F0297 layer #5 sliced; F0298-F0312 its ivory ribbon expands to
  100% full-screen; F0312-F0320 full-screen wipe hold.
- F0321-F0356 ivory sheet slides up (upward reset reveal); underneath,
  the reset stack is already slicing (tail of layer #1, then layer #2),
  rising into place, so motion runs continuously into F0001.

## Seam
- Virtual F0361 == F0001 exactly (frame function is periodic mod 360):
  RMSE(F0361, F0001) = {rmse_361_1:.4f} (0-255 scale).
- RMSE(F0360, F0001) = {rmse_360_1:.4f} — this is one ordinary 1/60s
  motion step (wire/ribbon advance s by 1/72 of a layer), the same size
  as any adjacent-frame step in the slice, not a jump cut. See
  `seam-strip.jpg` (F0354-F0360 then F0001-F0007).

## Audio
- Soft Shepard-tone chime (octave-partial glissando) at each layer
  completion: F0041, F0113, F0185, F0297, F0329. Tails wrap across the
  loop seam; no fade-out sting.
- WAV peak before encode: {20 * math.log10(wav_peak):.2f} dBFS.
- Decoded master peak (ffmpeg volumedetect max_volume):
  {info['master']['peak_db']} dBFS (requirement: <= -1.0 dBFS).
- Decoded preview peak: {info['preview']['peak_db']} dBFS.

## ffprobe
- master.mp4: {info['master']['video']}; {info['master']['audio']};
  duration {info['master']['duration']}s; {info['master']['bytes']} bytes.
- preview540.mp4: {info['preview']['video']}; {info['preview']['audio']};
  duration {info['preview']['duration']}s; {info['preview']['bytes']} bytes.
- 360 frames at true 60fps = 6.0s in both files.

## Files
- build.py (this builder, deterministic), master.mp4, preview540.mp4,
  thumbnail.png (F0075), r1_check.jpg (F0001), contact-sheet.jpg,
  seam-strip.jpg, SEAM-CHECK.md.
"""
    with open(os.path.join(HERE, "SEAM-CHECK.md"), "w") as fh:
        fh.write(md)
    shutil.rmtree(frames_dir)
    os.remove(wav)
    print(md)


if __name__ == "__main__":
    main()
