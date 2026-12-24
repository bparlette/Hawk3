"""
01_domino_droste_3d/build.py — THE CROWN-JEWEL 2-PASS DROSTE DOMINO (3D, Cycles Metal)

Spec:
- 8 beveled pearl-ivory dominoes (W=1.08, H=1.92, T=0.24, >=4 bevel segments) with subsurface
  warmth, inlaid brushed-gold center bar, and recessed obsidian pips on veined obsidian marble.
- Bottom-front pivot (0,0,0) on Z=0; 65mm f/2.8 shallow DoF racking focus onto Domino #8.
- CLI flags ready for Neon's variants:
    --face-dir <path>   Maps custom images onto front faces of dominoes #1-#7
    --theme <ivory|holiday>  ivory (default) or holiday (crimson/emerald lacquer + gold pips)
- F0001: #1-#2 already down, #3 mid-fall (34 deg), #4-#8 standing crisp (5->4->3->2->1 countable).
- 90-95% Hesitation Beat (F0152-F0179, 27f): +16% wider final gap (0.91 vs 0.78), #8 tips
  16 deg -> 19 deg for 0.45s while subtle golden dust motes catch the 3000K key light,
  before slamming flat (90 deg) at F0220 with a 1.2 deg micro-bounce.
- 2-Pass 32-bit float Linear OpenEXR Droste Lock: Pass 1 renders F0001 to pass1_frame0001.exr,
  mapped onto #8's inner flat back face, crossfaded PBR -> pure Emission(1.0) over F0330-F0360,
  while camera rolls -90 deg Z and dives with non-zero end velocity (0.25*u + 0.75*u^1.45)
  to exact d_lock at virtual F0361.
"""

import glob
import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler, Quaternion

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

# Domino geometry constants (exact 9:16 silhouette)
W = 1.08
HD = 1.92
T = 0.24
BEVEL = 0.022
# Inner flat back-face rectangle (strictly inside 45-deg bevels, exact 9:16 aspect)
W_IN = W - 2.0 * BEVEL
H_IN = W_IN * (16.0 / 9.0)
Z_IN_BASE = (HD - H_IN) * 0.5
D_LOCK = hb.camera_lock_distance(H_IN)

X_POS = [0.00, 0.78, 1.56, 2.34, 3.12, 3.90, 4.68, 5.59]  # +16% wider gap before #8 (0.91 vs 0.78)
SLIDE_8 = 0.92  # realistic momentum glide on polished marble after slam so #7 clears #8

PIP_LAYOUTS = [
    (6, 5), (5, 4), (5, 3), (4, 3),
    (6, 4), (5, 2), (6, 3), (6, 6),
]

PIP_COORDS_2D = {
    1: [(0.0, 0.0)],
    2: [(-0.24, -0.24), (0.24, 0.24)],
    3: [(-0.25, -0.25), (0.0, 0.0), (0.25, 0.25)],
    4: [(-0.24, -0.24), (0.24, -0.24), (-0.24, 0.24), (0.24, 0.24)],
    5: [(-0.25, -0.25), (0.25, -0.25), (0.0, 0.0), (-0.25, 0.25), (0.25, 0.25)],
    6: [(-0.24, -0.27), (0.24, -0.27), (-0.24, 0.0), (0.24, 0.0), (-0.24, 0.27), (0.24, 0.27)],
}


def make_recessed_pip_mat(gold: bool = False):
    if gold:
        return hb.make_brushed_brass_mat("GoldPipMat", gold=True)
    mat = bpy.data.materials.new("ObsidianPipMat")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.012, 0.014, 0.020, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.9
        bsdf.inputs["Coat Roughness"].default_value = 0.03
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def create_luxury_domino(
    idx: int,
    body_mat,
    bar_mat,
    pip_mat,
    back_mat=None,
    front_img_mat=None,
):
    """
    Creates beveled domino with origin at bottom-front edge (0, 0, 0):
    x in [-T, 0], y in [-W/2, +W/2], z in [0, HD].
    Front face (x = 0) gets inlaid brushed-gold divider bar & recessed pips (or custom image).
    Back face (x = -T) on Domino #8 gets exact inner-flat Droste EXR UV mapping.
    """
    mesh = bpy.data.meshes.new(f"DominoMesh_{idx+1}")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = (v.co.x - 0.5) * T
        v.co.y = v.co.y * W
        v.co.z = (v.co.z + 0.5) * HD

    # 5-segment luxury bevel (>= 4 segments required)
    bmesh.ops.bevel(
        bm,
        geom=list(bm.edges),
        offset=BEVEL,
        segments=5,
        profile=0.5,
        affect="EDGES",
    )
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for f in bm.faces:
        # Flat back face (-X) -> Droste EXR on #8
        if back_mat is not None and f.normal.x < -0.999:
            f.material_index = 1
            for loop in f.loops:
                co = loop.vert.co
                u = (W_IN * 0.5 - co.y) / W_IN
                v = (co.z - Z_IN_BASE) / H_IN
                loop[uv_layer].uv = (u, v)
        # Flat front face (+X) -> optional custom image on #1-#7
        elif front_img_mat is not None and f.normal.x > 0.999:
            f.material_index = 2
            for loop in f.loops:
                co = loop.vert.co
                u = (co.y + W_IN * 0.5) / W_IN
                v = (co.z - Z_IN_BASE) / H_IN
                loop[uv_layer].uv = (u, v)
        else:
            f.material_index = 0
        f.smooth = True

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(f"Domino_{idx+1}", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(body_mat)
    if back_mat is not None:
        obj.data.materials.append(back_mat)
    elif front_img_mat is not None:
        obj.data.materials.append(body_mat)  # slot 1 placeholder
    if front_img_mat is not None:
        obj.data.materials.append(front_img_mat)

    # Add inlaid brushed-gold center bar + pips on front face (+X) unless custom face image used
    if front_img_mat is None:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0025, 0.0, HD * 0.5))
        bar = bpy.context.active_object
        bar.name = f"GoldBar_{idx+1}"
        bar.scale = (0.009, W * 0.78, 0.030)
        bpy.ops.object.transform_apply(scale=True)
        bev = bar.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.0025
        bev.segments = 4
        bar.data.materials.append(bar_mat)
        bar.parent = obj

        top_n, bot_n = PIP_LAYOUTS[idx % len(PIP_LAYOUTS)]
        for half_z, count in ((HD * 0.74, top_n), (HD * 0.26, bot_n)):
            for py, pz in PIP_COORDS_2D[count]:
                bpy.ops.mesh.primitive_cylinder_add(
                    vertices=28,
                    radius=0.056,
                    depth=0.010,
                    location=(0.0018, py * W * 0.88, half_z + pz * (HD * 0.42)),
                    rotation=(0.0, math.pi * 0.5, 0.0),
                )
                pip = bpy.context.active_object
                pip.name = f"Pip_{idx+1}"
                pbev = pip.modifiers.new("Bevel", "BEVEL")
                pbev.width = 0.002
                pbev.segments = 4
                for poly in pip.data.polygons:
                    poly.use_smooth = True
                pip.data.materials.append(pip_mat)
                pip.parent = obj

    return obj


def create_dust_motes(scene):
    """Soft out-of-focus golden bokeh dust motes behind Domino #8 catching the 3000K key beam."""
    mat = bpy.data.materials.new("GoldenDustMote")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    trans = nt.nodes.new("ShaderNodeBsdfTransparent")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (1.0, 0.76, 0.36, 1.0)
    emis.inputs["Strength"].default_value = 1.6
    mix.inputs["Fac"].default_value = 0.38
    nt.links.new(trans.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])

    import random
    rng = random.Random(20261223)
    motes = []
    for i in range(18):
        r = rng.uniform(0.012, 0.024)
        # Keep behind the domino plane (y in +1.4..+3.4) so f/2.8 DoF renders soft golden bokeh, never sharp dots on pips
        bx = rng.uniform(2.2, 5.8)
        by = rng.uniform(1.45, 3.40)
        bz = rng.uniform(0.85, 2.55)
        ph = rng.uniform(0.0, math.tau)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=(bx, by, bz))
        m = bpy.context.active_object
        m.name = f"DustMote_{i}"
        m.data.materials.append(mat)
        motes.append((m, bx, by, bz, ph))
    return motes


def _raw_domino_angle_deg(idx: int, f: float) -> float:
    rest = [72.0, 72.0, 72.0, 72.0, 72.0, 72.0, 75.0, 90.0][idx]
    if idx == 0:
        return rest
    if idx == 1:
        return 66.0 + (rest - 66.0) * hb.smooth((f - 1.0) / 16.0)
    if idx == 2:
        if f <= 26.0:
            return 34.0 + (rest - 34.0) * hb.smooth((f - 1.0) / 25.0)
        return rest

    starts = {3: 18.0, 4: 46.0, 5: 70.0, 6: 91.0}
    durs = {3: 32.0, 4: 30.0, 5: 28.0, 6: 36.0}
    if idx in starts:
        s = starts[idx]
        if f <= s:
            return 0.0
        d = durs[idx]
        if f >= s + d:
            return rest
        return rest * hb.smooth((f - s) / d)

    # Domino #8 (idx == 7):
    # Hits at F140 -> tips to 16 deg at F152 -> 27-frame hesitation (16 -> 19 deg over F152..F179, 0.45s!)
    # -> slams flat to 90.0 deg at F220 -> 1.2 deg micro-bounce F220..F234 -> dead flat 90.0 deg
    if f <= 140.0:
        return 0.0
    if f <= 152.0:
        return 16.0 * hb.smooth((f - 140.0) / 12.0)
    if f <= 179.0:
        u = (f - 152.0) / 27.0
        return 16.0 + 3.0 * u
    if f <= 220.0:
        u = hb.clamp((f - 179.0) / 41.0)
        return 19.0 + 71.0 * (u * u * (2.25 - 1.25 * u))
    if f <= 234.0:
        b = math.sin(math.pi * (f - 220.0) / 14.0)
        return 90.0 - 1.2 * b
    return 90.0


def compute_all_angles_deg(f: float) -> list[float]:
    """
    Solves exact non-penetrating domino chain angles backwards from #8 -> #1 so no domino's
    top-front edge ever clips through the back face of the domino in front of it!
    """
    angs = [0.0] * 8
    angs[7] = _raw_domino_angle_deg(7, f)
    for i in range(6, -1, -1):
        want = _raw_domino_angle_deg(i, f)
        if want <= 0.01:
            angs[i] = 0.0
            continue
        dx = domino_x_pos(i + 1, f) - domino_x_pos(i, f)
        th_next = math.radians(angs[i + 1])
        # Exact geometric contact limit between domino i's top-front corner (HD*sin(th), HD*cos(th))
        # and domino i+1's back face line (normal = (-cos(th_next), sin(th_next)), offset = dx*cos(th_next) + T):
        # Wait: dot((x - x_{i+1}, z), (cos(th_next), -sin(th_next))) <= -T
        # => (HD*sin(th) - dx)*cos(th_next) - HD*cos(th)*sin(th_next) <= -T - 0.012
        # => HD * sin(th - th_next) <= dx * cos(th_next) - T - 0.012!
        rhs = (dx * math.cos(th_next) - T - 0.014) / HD
        if rhs >= 0.999:
            max_deg = 88.0
        elif rhs <= -0.999:
            max_deg = angs[i + 1]
        else:
            max_deg = math.degrees(th_next + math.asin(rhs))
        angs[i] = min(want, max(0.0, max_deg))
    return angs


def domino_x_pos(idx: int, f: float) -> float:
    base_x = X_POS[idx]
    if idx < 7 or f <= 179.0:
        return base_x
    if f >= 224.0:
        return base_x + SLIDE_8
    return base_x + SLIDE_8 * hb.smooth((f - 179.0) / 45.0)


def build_and_animate(scene, exr_path: str | None, theme: str = "ivory", face_dir: str | None = None):
    studio = hb.setup_cinema_studio(
        scene,
        center=(3.5, 0.0, 0.95),
        floor_kind="obsidian",
        floor_z=0.0,
        key_energy=1550.0,
        rim_energy=1150.0,
        fill_energy=540.0,
    )

    gold_bar_mat = hb.make_brushed_brass_mat("InlaidGoldBar", gold=True)
    pip_mat = make_recessed_pip_mat(gold=(theme == "holiday"))
    droste_mat, droste_mix = hb.make_droste_exr_mat(exr_path, name="Domino8DrosteEXR")

    custom_imgs = []
    if face_dir and os.path.isdir(face_dir):
        for ext in ("*.png", "*.jpg", "*.jpeg", "*.webp"):
            custom_imgs.extend(glob.glob(os.path.join(face_dir, ext)))
        custom_imgs.sort()

    ivory_mat = hb.make_pearl_ivory_mat("DominoPearlIvory")
    crimson_mat = hb.make_holiday_lacquer_mat("crimson")
    emerald_mat = hb.make_holiday_lacquer_mat("emerald")

    dominoes = []
    for i in range(8):
        if theme == "holiday":
            b_mat = crimson_mat if (i % 2 == 0) else emerald_mat
        else:
            b_mat = ivory_mat

        f_img_mat = None
        if i < 7 and i < len(custom_imgs):
            f_img_mat = hb.make_image_face_mat(custom_imgs[i], name=f"CustomFace_{i+1}")

        d = create_luxury_domino(
            i,
            body_mat=b_mat,
            bar_mat=gold_bar_mat,
            pip_mat=pip_mat,
            back_mat=droste_mat if i == 7 else None,
            front_img_mat=f_img_mat,
        )
        dominoes.append(d)

    motes = create_dust_motes(scene)

    # 3/4 hero portrait angle from +X, -Y looking back-left across the entire 8-domino diagonal:
    # - All 8 dominoes fit inside 9:16 frame (85-90% vertical height, zero clipped edges!)
    # - Remaining count (5->4->3->2->1 standing) is 100% visible muted in <1s
    # - Domino #8 & #4-#7 front faces (+X, gold bar + pips) face directly toward camera!
    cam_start = Vector((9.55, -7.10, 4.10))
    look_start = Vector((3.25, 0.0, 0.88))
    cam = hb.setup_portrait_camera(scene, location=cam_start, target=look_start, lens_mm=hb.LENS_MM, dof_fstop=2.8)

    q_end = Euler((0.0, 0.0, -math.pi * 0.5), "XYZ").to_quaternion()

    # Exact flat Droste lock target above Domino #8's inner flat back face at virtual F0361
    x_center_end = X_POS[7] + SLIDE_8 + Z_IN_BASE + H_IN * 0.5
    cam_end = Vector((x_center_end, 0.0, T + D_LOCK))

    for f in range(1, hb.TOTAL_FRAMES + 1):
        angs_deg = compute_all_angles_deg(float(f))
        for i, d in enumerate(dominoes):
            ang = math.radians(angs_deg[i])
            d.location = (domino_x_pos(i, float(f)), 0.0, 0.0)
            d.rotation_euler = (0.0, ang, 0.0)
            d.keyframe_insert(data_path="location", frame=f)
            d.keyframe_insert(data_path="rotation_euler", frame=f)

        # Subtle floating dust motes catching key light during hesitation beat, drifting out of cone before F310
        for m, bx, by, bz, ph in motes:
            t_s = (f - 1) / 60.0
            lift = 0.0 if f < 235 else ((f - 235) / 85.0) ** 2 * 4.5
            m.location = (
                bx + 0.09 * math.sin(t_s * 1.5 + ph),
                by + 0.08 * math.cos(t_s * 1.2 + ph),
                bz + 0.06 * math.sin(t_s * 1.9 + ph * 0.7) + lift,
            )
            sc = 1.0 if f < 260 else max(0.001, 1.0 - (f - 260) / 45.0)
            m.scale = (sc, sc, sc)
            m.keyframe_insert(data_path="location", frame=f)
            m.keyframe_insert(data_path="scale", frame=f)

        # Camera focus rack onto Domino #8 + Droste dive (virtual F0361 == F0001)
        if f <= 218:
            t_hold = hb.smooth((f - 1.0) / 217.0)
            # Push gently toward Domino #8 during the hesitation beat to heighten dramatic tension
            drift_loc = cam_start + Vector((-1.15 * t_hold, 1.85 * t_hold, -1.05 * t_hold))
            focus_pt = look_start.lerp(Vector((domino_x_pos(7, float(f)) - 0.18, 0.0, 0.96)), hb.smooth((f - 55.0) / 110.0))
            cam.location = drift_loc
            q_cur = (focus_pt - drift_loc).to_track_quat("-Z", "Y")
            cam.rotation_euler = q_cur.to_euler("XYZ")
            cam.data.dof.use_dof = True
            cam.data.dof.aperture_fstop = 2.8
            cam.data.dof.focus_distance = (Vector((domino_x_pos(7, float(f)), 0.0, 0.96)) - drift_loc).length
        else:
            u_xy = hb.clamp((f - 218.0) / (350.0 - 218.0))
            s_xy = hb.smoother(u_xy)

            u_z = (f - 218.0) / (361.0 - 218.0)  # virtual F0361 target!
            e_z = 0.25 * u_z + 0.75 * (u_z ** 1.45)

            p218 = cam_start + Vector((-1.15, 1.85, -1.05))
            focus218 = Vector((domino_x_pos(7, 218.0) - 0.18, 0.0, 0.96))
            q218 = (focus218 - p218).to_track_quat("-Z", "Y")

            arc_z = 1.05 * math.sin(math.pi * hb.clamp(u_z / 0.86)) * (1.0 - hb.smooth((u_z - 0.72) / 0.20))
            cx = p218.x + (cam_end.x - p218.x) * s_xy
            cy = p218.y + (cam_end.y - p218.y) * s_xy
            cz = p218.z + (cam_end.z - p218.z) * e_z + arc_z
            cam.location = Vector((cx, cy, cz))

            q_dive = q218.slerp(q_end, s_xy)
            cam.rotation_euler = q_dive.to_euler("XYZ")

            # Stop down aperture during final dive so the Droste portal is razor-sharp edge to edge
            dof_fade = hb.smooth((f - 270.0) / 55.0)
            cam.data.dof.aperture_fstop = 2.8 + 29.2 * dof_fade
            cam.data.dof.focus_distance = max(0.2, cz - T)
            if f >= 332:
                cam.data.dof.use_dof = False

        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        cam.data.dof.keyframe_insert(data_path="use_dof", frame=f)
        cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)

        # Crossfade Domino #8 back face from glossy Principled BSDF to pure Emission(1.0) over F0330-F0360
        fac = hb.smooth((f - 330.0) / 30.0) if f >= 330 else 0.0
        droste_mix.inputs["Fac"].default_value = fac
        droste_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"

    return studio


def main():
    args = hb.parse_cli_args({"theme": "ivory", "face_dir": "", "out_dir": ""})
    rnd = args["round"]
    theme = args["theme"]
    face_dir = args["face_dir"] or None
    base_dir = args["out_dir"] if args["out_dir"] else THIS_DIR

    if rnd in ("r1", "r2"):
        w, h = 540, 960
        spp = args["samples"] or 32
    else:
        w, h = 1080, 1920
        spp = args["samples"] or 160

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    os.makedirs(out_dir, exist_ok=True)
    exr_path = os.path.join(out_dir, "pass1_frame0001.exr")

    # PASS 1: Render Frame 1 as 32-bit float Linear OpenEXR (motion blur off on Pass 1 target texture
    # or matched? Wait: Frame 1 of Pass 2 has motion blur ON, so enabling motion blur on Pass 1 EXR
    # makes #8's Droste portal match Pass 2's Frame 1 motion-blurred pixels bit-for-bit!)
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=True, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=None, theme=theme, face_dir=face_dir)
    scene.frame_set(1)
    scene.render.filepath = exr_path
    bpy.ops.render.render(write_still=True)

    # PASS 2: Rebuild with 32-bit Linear Rec.709 pass1_frame0001.exr mapped onto Domino #8
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=exr_path, theme=theme, face_dir=face_dir)

    if rnd == "r1":
        frames = [1, 165, 360]
    elif rnd == "r2":
        frames = hb.r2_frame_list()
    else:
        frames = list(range(1, hb.TOTAL_FRAMES + 1))

    # Disable motion blur only during final pure-emission lock F0350..F0360 so EXR maps pixel-sharp
    for f in frames:
        scene.render.use_motion_blur = (f < 345)
        scene.frame_set(int(f))
        scene.render.filepath = os.path.join(out_dir, f"frame_{int(f):04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
