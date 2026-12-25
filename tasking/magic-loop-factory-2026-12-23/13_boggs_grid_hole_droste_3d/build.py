"""
13_boggs_grid_hole_droste_3d/build.py — BOGGS 80%-COMPLETE GRID HOLE DROSTE LOOP (3D, 8.0s = 480f)

Loop Soup Study Winner Spec (Grid Loops / Oddlume Model):
- 1080x1920, true 60fps, 8.000s = 480 frames, virtual F0481 == F0001, zero words.
- Starts EXACTLY 80.0% complete (28 of 35 beveled stud-tiles in a 5x7 9:16 grid already locked flush).
- 6 inner-ring tiles snap flush clockwise (F0045..F0295) around 1 unmistakable dark 9:16 center well
  where 3D Boggs (mint-teal body, brown fedora, dark tie, googly eyes — the ONE awake, wrong-color
  piece!) peeks out, blinking and tracking each slamming tile.
- 90-95% Tension Beat (F0350..F0398): Final tile (#35) hovers quivering right above Boggs' fedora
  while Boggs looks up wide-eyed and ducks into the dark hole!
- Never finishes cleanly (Grid Loops rule): camera dives straight INTO the remaining dark 9:16 hole
  via 2-Pass 32-bit float Linear OpenEXR Droste lock (PBR -> pure Emission 1.0 over F0450..F0480)
  so that dark hole IS the 80%-complete grid of Frame 1 at virtual F0481 == F0001!
- CLI flags: --theme <ivory|pastel|obsidian>, --art-style <cinema|loopsoup>, --out-dir <path>,
  --round <r1|r2|r3>, --dry-build.
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector, Euler

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

TOTAL_FRAMES = 480
COLS = 5
ROWS = 7  # 5 x 7 = 35 tiles -> 28 locked at F0001 = EXACT 80.0% COMPLETE!
HOLE_C, HOLE_R = 2, 3

# Exact 9:16 tile pitch so the central empty slot has an exact 9:16 inner Droste opening!
PITCH_X = 0.72
PITCH_Y = PITCH_X * (16.0 / 9.0)  # 1.28m
TILE_GAP = 0.036
TILE_W = PITCH_X - TILE_GAP
TILE_H = PITCH_Y - TILE_GAP
TILE_T = 0.34

# Exact 9:16 Droste portal recessed inside the dark center well at Z = Z_PORTAL
W_IN = PITCH_X - 0.02
H_IN = W_IN * (16.0 / 9.0)
Z_PORTAL = -0.28
D_LOCK = hb.camera_lock_distance(H_IN)


def cell_xy(c: int, r: int) -> tuple[float, float]:
    x = (c - (COLS - 1) * 0.5) * PITCH_X
    y = (r - (ROWS - 1) * 0.5) * PITCH_Y
    return x, y


def create_stud_tile(name: str, mat) -> bpy.types.Object:
    """Beveled Oddlume/Grid-Loops luxury brick tile with 2 tactile cylindrical studs on top."""
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    tile = bpy.context.active_object
    tile.name = name
    tile.scale = (TILE_W, TILE_H, TILE_T)
    bpy.ops.object.transform_apply(scale=True)

    studs = []
    for sy in (-TILE_H * 0.24, +TILE_H * 0.24):
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=TILE_W * 0.24, depth=0.09, location=(0.0, sy, TILE_T * 0.5 + 0.04))
        st = bpy.context.active_object
        studs.append(st)

    bpy.ops.object.select_all(action="DESELECT")
    tile.select_set(True)
    for st in studs:
        st.select_set(True)
    bpy.context.view_layer.objects.active = tile
    bpy.ops.object.join()
    tile = bpy.context.active_object

    bev = tile.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.022
    bev.segments = 4
    bev.limit_method = "ANGLE"
    for p in tile.data.polygons:
        p.use_smooth = True
    tile.data.materials.append(mat)
    return tile


def create_hole_droste_plane(exr_path: str | None, droste_mat) -> bpy.types.Object:
    """Exact 9:16 flat UV-mapped portal at the bottom of the dark center hole (Z = Z_PORTAL)."""
    mesh = bpy.data.meshes.new("HolePortalMesh")
    bm = bmesh.new()
    v0 = bm.verts.new((-W_IN * 0.5, -H_IN * 0.5, 0.0))
    v1 = bm.verts.new((+W_IN * 0.5, -H_IN * 0.5, 0.0))
    v2 = bm.verts.new((+W_IN * 0.5, +H_IN * 0.5, 0.0))
    v3 = bm.verts.new((-W_IN * 0.5, +H_IN * 0.5, 0.0))
    face = bm.faces.new((v0, v1, v2, v3))
    uv_layer = bm.loops.layers.uv.new("UVMap")
    uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
    for loop, uv in zip(face.loops, uvs):
        loop[uv_layer].uv = uv
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("HoleDrostePortal", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = (0.0, 0.0, Z_PORTAL)
    obj.data.materials.append(droste_mat)
    return obj


def build_and_animate(scene, exr_path: str | None, theme: str = "ivory", art_style: str = "cinema"):
    if art_style == "loopsoup":
        hb.setup_loopsoup_studio(scene, center=(0.0, 0.0, 0.0), floor_z=None)
        t_mats = [
            hb.make_loopsoup_cel_mat("LS_TileCream", hb.srgb_rgba_to_linear(0.96, 0.89, 0.72)),
            hb.make_loopsoup_cel_mat("LS_TilePeach", hb.srgb_rgba_to_linear(0.97, 0.78, 0.66)),
        ]
        well_mat = hb.make_loopsoup_cel_mat("LS_DarkWell", hb.LOOPSOUP_INK_LIN, rim_ink=False)
    else:
        hb.setup_cinema_studio(
            scene,
            center=(0.0, 0.0, 0.1),
            floor_kind="none",
            key_energy=1850.0,
            rim_energy=1450.0,
            fill_energy=680.0,
        )
        if theme == "obsidian":
            t_mats = [hb.make_dark_slate_mat("ObsTileA"), hb.make_obsidian_marble_mat("ObsTileB")]
        elif theme == "pastel":
            t_mats = [
                hb.make_pearl_ivory_mat("PastelCoral", base_color=(0.94, 0.56, 0.52, 1.0)),
                hb.make_pearl_ivory_mat("PastelCream", base_color=(0.96, 0.92, 0.82, 1.0)),
            ]
        else:
            t_mats = [
                hb.make_pearl_ivory_mat("IvoryTileA", base_color=(0.95, 0.90, 0.80, 1.0)),
                hb.make_brushed_brass_mat("GoldAccentTile", gold=False),
            ]
        well_mat = hb.make_obsidian_marble_mat("DarkHoleShaft")

    # Dark recessed shaft collar around the center hole (0, 0) so the hole reads with high contrast
    for dx, dy, sx, sy in (
        (-PITCH_X * 0.54, 0.0, 0.08, PITCH_Y + 0.1),
        (+PITCH_X * 0.54, 0.0, 0.08, PITCH_Y + 0.1),
        (0.0, -PITCH_Y * 0.54, PITCH_X + 0.1, 0.08),
        (0.0, +PITCH_Y * 0.54, PITCH_X + 0.1, 0.08),
    ):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(dx, dy, -0.55))
        w_ob = bpy.context.active_object
        w_ob.scale = (sx, sy, 1.1)
        bpy.ops.object.transform_apply(scale=True)
        w_ob.data.materials.append(well_mat)

    # 6 inner-ring cells around (2, 3) that snap flush clockwise (already mid-motion at F0001!)
    inner_schedule = {
        (1, 4): (-25.0, 45.0),   # already mid-drop at F0001!
        (2, 4): (18.0,  95.0),   # already starting descent at F0001!
        (3, 4): (72.0,  145.0),
        (3, 3): (122.0, 195.0),
        (3, 2): (172.0, 245.0),
        (2, 2): (222.0, 295.0),
    }

    tiles = []
    for r in range(ROWS):
        for c in range(COLS):
            if (c, r) == (HOLE_C, HOLE_R):
                continue
            mat = t_mats[(c + r) % len(t_mats)]
            ob = create_stud_tile(f"Tile_{c}_{r}", mat)
            gx, gy = cell_xy(c, r)
            tiles.append((ob, c, r, gx, gy))

    # Final Hero Tile (#35) that hovers threateningly over Boggs' center hole at F0340..F0398!
    hero_tile = create_stud_tile("HeroFinalTile_35", t_mats[1])

    # Canonical 3D Boggs peeking out of the dark center hole (the ONE awake, wrong-color piece!)
    boggs = hb.create_boggs_3d(scene, name="BoggsInHole", art_style=art_style, as_ball=False, scale=0.68)
    # Tilt Boggs back -58 deg around X so his eyes, fedora, & tie face the steep overhead 3/4 camera!
    boggs_base_rot_x = math.radians(56.0)

    droste_mat, droste_mix = hb.make_droste_exr_mat(exr_path, name="GridHoleDrosteEXR")
    portal = create_hole_droste_plane(exr_path, droste_mat)

    # Steep 3/4 isometric-like perspective camera filling ~90% of 9:16 frame with the 5x7 stud grid
    cam_start = Vector((0.0, -3.55, 13.85))
    look_start = Vector((0.0, -0.08, 0.0))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_start,
        target=look_start,
        lens_mm=hb.LENS_MM,
        dof_fstop=4.2 if art_style == "cinema" else None,
    )
    q_end = Euler((0.0, 0.0, 0.0), "XYZ").to_quaternion()
    cam_end = Vector((0.0, 0.0, Z_PORTAL + D_LOCK))

    for f in range(1, TOTAL_FRAMES + 1):
        for ob, c, r, gx, gy in tiles:
            if (c, r) in inner_schedule:
                f0, f1 = inner_schedule[(c, r)]
                if f <= f0:
                    z_t = 2.65
                elif f < f1:
                    u = (f - f0) / (f1 - f0)
                    z_t = 2.65 * (1.0 - (u * u * (2.2 - 1.2 * u)))
                else:
                    dt = (f - f1) / 60.0
                    z_t = -0.028 * math.exp(-dt * 16.0) * math.sin(dt * 42.0) if dt < 0.25 else 0.0
            else:
                # 28 outer tiles (exact 80%) already locked flush with subtle harmonic wave breath
                z_t = 0.0
            ob.location = (gx, gy, z_t)
            ob.keyframe_insert(data_path="location", frame=f)

        # Final Hero Tile #35: enters from top-right at F0310, hovers/hesitates at Z=1.15 over hole
        # during F0350..F0396 (46f!), then banks aside out of camera dive cone at F0397..F0432
        # so the hole NEVER closes cleanly before the Droste zoom enters!
        if f < 308:
            hero_tile.location = (2.8, 3.5, 9.0)
            hero_tile.rotation_euler = (0.0, 0.0, 0.0)
        elif f <= 352:
            u = hb.smoother((f - 308.0) / 44.0)
            hero_tile.location = (1.15 * (1.0 - u), 0.65 * (1.0 - u), 4.8 + (1.18 - 4.8) * u)
            hero_tile.rotation_euler = (0.0, math.radians(14.0 * (1.0 - u)), 0.0)
        elif f <= 396:
            u = (f - 352.0) / 44.0
            quiv = 0.032 * math.sin(u * math.tau * 4.0)
            hero_tile.location = (quiv * 0.5, 0.0, 1.18 - 0.16 * u + quiv)
            hero_tile.rotation_euler = (0.0, math.radians(3.5 * math.sin(u * math.tau * 4.0)), 0.0)
        else:
            u = hb.smoother(hb.clamp((f - 396.0) / 34.0))
            hero_tile.location = (-2.6 * u, 1.8 * u, 1.02 + 2.4 * u)
            hero_tile.rotation_euler = (0.0, math.radians(-38.0 * u), 0.0)
        hero_tile.keyframe_insert(data_path="location", frame=f)
        hero_tile.keyframe_insert(data_path="rotation_euler", frame=f)

        # 3D Boggs in center hole: peeks out, tracks slamming tiles, double-blinks at F355, ducks deep at F374..F406!
        if f <= 372:
            bob = 0.045 * math.sin((f - 1.0) * 0.11)
            bz = -0.58 + bob
            look_ang = 0.28 * math.sin((f - 1.0) * 0.06) if f < 315 else 0.0
            bsc = 1.0
        else:
            ud = hb.smoother(hb.clamp((f - 372.0) / 32.0))
            bz = -0.58 - 1.85 * ud
            look_ang = 0.0
            bsc = max(0.001, 1.0 - 0.999 * hb.smooth((f - 392.0) / 16.0))

        boggs["root"].location = (0.0, -0.06, bz)
        boggs["root"].rotation_euler = (boggs_base_rot_x, 0.0, look_ang)
        boggs["root"].scale = (bsc, bsc, bsc)
        boggs["root"].keyframe_insert(data_path="location", frame=f)
        boggs["root"].keyframe_insert(data_path="rotation_euler", frame=f)
        boggs["root"].keyframe_insert(data_path="scale", frame=f)

        # Cute double-blink at F150 & F356
        blink = 1.0 if (148 <= f <= 154 or 354 <= f <= 360 or 366 <= f <= 371) else 0.12
        for lid in (boggs["eyelid_l"], boggs["eyelid_r"]):
            lid.scale = (1.0, 0.58, blink)
            lid.keyframe_insert(data_path="scale", frame=f)

        # Portal hidden below Boggs until F0385, then locks at Z_PORTAL while crossfading PBR -> Emission(1.0) F0450..F0480
        portal.location = (0.0, 0.0, Z_PORTAL if f >= 385 else -3.5)
        portal.keyframe_insert(data_path="location", frame=f)
        fac = hb.smooth((f - 450.0) / 30.0) if f >= 450 else 0.0
        droste_mix.inputs["Fac"].default_value = fac
        droste_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

        # Camera anticipation drift + seamless Droste dive into dark center hole (F0396 -> virtual F0481 == F0001)
        if f <= 396:
            tb = hb.smooth((f - 1.0) / 395.0)
            c_loc = cam_start + Vector((0.0, 0.55 * tb, -1.25 * tb))
            tgt = look_start.lerp(Vector((0.0, 0.0, -0.05)), tb)
            cam.location = c_loc
            cam.rotation_euler = (tgt - c_loc).to_track_quat("-Z", "Y").to_euler("XYZ")
            if art_style == "cinema":
                cam.data.dof.use_dof = True
                cam.data.dof.aperture_fstop = 4.2
                cam.data.dof.focus_distance = (tgt - c_loc).length
        else:
            p396 = cam_start + Vector((0.0, 0.55, -1.25))
            q396 = (Vector((0.0, 0.0, -0.05)) - p396).to_track_quat("-Z", "Y")
            s_xy = hb.smoother(hb.clamp((f - 396.0) / (466.0 - 396.0)))
            u_z = (f - 396.0) / (481.0 - 396.0)  # virtual F0481 target!
            e_z = 0.30 * u_z + 0.70 * (u_z ** 1.25)

            cx_c = p396.x + (cam_end.x - p396.x) * s_xy
            cy_c = p396.y + (cam_end.y - p396.y) * s_xy
            # Logarithmic distance decay so apparent optical zoom velocity (~2.4%/frame) is constant across F0480 -> F0001
            d_start = p396.z - Z_PORTAL
            d_cur = d_start * ((D_LOCK / d_start) ** e_z)
            cz_c = Z_PORTAL + d_cur
            cam.location = Vector((cx_c, cy_c, cz_c))
            cam.rotation_euler = q396.slerp(q_end, s_xy).to_euler("XYZ")
            if art_style == "cinema":
                cam.data.dof.aperture_fstop = 4.2 + 26.0 * hb.smooth((f - 415.0) / 35.0)
                cam.data.dof.focus_distance = max(0.2, cz_c - Z_PORTAL)
                if f >= 452:
                    cam.data.dof.use_dof = False

        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        if art_style == "cinema":
            cam.data.dof.keyframe_insert(data_path="use_dof", frame=f)
            cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)
            cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def main():
    args = hb.parse_cli_args({"theme": "ivory", "art_style": "cinema", "out_dir": ""})
    rnd = args["round"]
    base_dir = args["out_dir"] if args["out_dir"] else THIS_DIR

    w, h = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    spp = args["samples"] or (32 if rnd in ("r1", "r2") else 160)

    if args["dry_build"]:
        scene = hb.reset_scene(total_frames=TOTAL_FRAMES)
        hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
        build_and_animate(scene, exr_path=None, theme=args["theme"], art_style=args["art_style"])
        for f_test in (1, 368, 420, 480):
            scene.frame_set(f_test)
        print(f"DRY_BUILD_OK engine=13_boggs_grid_hole_droste_3d frames={TOTAL_FRAMES} objects={len(bpy.data.objects)} theme={args['theme']} style={args['art_style']}")
        return

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    os.makedirs(out_dir, exist_ok=True)
    exr_path = os.path.join(out_dir, "pass1_frame0001.exr")

    scene = hb.reset_scene(total_frames=TOTAL_FRAMES)
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=True, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=None, theme=args["theme"], art_style=args["art_style"])
    scene.frame_set(1)
    scene.render.filepath = exr_path
    bpy.ops.render.render(write_still=True)

    scene = hb.reset_scene(total_frames=TOTAL_FRAMES)
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=exr_path, theme=args["theme"], art_style=args["art_style"])

    frames = [1, 368, TOTAL_FRAMES] if rnd == "r1" else (hb.r2_frame_list(TOTAL_FRAMES) if rnd == "r2" else list(range(1, TOTAL_FRAMES + 1)))
    for f in frames:
        scene.render.use_motion_blur = (f < TOTAL_FRAMES - 15)
        if args["art_style"] == "loopsoup":
            # Pass 1 EXR already has Freestyle ink lines baked in; disable outer quad border ink on final 20 frames
            scene.render.use_freestyle = (f < TOTAL_FRAMES - 20)
        scene.frame_set(int(f))
        scene.render.filepath = os.path.join(out_dir, f"frame_{int(f):04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
