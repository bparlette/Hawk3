"""
01_domino_droste/build.py — Attached-Picture Domino Droste (1080x1920 @ 60fps, 360f).
Thin module importing shared loop_harness.py. 2-Pass Linear EXR Droste lock.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

FACTORY_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOOP_DIR = os.path.dirname(os.path.abspath(__file__))
if FACTORY_DIR not in sys.path:
    sys.path.insert(0, FACTORY_DIR)

import loop_harness as H

W, HD, T = 1.08, 1.92, 0.24  # Exact 9:16 face ratio!
BEVEL = 0.022
W_IN = W - 2.0 * BEVEL                    # 1.036 exact flat width after bevel
H_IN = W_IN * (16.0 / 9.0)                # 1.84178 exact 9:16 inner height (zero bevel edge visible!)
Z_IN_BASE = (HD - H_IN) * 0.5             # Centered vertically on flat back face
D_LOCK = H_IN * (H.LENS_MM / H.SENSOR_H_MM)  # Pixel-exact 1:1 9:16 Droste lock!
XS = [0.0, 0.78, 1.56, 2.34, 3.12, 3.90, 4.68, 5.59]  # Gap before #8 is 0.91 (+16%!)
SLIDE_8 = 0.92  # Natural low-friction marble slide as #8 slams flat so #7 never occludes back face!

# Camera pose at Frame 1: 3/4 down-the-barrel portrait view — all 5 standing (#4..#8) countable & #8 prominent!
CAM1_LOC = Vector((10.35, -3.55, 4.35))
CAM1_TGT = Vector((3.85, -0.05, 0.82))
CAM_END_LOC = Vector((XS[7] + SLIDE_8 + HD * 0.5, 0.0, T + D_LOCK))


def clamp(v, lo=0.0, hi=1.0):
    return lo if v < lo else (hi if v > hi else v)


def smooth(t):
    x = clamp(t)
    return x * x * (3.0 - 2.0 * x)


def make_beveled_domino(name, x_pos, body_mat, droste_mat=None):
    """Create beveled domino with local pivot at bottom-front edge (0,0,0)."""
    mesh = bpy.data.meshes.new(name + "_Mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = Vector((x_pos, 0.0, 0.0))

    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    # Scale to (T, W, HD) and shift so front face is x=0, bottom is z=0, centered in Y
    for v in bm.verts:
        v.co.x = (v.co.x - 0.5) * T
        v.co.y = v.co.y * W
        v.co.z = (v.co.z + 0.5) * HD

    # Luxury bevels (zero sharp 90-deg CG edges)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=BEVEL, segments=3, affect="EDGES", clamp_overlap=True)
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    obj.data.materials.append(body_mat)
    if droste_mat is not None:
        obj.data.materials.append(droste_mat)

    for f in bm.faces:
        f.smooth = True
        # Back face (normal ~ -X) receives exact upright 9:16 UV mapping over inner flat bounds!
        if droste_mat is not None and f.normal.x < -0.92 and abs(f.calc_center_median().x + T) < 0.015:
            f.material_index = 1
            for loop in f.loops:
                co = loop.vert.co
                u = (W_IN * 0.5 - co.y) / W_IN
                v = (co.z - Z_IN_BASE) / H_IN
                loop[uv_layer].uv = (u, v)
        else:
            f.material_index = 0

    bm.to_mesh(mesh)
    bm.free()
    return obj


def domino_angle_deg(idx, frame):
    """Exact planted +Y fall angles (deg): #1-#2 down, #3 mid-fall 34deg at F1, #8 27f hesitation."""
    if idx == 0:
        return 86.0
    if idx == 1:
        return 76.0
    if idx == 2:
        # F1 = 34 deg -> settles at 72 deg
        return 34.0 + 38.0 * smooth((frame - 1) / 36.0)
    if idx in (3, 4, 5):
        starts = {3: 18, 4: 46, 5: 70}
        s = starts[idx]
        if frame < s:
            return 0.0
        t = clamp((frame - s) / 48.0)
        return 72.0 * (t ** 1.35)
    if idx == 6:
        # Domino #7 tips at F91, kisses #8 cleanly at 33 deg at F140 (zero clipping during F152-F179!),
        # then follows through to 60 deg as #8 falls & slides clear!
        if frame < 91:
            return 0.0
        if frame < 140:
            t = (frame - 91) / 49.0
            return 33.0 * (t ** 1.35)
        if frame <= 179:
            return 33.0 + 3.0 * ((frame - 140) / 39.0)
        return 36.0 + 24.0 * smooth((frame - 179) / 42.0)
    # Domino #8 (idx == 7): struck at F140, tips to 16 deg at F152, creeps 16->19 deg for 27f (F152-F179),
    # then slams flat (90 deg) at F220 with crisp 1.2 deg bounce!
    if frame < 140:
        return 0.0
    if frame < 152:
        return 16.0 * smooth((frame - 140) / 12.0)
    if frame <= 179:
        # 27-frame (0.45s) nail-biting 90-95% hesitation creep!
        return 16.0 + 3.0 * ((frame - 152) / 27.0)
    if frame <= 220:
        t = (frame - 179) / 41.0
        return 19.0 + 71.0 * (t ** 2.35)
    if frame <= 238:
        t = (frame - 220) / 18.0
        return 90.0 - 1.2 * math.sin(t * math.pi)
    return 90.0


def build_scene(exr_path=None):
    scene = H.reset_scene()
    H.setup_luxury_studio(scene, floor_z=0.0)
    ivory = H.make_pearl_ivory_mat()
    droste_mat, droste_mix = (H.make_droste_face_mat(exr_path) if exr_path else (None, None))

    dominoes = []
    for i, xp in enumerate(XS):
        d = make_beveled_domino(f"Domino_{i+1}", xp, ivory, droste_mat if i == 7 else None)
        dominoes.append(d)

    # Subtle brushed-brass inlay rail along obsidian floor to guide the eye
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(3.0, 0.0, 0.002))
    rail = bpy.context.active_object
    rail.scale = (8.8, 0.035, 0.004)
    rail.data.materials.append(H.make_brass_mat())

    cam = H.setup_portrait_camera(scene, location=CAM1_LOC, target=CAM1_TGT, dof_fstop=2.8, dof_dist=6.2)
    q_start = (CAM1_TGT - CAM1_LOC).to_track_quat("-Z", "Y")
    q_end = Euler((0.0, 0.0, -math.pi * 0.5), "XYZ").to_quaternion()

    # Animate all 360 frames + virtual Frame 361 (Velocity > Pixels law!)
    for f in range(1, H.TOTAL_FRAMES + 2):
        for i, d in enumerate(dominoes):
            d.rotation_euler = Euler((0.0, math.radians(domino_angle_deg(i, f)), 0.0), "XYZ")
            d.keyframe_insert(data_path="rotation_euler", frame=f)
            if i == 7:
                # Smooth realistic marble glide as #8 slams flat so #7 never overlaps back face
                s8 = SLIDE_8 * smooth((f - 179.0) / 46.0)
                d.location = Vector((XS[7] + s8, 0.0, 0.0))
                d.keyframe_insert(data_path="location", frame=f)

        # Camera dive F221..F361: tracks #8 dead-center while rolling -90 deg, aligns XY+rot cleanly
        # by F354 so final frames F354..F361 dive pure -Z straight into exact 1:1 Frame-1 lock!
        if f <= 220:
            # Subtle alive breathing drift so frames 1..220 never stall
            drift = math.sin((f - 1) / 220.0 * math.pi) * 0.14
            cam.location = CAM1_LOC + Vector((-drift, drift * 0.4, -drift * 0.2))
            cam.rotation_euler = q_start.to_euler()
            cam.data.dof.focus_distance = (CAM1_TGT - cam.location).length
        else:
            u = (f - 220) / (361.0 - 220.0)
            # Non-zero end velocity curve for Z dive, while XY & rotation lock cleanly by F354
            w_z = 0.25 * u + 0.75 * (u ** 1.45)
            w_xy = smooth(clamp((f - 220.0) / 132.0))
            w_rot = smooth(clamp((f - 220.0) / 134.0))
            # Arc smoothly over #8's center so #8 stays centered throughout the entire dive
            cx = CAM1_LOC.x + (CAM_END_LOC.x - CAM1_LOC.x) * w_xy
            cy = CAM1_LOC.y + (CAM_END_LOC.y - CAM1_LOC.y) * w_xy
            cz_arc = math.sin(w_z * math.pi) * 1.65  # Graceful overhead swoop height
            cz = CAM1_LOC.z + (CAM_END_LOC.z - CAM1_LOC.z) * w_z + cz_arc * (1.0 - w_z)
            # Final 12 frames: pure smooth non-zero -Z glide right into D_LOCK at virtual F361
            if f >= 352:
                u_fin = (f - 352.0) / (361.0 - 352.0)
                cx = CAM_END_LOC.x
                cy = CAM_END_LOC.y
                cz = (T + D_LOCK) + (1.0 - u_fin) * 0.09
            cam.location = Vector((cx, cy, cz))
            cam.rotation_euler = q_start.slerp(q_end, w_rot).to_euler()
            cam.data.dof.focus_distance = (Vector((XS[7] + SLIDE_8 + HD * 0.5, 0.0, T)) - cam.location).length
            # Crisp focus at lock so Droste EXR is tack-sharp!
            cam.data.dof.aperture_fstop = 2.8 + 13.2 * smooth((f - 300) / 50.0)

        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)
        cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)

        if droste_mix is not None:
            # Crossfade glossy PBR -> pure Linear Emission (1.0) over F330-F360 for bit-exact AgX match!
            fac = smooth((f - 330.0) / 30.0)
            droste_mix.inputs["Fac"].default_value = fac
            droste_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

    return scene


def main():
    args = H.parse_cli_args()
    rnd = args["round"]
    exr_path = os.path.join(LOOP_DIR, "pass1_frame0001.exr")

    if rnd == "r1":
        w, h, samp = 540, 960, args["samples"] or 16
        # Pass 1: Frame 1 Linear EXR
        sc = build_scene(exr_path=None)
        H.configure_cycles_metal(sc, w, h, samp, exr=True)
        sc.frame_set(1)
        sc.render.filepath = exr_path
        bpy.ops.render.render(write_still=True)
        # Pass 2: 3 stills only (F0001, F_beat=165, F0360)
        sc2 = build_scene(exr_path=exr_path)
        H.configure_cycles_metal(sc2, w, h, samp, exr=False)
        H.render_frames(sc2, [1, 165, 360], os.path.join(LOOP_DIR, "frames_r1"))

    elif rnd == "r2":
        w, h, samp = 540, 960, args["samples"] or 16
        sc = build_scene(exr_path=None)
        H.configure_cycles_metal(sc, w, h, samp, exr=True)
        sc.frame_set(1)
        sc.render.filepath = exr_path
        bpy.ops.render.render(write_still=True)
        sc2 = build_scene(exr_path=exr_path)
        H.configure_cycles_metal(sc2, w, h, samp, exr=False)
        cs_frames = [int(round(1 + i * (359 / 19))) for i in range(20)]
        seam_frames = list(range(351, 361)) + list(range(1, 11))
        frames = sorted(set(cs_frames + seam_frames))
        H.render_frames(sc2, frames, os.path.join(LOOP_DIR, "frames_r2"))

    elif rnd == "r3":
        w, h, samp = 1080, 1920, args["samples"] or 32
        sc = build_scene(exr_path=None)
        H.configure_cycles_metal(sc, w, h, samp, exr=True)
        sc.frame_set(1)
        sc.render.filepath = exr_path
        bpy.ops.render.render(write_still=True)
        sc2 = build_scene(exr_path=exr_path)
        H.configure_cycles_metal(sc2, w, h, samp, exr=False)
        H.render_frames(sc2, list(range(1, H.TOTAL_FRAMES + 1)), os.path.join(LOOP_DIR, "frames_r3"))


if __name__ == "__main__":
    main()
