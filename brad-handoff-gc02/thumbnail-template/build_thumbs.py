#!/usr/bin/env python3
"""Unified thumbnail system — AiDiariesDaily / The Group Chat Replay / Golden Hour Rewind.
One geometry, three colorways. Full-bleed, no black bars.
Canvas 1080x1920. Face zone top 60%. Bug top-left. Kicker+headline bottom-left,
ending at 84% height (above Shorts title/views overlay). Channel strip at base.
"""
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import os

ROOT = os.path.expanduser("~/workspace/ai-diary/branding/thumbnail-system")
W, H = 1080, 1920
HEAD = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedExtraBold.ttf"
KICK = "/usr/share/fonts/truetype/noto/NotoSansDisplay-CondensedBold.ttf"
BUGF = "/usr/share/fonts/truetype/noto/NotoSansDisplay-ExtraBold.ttf"

CHANNELS = {
    "aidiaries": dict(name="AiDIARIES DAILY", color=(225, 6, 0),    accent=(255, 212, 0)),
    "groupchat": dict(name="GROUP CHAT",     color=(94, 39, 80),   accent=(255, 179, 199)),
    "goldenhour":dict(name="GOLDEN HOUR",    color=(201, 120, 0),  accent=(255, 232, 176), ink=(27, 18, 4)),
}

def cover(img, focal_y=0.5, box=None):
    """Full-bleed from a clean landscape band: blurred/darkened fill to every edge
    (NO black bars) + sharp subject band at fixed y. Production grabs clean source
    frames pre-captions; this is also the landscape-source rule."""
    if box:
        img = img.crop((int(img.width*box[0]), int(img.height*box[1]),
                        int(img.width*box[2]), int(img.height*box[3])))
    scale = max(W / img.width, H / img.height)
    bg = img.resize((int(img.width*scale)+1, int(img.height*scale)+1), Image.LANCZOS)
    x = max(0, min(bg.width-W, int(bg.width*focal_y - W/2)))
    bg = bg.crop((x, (bg.height-H)//2, x+W, (bg.height-H)//2+H))
    bg = bg.filter(ImageFilter.GaussianBlur(45))
    bg = ImageEnhance.Brightness(bg).enhance(0.52)
    fh = 960  # fixed subject-band height on every thumb, every channel
    fg = img.resize((int(img.width * fh / img.height), fh), Image.LANCZOS)
    if fg.width >= W:
        x = max(0, min(fg.width-W, int(fg.width*focal_y - W/2)))
        fg = fg.crop((x, 0, x+W, fh))
    else:
        fg = fg.resize((W, int(fh * W / fg.width)), Image.LANCZOS).crop((0,0,W,fh))
    bg.paste(fg, (0, 190))
    return bg

def grade(img, warm=False):
    img = ImageEnhance.Color(img).enhance(1.10)
    img = ImageEnhance.Contrast(img).enhance(1.06)
    img = ImageEnhance.Sharpness(img).enhance(1.15)
    if warm:
        r, g, b = img.split()
        img = Image.merge("RGB", (r.point(lambda v: min(255, int(v * 1.06))),
                                  g, b.point(lambda v: int(v * 0.92))))
    return img

def scrim(img):
    """Bottom gradient only — image still bleeds to every edge."""
    grad = Image.new("L", (1, H), 0)
    for y in range(H):
        t = max(0.0, (y - H * 0.52) / (H * 0.48))
        grad.putpixel((0, y), int(215 * t ** 1.35))
    black = Image.new("RGB", (W, H), (0, 0, 0))
    return Image.composite(black, img, grad.resize((W, H)))

def tracked(draw, xy, text, font, fill, tracking=6):
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=font, fill=fill)
        x += draw.textlength(ch, font=font) + tracking
    return x

def fit_font(lines, max_w=952, start=196):
    size = start
    while size > 90:
        f = ImageFont.truetype(HEAD, size)
        if all(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(l, font=f) <= max_w for l in lines):
            return f, size
        size -= 6
    return ImageFont.truetype(HEAD, size), size

VARIANTS = {"A": dict(text_ends_frac=0.845, kicker=True),
            "B": dict(text_ends_frac=0.775, kicker=False)}

def make(frame, channel, kicker, lines, accent_words, out, focal_y=0.32, box=None, variant="A"):
    # A/B adopted Cherie Dec 13 2026: A = 84.5% + kicker (control),
    # B = 77.5% no kicker (Neon R3: A overlaps 2-line Shorts title chrome by 122px)
    var = VARIANTS[variant]
    ch = CHANNELS[channel]
    img = scrim(grade(cover(Image.open(frame).convert("RGB"), focal_y, box),
                      warm=(channel == "goldenhour")))
    d = ImageDraw.Draw(img, "RGBA")

    # top channel bar (full width, 16px) + bottom strip (20px): the corporate frame
    d.rectangle([0, 0, W, 16], fill=ch["color"])
    d.rectangle([0, H - 20, W, H], fill=ch["color"])

    # logo bug: identical pill, identical position/size on every thumb, every channel
    bf = ImageFont.truetype(BUGF, 44)
    tw = d.textlength(ch["name"], font=bf)
    d.rounded_rectangle([48, 52, 48 + tw + 104, 52 + 84], radius=42, fill=ch["color"])
    d.ellipse([76, 80, 104, 108], fill=(255, 255, 255))          # play-dot
    d.polygon([(86, 86), (86, 102), (99, 94)], fill=ch["color"])
    d.text((120, 70), ch["name"], font=bf, fill=ch.get("ink", (255, 255, 255)))

    # kicker: small tracked caps + accent rule
    font, size = fit_font(lines)
    lh = int(size * 0.98)
    block_h = lh * len(lines)
    base = int(H * var["text_ends_frac"])      # headline block ends here, above UI overlay
    top = base - block_h
    d.rectangle([64, top - 86, 64 + 72, top - 72], fill=ch["accent"])
    if var["kicker"]:
        tracked(d, (64, top - 62), kicker, ImageFont.truetype(KICK, 46), ch["accent"], tracking=8)

    # headline: white, ONE accent word/number (narrow exception Cherie Dec 13: 2 accent words ONLY for a proper name/inseparable phrase, e.g. MICK JAGGER — pass both in accent_words), soft shadow, left-aligned always
    y = top
    for line in lines:
        x = 64
        for word in line.split(" "):
            fill = ch["accent"] if word.strip("?!.,") in accent_words else (255, 255, 255)
            d.text((x + 4, y + 5), word, font=font, fill=(0, 0, 0, 160))
            d.text((x, y), word, font=font, fill=fill)
            x += d.textlength(word + " ", font=font)
        y += lh
    img.save(out, quality=92)
    return out

FOCAL = [0.38, 0.55, 0.50, 0.35, 0.50, 0.34, 0.56, 0.50, 0.50]
SAMPLES = [
    ("frames/a1.jpg", "aidiaries",  "VIRAL MOMENT",      ["1,099 DAYS", "ARMY FINALLY WON"], {"1,099"}, (0,0.19,1,0.55)),
    ("frames/a2.jpg", "aidiaries",  "VIRAL MOMENT",      ["83 AND 83", "JAGGER PLAYED HER"],  {"83"}, (0,0.19,1,0.55)),
    ("frames/a3.jpg", "aidiaries",  "VIRAL MOMENT",      ["ROGAN", "DANCED?!"],               {"DANCED"}, (0,0.42,1,0.70)),
    ("frames/g1.jpg", "groupchat",  "THE VERDICT",       ["TOO MUCH", "FOR PUNCH?"],          {"MUCH"}, (0.08,0.24,0.85,0.50)),
    ("frames/g2.jpg", "groupchat",  "THE VERDICT",       ["THE ROOM", "STOOD UP"],            {"STOOD"}, (0,0.20,1,0.58)),
    ("frames/g3.jpg", "groupchat",  "DEBATE ROUND 2",    ["WHO WAS", "RIGHT?"],               {"RIGHT"}, (0,0.20,0.80,0.58)),
    ("frames/h1.jpg", "goldenhour", "WHERE ARE THEY NOW", ["DISCO TOOK", "OVER · 1977"],      {"1977"}, (0,0.245,1,0.525)),
    ("frames/h2.jpg", "goldenhour", "MEMORY LANE",       ["49 YEARS", "LATER"],               {"49"}, (0.15,0.375,0.85,0.475)),
    ("frames/h3.jpg", "goldenhour", "WHERE ARE THEY NOW", ["TRAVOLTA", "NOW"],                 {"NOW"}, (0.10,0.20,0.90,0.365)),
]

if __name__ == "__main__":
    os.makedirs(f"{ROOT}/thumbs", exist_ok=True)
    outs = []
    for i, (f, c, k, lines, acc, box) in enumerate(SAMPLES, 1):
        outs.append(make(f"{ROOT}/{f}", c, k, lines, acc, f"{ROOT}/thumbs/{i:02d}-{c}.jpg", box=box, focal_y=FOCAL[i-1]))

    # 3x3 grid mockup at phone-grid proportions, black gutters like the Shorts shelf
    tw, th, gut = 360, 640, 6
    grid = Image.new("RGB", (tw * 3 + gut * 4, th * 3 + gut * 4), (10, 10, 10))
    for i, o in enumerate(outs):
        t = Image.open(o).resize((tw, th), Image.LANCZOS)
        grid.paste(t, (gut + (i % 3) * (tw + gut), gut + (i // 3) * (th + gut)))
    grid.save(f"{ROOT}/grid-9.jpg", quality=92)

    # anatomy sheet: one thumb + labeled callouts
    a = Image.open(outs[0]).resize((540, 960), Image.LANCZOS)
    sheet = Image.new("RGB", (1500, 1060), (18, 18, 20))
    sheet.paste(a, (50, 50))
    d = ImageDraw.Draw(sheet)
    tf = ImageFont.truetype(BUGF, 52); lf = ImageFont.truetype(KICK, 40)
    d.text((650, 60), "ONE SYSTEM, 3 COLORWAYS", font=tf, fill=(255, 255, 255))
    notes = [
        ("FULL-BLEED", "image to every edge, no black bars"),
        ("BUG, TOP-LEFT", "same pill, same spot, every video"),
        ("KICKER", "VIRAL MOMENT / THE VERDICT / MEMORY LANE"),
        ("HEADLINE", "max 4 words, 2 lines, left-aligned"),
        ("ONE ACCENT", "only the number/verdict word is colored"),
        ("ENDS AT 84%", "clear of Shorts title + views overlay"),
        ("CHANNEL STRIP", "red / plum / amber frame top + base"),
    ]
    y = 170
    for title, sub in notes:
        d.text((650, y), title, font=lf, fill=(255, 212, 0))
        d.text((650, y + 48), sub, font=lf, fill=(210, 210, 210))
        y += 122
    sheet.save(f"{ROOT}/anatomy.jpg", quality=92)
    print("done", outs)
