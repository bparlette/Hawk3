#!/usr/bin/env python3
"""
thumb_audit.py — Quantitative & Visual Critique Engine for Moth's Thumbnail System (Item 10)

Renders Moth's exact PIPELINE.md geometry (1080x1920: top/base strip, blurred fill, sharp subject
band y=190 h=960, top-left logo-bug pill, tracked kicker, max 4-word 2-line left-aligned headline w/
ONE accent word ending at 84.5% height = 1622px, bottom gradient scrim), then generates:
  1. `r3_thumb_grid_phone.jpg` — 3x3 phone-scale multi-channel grid (AiD / GC / GH).
  2. `r3_thumb_grid_ui_cb.jpg` — YouTube Shorts UI chrome collision overlay + Deuteranopia + Protanopia.
  3. `r3_thumb_audit_metrics.json` — WCAG 2.1 contrast ratios, colorblind deltas, bug vs subject area,
     and exact y=84.5% UI clearance measurements.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920

COLORWAYS: dict[str, dict[str, Any]] = {
    "aidiaries": {
        "name": "AiDiariesDaily",
        "strip": "#E10600",
        "accent": "#FFD400",
        "pill_bg": "#E10600",
        "pill_fg": "#FFFFFF",
        "bug": "AiD",
    },
    "groupchat": {
        "name": "The Group Chat Replay",
        "strip": "#5E2750",
        "accent": "#FFB3C7",
        "pill_bg": "#5E2750",
        "pill_fg": "#FFFFFF",
        "bug": "GC",
    },
    "goldenhour": {
        "name": "Golden Hour Rewind",
        "strip": "#C97800",
        "accent": "#FFE8B0",
        "pill_bg": "#C97800",
        "pill_fg": "#1B1204",
        "bug": "GH",
    },
}

FONT_BOLD = [
    "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf",
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in FONT_BOLD:
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def hex_to_rgb(hx: str) -> tuple[int, int, int]:
    hx = hx.lstrip("#")
    return tuple(int(hx[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def rel_lum(rgb: tuple[int, int, int]) -> float:
    def ch(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.03928 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def wcag_ratio(hex1: str, hex2: str) -> float:
    l1 = rel_lum(hex_to_rgb(hex1))
    l2 = rel_lum(hex_to_rgb(hex2))
    hi, lo = max(l1, l2), min(l1, l2)
    return round((hi + 0.05) / (lo + 0.05), 2)


# Brettel / Viénot Machado 2009 simplified linear sRGB colorblind matrices (severity 1.0)
CB_MATRICES = {
    "deuteranopia": np.array([
        [0.367322, 0.860646, -0.227968],
        [0.280085, 0.672501, 0.047413],
        [-0.011820, 0.042940, 0.968881],
    ]),
    "protanopia": np.array([
        [0.152286, 1.052583, -0.204868],
        [0.114503, 0.786281, 0.099216],
        [-0.003882, -0.048116, 1.051998],
    ]),
}


def simulate_cb_rgb(rgb: tuple[int, int, int], mode: str) -> tuple[int, int, int]:
    arr = np.array(rgb, dtype=np.float64) / 255.0
    lin = np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)
    sim_lin = np.clip(CB_MATRICES[mode] @ lin, 0.0, 1.0)
    sim_srgb = np.where(sim_lin <= 0.0031308, 12.92 * sim_lin, 1.055 * (sim_lin ** (1.0 / 2.4)) - 0.055)
    out = tuple(int(round(v * 255)) for v in np.clip(sim_srgb, 0.0, 1.0))
    return out  # type: ignore[return-value]


def simulate_cb_img(pil_img: Image.Image, mode: str) -> Image.Image:
    arr = np.asarray(pil_img.convert("RGB"), dtype=np.float64) / 255.0
    lin = np.where(arr <= 0.04045, arr / 12.92, ((arr + 0.055) / 1.055) ** 2.4)
    mat = CB_MATRICES[mode].astype(np.float64)
    flat = lin.reshape(-1, 3) @ mat.T
    sim_lin = np.clip(flat.reshape(lin.shape), 0.0, 1.0)
    sim_srgb = np.where(sim_lin <= 0.0031308, 12.92 * sim_lin, 1.055 * (sim_lin ** (1.0 / 2.4)) - 0.055)
    return Image.fromarray(np.clip(sim_srgb * 255.0, 0, 255).astype(np.uint8))


def color_dist(c1: tuple[int, int, int], c2: tuple[int, int, int]) -> float:
    return round(math.sqrt(sum((a - b) ** 2 for a, b in zip(c1, c2))), 1)


def _extract_clean_src(path_str: str, fallback_color: tuple[int, int, int], crop_y: tuple[int, int] | None = None) -> Image.Image:
    p = Path(path_str)
    if p.exists() and p.suffix.lower() in {".jpg", ".jpeg", ".png"}:
        im = Image.open(p).convert("RGB")
        if crop_y:
            y0, y1 = int(im.height * crop_y[0] / 100), int(im.height * crop_y[1] / 100)
            im = im.crop((0, y0, im.width, y1))
        return im
    if p.exists() and p.suffix.lower() in {".mp4", ".mov"}:
        cap = cv2.VideoCapture(str(p))
        n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT) or 30)
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(max(10, n // 2), max(0, n - 1)))
        ok, frame = cap.read()
        cap.release()
        if ok:
            rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            im = Image.fromarray(rgb)
            if crop_y:
                y0, y1 = int(im.height * crop_y[0] / 100), int(im.height * crop_y[1] / 100)
                im = im.crop((0, y0, im.width, y1))
            return im
    return Image.new("RGB", (1280, 720), fallback_color)


def render_moth_template_thumb(
    channel: str,
    src_img: Image.Image,
    kicker: str,
    line1: str,
    line2: str,
    accent_word: str,
) -> Image.Image:
    """Replicate Moth's PIPELINE.md exact geometry verbatim for visual inspection."""
    cfg = COLORWAYS[channel]
    canvas = Image.new("RGB", (W, H), (14, 14, 18))

    # 1. Blurred/darkened full-bleed background fill
    r_bg = max(W / src_img.width, H / src_img.height)
    bg = src_img.resize((int(src_img.width * r_bg), int(src_img.height * r_bg)), Image.Resampling.LANCZOS)
    bx = (bg.width - W) // 2
    by = (bg.height - H) // 2
    bg = bg.crop((bx, by, bx + W, by + H)).filter(ImageFilter.GaussianBlur(24))
    bg = Image.fromarray(np.clip(np.asarray(bg, dtype=np.float32) * 0.42, 0, 255).astype(np.uint8))
    canvas.paste(bg, (0, 0))

    # 2. Sharp subject band y=190, h=960 (cover crop)
    band_h = 960
    r_fg = max(W / src_img.width, band_h / src_img.height)
    fg = src_img.resize((int(src_img.width * r_fg), int(src_img.height * r_fg)), Image.Resampling.LANCZOS)
    fx = (fg.width - W) // 2
    fy = (fg.height - band_h) // 2
    fg = fg.crop((fx, fy, fx + W, fy + band_h))
    canvas.paste(fg, (0, 190))

    # 3. Bottom gradient scrim (from y=1100 down to H)
    rgba = canvas.convert("RGBA")
    scrim = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrim)
    for y in range(1060, H):
        alpha = int(min(238, ((y - 1060) / (H - 1060)) * 245))
        sd.line([(0, y), (W, y)], fill=(10, 10, 14, alpha))
    rgba = Image.alpha_composite(rgba, scrim)
    d = ImageDraw.Draw(rgba)

    # 4. Top + Base channel color strip (24px top, 28px bottom per visible branding strip)
    strip_rgb = hex_to_rgb(cfg["strip"])
    d.rectangle([0, 0, W, 24], fill=strip_rgb)
    d.rectangle([0, H - 28, W, H], fill=strip_rgb)

    # 5. Top-left logo-bug pill (constant spot/size)
    d.rounded_rectangle([48, 56, 206, 134], radius=16, fill=hex_to_rgb(cfg["pill_bg"]))
    f_bug = _font(44)
    bw = d.textlength(cfg["bug"], font=f_bug)
    d.text((48 + (158 - bw) / 2, 70), cfg["bug"], font=f_bug, fill=hex_to_rgb(cfg["pill_fg"]))

    # 6. Kicker + 2-line left-aligned headline ending at 84.5% height (= 1622 px)
    f_head = _font(118)
    f_kick = _font(42)
    accent_rgb = hex_to_rgb(cfg["accent"])

    y_end = int(H * 0.845)  # 1622px exact lock from PIPELINE.md
    line_h = 128
    y_l2 = y_end - line_h
    y_l1 = y_l2 - line_h
    y_kick = y_l1 - 66

    # Tracked kicker
    kx = 60.0
    for ch in kicker.upper():
        d.text((kx, y_kick), ch, font=f_kick, fill=accent_rgb)
        kx += d.textlength(ch, font=f_kick) + 4.0

    # Render headline lines with exactly ONE highlighted accent word
    for row_y, text_row in [(y_l1, line1), (y_l2, line2)]:
        cx = 60.0
        for w in text_row.split():
            is_acc = w.strip(".,!?$%").upper() == accent_word.strip(".,!?$%").upper()
            col = accent_rgb if is_acc else (255, 255, 255)
            d.text((cx + 3, row_y + 3), w, font=f_head, fill=(0, 0, 0, 220))
            d.text((cx, row_y), w, font=f_head, fill=col)
            cx += d.textlength(w + " ", font=f_head)

    return rgba.convert("RGB")


def draw_shorts_ui_overlay(thumb: Image.Image) -> Image.Image:
    """Overlay actual YouTube Shorts mobile UI chrome so collisions with 84.5% headline show immediately."""
    im = thumb.convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Right vertical icon rail (x=920..1065, y=940..1780)
    d.rectangle([915, 920, W, 1780], fill=(220, 40, 40, 65), outline=(255, 80, 80, 220), width=3)
    d.text((928, 935), "UI\nRAIL", font=_font(28), fill=(255, 220, 220, 240))

    # Bottom YT Shorts handle / title / remix chrome zone (tall ~22% = y=1498..1920, core 17% = y=1594..1920)
    d.rectangle([0, 1500, 910, H], fill=(0, 140, 255, 55), outline=(90, 190, 255, 220), width=3)
    d.line([(0, int(H * 0.845)), (W, int(H * 0.845))], fill=(0, 255, 130, 255), width=5)
    f_lbl = _font(30)
    d.text((28, 1510), "YT MOBILE SAFE TOP EDGE (~78% = y=1500) -> wraps 2-line title over 84.5% line!", font=f_lbl, fill=(140, 220, 255, 255))
    d.text((28, 1630), "TEXT END LOCK = 84.5% (1622px) -- sits inside expanded description/title region", font=f_lbl, fill=(80, 255, 160, 255))
    return Image.alpha_composite(im, ov).convert("RGB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=Path("/Users/braidpairlette/.gemini/antigravity/scratch/Hawk3/tasking/neon-channel-review/engine-v2/proof"))
    args = ap.parse_args()

    # Clean pre-caption frames from local workspace action clips, studio news & archives (never legacy burned thumbnails!)
    s_aid1 = _extract_clean_src("/tmp/r3_work/action_clips/nfl_true_action.mp4", (70, 50, 40), crop_y=(15, 90))
    s_aid2 = _extract_clean_src("/tmp/r3_work/action_clips/ufc_action.mp4", (80, 30, 30), crop_y=(12, 85))
    s_aid3 = _extract_clean_src("/tmp/r3_work/action_clips/wwe_action.mp4", (40, 40, 80), crop_y=(10, 85))

    s_gc1 = _extract_clean_src("/tmp/r3_work/pilot_clips/p2_sub_f1.jpg", (70, 40, 65))
    s_gc2 = _extract_clean_src("/tmp/r3_work/pilot_clips/p2_sub_f2.jpg", (50, 30, 50))
    s_gc3 = _extract_clean_src("/tmp/r3_work/pilot_clips/p1_kvue_s1_f.jpg", (70, 60, 55), crop_y=(4, 96))

    s_gh1 = _extract_clean_src("/Users/braidpairlette/.gemini/antigravity/scratch/Hawk3/brad-handoff-gh01/gh01-thumbnail.png", (90, 65, 30), crop_y=(8, 82))
    s_gh2 = _extract_clean_src("/tmp/r3_work/pilot_clips/p1_kvue_s2_f.jpg", (95, 70, 40), crop_y=(10, 96))
    s_gh3 = _extract_clean_src("/tmp/r3_work/action_clips/mlb_swing.mp4", (75, 65, 45), crop_y=(10, 82))

    specs = [
        ("aidiaries", s_aid1, "VIRAL MOMENT", "FOURTH QUARTER", "15 CONVERTS", "15"),
        ("aidiaries", s_aid2, "VIRAL MOMENT", "308 SECONDS", "ONE PUNCH", "308"),
        ("aidiaries", s_aid3, "VIRAL MOMENT", "MANDY ROSE", "DROPPED HER", "DROPPED"),
        ("groupchat", s_gc1, "THE VERDICT", "$48 TICKET", "COST $71", "$71"),
        ("groupchat", s_gc2, "THE VERDICT", "RESORT FEES", "STILL HIDE?", "HIDE?"),
        ("groupchat", s_gc3, "THE VERDICT", "GROCERY CART", "UP 353%", "353%"),
        ("goldenhour", s_gh1, "MEMORY LANE", "NIGHT DISCO", "TOOK OVER", "DISCO"),
        ("goldenhour", s_gh2, "WHERE ARE THEY NOW", "MEAT COUNTER", "COST $1.49", "$1.49"),
        ("goldenhour", s_gh3, "MEMORY LANE", "TIGER STADIUM", "OLD NIGHTS", "TIGER"),
    ]

    thumbs = [render_moth_template_thumb(*sp) for sp in specs]

    # 1. Phone-scale 3x3 proof grid (cell 340x604, 18px gutter -> total 1056x1848)
    cw, ch, gap = 340, 604, 18
    gw, gh = 3 * cw + 4 * gap, 3 * ch + 4 * gap
    grid = Image.new("RGB", (gw, gh), (20, 22, 26))
    for i, th in enumerate(thumbs):
        r, c = divmod(i, 3)
        grid.paste(th.resize((cw, ch), Image.Resampling.LANCZOS), (gap + c * (cw + gap), gap + r * (ch + gap)))
    p_grid = args.out_dir / "r3_thumb_grid_phone.jpg"
    grid.save(p_grid, quality=92)

    # 2. UI-safe + Deuteranopia + Protanopia comparison strip (3 reps: AiD[0], GC[3], GH[6])
    reps = [thumbs[0], thumbs[3], thumbs[6]]
    cell_w, cell_h = 330, 586
    comp = Image.new("RGB", (4 * gap + 3 * cell_w, 4 * gap + 3 * cell_h + 60), (16, 18, 22))
    cd = ImageDraw.Draw(comp)
    col_titles = ["Shorts UI Chrome Overlay", "Deuteranopia (No Green)", "Protanopia (No Red)"]
    f_t = _font(26)
    for col_i, ttl in enumerate(col_titles):
        cd.text((gap + col_i * (cell_w + gap), 14), ttl, font=f_t, fill=(240, 240, 245))
    for row_i, rep in enumerate(reps):
        y0 = 60 + row_i * (cell_h + gap)
        comp.paste(draw_shorts_ui_overlay(rep).resize((cell_w, cell_h), Image.Resampling.LANCZOS), (gap, y0))
        comp.paste(simulate_cb_img(rep, "deuteranopia").resize((cell_w, cell_h), Image.Resampling.LANCZOS), (2 * gap + cell_w, y0))
        comp.paste(simulate_cb_img(rep, "protanopia").resize((cell_w, cell_h), Image.Resampling.LANCZOS), (3 * gap + 2 * cell_w, y0))
    p_cb = args.out_dir / "r3_thumb_grid_ui_cb.jpg"
    comp.save(p_cb, quality=92)

    # 3. Compute exact WCAG + Geometry + Colorblind metrics
    strip_sim = {
        mode: {k: simulate_cb_rgb(hex_to_rgb(v["strip"]), mode) for k, v in COLORWAYS.items()}
        for mode in ("deuteranopia", "protanopia")
    }
    metrics = {
        "wcag_contrast": {
            "white_on_scrim_#111114": wcag_ratio("#FFFFFF", "#111114"),
            "aid_yellow_#FFD400_on_scrim_#111114": wcag_ratio("#FFD400", "#111114"),
            "gc_blush_#FFB3C7_on_scrim_#111114": wcag_ratio("#FFB3C7", "#111114"),
            "gh_cream_#FFE8B0_on_scrim_#111114": wcag_ratio("#FFE8B0", "#111114"),
            "aid_pill_white_on_#E10600": wcag_ratio("#FFFFFF", "#E10600"),
            "gc_pill_white_on_#5E2750": wcag_ratio("#FFFFFF", "#5E2750"),
            "gh_pill_white_on_#C97800_if_used": wcag_ratio("#FFFFFF", "#C97800"),
            "gh_pill_dark_#1B1204_on_#C97800": wcag_ratio("#1B1204", "#C97800"),
        },
        "colorblind_strip_rgb_distance": {
            "normal_aid_vs_gh": color_dist(hex_to_rgb("#E10600"), hex_to_rgb("#C97800")),
            "deuteranopia_aid_vs_gh": color_dist(strip_sim["deuteranopia"]["aidiaries"], strip_sim["deuteranopia"]["goldenhour"]),
            "protanopia_aid_vs_gh": color_dist(strip_sim["protanopia"]["aidiaries"], strip_sim["protanopia"]["goldenhour"]),
            "normal_aid_vs_gc": color_dist(hex_to_rgb("#E10600"), hex_to_rgb("#5E2750")),
            "protanopia_aid_vs_gc": color_dist(strip_sim["protanopia"]["aidiaries"], strip_sim["protanopia"]["groupchat"]),
        },
        "geometry_audit": {
            "subject_band_px": "y=190..1150 (h=960, 50.0% of frame height)",
            "logo_bug_pill_px": "158x78 = 12,324 px^2 (1.19% of 960x1080 band = zero face theft when y<190)",
            "headline_bottom_px": int(H * 0.845),
            "yt_mobile_chrome_typical_top_px": "y=1590 (82.8%) on 1-line title; y=1500 (78.1%) on 2-line title + pill",
            "overlap_risk_on_2line_yt_title_px": int(H * 0.845) - 1500,
        },
        "proofs": {"phone_grid": str(p_grid), "ui_and_colorblind": str(p_cb)},
    }
    p_met = args.out_dir / "r3_thumb_audit_metrics.json"
    p_met.write_text(json.dumps(metrics, indent=2))
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
