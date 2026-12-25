"""
11_mercury_droplet_merge_3d/build.py — LIQUID-METAL MERCURY DROPLET MERGE (3D Metaballs, Cycles Metal)

Spec:
- 18 mirror-chrome liquid-metal droplets spiraling inward along a sculpted veined-obsidian
  vortex bowl with inlaid brushed-gold concentric rings, fusing organically via Blender's
  family-linked Metaball surface-tension solver.
- 90-95% tension beat (F0276..F0302, 26f = 0.43s): final twin mercury lobes orbit millimetres
  apart with elastic quadrupole surface-tension wobble before snapping into 1 giant, flawless
  liquid-metal mirror sphere at F0308!
- Seamless 2-Pass 32-bit float Linear OpenEXR Droste Lock: a precision 9:16 optical mirror
  meniscus window rises flush at the center of the merged mercury sphere (F0310..F0330) and
  crossfades PBR -> pure Emission(1.0) over F0330..F0360 as the camera dives along -Z with
  non-zero end velocity (0.25*u + 0.75*u^1.45) to exact d_lock at virtual F0361 == F0001!
- CLI flags: --metal <mercury|gold|copper>, --art-style <cinema|loopsoup>, --out-dir <path>,
  --round r1|r2|r3, --dry-build.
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

N_DROPLETS = 18
PORTAL_W = 0.86
PORTAL_BEV = 0.016
W_IN = PORTAL_W - 2.0 * PORTAL_BEV
H_IN = W_IN * (16.0 / 9.0)
PORTAL_H = H_IN + 2.0 * PORTAL_BEV
D_LOCK = hb.camera_lock_distance(H_IN)


def make_liquid_metal_mat(metal: str = "mercury", art_style: str = "cinema"):
    if art_style == "loopsoup":
        idx = 5 if metal == "mercury" else (2 if metal == "gold" else 4)
        return hb.make_loopsoup_cel_mat(f"LS_Metal_{metal}", hb.LOOPSOUP_PASTELS_LIN[idx])

    colors = {
        "mercury": (0.95, 0.97, 1.00, 1.0),
        "gold":    (1.00, 0.78, 0.28, 1.0),
        "copper":  (0.96, 0.50, 0.32, 1.0),
    }
    col = colors.get(metal, colors["mercury"])
    mat = bpy.data.materials.new(f"LiquidMetal_{metal}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = col
    bsdf.inputs["Metallic"].default_value = 1.0
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
        bsdf.inputs["Coat Roughness"].default_value = 0.01
    hb._add_micro_surface(nt, bsdf, scale=28.0, r_min=0.012, r_max=0.038, bump_dist=0.0005)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def bowl_z(r: float) -> float:
    """Smooth parabolic-hyperbolic vortex dish profile z(r)."""
    return 0.08 + 0.14 * (r ** 1.65)


def create_vortex_bowl(scene, bowl_mat, ring_mat):
    """Sculpted tall-framed elliptical/circular obsidian vortex basin with concentric gold inlays."""
    mesh = bpy.data.meshes.new("VortexBowlMesh")
    bm = bmesh.new()
    n_rings = 36
    n_segs = 96
    r_max = 3.25
    ring_verts = []

    # Center vertex
    v_center = bm.verts.new((0.0, 0.0, bowl_z(0.0)))
    for ir in range(1, n_rings + 1):
        rr = r_max * (ir / float(n_rings))
        zz = bowl_z(rr)
        # Elongate 1.32x along Y so the inclined 3/4 portrait camera sees an 88%-tall vertical oval arena!
        row = [bm.verts.new((rr * math.cos(k * math.tau / n_segs), rr * 1.32 * math.sin(k * math.tau / n_segs), zz)) for k in range(n_segs)]
        ring_verts.append(row)

    for k in range(n_segs):
        kn = (k + 1) % n_segs
        bm.faces.new((v_center, ring_verts[0][k], ring_verts[0][kn]))
    for ir in range(n_rings - 1):
        for k in range(n_segs):
            kn = (k + 1) % n_segs
            bm.faces.new((ring_verts[ir][k], ring_verts[ir + 1][k], ring_verts[ir + 1][kn], ring_verts[ir][kn]))

    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()

    bowl = bpy.data.objects.new("ObsidianVortexBowl", mesh)
    scene.collection.objects.link(bowl)
    bowl.data.materials.append(bowl_mat)

    # 4 concentric inlaid gold harmonic guide rings on the vortex slope
    for rr in (0.75, 1.38, 2.05, 2.75):
        bpy.ops.mesh.primitive_torus_add(
            major_segments=96,
            minor_segments=16,
            major_radius=rr,
            minor_radius=0.016,
            location=(0.0, 0.0, bowl_z(rr) + 0.006),
        )
        tr = bpy.context.active_object
        tr.scale = (1.0, 1.32, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        for p in tr.data.polygons:
            p.use_smooth = True
        tr.data.materials.append(ring_mat)

    return bowl


def create_reflection_light_dome(scene):
    """4 off-camera studio softbox strips so mirror-chrome mercury reflects rich contrast ribbons, never black."""
    specs = [
        ("MercSoftA", (-4.2, -2.5, 5.2), 1900.0, (1.0, 0.88, 0.72), 2.4, 7.5),
        ("MercSoftB", (+4.2, -2.0, 5.0), 1750.0, (0.70, 0.86, 1.00), 2.4, 7.5),
        ("MercSoftC", (0.0, +4.8, 4.6),  1600.0, (1.0, 0.95, 0.88), 7.2, 2.2),
        ("MercTopRing", (0.0, -0.4, 7.2), 1150.0, (0.94, 0.97, 1.00), 4.5, 4.5),
    ]
    for nm, loc, en, col, sx, sy in specs:
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = en
        ld.color = col
        ld.shape = "RECTANGLE"
        ld.size = sx
        ld.size_y = sy
        ob = bpy.data.objects.new(nm, ld)
        scene.collection.objects.link(ob)
        ob.location = Vector(loc)
        ob.rotation_euler = (Vector((0.0, 0.0, 0.4)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        ob.visible_camera = False


def create_droste_meniscus_portal(exr_path: str | None, metal_mat, droste_mat):
    """9:16 beveled mirror-meniscus tablet whose +Z top face maps pass1_frame0001.exr cleanly."""
    t_p = 0.06
    mesh = bpy.data.meshes.new("MercuryPortalMesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = v.co.x * PORTAL_W
        v.co.y = v.co.y * PORTAL_H
        v.co.z = v.co.z * t_p

    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=PORTAL_BEV, segments=4, profile=0.5, affect="EDGES")
    bm.faces.ensure_lookup_table()
    uv_layer = bm.loops.layers.uv.new("UVMap")

    for f in bm.faces:
        if f.normal.z > 0.999:
            f.material_index = 1
            for loop in f.loops:
                co = loop.vert.co
                u = (co.x + W_IN * 0.5) / W_IN
                v = (co.y + H_IN * 0.5) / H_IN
                loop[uv_layer].uv = (u, v)
        else:
            f.material_index = 0
        f.smooth = True

    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new("MercuryDrostePortal", mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(metal_mat)
    obj.data.materials.append(droste_mat)
    return obj


def droplet_state(idx: int, f: float) -> tuple[float, float, float, float]:
    """
    Returns (x, y, z, scale) for droplet idx in 0..17 at frame f:
    - F0001..F0276: 18 droplets spiral inward from outer rings (r ~ 1.25..2.55) into 2 twin lobes.
    - F0276..F0302 (26f = 0.43s tension beat!): 2 fat twin mercury lobes (odd vs even parity)
      orbit 0.24m apart with elastic surface-tension neck stretching, teasing full coalescence!
    - F0302..F0314: snap into 1 giant central mirror sphere at (0, 0, z_merge) with damped ringing!
    """
    ring_tier = idx % 3
    r0 = [2.42, 1.88, 1.36][ring_tier] + 0.06 * math.sin(idx * 2.1)
    ang0 = idx * (math.tau / float(N_DROPLETS)) + ring_tier * 0.28
    parity = 1.0 if (idx % 2 == 0) else -1.0

    if f <= 276.0:
        u = (f - 1.0) / 275.0
        # Logarithmic inward spiral collapsing toward twin lobes (r_lobe = 0.23)
        e = u * u * (2.1 - 1.1 * u)
        r_cur = r0 * (1.0 - e) + 0.23 * e
        ang_cur = ang0 + (2.65 + 0.35 * ring_tier) * math.tau * (u ** 1.25)
        # Funnel smoothly into 2 opposite phase angles (0 and pi + spin) as u -> 1
        lobe_ang = (math.pi * 0.5 if parity > 0 else -math.pi * 0.5) + 2.8 * math.tau * (u ** 1.25)
        mix_lobe = hb.smoother((u - 0.58) / 0.42)
        # Blend Cartesian coordinates so angle wrap never glitches
        x_sp, y_sp = r_cur * math.cos(ang_cur), r_cur * 1.30 * math.sin(ang_cur)
        x_lb, y_lb = 0.23 * math.cos(lobe_ang), 0.23 * math.sin(lobe_ang)
        x = x_sp * (1.0 - mix_lobe) + x_lb * mix_lobe
        y = y_sp * (1.0 - mix_lobe) + y_lb * mix_lobe
        rad_sc = 0.88 + 0.22 * mix_lobe
    elif f <= 302.0:
        # 26-frame surface-tension wobble beat between the 2 kissing mercury lobes!
        u = (f - 276.0) / 26.0
        base_a = (math.pi * 0.5 if parity > 0 else -math.pi * 0.5) + 2.8 * math.tau + u * math.pi * 1.35
        # Elastic breathing distance between the 2 lobes (stretching the liquid metaball neck!)
        sep = 0.23 - 0.04 * u + 0.042 * math.sin(u * math.tau * 2.5)
        x = sep * math.cos(base_a)
        y = sep * math.sin(base_a)
        rad_sc = 1.10 + 0.07 * math.cos(u * math.tau * 2.5)
    else:
        # Snap into 1 giant flawless central mirror sphere with damped surface-tension ringing!
        u = hb.smoother(hb.clamp((f - 302.0) / 10.0))
        dt = max(0.0, (f - 308.0) / 60.0)
        wob = math.exp(-dt * 9.5) * math.cos(dt * 36.0) if f >= 308.0 else 0.0
        sep = 0.19 * (1.0 - u) + 0.025 * wob
        base_a = (math.pi * 0.5 if parity > 0 else -math.pi * 0.5) + 2.8 * math.tau + math.pi * 1.35
        x = sep * math.cos(base_a)
        y = sep * math.sin(base_a)
        rad_sc = 1.10 + 0.26 * u - 0.06 * wob

    r_eff = math.hypot(x, y / 1.30)
    z = bowl_z(r_eff) + 0.19 * rad_sc
    return x, y, z, rad_sc


def build_and_animate(scene, exr_path: str | None, metal: str = "mercury", art_style: str = "cinema"):
    if art_style == "loopsoup":
        hb.setup_loopsoup_studio(scene, center=(0.0, 0.0, 0.5), floor_z=0.0)
        bowl_mat = hb.make_loopsoup_cel_mat("LS_Bowl", hb.LOOPSOUP_PASTELS_LIN[3], rim_ink=False)
        ring_mat = hb.make_loopsoup_cel_mat("LS_Inlay", hb.LOOPSOUP_PASTELS_LIN[2], rim_ink=False)
    else:
        hb.setup_cinema_studio(
            scene,
            center=(0.0, 0.0, 0.45),
            floor_kind="none",
            key_energy=1550.0,
            rim_energy=1350.0,
            fill_energy=620.0,
        )
        create_reflection_light_dome(scene)
        bowl_mat = hb.make_obsidian_marble_mat("VortexObsidian")
        ring_mat = hb.make_brushed_brass_mat("VortexGoldInlay", gold=True)

    metal_mat = make_liquid_metal_mat(metal=metal, art_style=art_style)
    create_vortex_bowl(scene, bowl_mat, ring_mat)

    # Create family-linked Blender Metaball droplets ("MercDrop", "MercDrop.001", ...)
    # Blender automatically fuses the entire family into one smooth liquid surface-tension mesh!
    droplet_objs = []
    for i in range(N_DROPLETS):
        mb = bpy.data.metaballs.new(f"MercMB_{i:02d}")
        if i == 0:
            mb.resolution = 0.045
            mb.render_resolution = 0.028
            mb.threshold = 0.60
            obj_name = "MercDrop"
        else:
            obj_name = f"MercDrop.{i:03d}"
        el = mb.elements.new(type="BALL")
        el.radius = 0.23
        el.stiffness = 2.0

        ob = bpy.data.objects.new(obj_name, mb)
        scene.collection.objects.link(ob)
        if i == 0:
            ob.data.materials.append(metal_mat)
        droplet_objs.append(ob)

    droste_mat, droste_mix = hb.make_droste_exr_mat(exr_path, name="MercuryDrosteEXR")
    portal = create_droste_meniscus_portal(exr_path, metal_mat, droste_mat)

    # Steep 3/4 overhead portrait camera framing 88% of the oval obsidian vortex arena
    cam_start = Vector((0.0, -4.65, 8.95))
    look_start = Vector((0.0, 0.08, 0.35))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_start,
        target=look_start,
        lens_mm=hb.LENS_MM,
        dof_fstop=3.2 if art_style == "cinema" else None,
    )

    q_end = Euler((0.0, 0.0, 0.0), "XYZ").to_quaternion()  # looking straight down -Z with +Y up!
    z_portal = 0.56
    cam_end = Vector((0.0, 0.0, z_portal + 0.03 + D_LOCK * 0.996))

    for f in range(1, hb.TOTAL_FRAMES + 1):
        for i, ob in enumerate(droplet_objs):
            dx, dy, dz, dsc = droplet_state(i, float(f))
            # Flatten central merged sphere slightly after F0316 so meniscus portal sits flush on top
            flat_z = 1.0 - 0.35 * hb.smooth((f - 316.0) / 22.0) if f >= 316 else 1.0
            ob.location = (dx, dy, dz * flat_z)
            ob.scale = (dsc, dsc, dsc * flat_z)
            ob.keyframe_insert(data_path="location", frame=f)
            ob.keyframe_insert(data_path="scale", frame=f)

        # Meniscus Droste portal emerges smoothly inside the merged sphere crown at F0310..F0330
        if f < 310:
            portal.location = (0.0, 0.0, -1.5)
            portal.scale = (0.01, 0.01, 0.01)
        else:
            up = hb.smoother((f - 310.0) / 20.0)
            portal.location = (0.0, 0.0, 0.25 + (z_portal - 0.25) * up)
            sc_p = 0.25 + 0.75 * up
            portal.scale = (sc_p, sc_p, 1.0)
        portal.keyframe_insert(data_path="location", frame=f)
        portal.keyframe_insert(data_path="scale", frame=f)

        fac = hb.smooth((f - 330.0) / 30.0) if f >= 330 else 0.0
        droste_mix.inputs["Fac"].default_value = fac
        droste_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

        if f <= 306:
            tb = hb.smooth((f - 1.0) / 305.0)
            c_loc = cam_start + Vector((0.0, 0.85 * tb, -1.15 * tb))
            tgt = look_start.lerp(Vector((0.0, 0.0, 0.42)), tb)
            cam.location = c_loc
            cam.rotation_euler = (tgt - c_loc).to_track_quat("-Z", "Y").to_euler("XYZ")
            if cam.data.dof.use_dof:
                cam.data.dof.aperture_fstop = 3.2
                cam.data.dof.focus_distance = (tgt - c_loc).length
        else:
            p306 = cam_start + Vector((0.0, 0.85, -1.15))
            q306 = (Vector((0.0, 0.0, 0.42)) - p306).to_track_quat("-Z", "Y")
            s_xy = hb.smoother(hb.clamp((f - 306.0) / (348.0 - 306.0)))
            u_z = (f - 306.0) / (361.0 - 306.0)  # virtual F0361 target!
            e_z = 0.25 * u_z + 0.75 * (u_z ** 1.45)

            cx_c = p306.x + (cam_end.x - p306.x) * s_xy
            cy_c = p306.y + (cam_end.y - p306.y) * s_xy
            cz_c = p306.z + (cam_end.z - p306.z) * e_z
            cam.location = Vector((cx_c, cy_c, cz_c))
            cam.rotation_euler = q306.slerp(q_end, s_xy).to_euler("XYZ")
            if art_style == "cinema":
                cam.data.dof.aperture_fstop = 3.2 + 26.0 * hb.smooth((f - 315.0) / 25.0)
                cam.data.dof.focus_distance = max(0.2, cz_c - (z_portal + 0.03))
                if f >= 334:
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
    args = hb.parse_cli_args({"metal": "mercury", "art_style": "cinema", "out_dir": ""})
    rnd = args["round"]
    base_dir = args["out_dir"] if args["out_dir"] else THIS_DIR

    w, h = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    spp = args["samples"] or (32 if rnd in ("r1", "r2") else 160)

    if args["dry_build"]:
        scene = hb.reset_scene()
        hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
        build_and_animate(scene, exr_path=None, metal=args["metal"], art_style=args["art_style"])
        deps = bpy.context.evaluated_depsgraph_get()
        for f_test in (1, 290, 310, 360):
            scene.frame_set(f_test)
            mb_eval = bpy.data.objects["MercDrop"].evaluated_get(deps)
            mesh_tmp = mb_eval.to_mesh()
            nv = len(mesh_tmp.vertices)
            mb_eval.to_mesh_clear()
            assert nv > 50, f"Metaball mesh empty at frame {f_test}"
        print(f"DRY_BUILD_OK engine=11_mercury_droplet_merge_3d objects={len(bpy.data.objects)} metal={args['metal']} style={args['art_style']}")
        return

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    os.makedirs(out_dir, exist_ok=True)
    exr_path = os.path.join(out_dir, "pass1_frame0001.exr")

    # PASS 1: Render Frame 1 as 32-bit float Linear OpenEXR
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=True, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=None, metal=args["metal"], art_style=args["art_style"])
    scene.frame_set(1)
    scene.render.filepath = exr_path
    bpy.ops.render.render(write_still=True)

    # PASS 2: Rebuild with 32-bit Linear EXR mapped onto central mercury meniscus portal
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=exr_path, metal=args["metal"], art_style=args["art_style"])

    frames = [1, 290, 360] if rnd == "r1" else (hb.r2_frame_list() if rnd == "r2" else list(range(1, hb.TOTAL_FRAMES + 1)))
    for f in frames:
        scene.render.use_motion_blur = (f < 345)
        scene.frame_set(int(f))
        scene.render.filepath = os.path.join(out_dir, f"frame_{int(f):04d}.png")
        bpy.ops.render.render(write_still=True)

    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
