import subprocess, math, os, random, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFont

D = os.path.expanduser("~/workspace/ai-diary/illusions-lane/fullscreen")
W, H, FPS = 1080, 1920, 30

def font(s):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
              "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p):
            return ImageFont.truetype(p, s)
    return ImageFont.load_default()

# ---------------- MASKS (all huge, edge-to-edge subjects) ----------------
def mask_kevin():
    """Stylized wax-Kevin silhouette: big head, ears, beard, grin, turtleneck
    shoulders, diagonal strap + fanny pack. Original drawing, no photo copy.
    Facial features are CUT OUT (random motion) so the face reads."""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    # shoulders / turtleneck torso filling bottom edge
    d.polygon([(0,1920),(0,1560),(300,1400),(780,1400),(1080,1560),(1080,1920)], fill=255)
    # neck
    d.rectangle([450,1180,630,1480], fill=255)
    # ears
    d.ellipse([95,720,235,960], fill=255)
    d.ellipse([845,720,985,960], fill=255)
    # head: tall oval, nearly full width
    d.ellipse([150,120,930,1330], fill=255)
    # jaw/beard block widening lower face
    d.polygon([(210,900),(870,900),(800,1330),(280,1330)], fill=255)
    # ---- cutouts (features) ----
    # hairline arc cut at top (short hair cap stays, forehead cut notch)
    d.pieslice([190,90,890,560], start=200, end=340, fill=0)
    # brows
    d.rounded_rectangle([290,600,470,660], 28, fill=0)
    d.rounded_rectangle([610,600,790,660], 28, fill=0)
    # eyes (big, wide)
    d.ellipse([310,690,450,800], fill=0)
    d.ellipse([630,690,770,800], fill=0)
    # nose
    d.polygon([(540,790),(480,960),(600,960)], fill=0)
    # huge grin (open smile cutout)
    d.pieslice([300,930,780,1280], start=15, end=165, fill=0)
    # turtleneck collar lines cut
    d.rectangle([380,1400,700,1445], fill=0)
    d.rectangle([380,1490,700,1535], fill=0)
    # diagonal strap cut across torso
    d.polygon([(120,1920),(760,1440),(880,1440),(300,1920)], fill=0)
    # fanny pack: re-add pouch shape (coherent) bottom center-right
    d.rounded_rectangle([430,1620,900,1860], 70, fill=255)
    d.rectangle([430,1710,900,1755], fill=0)  # zipper line cut
    return m

def mask_bird():
    """Giant bird, wingtips touching both edges, tail to bottom, head top."""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(60,760),(420,980),(660,980),(1020,760),(880,1180),(540,1080),(200,1180)], fill=255)  # spread wings
    d.polygon([(420,900),(660,900),(720,1500),(540,1780),(360,1500)], fill=255)  # body to tail
    d.polygon([(360,1500),(720,1500),(900,1920),(180,1920)], fill=255)  # tail fan to bottom edge
    d.ellipse([400,420,680,720], fill=255)  # head
    d.polygon([(640,520),(900,600),(640,660)], fill=255)  # beak
    d.ellipse([540,520,610,590], fill=0)  # eye cutout
    return m

def mask_rock():
    """Bald head, raised brow, massive shoulders (test only)."""
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.polygon([(0,1920),(0,1420),(260,1300),(820,1300),(1080,1420),(1080,1920)], fill=255)
    d.rectangle([430,1120,650,1400], fill=255)
    d.ellipse([120,700,250,940], fill=255); d.ellipse([830,700,960,940], fill=255)
    d.ellipse([170,80,910,1280], fill=255)
    d.rounded_rectangle([280,520,460,575], 25, fill=0)   # low brow
    d.rounded_rectangle([620,450,800,505], 25, fill=0)   # raised brow
    d.ellipse([300,610,440,710], fill=0); d.ellipse([640,540,780,640], fill=0)
    d.polygon([(540,700),(475,900),(605,900)], fill=0)
    d.pieslice([330,880,750,1180], start=20, end=160, fill=0)
    return m

def mask_word(word="WOW"):
    m = Image.new("L", (W, H), 0); d = ImageDraw.Draw(m)
    d.text((W//2, H//2), word, font=font(430), fill=255, anchor="mm", stroke_width=10, stroke_fill=255)
    return m

MASKS = {"kevin-wax": mask_kevin, "bird": mask_bird, "rock": mask_rock, "word-wow": mask_word}

# ---------------- RENDER ----------------
COLORS = [(255,70,70),(255,210,60),(70,160,255),(80,255,170),(255,120,220),(245,245,245)]

def make_points(mask):
    marr = np.array(mask) > 0
    rng = np.random.default_rng(7)
    pts = []
    for y in range(12, H, 24):
        for x in range(12, W, 24):
            pts.append((x + int(rng.integers(-5, 6)), y + int(rng.integers(-5, 6))))
    pcol = [COLORS[i % len(COLORS)] for i in range(len(pts))]
    random.Random(3).shuffle(pcol)
    inside = [bool(marr[min(H-1, max(0, y)), min(W-1, max(0, x))]) for x, y in pts]
    fang = [float(a) for a in rng.uniform(0, math.pi, len(pts))]
    return pts, pcol, inside, fang

def render_frame(pts, pcol, inside, fang, t, freeze_seed=None):
    img = Image.new("RGB", (W, H), (8, 8, 18)); dr = ImageDraw.Draw(img)
    r = np.random.default_rng(freeze_seed if freeze_seed is not None else int(t * FPS) + 1000)
    coh_x = math.sin(t * 5.0) * 17; coh_y = math.cos(t * 5.0) * 9
    # pre-draw randoms vectorized-ish
    rdx = r.integers(-15, 16, len(pts)); rdy = r.integers(-15, 16, len(pts))
    rang = r.uniform(0, math.pi, len(pts))
    L = 18
    for i, ((x, y), c, ins) in enumerate(zip(pts, pcol, inside)):
        if ins:
            dx, dy, ang = coh_x, coh_y, fang[i]
        else:
            dx, dy, ang = int(rdx[i]), int(rdy[i]), float(rang[i])
        dr.line([x+dx, y+dy, x+dx+L*math.cos(ang), y+dy+L*math.sin(ang)], fill=c, width=8)
    return img

def overlay(img, kind):
    dr = ImageDraw.Draw(img)
    if kind == "pause":  # small corner pill, noise continues behind/around
        dr.rounded_rectangle([40, 40, 210, 150], 34, fill=(255,255,255))
        dr.rectangle([85, 68, 112, 122], fill=(10,10,20)); dr.rectangle([138, 68, 165, 122], fill=(10,10,20))
    elif kind == "freeze":
        dr.rounded_rectangle([40, 40, 300, 160], 36, fill=(255,60,60))
        dr.rectangle([85, 72, 112, 128], fill=(255,255,255)); dr.rectangle([138, 72, 165, 128], fill=(255,255,255))
        dr.text((235, 102), "?", font=font(78), fill=(255,255,255), anchor="mm")
    elif kind == "verdict":
        dr.ellipse([880, 40, 1040, 200], fill=(255,210,60))
        dr.text((960, 125), "?", font=font(115), fill=(10,10,20), anchor="mm")
    return img

def vo(name, text):
    txt = f"{D}/{name}-vo.txt"
    open(txt, "w").write("Narrator: " + text + "\n")
    subprocess.run(["/opt/hatch/bin/tts", "synthesize-script", "--script", txt,
                    "--speaker", "Narrator=avocado_v2:melody",
                    "--output", f"{D}/{name}-vo.mp3", "--format", "mp3", "--speed", "106"], check=True)
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration",
                                          "-of","csv=p=0", f"{D}/{name}-vo.mp3"]))

def build(name, mask, text):
    mask.save(f"{D}/{name}-mask.png")
    pts, pcol, inside, fang = make_points(mask)
    print(name, "points", len(pts), "inside", sum(inside))
    dur = vo(name, text); print(name, "vo dur", dur)
    n = int(dur * FPS)
    fr = f"{D}/frames-{name}"
    shutil.rmtree(fr, ignore_errors=True); os.makedirs(fr)
    freeze_t = dur * 0.40
    for f in range(n):
        t = f / FPS; frac = t / dur
        if 0.40 < frac < 0.62:   # freeze proof: ONE static frame held
            img = render_frame(pts, pcol, inside, fang, freeze_t, freeze_seed=4242)
            img = overlay(img, "freeze")
        elif frac <= 0.40:
            img = overlay(render_frame(pts, pcol, inside, fang, t), "pause")
        else:
            img = overlay(render_frame(pts, pcol, inside, fang, t), "verdict")
        img.save(f"{fr}/f{f:05d}.jpg", quality=90)
    # M&E stem + mux. CRF 18: noise is near-incompressible; keep dashes crisp
    # so paused frame stays pure static (no shape leak from blocking).
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"sine=frequency=392:duration={dur}",
                    "-f","lavfi","-i",f"sine=frequency=587:duration={dur}",
                    "-filter_complex","[0][1]amix=inputs=2,volume=0.035", f"{D}/{name}-me.wav"], check=True)
    out = f"{D}/kinetic-{name}-fullscreen.mp4"
    subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",f"{fr}/f%05d.jpg",
                    "-i",f"{D}/{name}-vo.mp3","-i",f"{D}/{name}-me.wav",
                    "-filter_complex","[1:a][2:a]amix=inputs=2:duration=first[a]",
                    "-map","0:v","-map","[a]","-c:v","libx264","-crf","18","-preset","medium",
                    "-pix_fmt","yuv420p","-c:a","aac","-shortest", out], check=True)
    # thumbnail = motion frame at 20% (shape visible only in motion; still = static, honest)
    Image.open(f"{fr}/f{int(n*0.2):05d}.jpg").save(f"{D}/{name}-thumbnail.png")
    Image.open(f"{fr}/f{int(n*0.5):05d}.jpg").save(f"{D}/{name}-freeze-proof.jpg", quality=92)
    info = subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "stream=width,height,r_frame_rate,codec_name","-show_entries","format=duration,size",
        "-of","default=nw=1", out]).decode()
    print(out); print(info)
    shutil.rmtree(fr, ignore_errors=True)
    return out

if __name__ == "__main__":
    # shape test sheet first: masks + one motion-sim frame each
    tiles = []
    for name, fn in MASKS.items():
        m = fn(); m.save(f"{D}/test-{name}-mask.png")
        pts, pcol, inside, fang = make_points(m)
        sim = render_frame(pts, pcol, inside, fang, 1.0)
        sim.save(f"{D}/test-{name}-sim.jpg", quality=90)
        tile = Image.new("RGB", (540, 1030), (20,20,30))
        tile.paste(m.convert("RGB").resize((270,480)), (0,40))
        tile.paste(sim.resize((270,480)), (270,40))
        td = ImageDraw.Draw(tile)
        td.text((270, 20), name, font=font(34), fill=(255,255,255), anchor="mm")
        # freeze sim bottom: static frame (shape should NOT read)
        frz = render_frame(pts, pcol, inside, fang, 1.0, freeze_seed=4242)
        tile.paste(frz.resize((540,480)), (0,530))
        td.text((270, 1012), "freeze frame below", font=font(26), fill=(255,210,60), anchor="mm")
        tiles.append(tile)
    sheet = Image.new("RGB", (540*len(tiles), 1030), (0,0,0))
    for i, t in enumerate(tiles):
        sheet.paste(t, (i*540, 0))
    sheet.save(f"{D}/shape-test-sheet.jpg", quality=90)
    print("shape test sheet done")

    build("kevin-wax", mask_kevin(),
          "Pause this and wax Kevin vanishes. No, really, try it. "
          "Every frame is just random dashes. The ones inside his face move together, "
          "so your brain builds a Kevin who is not in any single frame. "
          "Freeze it, and he is gone. Genius brain, or total glitch? Did you see him?")
    build("bird", mask_bird(),
          "Pause this video and the bird vanishes. No, really, try it. "
          "Every frame is just random dashes. The ones inside the bird move together, "
          "so your brain stitches them into a shape that is not in any single frame. "
          "Freeze it, and the shape is gone. Genius brain, or total glitch?")
    print("done")
