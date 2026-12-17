import subprocess, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont
D=os.path.expanduser("~/workspace/ai-diary/illusions-lane")
W,H,FPS=1080,1920,30
def font(s):
    for p in ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        if os.path.exists(p): return ImageFont.truetype(p,s)
    return ImageFont.load_default()
def vo(name,text):
    open(f"{D}/{name}.txt","w").write("Narrator: "+text+"\n")
    subprocess.run(["/opt/hatch/bin/tts","synthesize-script","--script",f"{D}/{name}.txt","--speaker","Narrator=avocado_v2:melody","--output",f"{D}/{name}.mp3","--format","mp3","--speed","108"],check=True)
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f"{D}/{name}.mp3"]))
def finish(frames,name,dur,vo=None):
    subprocess.run(["ffmpeg","-y","-v","error","-f","lavfi","-i",f"sine=frequency=392:duration={dur}","-f","lavfi","-i",f"sine=frequency=587:duration={dur}","-filter_complex","[0][1]amix=inputs=2,volume=0.04",f"{D}/{name}-me.wav"],check=True)
    subprocess.run(["ffmpeg","-y","-v","error","-framerate",str(FPS),"-i",f"{frames}/f%05d.jpg","-i",f"{D}/{vo or name}.mp3","-i",f"{D}/{name}-me.wav","-filter_complex","[1:a][2:a]amix=inputs=2:duration=first[a]","-map","0:v","-map","[a]","-c:v","libx264","-pix_fmt","yuv420p","-c:a","aac","-shortest",f"{D}/{name}.mp4"],check=True)
    print(name, subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration,size","-of","default=nw=1",f"{D}/{name}.mp4"]).decode())

# ---------- KINETIC NOISE BIRD ----------
mask=Image.new("L",(W,H),0); md=ImageDraw.Draw(mask)
# flying bird silhouette: body ellipse rotated approx via polygons, wing, head, tail, beak
md.polygon([(300,1050),(520,880),(820,860),(700,1030),(470,1140)],fill=255)  # body
md.polygon([(480,920),(430,560),(560,520),(640,860)],fill=255)  # raised wing
md.polygon([(330,1040),(150,940),(210,1130),(360,1120)],fill=255)  # tail
md.ellipse([760,790,920,950],fill=255)  # head
md.polygon([(900,850),(1030,890),(900,920)],fill=255)  # beak
mask.save(f"{D}/bird-mask.png")
marr=np.array(mask)>0
rng=np.random.default_rng(7)
pts=[]
for y in range(260,1620,26):
    for x in range(30,1060,26):
        pts.append((x+rng.integers(-6,7),y+rng.integers(-6,7)))
colors=[(255,70,70),(255,210,60),(70,160,255),(80,255,170),(255,120,220),(240,240,240)]
pcol=[colors[i%len(colors)] for i in range(len(pts))]
random.Random(3).shuffle(pcol)
inside=[bool(marr[min(H-1,max(0,y)),min(W-1,max(0,x))]) for x,y in pts]
fang=[float(a) for a in rng.uniform(0,3.14159,len(pts))]

ktext=("Pause this video and the bird vanishes. No, really, try it. "
"Every frame is just random dashes. The ones inside the bird move together, "
"so your brain stitches them into a shape that is not in any single frame. "
"Freeze it, and the shape is gone. Genius brain, or total glitch?")
kdur=vo("kinetic-vo",ktext); print("kinetic vo",kdur)
n=int(kdur*FPS)
fr=f"{D}/frames-kinetic"
for f in range(n):
    t=f/FPS; frac=t/kdur
    img=Image.new("RGB",(W,H),(8,8,18)); dr=ImageDraw.Draw(img)
    freeze = 0.38<frac<0.58
    tt = 0.38*kdur if freeze else t
    r=np.random.default_rng(1000+f if not freeze else 4242)
    coh_x=math.sin(tt*5.0)*16; coh_y=math.cos(tt*5.0)*8
    for (x,y),c,ins,fa in zip(pts,pcol,inside,fang):
        if ins: dx,dy=coh_x,coh_y
        else: dx,dy=r.integers(-14,15),r.integers(-14,15)
        ang=r.uniform(0,math.pi) if not ins else fa
        L=17
        dr.line([x+dx,y+dy,x+dx+L*math.cos(ang),y+dy+L*math.sin(ang)],fill=c,width=7)
    # global-clean overlay: pause icon / check / question only
    if frac<0.38:
        dr.rounded_rectangle([390,70,690,220],40,fill=(255,255,255))
        dr.rectangle([470,105,520,185],fill=(10,10,20)); dr.rectangle([560,105,610,185],fill=(10,10,20))
    elif freeze:
        dr.rounded_rectangle([330,70,750,220],40,fill=(255,70,70))
        dr.text((540,145),"⏸ ?",font=font(90),fill=(255,255,255),anchor="mm")
    else:
        dr.ellipse([440,60,640,260],fill=(255,210,60))
        dr.text((540,165),"?",font=font(130),fill=(10,10,20),anchor="mm")
    img.save(f"{fr}/f{f:05d}.jpg",quality=88)
finish(fr,"kinetic-bird-sample",kdur,"kinetic-vo")
Image.open(f"{fr}/f{int(n*0.2):05d}.jpg").save(f"{D}/kinetic-thumbnail.png")

# ---------- COLOR AFTERIMAGE ----------
def scene(mode):
    # mode: false (inverted saturated) or grey
    img=Image.new("RGB",(W,H),(0,0,0)); dr=ImageDraw.Draw(img)
    if mode=="false":
        sky,ground,sun,house,roof,tree,trunk=(255,140,0),(40,60,255),(0,80,255),(0,255,200),(255,0,180),(255,0,90),(0,255,120)
    else:
        sky,ground,sun,house,roof,tree,trunk=[(v,v,v) for v in (190,120,230,160,90,110,80)]
    dr.rectangle([0,0,W,1250],fill=sky); dr.rectangle([0,1250,W,H],fill=ground)
    dr.ellipse([720,180,980,440],fill=sun)
    dr.rectangle([180,820,620,1300],fill=house)
    dr.polygon([(140,830),(400,560),(660,830)],fill=roof)
    dr.rectangle([340,1040,470,1300],fill=roof)
    dr.rectangle([800,980,870,1320],fill=trunk)
    dr.ellipse([640,620,1030,1010],fill=tree)
    return img
atext=("Stare at the dot. Do not look away. "
"Your color sensors are adapting to these wrong colors right now. "
"Now look at the grey picture. See color that is not there? "
"That is your eyes reporting the opposite. Real magic, or broken brain?")
adur=vo("afterimage-vo",atext); print("after vo",adur)
n=int(adur*FPS); fr=f"{D}/frames-after"
false_img,grey_img=scene("false"),scene("grey")
for f in range(n):
    t=f/FPS; frac=t/adur
    if frac<0.52:
        img=false_img.copy(); dr=ImageDraw.Draw(img)
        dr.ellipse([515,935,565,985],fill=(0,0,0),outline=(255,255,255),width=6)
        remain=max(1,math.ceil((0.52*adur)-t))
        dr.ellipse([440,70,640,270],fill=(255,255,255))
        dr.text((540,175),str(remain),font=font(120),fill=(10,10,20),anchor="mm")
    elif frac<0.78:
        img=grey_img.copy(); dr=ImageDraw.Draw(img)
        dr.ellipse([515,935,565,985],fill=(0,0,0),outline=(255,255,255),width=6)
        dr.text((540,160),"👁 ?",font=font(110),fill=(20,20,20),anchor="mm")
    else:
        img=Image.new("RGB",(W,H),(245,245,245)); dr=ImageDraw.Draw(img)
        half=false_img.resize((W//2,H//2)); dr_img=grey_img.resize((W//2,H//2))
        img.paste(half,(0,420)); img.paste(dr_img,(W//2,420))
        dr.ellipse([390,90,690,390],fill=(255,210,60))
        dr.text((540,245),"?",font=font(170),fill=(10,10,20),anchor="mm")
        for i,c in enumerate([(255,70,70),(70,220,120),(70,140,255)]):
            dr.ellipse([300+i*190,1450,430+i*190,1580],fill=c)
    img.save(f"{fr}/f{f:05d}.jpg",quality=90)
finish(fr,"afterimage-sample",adur,"afterimage-vo")
false_img.save(f"{D}/afterimage-thumbnail.png")
print("done")
