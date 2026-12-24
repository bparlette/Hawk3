#!/usr/bin/env python3
"""Regenerate the 7 meme-domino faces (720x1080 PNG, Pillow only).

Escalating panic 94% -> 99.9%: eyes grow and converge, mouth opens, sweat
drops appear, and the whole card tilts increasingly crooked. Domino #8 gets
NO face — it is the Droste lock (see build.py).

Usage: python3 make_faces.py [--out-dir meme_faces]
The committed faces in meme_faces/ are the reference set; rerunning this
reproduces the same design (font rendering may vary slightly by platform).
"""
import argparse
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

LABELS = ["94%", "95%", "96%", "97%", "98%", "99%", "99.9%"]
NAMES = ["face_01_94pct.png", "face_02_95pct.png", "face_03_96pct.png",
         "face_04_97pct.png", "face_05_98pct.png", "face_06_99pct.png",
         "face_07_99_9pct.png"]
CREAM = (242, 236, 220)
INK = (24, 24, 26)
RED = (196, 30, 34)
MOUTH = (122, 32, 34)
SWEAT = (92, 168, 240)


def font(size):
    for fp in ("/System/Library/Fonts/Helvetica.ttc",
               "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"):
        if Path(fp).exists():
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                pass
    return ImageFont.load_default()


def make_face(i, label):
    """i = 0..6 panic level."""
    t = i / 6.0
    img = Image.new("RGB", (720, 1080), CREAM)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([28, 28, 692, 1052], radius=56, outline=INK, width=14)
    # Eyes: grow + converge + pupils shrink as panic rises
    eye_r = 104 + 62 * t
    eye_y = 372
    gap = 138 - 26 * t
    for sx in (-1, 1):
        cx = 360 + sx * gap
        d.ellipse([cx - eye_r, eye_y - eye_r, cx + eye_r, eye_y + eye_r],
                  fill=(255, 255, 255), outline=INK, width=10)
        pr = 40 - 12 * t
        d.ellipse([cx - pr, eye_y - pr + 18 * t, cx + pr, eye_y + pr + 18 * t],
                  fill=INK)
    # Sweat drops from 97% up
    if i >= 3:
        for sx in (-1, 1):
            cx = 360 + sx * (gap + eye_r - 6)
            cy = eye_y - eye_r + 26
            d.ellipse([cx - 17, cy - 34, cx + 17, cy + 34], fill=SWEAT)
    # Mouth: flat line -> wide open oval
    mw = 92 + 128 * t
    mh = 13 + 104 * t * t
    my = 588 + 26 * t
    d.ellipse([360 - mw, my - mh, 360 + mw, my + mh], fill=MOUTH, outline=INK, width=8)
    # Percentage label (the gag; numbers only)
    f = font(150 if len(label) <= 3 else 128)
    d.text((360, 918), label, font=f, fill=RED, anchor="mm")
    # Increasingly crooked card
    if i:
        img = img.rotate(-1.6 * t, resample=Image.Resampling.BICUBIC,
                         fillcolor=CREAM)
    return img


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path,
                    default=Path(__file__).parent / "meme_faces")
    args = ap.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    for i, (label, name) in enumerate(zip(LABELS, NAMES)):
        make_face(i, label).save(args.out_dir / name)
        print("WROTE", args.out_dir / name)


if __name__ == "__main__":
    main()
