"""
02_softbody_tetris_3d/build.py — SUBSURFACE JELLY SOFTBODY TETRIS (3D — C4D4U Level)

Spec:
- Translucent glossy amber, emerald, and ruby jelly tetrominoes (real refractive transmission=12
  + subsurface scattering + Shadow Caustics) dropping into a machined dark-slate 9:16 vertical well
  using real Blender Softbody Lattice physics.
- F0001: Bottom 3 rows already packed except 1 glowing vertical I-slot; 2 jelly pieces already mid-drop.
- 90-95% Beat (F0170-F0194, 24f = 0.40s): Final glossy I-piece catches off-center on the chamfered
  lip of the last slot, jiggling elastically for 0.40s before squishing flush into perfection at F0210.
- Seam: Flush-packed stack compresses downward by 1 pattern cycle while a full-frame 2-Pass
  32-bit EXR Droste portal (inner face wider/taller than the visible frame at every frame it is
  visible, centred on the well) dissolves in over F0214-F0300 and camera locks seamlessly
  into Frame 1 at virtual F0361 (PBR -> pure Emission 1.0 over F0330-F0360). No inset tablet:
  the portal border is outside the frame from its first visible frame (fix 2026-12-23, see
  PORTAL_W note below; the old 1.98-wide tablet centred at z=1.66 floated as a smaller inset
  well for ~110 frames while the slow-start dolly caught up).
"""

import math
import os
import sys
import bpy
import bmesh
from mathutils import Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

CELL = 0.62
COLS = 5
ROWS = 8
WELL_W = COLS * CELL          # 3.10
WELL_H = ROWS * CELL          # 4.96
DEPTH = 0.58
GAP = 0.026                   # crisp chamfer gap so individual jelly blocks & bevels sparkle

# Droste clear window dimensions (exact 9:16 inner flat face).
# FIX (inset-well defect): portal inner face must OVERFILL the frame at emergence, not grow
# into it. Visible width at the portal plane (cam y~-10.46, portal front y=-0.55, 65mm lens,
# 36mm sensor height, 9:16) is ~3.09 and visible height ~5.49. W_IN=3.27 / H_IN=5.81 clears
# both with margin, and the portal is centred on the well/frame centre (z_portal=z_center),
# so no portal border, rim, or surrounding real stack is ever visible as an inset.
PORTAL_W = WELL_W + 0.24
PORTAL_BEV = 0.035
W_IN = PORTAL_W - 2.0 * PORTAL_BEV
H_IN = W_IN * (16.0 / 9.0)
PORTAL_H = H_IN + 2.0 * PORTAL_BEV
D_LOCK = hb.camera_lock_distance(H_IN)


def grid_xy(col: float, row: float) -> tuple[float, float]:
    """Converts grid cell (col in 0..4, row in 0..7) center to world (X, Z) on Y=0 plane."""
    x = (col - (COLS - 1) * 0.5) * CELL
    z = 0.42 + (row + 0.5) * CELL
    return x, z


def create_jelly_tetromino(name: str, cells: list[tuple[int, int]], mat, scene) -> tuple[bpy.types.Object, bpy.types.Object]:
    """
    Builds a single smooth, multi-beveled translucent jelly tetromino from cell offsets
    around its local centroid, wrapped in a real Blender SOFT_BODY 3x3x5 Lattice!
    """
    cx = sum(c[0] for c in cells) / len(cells)
    cz = sum(c[1] for c in cells) / len(cells)

    objs = []
    for i, (dc, dr) in enumerate(cells):
        lx = (dc - cx) * CELL
        lz = (dr - cz) * CELL
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(lx, 0.0, lz))
        cube = bpy.context.active_object
        cube.scale = (CELL - GAP, DEPTH, CELL - GAP)
        bpy.ops.object.transform_apply(scale=True)
        objs.append(cube)

    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    if len(objs) > 1:
        bpy.ops.object.join()
    jelly = bpy.context.active_object
    jelly.name = name

    # 5-segment luxury rounded jelly bevel + subdivision for silky refraction
    bev = jelly.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.075
    bev.segments = 5
    bev.limit_method = "ANGLE"

    sub = jelly.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 1
    sub.render_levels = 1

    for poly in jelly.data.polygons:
        poly.use_smooth = True
    jelly.data.materials.append(mat)

    # Bounding dimensions for 3x3x4 Softbody Lattice
    xs = [(c[0] - cx) * CELL for c in cells]
    zs = [(c[1] - cz) * CELL for c in cells]
    span_x = (max(xs) - min(xs)) + CELL + 0.16
    span_z = (max(zs) - min(zs)) + CELL + 0.16

    lat_data = bpy.data.lattices.new(f"{name}_LatData")
    lat_data.points_u = 3
    lat_data.points_v = 3
    lat_data.points_w = 4
    lat_obj = bpy.data.objects.new(f"{name}_Lattice", lat_data)
    scene.collection.objects.link(lat_obj)
    lat_obj.scale = (span_x, DEPTH + 0.16, span_z)

    # Parent jelly mesh to lattice controller, or drive both via a root Empty so lattice deforms world motion!
    root = bpy.data.objects.new(f"{name}_Root", None)
    scene.collection.objects.link(root)
    jelly.parent = root
    lat_obj.parent = root

    lat_mod = jelly.modifiers.new("JellySoftLattice", "LATTICE")
    lat_mod.object = lat_obj

    # Real Blender Softbody physics on the Lattice!
    bpy.context.view_layer.objects.active = lat_obj
    bpy.ops.object.modifier_add(type="SOFT_BODY")
    sb = lat_obj.modifiers["Softbody"].settings
    sb.use_goal = True
    sb.goal_default = 0.66
    sb.goal_min = 0.45
    sb.goal_max = 0.92
    sb.goal_spring = 0.52
    sb.goal_friction = 1.65
    sb.use_edges = True
    sb.pull = 0.82
    sb.push = 0.82
    sb.damping = 2.2
    sb.bend = 2.4
    sb.mass = 0.35

    return root, jelly


def create_machined_slate_well(scene, slate_mat, brass_mat):
    """Machined dark-slate 9:16 vertical well with warm backlit quartz diffuser so jelly glows like C4D4U jewels."""
    well_objs = []
    wall_t = 0.24
    z_bot = 0.42
    z_mid = z_bot + WELL_H * 0.5

    # Bottom base, left wall, right wall, top crown
    specs = [
        ("WellBase", (0.0, 0.0, z_bot - wall_t * 0.5), (WELL_W + 2 * wall_t, DEPTH + 0.34, wall_t)),
        ("WellLeft", (-WELL_W * 0.5 - wall_t * 0.5, 0.0, z_mid), (wall_t, DEPTH + 0.28, WELL_H + 0.12)),
        ("WellRight", (WELL_W * 0.5 + wall_t * 0.5, 0.0, z_mid), (wall_t, DEPTH + 0.28, WELL_H + 0.12)),
        ("WellBack", (0.0, DEPTH * 0.5 + 0.16, z_mid), (WELL_W + 2 * wall_t, 0.12, WELL_H + 0.24)),
    ]
    for nm, loc, sc in specs:
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        ob = bpy.context.active_object
        ob.name = nm
        ob.scale = sc
        bpy.ops.object.transform_apply(scale=True)
        bev = ob.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.022
        bev.segments = 4
        ob.data.materials.append(slate_mat)
        well_objs.append(ob)

    # Warm museum-grade backlit diffuser strips embedded in back wall so refractive jelly radiates jewel tones
    glow_mat = bpy.data.materials.new("BacklitDiffuser")
    glow_mat.use_nodes = True
    nt = glow_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (1.0, 0.91, 0.78, 1.0)
    emis.inputs["Strength"].default_value = 1.65
    nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])

    for c in range(COLS):
        gx, _ = grid_xy(c, 0)
        # Make column 3 (the empty vertical I-slot!) subtly brighter warm-gold to telegraph the target slot immediately
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(gx, DEPTH * 0.5 + 0.085, z_mid))
        strip = bpy.context.active_object
        strip.name = f"DiffuserCol_{c}"
        strip.scale = (CELL * 0.72, 0.02, WELL_H * 0.96)
        bpy.ops.object.transform_apply(scale=True)
        if c == 3:
            slot_mat = glow_mat.copy()
            slot_mat.node_tree.nodes["Emission"].inputs["Color"].default_value = (1.0, 0.84, 0.46, 1.0)
            slot_mat.node_tree.nodes["Emission"].inputs["Strength"].default_value = 2.85
            strip.data.materials.append(slot_mat)
        else:
            strip.data.materials.append(glow_mat)

    # Brushed-brass machined precision rail trims on left & right inner bevels
    for sgn in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(sgn * (WELL_W * 0.5 + 0.02), -DEPTH * 0.5 + 0.02, z_mid),
        )
        rail = bpy.context.active_object
        rail.scale = (0.035, 0.045, WELL_H)
        bpy.ops.object.transform_apply(scale=True)
        bev = rail.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.006
        bev.segments = 4
        rail.data.materials.append(brass_mat)
        well_objs.append(rail)

    return well_objs


def create_droste_jelly_portal(exr_path: str | None, jelly_rim_mat, droste_mat):
    """
    9:16 beveled crystal-jelly portal tablet whose front face (-Y, facing camera at -Y)
    maps pass1_frame0001.exr onto the exact inner flat rectangle (W_IN x H_IN).
    """
    t_p = 0.14
    mesh = bpy.data.meshes.new("JellyPortalMesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * PORTAL_W
        v.co.y = v.co.y * t_p
        v.co.z = v.co.z * PORTAL_H

    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=PORTAL_BEV, segments=5, profile=0.5, affect="EDGES")
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for f in bm.faces:
        # ALL faces use the Droste material: during the dissolve the front face is partly
        # transparent, so an opaque rim/back interior would show through as a dark brown
        # slab (measured F0228 luma crash 111 -> 32 in the first proof). With Droste on
        # every face the camera ray passes front+back transparent layers to the real stack.
        f.material_index = 1
        for loop in f.loops:
            co = loop.vert.co
            u = (co.x + W_IN * 0.5) / W_IN
            v = (co.z + H_IN * 0.5) / H_IN
            loop[uv_layer].uv = (u, v)
        f.smooth = True

    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new("DrosteJellyPortal", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(jelly_rim_mat)
    obj.data.materials.append(droste_mat)
    return obj


def build_and_animate(scene, exr_path: str | None):
    z_center = 0.42 + WELL_H * 0.48
    studio = hb.setup_cinema_studio(
        scene,
        center=(0.0, 0.0, z_center),
        floor_kind="slate",
        floor_z=0.18,
        key_energy=1850.0,
        rim_energy=1550.0,
        fill_energy=780.0,
    )

    slate_mat = hb.make_dark_slate_mat("TetrisMachinedSlate")
    brass_mat = hb.make_brushed_brass_mat("TetrisBrassTrim", gold=True)
    amber_mat = hb.make_refractive_jelly_mat("AmberJelly", (1.00, 0.56, 0.06, 1.0), ior=1.45, sss=0.16)
    emerald_mat = hb.make_refractive_jelly_mat("EmeraldJelly", (0.06, 0.82, 0.36, 1.0), ior=1.45, sss=0.16)
    ruby_mat = hb.make_refractive_jelly_mat("RubyJelly", (0.96, 0.08, 0.20, 1.0), ior=1.46, sss=0.18)

    well_objs = create_machined_slate_well(scene, slate_mat, brass_mat)

    # Base packed rows 0..2 across cols 0,1,2 and col 4 (leaving col 3 open as the glowing 4-tall vertical I-slot!)
    # Exact cell tiling of rows 0..2 (cols 0,1,2 = 9 cells; col 4 = 3 cells):
    base_defs = [
        ("Base_L1", [(0, 0), (1, 0), (0, 1), (0, 2)], emerald_mat),
        ("Base_T1", [(2, 0), (1, 1), (2, 1), (2, 2)], amber_mat),
        ("Base_Dot", [(1, 2)], ruby_mat),
        ("Base_R3", [(4, 0), (4, 1), (4, 2)], amber_mat),
    ]

    casters = []
    static_roots = []
    for nm, cells, mat in base_defs:
        cx = sum(c[0] for c in cells) / len(cells)
        cz = sum(c[1] for c in cells) / len(cells)
        wx, wz = grid_xy(cx, cz)
        rt, jl = create_jelly_tetromino(nm, cells, mat, scene)
        rt.location = (wx, 0.0, wz)
        static_roots.append((rt, wx, wz))
        casters.append(jl)

    # Active dropping pieces filling Row 3 (cols 0,1,2 and col 4) + Final Hero 4-tall Vertical I-Piece into col 3!
    # At F0001: Drop_A (2-cell horizontal emerald bar -> cols 0,1 row 3) & Drop_B (1-cell ruby jewel -> col 4 row 3)
    # are ALREADY mid-drop! Drop_C (1-cell amber jewel -> col 2 row 3) lands at F116, leaving ONLY col 3 rows 0..3!
    drop_a_rt, drop_a_jl = create_jelly_tetromino("Drop_EmeraldBar", [(0, 3), (1, 3)], emerald_mat, scene)
    drop_b_rt, drop_b_jl = create_jelly_tetromino("Drop_RubyCube", [(4, 3)], ruby_mat, scene)
    drop_c_rt, drop_c_jl = create_jelly_tetromino("Drop_AmberCap", [(2, 3)], amber_mat, scene)
    hero_i_rt, hero_i_jl = create_jelly_tetromino("Hero_RubyIPiece", [(3, 0), (3, 1), (3, 2), (3, 3)], ruby_mat, scene)
    casters.extend([drop_a_jl, drop_b_jl, drop_c_jl, hero_i_jl])

    # Enable Shadow Caustics on key light, jelly casters, and machined slate receivers!
    hb.enable_shadow_caustics(scene, lights=[studio["key"]], casters=casters, receivers=well_objs + ([studio["floor"]] if studio["floor"] else []))

    droste_mat, droste_mix = hb.make_droste_exr_mat(exr_path, name="TetrisDrosteEXR")
    # Brass rim (not refractive amber jelly): rim sits outside the frame, and a non-transmissive
    # rim guarantees zero black refraction fringe if it ever grazes an edge.
    portal = create_droste_jelly_portal(exr_path, brass_mat, droste_mat)
    # Camera-only ray visibility: the full-frame portal must not shadow, reflect, or refract
    # the real stack behind it while it dissolves in.
    portal.visible_shadow = False
    portal.visible_diffuse = False
    portal.visible_glossy = False
    portal.visible_transmission = False
    portal.visible_volume_scatter = False
    # Dissolve control: insert Transparent <-> Droste mix in front of the material output.
    # fade_mix Fac 0 = fully transparent (real scene), 1 = full EXR portal image.
    _nt = droste_mat.node_tree
    _out = next(n for n in _nt.nodes if n.type == "OUTPUT_MATERIAL")
    _src = _out.inputs["Surface"].links[0].from_socket
    _transp = _nt.nodes.new("ShaderNodeBsdfTransparent")
    fade_mix = _nt.nodes.new("ShaderNodeMixShader")
    fade_mix.inputs["Fac"].default_value = 0.0
    _nt.links.new(_transp.outputs["BSDF"], fade_mix.inputs[1])
    _nt.links.new(_src, fade_mix.inputs[2])
    _nt.links.new(fade_mix.outputs["Shader"], _out.inputs["Surface"])

    # Portrait camera framing the entire 9:16 machined slate well at 88% vertical height with clean margin
    cam_start = Vector((0.0, -10.85, z_center + 0.04))
    look_start = Vector((0.0, 0.0, z_center - 0.03))
    cam = hb.setup_portrait_camera(scene, location=cam_start, target=look_start, lens_mm=hb.LENS_MM, dof_fstop=4.0)

    # Portal final lock position centered at (0, -0.48, z_portal) — inset 0.4% inside W_IN so zero bevel leaks
    y_portal = -0.48
    z_portal = z_center  # centred on well/frame centre (was 0.42+2*CELL=1.66, low inset)
    cam_end = Vector((0.0, y_portal - 0.07 - D_LOCK * 0.995, z_portal))

    def drop_curve(f: float, f_start: float, f_land: float, z_from: float, z_to: float) -> tuple[float, float]:
        """Returns (z, squash_z) with crisp gravity drop + damped elastic jelly bounce on landing."""
        if f <= f_start:
            return z_from, 1.0
        if f < f_land:
            u = (f - f_start) / (f_land - f_start)
            return z_from + (z_to - z_from) * (u * u), 1.0 + 0.07 * u
        dt = (f - f_land) / 60.0
        wob = math.exp(-dt * 9.5) * math.cos(dt * 34.0)
        sq = 1.0 - 0.19 * wob
        # Keep bottom face pinned during squash
        return z_to - 0.04 * (1.0 - sq), sq

    ax, az = grid_xy(0.5, 3.0)
    bx, bz = grid_xy(4.0, 3.0)
    cx, cz_c = grid_xy(2.0, 3.0)
    hx, hz = grid_xy(3.0, 1.5)

    for f in range(1, hb.TOTAL_FRAMES + 1):
        # Stack downward compression after flush Tetris lock at F0210 (compresses by 1 row = CELL over F0216..F0278)
        comp = CELL * hb.smoother((f - 216.0) / 62.0) if f >= 216 else 0.0
        comp_sq = 1.0 - 0.07 * math.sin(math.pi * hb.clamp((f - 210.0) / 22.0)) if 210 <= f <= 232 else 1.0

        for rt, wx, wz in static_roots:
            rt.location = (wx, 0.0, wz - comp)
            inv_xy = 1.0 / math.sqrt(max(0.5, comp_sq))
            rt.scale = (inv_xy, inv_xy, comp_sq)
            rt.keyframe_insert(data_path="location", frame=f)
            rt.keyframe_insert(data_path="scale", frame=f)

        # Drop A: already mid-drop at F0001 (z = az + 1.45), lands at F0024!
        za, sqa = drop_curve(float(f), -14.0, 24.0, az + 2.35, az)
        drop_a_rt.location = (ax, 0.0, za - comp)
        drop_a_rt.scale = (1.0 / math.sqrt(sqa), 1.0 / math.sqrt(sqa), sqa * comp_sq)
        drop_a_rt.keyframe_insert(data_path="location", frame=f)
        drop_a_rt.keyframe_insert(data_path="scale", frame=f)

        # Drop B: already mid-drop higher up at F0001, lands at F0068!
        zb, sqb = drop_curve(float(f), -6.0, 68.0, bz + 3.10, bz)
        drop_b_rt.location = (bx, 0.0, zb - comp)
        drop_b_rt.scale = (1.0 / math.sqrt(sqb), 1.0 / math.sqrt(sqb), sqb * comp_sq)
        drop_b_rt.keyframe_insert(data_path="location", frame=f)
        drop_b_rt.keyframe_insert(data_path="scale", frame=f)

        # Drop C: enters from top at F0054, lands at F0116!
        zc, sqc = drop_curve(float(f), 54.0, 116.0, cz_c + 3.80, cz_c)
        drop_c_rt.location = (cx, 0.0, zc - comp)
        drop_c_rt.scale = (1.0 / math.sqrt(sqc), 1.0 / math.sqrt(sqc), sqc * comp_sq)
        drop_c_rt.keyframe_insert(data_path="location", frame=f)
        drop_c_rt.keyframe_insert(data_path="scale", frame=f)

        # HERO FINAL I-PIECE (4-tall ruby jewel):
        # F0112..F0170: drops toward open vertical I-slot (col 3), slightly off-center (+0.085m)
        # F0170..F0194 (24f = 0.40s hesitation beat!): catches on chamfered lip at top of row 3,
        #   tilts & jiggles elastically for 0.40s!
        # F0194..F0210: slips into slot and squishes flush into perfection at F0210!
        z_lip = hz + 2.02 * CELL
        if f < 112:
            xh, zh, roty, sqh = hx + 0.085, hz + 5.60, 0.0, 1.0
        elif f < 170:
            u = (f - 112.0) / 58.0
            xh = hx + 0.085
            zh = (hz + 5.60) + (z_lip - (hz + 5.60)) * (u * u)
            roty = 0.0
            sqh = 1.0 + 0.06 * u
        elif f <= 194:
            # 24-frame (0.40s) lip-catch elastic jiggle!
            u = (f - 170.0) / 24.0
            jig = math.exp(-u * 1.8) * math.sin(u * math.tau * 3.2)
            xh = hx + 0.085 * (1.0 - 0.65 * hb.smooth((u - 0.62) / 0.38)) + 0.018 * jig
            zh = z_lip - 0.035 * math.sin(u * math.pi) + 0.024 * jig
            roty = math.radians(4.8 * (1.0 - hb.smooth((u - 0.70) / 0.30)) + 2.6 * jig)
            sqh = 1.0 - 0.11 * abs(jig)
        elif f < 210:
            u = (f - 194.0) / 16.0
            e = u * u * (2.2 - 1.2 * u)
            xh = hx + 0.028 * (1.0 - hb.smooth(u))
            zh = z_lip + (hz - z_lip) * e
            roty = 0.0
            sqh = 1.08 - 0.08 * u
        else:
            dt = (f - 210.0) / 60.0
            wob = math.exp(-dt * 9.0) * math.cos(dt * 32.0)
            xh = hx
            sqh = (1.0 - 0.21 * wob) * comp_sq
            zh = hz - 0.05 * (1.0 - sqh) - comp
            roty = 0.0

        hero_i_rt.location = (xh, 0.0, zh)
        hero_i_rt.rotation_euler = (0.0, roty, 0.0)
        hero_i_rt.scale = (1.0 / math.sqrt(max(0.5, sqh)), 1.0 / math.sqrt(max(0.5, sqh)), sqh)
        hero_i_rt.keyframe_insert(data_path="location", frame=f)
        hero_i_rt.keyframe_insert(data_path="rotation_euler", frame=f)
        hero_i_rt.keyframe_insert(data_path="scale", frame=f)

        # Droste portal: full-frame from its first visible frame, revealed by dissolve only.
        # (Old code scaled a 1.98-wide tablet 0.20->1.0 at z=1.66 while the camera dolly
        # lagged ~110 frames behind it -- that is the smaller inset well in F0228-F0341.)
        if f < 214:
            portal.location = (0.0, 2.5, z_portal)  # hidden behind back wall before row clear!
            portal.scale = (0.01, 0.01, 0.01)
            fade_fac = 0.0
        else:
            portal.location = (0.0, y_portal, z_portal)
            portal.scale = (1.0, 1.0, 1.0)
            fade_fac = hb.smoother((f - 214.0) / 86.0)  # F0214..F0300 dissolve to Frame 1
        portal.keyframe_insert(data_path="location", frame=f)
        portal.keyframe_insert(data_path="scale", frame=f)
        fade_mix.inputs["Fac"].default_value = fade_fac
        fade_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

        # Crossfade portal front face PBR -> pure Emission(1.0) over F0330..F0360
        fac = hb.smooth((f - 330.0) / 30.0) if f >= 330 else 0.0
        droste_mix.inputs["Fac"].default_value = fac
        droste_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

        # Camera subtle anticipation breathe + seamless Droste glide into portal at virtual F0361
        if f <= 222:
            t_b = hb.smooth((f - 1.0) / 221.0)
            c_loc = cam_start + Vector((0.0, 0.42 * t_b, -0.06 * t_b))
            tgt = look_start.lerp(Vector((0.15, 0.0, z_center - 0.12)), hb.smooth((f - 120.0) / 75.0))
            cam.location = c_loc
            cam.rotation_euler = (tgt - c_loc).to_track_quat("-Z", "Y").to_euler("XYZ")
            cam.data.dof.use_dof = True
            cam.data.dof.aperture_fstop = 4.0
            cam.data.dof.focus_distance = abs(c_loc.y)
        else:
            p222 = cam_start + Vector((0.0, 0.42, -0.06))
            tgt222 = Vector((0.15, 0.0, z_center - 0.12))
            q222 = (tgt222 - p222).to_track_quat("-Z", "Y")
            q_end = (Vector((0.0, y_portal, z_portal)) - cam_end).to_track_quat("-Z", "Y")

            s_xz = hb.smoother(hb.clamp((f - 222.0) / (348.0 - 222.0)))
            u_y = (f - 222.0) / (361.0 - 222.0)  # virtual F0361 target
            e_y = 0.25 * u_y + 0.75 * (u_y ** 1.45)

            cx_c = p222.x + (cam_end.x - p222.x) * s_xz
            cy_c = p222.y + (cam_end.y - p222.y) * e_y
            cz_c2 = p222.z + (cam_end.z - p222.z) * s_xz
            cam.location = Vector((cx_c, cy_c, cz_c2))
            cam.rotation_euler = q222.slerp(q_end, s_xz).to_euler("XYZ")
            cam.data.dof.aperture_fstop = 4.0 + 24.0 * hb.smooth((f - 270.0) / 55.0)
            cam.data.dof.focus_distance = max(0.2, abs(cy_c - (y_portal - 0.07)))
            if f >= 332:
                cam.data.dof.use_dof = False

        cam.keyframe_insert(data_path="location", frame=f)
        cam.keyframe_insert(data_path="rotation_euler", frame=f)
        cam.data.dof.keyframe_insert(data_path="use_dof", frame=f)
        cam.data.dof.keyframe_insert(data_path="aperture_fstop", frame=f)
        cam.data.dof.keyframe_insert(data_path="focus_distance", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"

    # Bake real Blender Softbody Lattice physics across all 360 frames so random-access frame_set works!
    for obj in bpy.data.objects:
        for mod in obj.modifiers:
            if mod.type == "SOFT_BODY":
                mod.point_cache.frame_start = 1
                mod.point_cache.frame_end = hb.TOTAL_FRAMES
    bpy.ops.ptcache.bake_all(bake=True)


def main():
    args = hb.parse_cli_args({"out_dir": ""})
    rnd = args["round"]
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

    # PASS 1: 32-bit float Linear OpenEXR of Frame 1
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=True, motion_blur=True, shutter=0.35, caustics=True)
    build_and_animate(scene, exr_path=None)
    scene.frame_set(1)
    scene.render.filepath = exr_path
    bpy.ops.render.render(write_still=True)

    # PASS 2: Full scene with 32-bit Linear EXR mapped onto the crystal-jelly clear portal
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35, caustics=True)
    build_and_animate(scene, exr_path=exr_path)

    if rnd == "r1":
        frames = [1, 182, 360]
    elif rnd == "r2":
        frames = hb.r2_frame_list()
    else:
        frames = list(range(1, hb.TOTAL_FRAMES + 1))

    for f in frames:
        scene.render.use_motion_blur = (f < 345)
        scene.frame_set(int(f))
        scene.render.filepath = os.path.join(out_dir, f"frame_{int(f):04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
