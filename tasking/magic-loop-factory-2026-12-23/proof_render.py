"""Low-res CPU proof driver (NOT master settings). Usage inside Blender:
blender -b --factory-startup --python proof_render.py -- --build 03_rotation_flip_3d/build.py \
  --frames r2 --width 270 --height 480 --samples 8 [--theme holiday] [--face-dir DIR] [--out-dir DIR]
Replicates each build's main() two-pass EXR flow for 01/02, single-pass for 03/04/05a.
Master 160spp/OIDN settings in build.py/harness are untouched; this only lowers proof res/spp.
"""
import importlib.util, os, sys, time
import bpy

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import harness_blender as hb

argv = sys.argv[sys.argv.index("--") + 1:]
args = {}
i = 0
while i < len(argv):
    if argv[i].startswith("--") and i + 1 < len(argv):
        args[argv[i][2:].replace("-", "_")] = argv[i + 1]; i += 2
    else:
        i += 1

build_path = os.path.join(ROOT, args["build"])
spec = importlib.util.spec_from_file_location("proof_build", build_path)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)

w, h, spp = int(args.get("width", 270)), int(args.get("height", 480)), int(args.get("samples", 8))
base = args.get("out_dir") or os.path.dirname(build_path)
out_dir = os.path.join(base, "_frames_r2")
os.makedirs(out_dir, exist_ok=True)
frames_arg = args.get("frames", "r2")
frames = hb.r2_frame_list() if frames_arg == "r2" else [int(x) for x in frames_arg.split(",")]
extra = {}
if "theme" in args: extra["theme"] = args["theme"]
if "face_dir" in args: extra["face_dir"] = args["face_dir"]
caustics = "02_" in args["build"] or "03_" in args["build"]
two_pass = "01_" in args["build"] or "02_" in args["build"]

t0 = time.time()
exr_path = os.path.join(out_dir, "pass1_frame0001.exr")
if two_pass:
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=True, motion_blur=True, shutter=0.35, caustics=caustics)
    mod.build_and_animate(scene, exr_path=None, **extra)
    scene.frame_set(1); scene.render.filepath = exr_path
    bpy.ops.render.render(write_still=True)
    print(f"PASS1 done {time.time()-t0:.1f}s", flush=True)
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35, caustics=caustics)
    mod.build_and_animate(scene, exr_path=exr_path, **extra)
else:
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35, caustics=caustics)
    mod.build_and_animate(scene, **extra)
if args.get("denoise") == "0":
    scene.cycles.use_denoising = False
print(f"BUILD done {time.time()-t0:.1f}s frames={frames}", flush=True)
for f in frames:
    tf = time.time()
    scene.render.use_motion_blur = (f < 345) and args.get("motion_blur", "1") != "0"
    scene.frame_set(int(f))
    scene.render.filepath = os.path.join(out_dir, f"frame_{int(f):04d}.png")
    bpy.ops.render.render(write_still=True)
    print(f"FRAME {f} {time.time()-tf:.1f}s elapsed={time.time()-t0:.1f}s", flush=True)
print(f"DONE_PROOF frames={len(frames)} dir={out_dir} total={time.time()-t0:.1f}s")
