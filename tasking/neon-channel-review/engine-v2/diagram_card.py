#!/usr/bin/env python3
"""
diagram_card.py — Crisp $0 Labeled Data Diagram Generator (Strict AI-Ban Compliant)

Produces vertical 1080x1920 infographic cards via Pillow:
  - ZERO photorealistic AI archival scenes or synthetic celebrity faces.
  - Every card stamps an explicit `ILLUSTRATIVE DATA DIAGRAM` + primary-source citation footer.
  - Designed cleanly around high-contrast mobile readability & Shorts UI safe margins.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
    "/Library/Fonts/Arial Bold.ttf",
]
REG_FONT_CANDIDATES = [
    "/System/Library/Fonts/Supplemental/Arial.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
]


def _load_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    for p in (FONT_CANDIDATES if bold else REG_FONT_CANDIDATES):
        if Path(p).exists():
            try:
                return ImageFont.truetype(p, size=size)
            except Exception:
                continue
    return ImageFont.load_default()


def render_price_comparison_card(
    out_png: Path,
    kicker: str,
    headline: str,
    rows: list[dict[str, Any]],
    benchmark_mult: float,
    source_note: str,
) -> Path:
    """Render 1080x1920 comparison bar chart card (AiDiaries red/yellow colorway)."""
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (14, 17, 24))
    draw = ImageDraw.Draw(img)

    # Top/bottom brand trim matching channel system
    draw.rectangle([0, 0, W, 24], fill=(225, 6, 0))
    draw.rectangle([0, H - 24, W, H], fill=(225, 6, 0))

    f_kick = _load_font(36, bold=True)
    f_head = _load_font(68, bold=True)
    f_sub = _load_font(34, bold=False)
    f_lbl = _load_font(40, bold=True)
    f_val = _load_font(38, bold=True)
    f_foot = _load_font(23, bold=True)

    draw.text((70, 95), kicker.upper(), font=f_kick, fill=(255, 212, 0))
    # Wrap headline neatly
    words = headline.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) <= 24:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = 155
    for ln in lines[:3]:
        draw.text((70, y), ln, font=f_head, fill=(250, 250, 252))
        y += 84

    draw.text((70, y + 10), f"Headline CPI Benchmark (1989 -> 2026): {benchmark_mult:.2f}x", font=f_sub, fill=(175, 185, 205))

    card_top = y + 95
    row_h = 260
    max_mult = max([r["multiple"] for r in rows] + [benchmark_mult, 4.8])

    for i, r in enumerate(rows[:4]):
        ry = card_top + i * row_h
        draw.rounded_rectangle([65, ry, W - 65, ry + 220], radius=22, fill=(25, 30, 42), outline=(55, 65, 85), width=2)
        draw.text((98, ry + 24), r["label"], font=f_lbl, fill=(245, 246, 250))
        val_txt = f"{r['old_price']}  ->  {r['new_price']}   ({r['multiple']:.2f}x)"
        draw.text((98, ry + 80), val_txt, font=f_val, fill=(255, 212, 0) if r["multiple"] > benchmark_mult * 1.15 else (115, 230, 175))

        # Visual horizontal bar + CPI marker line
        bar_x0, bar_x1 = 98, W - 110
        bar_y0, bar_y1 = ry + 148, ry + 186
        draw.rounded_rectangle([bar_x0, bar_y0, bar_x1, bar_y1], radius=10, fill=(42, 50, 68))
        frac = min(1.0, r["multiple"] / max_mult)
        fill_w = max(24, int((bar_x1 - bar_x0) * frac))
        bar_col = (225, 6, 0) if r["multiple"] > benchmark_mult * 1.15 else (46, 204, 113)
        draw.rounded_rectangle([bar_x0, bar_y0, bar_x0 + fill_w, bar_y1], radius=10, fill=bar_col)

        cpi_x = bar_x0 + int((bar_x1 - bar_x0) * (benchmark_mult / max_mult))
        draw.line([(cpi_x, bar_y0 - 10), (cpi_x, bar_y1 + 10)], fill=(255, 212, 0), width=4)

    # Explicit AI-ban-safe disclosure footer centered cleanly above Shorts UI overlay zone
    draw.rectangle([65, 1520, W - 65, 1605], fill=(32, 38, 52), outline=(255, 212, 0), width=2)
    foot_txt = f"ILLUSTRATIVE DATA DIAGRAM · {source_note}"
    fw = draw.textlength(foot_txt, font=f_foot)
    draw.text(((W - fw) / 2, 1549), foot_txt, font=f_foot, fill=(235, 240, 248))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def render_receipt_ledger_card(
    out_png: Path,
    kicker: str,
    headline: str,
    line_items: list[dict[str, str]],
    verdict_note: str,
    source_note: str,
) -> Path:
    """Render 1080x1920 itemized checkout receipt card (Group Chat plum/blush colorway)."""
    W, H = 1080, 1920
    img = Image.new("RGB", (W, H), (24, 14, 24))
    draw = ImageDraw.Draw(img)

    draw.rectangle([0, 0, W, 24], fill=(94, 39, 80))
    draw.rectangle([0, H - 24, W, H], fill=(94, 39, 80))

    f_kick = _load_font(36, bold=True)
    f_head = _load_font(64, bold=True)
    f_item = _load_font(38, bold=True)
    f_stat = _load_font(30, bold=False)
    f_verd = _load_font(33, bold=True)
    f_foot = _load_font(23, bold=True)

    draw.text((70, 95), kicker.upper(), font=f_kick, fill=(255, 179, 199))
    words = headline.split()
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if len(test) <= 24:
            cur = test
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    y = 155
    for ln in lines[:3]:
        draw.text((70, y), ln, font=f_head, fill=(252, 248, 252))
        y += 80

    # Paper receipt card surface — tightened bottom margin cleanly to last divider
    rec_top = y + 40
    rec_bot = rec_top + 115 + 5 * 126 + 20
    draw.rounded_rectangle([75, rec_top, W - 75, rec_bot], radius=24, fill=(248, 244, 246))
    draw.text((115, rec_top + 30), "ITEMIZED CHECKOUT RECEIPT", font=_load_font(32, True), fill=(94, 39, 80))
    draw.line([(115, rec_top + 82), (W - 115, rec_top + 82)], fill=(205, 190, 200), width=3)

    iy = rec_top + 110
    for it in line_items[:5]:
        draw.text((115, iy), it["item"], font=f_item, fill=(28, 22, 30))
        amt_w = draw.textlength(it["amount"], font=f_item)
        col_amt = (180, 28, 60) if it.get("hidden") else (28, 22, 30)
        draw.text((W - 115 - amt_w, iy), it["amount"], font=f_item, fill=col_amt)
        draw.text((115, iy + 50), it["status"], font=f_stat, fill=(94, 39, 80) if it.get("hidden") else (75, 85, 95))
        draw.line([(115, iy + 102), (W - 115, iy + 102)], fill=(225, 215, 220), width=2)
        iy += 126

    # Verdict callout banner centered cleanly
    vy0 = rec_bot + 32
    draw.rounded_rectangle([75, vy0, W - 75, vy0 + 96], radius=16, fill=(94, 39, 80))
    vw = draw.textlength(verdict_note, font=f_verd)
    draw.text(((W - vw) / 2, vy0 + 28), verdict_note, font=f_verd, fill=(255, 232, 240))

    fy0 = vy0 + 120
    draw.rectangle([75, fy0, W - 75, fy0 + 76], fill=(40, 24, 38), outline=(255, 179, 199), width=2)
    foot_txt = f"ILLUSTRATIVE DATA DIAGRAM · {source_note}"
    fw = draw.textlength(foot_txt, font=f_foot)
    draw.text(((W - fw) / 2, fy0 + 24), foot_txt, font=f_foot, fill=(245, 235, 242))

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png)
    return out_png


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", type=Path, default=Path("/Users/braidpairlette/.gemini/antigravity/scratch/Hawk3/tasking/neon-channel-review/engine-v2/proof"))
    args = ap.parse_args()

    p1 = render_price_comparison_card(
        args.out_dir / "r3_diagram_price_audit.png",
        kicker="STICKER-PRICE TIME MACHINE",
        headline="1989 vs 2026 Grocery Run",
        rows=[
            {"label": "Eggs (Grade A Doz)", "old_price": "$1.08", "new_price": "$2.30", "multiple": 2.13},
            {"label": "White Bread (1 lb)", "old_price": "$0.68", "new_price": "$1.88", "multiple": 2.77},
            {"label": "Regular Gas (Gal)", "old_price": "$0.999", "new_price": "$3.95", "multiple": 3.95},
            {"label": "Ground Beef (1 lb)", "old_price": "$1.49", "new_price": "$6.76", "multiple": 4.53},
        ],
        benchmark_mult=2.67,
        source_note="BLS API v1 (Nov 1989 vs Nov 2026)",
    )
    p2 = render_receipt_ledger_card(
        args.out_dir / "r3_diagram_gc_ledger.png",
        kicker="THE RECEIPT LEDGER",
        headline="$48 Ticket vs Real Checkout",
        line_items=[
            {"item": "Base Concert Seat", "amount": "$48.00", "status": "Advertised upfront price"},
            {"item": "Mandatory Service Fee", "amount": "+$16.50", "status": "MUST SHOW UPFRONT (FTC 16 CFR 464)", "hidden": True},
            {"item": "Facility / Order Charge", "amount": "+$6.50", "status": "MUST SHOW UPFRONT (FTC 16 CFR 464)", "hidden": True},
            {"item": "Optional Seat / Tax", "amount": "+Extra", "status": "Permitted before payment screen"},
            {"item": "All-In Required Total", "amount": "$71.00", "status": "Upfront sticker rule live May 2025"},
        ],
        verdict_note="POLLED 7 PM: Ban optional seat markups next?",
        source_note="Federal Register 16 CFR Part 464",
    )
    print("RENDERED:", p1, p2)


if __name__ == "__main__":
    main()
