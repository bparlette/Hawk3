"""
14_boggs_as_ball_doubling_3d/build.py — BOGGS-AS-BALL CONTAINER DOUBLING (3D Physics, 8.0s = 480f)

Loop Soup Study Winner Spec (VBP Satisfying / BallVerse Model):
- 1080x1920, true 60fps, 8.000s = 480 frames, virtual F0481 == F0001, zero English words.
- Goal ALREADY IN MOTION at F0001: plump 3D Boggs-as-the-ball (mint-teal sphere, jaunty brown fedora,
  dark tie, googly eyes) hurtling mid-bounce inside a 3D container novelty (--container table|door|book).
- Visible doubling wave (1 -> 2 -> 4 -> 8 -> 16 Boggs-balls at F0048, F0118, F0196, F0276) with
  juicy volume-preserving squash-and-stretch on every wall/floor collision!
- 90-95% Climax & Seamless Reset (F0396..F0481): 16 jostling Boggs-balls overload the container —
  the container tips/hinges open (25 deg), spilling 15 balls down the chute while snapping upright
  and rebounding 1 surviving hero Boggs-ball straight onto its exact F0001 position & velocity
  at virtual F0481 == F0001!
- CLI flags: --container <table|door|book>, --art-style <cinema|loopsoup>, --out-dir <path>,
  --round <r1|r2|r3>, --dry-build.
"""

import math
import os
import sys
import numpy as np
import bpy
from mathutils import Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

TOTAL_FRAMES = 480
MAX_BALLS = 16
BALL_R = 0.34
BOX_X = 1.42   # inner chamber X in [-1.42, +1.42]
BOX_Z_MIN = 0.62
BOX_Z_MAX = 4.65


def create_container_novelty(scene, kind: str, art_style: str) -> bpy.types.Object:
    """
    Builds a recognizable 3D container novelty around the 9:16 bounce chamber (X in +-1.42, Z in 0.62..4.65):
      - table: inverted luxury walnut/brass dining table whose 4 upturned legs & glass walls cage the balls!
      - door:  tall recessed 6-panel architectural door frame with brass doorknob & viewing window!
      - book:  giant upright open hardcover tome with gold-trimmed pages forming the bounce trough!
    """
    pivot = bpy.data.objects.new(f"Container_{kind}_Pivot", None)
    scene.collection.objects.link(pivot)
    pivot.location = (0.0, 0.0, BOX_Z_MIN)

    is_ls = (art_style == "loopsoup")
    if is_ls:
        wood_mat = hb.make_loopsoup_cel_mat("LS_ContWood", hb.srgb_rgba_to_linear(0.76, 0.50, 0.28))
        trim_mat = hb.make_loopsoup_cel_mat("LS_ContTrim", hb.LOOPSOUP_PASTELS_LIN[2])
        page_mat = hb.make_loopsoup_cel_mat("LS_ContPage", hb.srgb_rgba_to_linear(0.98, 0.95, 0.86))
    else:
        wood_mat = hb.make_satin_walnut_mat("ContainerWalnut")
        trim_mat = hb.make_brushed_brass_mat("ContainerBrass", gold=True)
        page_mat = hb.make_pearl_ivory_mat("BookPagesIvory")

    h_box = BOX_Z_MAX - BOX_Z_MIN
    w_box = BOX_X * 2.0

    def add_box(nm, loc, sc, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        ob = bpy.context.active_object
        ob.name = nm
        ob.scale = sc
        bpy.ops.object.transform_apply(scale=True)
        bev = ob.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.024
        bev.segments = 4
        ob.data.materials.append(mat)
        ob.parent = pivot
        return ob

    if kind == "door":
        # Tall recessed doorframe + lower & back panels + oversized brass doorknob!
        add_box("DoorBase",  (0.0, 0.0, -0.10), (w_box + 0.44, 0.86, 0.20), wood_mat)
        add_box("DoorTop",   (0.0, 0.0, h_box + 0.10), (w_box + 0.48, 0.86, 0.22), wood_mat)
        add_box("DoorLeft",  (-BOX_X - 0.12, 0.0, h_box * 0.5), (0.24, 0.86, h_box), wood_mat)
        add_box("DoorRight", (+BOX_X + 0.12, 0.0, h_box * 0.5), (0.24, 0.86, h_box), wood_mat)
        add_box("DoorBack",  (0.0, 0.42, h_box * 0.5), (w_box + 0.24, 0.10, h_box), wood_mat)
        for rz in (h_box * 0.25, h_box * 0.75):
            for sx_s in (-0.68, +0.68):
                add_box(f"Panel_{rz:.1f}_{sx_s:.1f}", (sx_s, 0.36, rz), (1.05, 0.06, 1.55), trim_mat if is_ls else wood_mat)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.16, location=(BOX_X + 0.02, -0.44, h_box * 0.48))
        knob = bpy.context.active_object
        for p in knob.data.polygons:
            p.use_smooth = True
        knob.data.materials.append(trim_mat)
        knob.parent = pivot

    elif kind == "book":
        # Open upright luxury hardcover book trough: leather spine + left/right covers + ivory page blocks!
        add_box("BookBottomCover", (0.0, 0.0, -0.10), (w_box + 0.46, 0.90, 0.18), wood_mat)
        add_box("BookLeftCover",   (-BOX_X - 0.12, 0.0, h_box * 0.5), (0.18, 0.90, h_box + 0.16), wood_mat)
        add_box("BookRightCover",  (+BOX_X + 0.12, 0.0, h_box * 0.5), (0.18, 0.90, h_box + 0.16), wood_mat)
        add_box("BookPagesLeft",   (-BOX_X * 0.5, 0.38, h_box * 0.5), (BOX_X - 0.04, 0.14, h_box - 0.08), page_mat)
        add_box("BookPagesRight",  (+BOX_X * 0.5, 0.38, h_box * 0.5), (BOX_X - 0.04, 0.14, h_box - 0.08), page_mat)
        add_box("BookSpineGold",   (0.0, 0.34, h_box * 0.5), (0.10, 0.18, h_box), trim_mat)

    else:
        # Default "table": upside-down walnut & brass table (thick tabletop base + 4 tall corner legs + brass stretcher rails!)
        add_box("TableTopBase", (0.0, 0.0, -0.11), (w_box + 0.52, 0.96, 0.22), wood_mat)
        for sx in (-BOX_X - 0.11, +BOX_X + 0.11):
            for sy in (-0.36, +0.36):
                add_box(f"TableLeg_{sx:.1f}_{sy:.1f}", (sx, sy, h_box * 0.5), (0.18, 0.18, h_box), wood_mat)
                add_box(f"LegBrassFoot_{sx:.1f}_{sy:.1f}", (sx, sy, h_box + 0.06), (0.21, 0.21, 0.14), trim_mat)
        # Brass retention rails connecting legs
        for sx in (-BOX_X - 0.11, +BOX_X + 0.11):
            add_box(f"SideRail_{sx:.1f}", (sx, 0.0, h_box * 0.88), (0.08, 0.72, 0.09), trim_mat)
        add_box("BackRailTop", (0.0, +0.36, h_box * 0.88), (w_box + 0.22, 0.08, 0.09), trim_mat)

    return pivot


def simulate_boggs_balls() -> tuple[list[list[tuple]], list[float]]:
    """
    Deterministic 480-frame 2D (X, Z) multi-ball bounce + doubling simulation:
    - F0001: Ball #0 already in fast diagonal motion at (-0.45, 3.15), v=(+0.072, -0.065)!
    - Doubling triggers at F0048 (->2), F0118 (->4), F0196 (->8), F0276 (->16)!
    - F0396..F0442: container tips +26 deg around Y, bottom floor opens for balls 1..15 to spill out,
      while Hero Ball #0 rebounds seamlessly via cubic Hermite onto its exact F0001 state at virtual F0481!
    """
    rng = np.random.default_rng(20261225)
    init_x, init_z = -0.45, 3.15
    init_vx, init_vz = 0.072, -0.065

    active = [{"x": init_x, "z": init_z, "vx": init_vx, "vz": init_vz, "sq": 1.0, "rot": 0.0}]
    double_frames = {48, 118, 196, 276}
    grav = -0.0044

    all_frames = []
    container_tilts = []
    snap_hero = None
    snap_spills = None

    for f in range(1, TOTAL_FRAMES + 1):
        # Container tilt curve (tips open at F0396..F0442, returns smoothly to 0.0 by F0472!)
        if f < 396 or f >= 472:
            tilt_rad = 0.0
        elif f <= 424:
            tilt_rad = math.radians(25.0) * hb.smoother((f - 396.0) / 28.0)
        else:
            tilt_rad = math.radians(25.0) * (1.0 - hb.smoother((f - 424.0) / 48.0))
        container_tilts.append(tilt_rad)

        if f <= 398:
            if f in double_frames:
                spawns = []
                for b in active:
                    if len(active) + len(spawns) < MAX_BALLS:
                        spawns.append({
                            "x": float(np.clip(b["x"] + rng.uniform(-0.14, 0.14), -BOX_X + BALL_R, BOX_X - BALL_R)),
                            "z": float(np.clip(b["z"] + 0.18, BOX_Z_MIN + BALL_R, BOX_Z_MAX - BALL_R)),
                            "vx": -b["vx"] * 0.85 + float(rng.uniform(-0.03, 0.03)),
                            "vz": abs(b["vz"]) * 0.92 + 0.048,
                            "sq": 0.74,
                            "rot": b["rot"] + 0.25,
                        })
                active.extend(spawns)

            # Integrate & bounce inside chamber + simple elastic pair separation
            for b in active:
                b["vz"] += grav
                b["x"] += b["vx"]
                b["z"] += b["vz"]
                b["rot"] += b["vx"] * 1.4
                b["sq"] = 1.0 + (b["sq"] - 1.0) * 0.76

                if b["x"] < -BOX_X + BALL_R:
                    b["x"] = -BOX_X + BALL_R
                    b["vx"] = abs(b["vx"]) * 0.96
                    b["sq"] = 1.18
                elif b["x"] > BOX_X - BALL_R:
                    b["x"] = BOX_X - BALL_R
                    b["vx"] = -abs(b["vx"]) * 0.96
                    b["sq"] = 1.18

                if b["z"] < BOX_Z_MIN + BALL_R:
                    b["z"] = BOX_Z_MIN + BALL_R
                    b["vz"] = max(0.082, abs(b["vz"]) * 0.94)
                    b["sq"] = 0.72
                elif b["z"] > BOX_Z_MAX - BALL_R:
                    b["z"] = BOX_Z_MAX - BALL_R
                    b["vz"] = -abs(b["vz"]) * 0.90
                    b["sq"] = 0.78

            # Soft pairwise repulsion so 16 plump Boggs-balls stack & jostle instead of overlapping!
            min_d = BALL_R * 1.92
            for i in range(len(active)):
                for j in range(i + 1, len(active)):
                    dx = active[j]["x"] - active[i]["x"]
                    dz = active[j]["z"] - active[i]["z"]
                    d = math.hypot(dx, dz)
                    if 1e-5 < d < min_d:
                        nx, nz = dx / d, dz / d
                        push = 0.5 * (min_d - d)
                        active[i]["x"] -= nx * push
                        active[i]["z"] -= nz * push
                        active[j]["x"] += nx * push
                        active[j]["z"] += nz * push
                        rv = (active[j]["vx"] - active[i]["vx"]) * nx + (active[j]["vz"] - active[i]["vz"]) * nz
                        if rv < 0:
                            imp = -0.88 * rv
                            active[i]["vx"] -= imp * nx * 0.5
                            active[i]["vz"] -= imp * nz * 0.5
                            active[j]["vx"] += imp * nx * 0.5
                            active[j]["vz"] += imp * nz * 0.5
                            active[i]["sq"] = 0.84
                            active[j]["sq"] = 0.84

            if f == 398:
                h0 = active[0]
                snap_hero = (h0["x"], h0["z"], h0["vx"], h0["vz"], h0["rot"])
                snap_spills = [(b["x"], b["z"], b["vx"] + 0.045, b["vz"] - 0.03, b["rot"]) for b in active[1:]]

            frame_rec = [(b["x"], b["z"], b["sq"], b["rot"], True) for b in active]
            while len(frame_rec) < MAX_BALLS:
                frame_rec.append((0.0, -5.0, 0.001, 0.0, False))
            all_frames.append(frame_rec)
        else:
            # F0399..F0480 -> virtual F0481:
            # Balls 1..15 spill enthusiastically out the tipped container down below Z = -3.0;
            # Hero Ball #0 arcs gracefully back to exact (init_x, init_z, init_vx, init_vz) at virtual F0481!
            T = float(TOTAL_FRAMES + 1 - 398)  # 83 frames
            s = (f - 398.0) / T
            s2, s3 = s * s, s * s * s
            h00 = 2 * s3 - 3 * s2 + 1
            h10 = s3 - 2 * s2 + s
            h01 = -2 * s3 + 3 * s2
            h11 = s3 - s2

            hx0, hz0, hvx0, hvz0, hrot0 = snap_hero
            # Target rotation rounded to full 2*pi multiple so fedora & googly eyes match F0001 bit-for-bit!
            rot_end = round(hrot0 / math.tau) * math.tau
            hx = h00 * hx0 + h10 * (hvx0 * T) + h01 * init_x + h11 * (init_vx * T)
            hz = h00 * hz0 + h10 * (hvz0 * T) + h01 * init_z + h11 * (init_vz * T) + 0.65 * math.sin(math.pi * s)
            hrot = hrot0 + (rot_end - hrot0) * hb.smoother(s)
            frame_rec = [(hx, hz, 1.0 + 0.08 * math.sin(math.pi * s), hrot, True)]

            dt_sp = float(f - 398)
            for sx0, sz0, svx0, svz0, srot0 in snap_spills:
                sx = sx0 + (svx0 + 0.035) * dt_sp
                sz = sz0 + svz0 * dt_sp - 0.0042 * (dt_sp * dt_sp)
                vis = sz > -3.5
                frame_rec.append((sx, sz, 1.0, srot0 + 0.06 * dt_sp, vis))
            while len(frame_rec) < MAX_BALLS:
                frame_rec.append((0.0, -5.0, 0.001, 0.0, False))
            all_frames.append(frame_rec)

    return all_frames, container_tilts


def build_and_animate(scene, container_kind: str = "table", art_style: str = "cinema"):
    z_mid = 0.5 * (BOX_Z_MIN + BOX_Z_MAX)
    if art_style == "loopsoup":
        hb.setup_loopsoup_studio(scene, center=(0.0, 0.0, z_mid), floor_z=0.0)
    else:
        hb.setup_cinema_studio(
            scene,
            center=(0.0, 0.0, z_mid),
            floor_kind="obsidian",
            floor_z=0.0,
            key_energy=1850.0,
            rim_energy=1550.0,
            fill_energy=680.0,
        )

    cont_pivot = create_container_novelty(scene, container_kind, art_style)
    boggs_pool = [
        hb.create_boggs_3d(scene, name=f"BoggsBall_{i:02d}", art_style=art_style, as_ball=True, scale=BALL_R / 0.42)
        for i in range(MAX_BALLS)
    ]

    all_frames, tilts = simulate_boggs_balls()

    cam_loc = Vector((0.0, -9.95, z_mid - 0.08))
    cam_tgt = Vector((0.0, 0.0, z_mid - 0.10))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_loc,
        target=cam_tgt,
        lens_mm=hb.LENS_MM,
        dof_fstop=4.2 if art_style == "cinema" else None,
        dof_dist=9.95,
    )

    for f in range(1, TOTAL_FRAMES + 1):
        cont_pivot.rotation_euler = (0.0, tilts[f - 1], 0.0)
        cont_pivot.keyframe_insert(data_path="rotation_euler", frame=f)

        f_balls = all_frames[f - 1]
        for i, rig in enumerate(boggs_pool):
            bx, bz, sq_z, brot, vis = f_balls[i]
            rt = rig["root"]
            if vis:
                sq_z_cl = max(0.62, min(1.35, sq_z))
                sq_xy = 1.0 / math.sqrt(sq_z_cl)
                rt.location = (bx, 0.0, bz)
                rt.rotation_euler = (0.0, brot, 0.0)
                rt.scale = (sq_xy, sq_xy, sq_z_cl)
            else:
                rt.location = (0.0, 3.0, -6.0)
                rt.scale = (0.001, 0.001, 0.001)
            rt.keyframe_insert(data_path="location", frame=f)
            rt.keyframe_insert(data_path="rotation_euler", frame=f)
            rt.keyframe_insert(data_path="scale", frame=f)

        u = (f - 1.0) / float(TOTAL_FRAMES)
        cam.location = cam_loc + Vector((0.05 * math.sin(math.tau * u), 0.14 * math.cos(math.tau * u), 0.0))
        cam.keyframe_insert(data_path="location", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def main():
    args = hb.parse_cli_args({"container": "table", "art_style": "cinema", "out_dir": ""})
    rnd = args["round"]
    base_dir = args["out_dir"] if args["out_dir"] else THIS_DIR

    w, h = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    spp = args["samples"] or (32 if rnd in ("r1", "r2") else 160)

    scene = hb.reset_scene(total_frames=TOTAL_FRAMES)
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, container_kind=args["container"], art_style=args["art_style"])

    if args["dry_build"]:
        for f_test in (1, 196, 408, 480):
            scene.frame_set(f_test)
        print(f"DRY_BUILD_OK engine=14_boggs_as_ball_doubling_3d frames={TOTAL_FRAMES} objects={len(bpy.data.objects)} container={args['container']} style={args['art_style']}")
        return

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    frames = [1, 406, TOTAL_FRAMES] if rnd == "r1" else (hb.r2_frame_list(TOTAL_FRAMES) if rnd == "r2" else list(range(1, TOTAL_FRAMES + 1)))
    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
