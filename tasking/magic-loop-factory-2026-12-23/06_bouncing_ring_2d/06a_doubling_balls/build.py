#!/usr/bin/env python3
"""06a_doubling_balls — Loop Soup early 2D, one-at-a-time trial.
Deterministic elastic physics (ellipse arena), exponential splitting 2->256,
held packed beat, bloom-wipe seam into opening. Uses checked-in synth_audio.py
and seam_check.py from Hawk3 magic-loop-factory. harness_2d.py needs cairo+cv2
(not present on this VM; pip install stalled) so glow/grain/trail are
reimplemented with PIL/numpy here — see NEON_NOTES.md. No shared harness edited.
"""
import math, sys, json, time
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent
FACTORY = Path.home()/"workspace/git/Hawk3/tasking/magic-loop-factory-2026-12-23"
sys.path.insert(0, str(FACTORY))
from synth_audio import render_collision_audio  # noqa

W,H,FPS,NFR = 360,640,60,360  # render third-res under load, upscale to 1080x1920
S=1/3
CX,CY,RX,RY = 540.0,960.0,452.0,812.0  # sim coords in 1080 space; draw scales 0.5
rng = np.random.default_rng(60601)
AMBER=(255,148,38); CYAN=(64,224,255); PINK=(255,96,160)

def target_count(f):
    # piecewise exponential ramp, hold at beat, final pack
    pts=[(1,2),(40,4),(78,8),(112,16),(146,32),(180,64),(214,128),(248,192),(275,224),(297,224),(306,256),(360,256)]
    for (f0,n0),(f1,n1) in zip(pts,pts[1:]):
        if f<=f1:
            u=(f-f0)/max(1,f1-f0)
            return n0*(n1/n0)**u
    return 256.0

def radius_for(n):
    return 28.0*(256.0/max(2.0,n))**0.30

class Ball:
    __slots__=("x","y","vx","vy","col","cool","born")
    def __init__(s,x,y,vx,vy,col,cool=0,born=1):
        s.x,s.y,s.vx,s.vy,s.col,s.cool,s.born=x,y,vx,vy,col,cool,born

def simulate():
    balls=[Ball(CX-200,CY-380,280,160,AMBER),Ball(CX+215,CY-240,-320,60,CYAN)]
    frames=[]; events=[]; sparks=[]; pulses=[]
    # opening state snapshot for seam lead-in (frames 329-360 approach frame1)
    for f in range(1,307):
        n_t=target_count(f); r=radius_for(n_t)
        # split to meet quota (impact-flagged balls preferred)
        quota=int(round(n_t))
        guard=0
        while len(balls)<quota and guard<40:
            guard+=1
            cand=[b for b in balls if b.cool<=0]
            if not cand: break
            b=max(cand,key=lambda b:b.vx*b.vx+b.vy*b.vy)
            balls.remove(b)
            sp=math.hypot(b.vx,b.vy)+1e-6
            px,py=-b.vy/sp,b.vx/sp
            kick=190.0
            for sgn,col in ((1,b.col),(-1,CYAN if b.col==AMBER else AMBER)):
                balls.append(Ball(b.x+px*sgn*r*0.55,b.y+py*sgn*r*0.55,
                    b.vx+px*sgn*kick,b.vy+py*sgn*kick-60,col,cool=27,born=f))  # 0.45s cooldown
            sparks.append([b.x,b.y,f,b.col])
            if len(events)<90 and (f%2==0 or len(balls)<40):
                events.append({"frame":f,"step_frac":(math.log2(max(2,len(balls)))-1)/7.0,
                    "kind":"kalimba_pop","amp":0.35+0.45*min(1,len(balls)/200),
                    "pan":max(-0.7,min(0.7,(b.x-CX)/600))})
        # physics substeps
        dt=1.0/FPS/4
        for _ in range(4):
            for b in balls:
                b.vy+=980*dt
                b.vx*=0.9995; b.vy*=0.9995
                sp=math.hypot(b.vx,b.vy)
                if sp>1500: b.vx*=1500/sp; b.vy*=1500/sp
                b.x+=b.vx*dt; b.y+=b.vy*dt
            # ellipse wall
            for b in balls:
                dx,dy=(b.x-CX)/(RX-r),(b.y-CY)/(RY-r)
                d=dx*dx+dy*dy
                if d>1.0:
                    s=1.0/math.sqrt(d); b.x=CX+dx*s*(RX-r); b.y=CY+dy*s*(RY-r)
                    nx,ny=dx/((RX-r)),dy/((RY-r)); nl=math.hypot(nx,ny); nx/=nl; ny/=nl
                    vn=b.vx*nx+b.vy*ny
                    if vn>0:
                        b.vx-=1.92*vn*nx; b.vy-=1.92*vn*ny
                        if vn>520 and f%3==0: pulses.append([f,b.col])
            # ball-ball via grid
            cell=max(24.0,2*r); grid={}
            for i,b in enumerate(balls):
                grid.setdefault((int(b.x//cell),int(b.y//cell)),[]).append(i)
            for (gx,gy),idxs in grid.items():
                neigh=[]
                for ax in (-1,0,1):
                    for ay in (-1,0,1): neigh+=grid.get((gx+ax,gy+ay),[])
                for i in idxs:
                    a=balls[i]
                    for j in neigh:
                        if j<=i: continue
                        b=balls[j]; dx,dy=b.x-a.x,b.y-a.y; d2=dx*dx+dy*dy; md=2*r
                        if d2<md*md and d2>1e-6:
                            d=math.sqrt(d2); nx,ny=dx/d,dy/d; push=(md-d)/2
                            a.x-=nx*push; a.y-=ny*push; b.x+=nx*push; b.y+=ny*push
                            rvx,rvy=b.vx-a.vx,b.vy-a.vy; vn=rvx*nx+rvy*ny
                            if vn<0:
                                imp=-vn*0.96
                                a.vx-=imp*nx; a.vy-=imp*ny; b.vx+=imp*nx; b.vy+=imp*ny
        for b in balls: b.cool=max(0,b.cool-1)
        frames.append([(b.x,b.y,b.col) for b in balls])
        if f%60==0: print(f"sim f{f} balls={len(balls)} r={r:.1f}",flush=True)
    return frames,events,sparks,pulses

# ---------- rendering ----------
def bg_image():
    yy=np.linspace(0,1,H,dtype=np.float32)[:,None]
    top=np.array([8,10,22],np.float32); bot=np.array([20,10,28],np.float32)
    arr=np.repeat((top*(1-yy)+bot*yy)[:,None,:],W,axis=1)
    # radial glow behind arena
    y,x=np.mgrid[0:H,0:W].astype(np.float32)
    d=((x-W/2)/207)**2+((y-H/2)/327)**2
    arr+= (np.exp(-d*1.6)*26)[:,:,None]*np.array([0.5,0.55,1.0],np.float32)
    return Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
BG=bg_image()
GRAIN=[np.random.default_rng(9000+i).normal(0,2.6,(H,W,1)).astype(np.float32) for i in range(8)]

def draw_scene(ball_list,r,frame,pulse=0.0,scale=1.0,alpha=1.0,sparks=()):
    img=BG.copy(); glow=Image.new("RGB",(W,H),(0,0,0))
    d=ImageDraw.Draw(img,"RGBA"); g=ImageDraw.Draw(glow)
    def T(x,y): return (W/2+(x-CX)*scale*S, H/2+(y-CY)*scale*S)
    x0,y0=T(CX-RX,CY-RY); x1,y1=T(CX+RX,CY+RY)
    d.ellipse([x0,y0,x1,y1],fill=(10,14,30,255))
    for wdt,col,a in [(26,(70,120,255),36),(10,(120,190,255),90),(4,(210,240,255),220)]:
        d.ellipse([x0,y0,x1,y1],outline=col+(int(a*alpha),),width=max(1,int(wdt*scale)))
    if pulse>0:
        d.ellipse([x0,y0,x1,y1],outline=(255,200,120,int(160*pulse*alpha)),width=14)
    rr=r*scale*S
    for (x,y,col) in ball_list:
        bx,by=T(x,y)
        g.ellipse([bx-rr*1.5,by-rr*1.5,bx+rr*1.5,by+rr*1.5],fill=tuple(int(c*0.55) for c in col))
    for (x,y,col) in ball_list:
        bx,by=T(x,y)
        d.ellipse([bx-rr,by-rr,bx+rr,by+rr],fill=col+(int(255*alpha),))
        d.ellipse([bx-rr*0.72,by-rr*0.72,bx+rr*0.25,by+rr*0.1],fill=(255,255,255,int(150*alpha)))
        d.ellipse([bx-rr,by-rr,bx+rr,by+rr],outline=(255,255,255,int(110*alpha)),width=max(1,int(2*scale)))
    for (x,y,age,col) in sparks:
        if age>14: continue
        bx,by=T(x,y); rad=(age*7+8)*scale*S; a=int(200*(1-age/14)*alpha)
        d.ellipse([bx-rad,by-rad,bx+rad,by+rad],outline=col+(a,),width=3)
    glow=glow.resize((W//2,H//2)).filter(ImageFilter.GaussianBlur(5)).resize((W,H))
    arr=np.asarray(img).astype(np.float32)+np.asarray(glow).astype(np.float32)*0.85
    return np.clip(arr,0,255)

def main():
    t0=time.time()
    frames,events,sparks,pulses=simulate()
    print("counts",[len(frames[i]) for i in (0,59,119,179,239,274,296,305)],flush=True)
    out=ROOT/"frames"; out.mkdir(exist_ok=True)
    pulse_at={}
    for f,col in pulses: pulse_at[f]=1.0
    spark_by={}
    for x,y,f,col in sparks:
        for age in range(15): spark_by.setdefault(f+age,[]).append((x,y,age,col))
    prev=None
    opening=frames[0]; r_open=radius_for(2)
    for f in range(1,NFR+1):
        if f<=306:
            bl=frames[f-1]; r=radius_for(target_count(f))
            # zoom-in begins 306 handled below; slight push-in 290-306
            scale=1.0+0.06*max(0,(f-290))/16 if f>290 else 1.0
            arr=draw_scene(bl,r,f,pulse=pulse_at.get(f,0),scale=scale,sparks=spark_by.get(f,()))
        elif f<=328:
            # bloom wipe: packed scene scales up, white-amber bloom fills frame
            u=(f-306)/22.0; ease=u*u*(3-2*u)
            bl=frames[305]; r=radius_for(256)
            arr=draw_scene(bl,r,f,scale=1.06+2.6*ease)
            bloom=np.zeros((H,W,3),np.float32)
            y,x=np.mgrid[0:H,0:W].astype(np.float32)
            d=np.sqrt(((x-W/2)/187)**2+((y-H/2)/300)**2)
            bloom[:]=np.clip(1.25-d,0,1)[:,:,None]**1.5*np.array([255,214,150],np.float32)
            arr=np.clip(arr*(1-ease*0.85)+bloom*(ease**1.4),0,255)
        else:
            # lead-in to frame1: opening orbs approach frame1 positions from above,
            # arena scale settles 1.03 -> 1.0017 at f360 (virtual f361 == f1)
            u=(f-328)/33.0  # f361 -> u=1
            ease=u
            bl=[]
            for (x,y,col) in opening:
                bl.append((x-30*(1-ease), y-150*(1-ease), col))
            arr=draw_scene(bl,r_open,f,scale=1.0+0.03*(1-ease))
            if f<=336:  # bloom clearing
                k=(336-f)/8.0
                y,x=np.mgrid[0:H,0:W].astype(np.float32)
                d=np.sqrt(((x-W/2)/187)**2+((y-H/2)/300)**2)
                bloom=np.clip(1.25-d,0,1)[:,:,None]**1.5*np.array([255,214,150],np.float32)
                arr=np.clip(arr*(1-k*0.8)+bloom*k*0.9,0,255)
        gr=GRAIN[f%8]
        Image.fromarray(np.clip(arr+gr,0,255).astype(np.uint8)).save(out/f"frame_{f:04d}.png",compress_level=1)
        if f%60==0: print(f"render f{f} {time.time()-t0:.0f}s",flush=True)
    # audio: split chimes + beat ticks + wipe whoosh-ish tick train
    ev=events[:]
    for i,f in enumerate(range(275,298,6)):
        ev.append({"frame":f,"step_frac":0.86+i*0.03,"kind":"soft_tick","amp":0.4,"pan":0})
    ev.append({"frame":322,"step_frac":0.97,"kind":"air_whoosh","amp":0.55,"pan":0,"dur_s":0.5})
    ev.append({"frame":352,"step_frac":0.02,"kind":"kalimba_pop","amp":0.4,"pan":-0.2})
    info=render_collision_audio(ev,ROOT/"audio.wav",style="kalimba_pop",seed=606)
    (ROOT/"audio_info.json").write_text(json.dumps(info,indent=2))
    print("audio",info); print(f"DONE {time.time()-t0:.0f}s")

if __name__=="__main__":
    main()
