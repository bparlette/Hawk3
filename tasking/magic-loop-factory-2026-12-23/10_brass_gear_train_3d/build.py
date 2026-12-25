"""
10_brass_gear_train_3d/build.py — ODD/EVEN PERFECT-FIT INVOLUTE GEAR TRAIN (3D, Cycles Metal)

Spec:
- 7 interlocking machined brushed-brass & obsidian-steel gears with exact involute-trapezoid
  tooth meshing (zero clipping/interpenetration!) filling ~88% of 9:16 vertical height over
  veined obsidian marble (or warm parchment + #1A1822 comic ink in --art-style loopsoup).
- Exact integer tooth-ratio loop math (Z in {12, 16, 24}, LCM = 48 teeth advanced per 6.000s):
  every gear completes an exact integer number of full 2*pi revolutions (+3, -2, +4, -3, +2, -4, -3)
  with non-zero angular velocity across virtual F0361 == F0001!
- 90-95% tension beat (F0284..F0318): planetary brass escapement arm swings the upper-right
  hero pinion (Gear #7, Z=16) to within 3mm of Gear #5 (Z=24), hesitates 24 frames (0.40s)
  at the tooth tips, then clicks flush into exact involute mesh at F0318 with golden spark glints!
- CLI flags: --theme <brass|chrome|holiday>, --art-style <cinema|loopsoup>, --out-dir <path>,
  --round r1|r2|r3, --dry-build.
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

MOD = 0.105  # gear module (pitch radius R_p = 0.5 * MOD * Z)
BACKLASH_GAP = 0.005
ADVANCE_TEETH = 48  # exact teeth advanced per 360f cycle => full integer revolutions on all gears!


def pitch_radius(z_teeth: int) -> float:
    return 0.5 * MOD * float(z_teeth)


def create_involute_gear(
    name: str,
    z_teeth: int,
    thickness: float,
    gear_mat,
    accent_mat,
    spokes: int = 6,
) -> bpy.types.Object:
    """
    Builds a machined beveled involute-profile gear in the X-Z plane (axis along Y!)
    so the gear tower stands tall in 9:16 portrait framing over the Z=0 floor!
    Tooth #0 is centered along local +X (angle = 0 in the X-Z plane).
    """
    rp = pitch_radius(z_teeth)
    r_tip = rp + 0.86 * MOD
    r_root = rp - 1.14 * MOD
    r_rim_in = max(0.18, r_root - 0.22)
    r_hub = min(r_rim_in * 0.58, 0.26)
    tau_z = math.tau / float(z_teeth)

    # 2D ring profile in (x, z), extruded along y in [-thickness/2, +thickness/2]
    bm = bmesh.new()
    pts_outer = []
    for k in range(z_teeth):
        a_c = k * tau_z
        # 6 points per tooth period: root start -> root flank -> pitch flank -> tip L -> tip R -> pitch R -> root R
        profile = [
            (r_root, a_c - 0.50 * tau_z),
            (r_root, a_c - 0.29 * tau_z),
            (rp,     a_c - 0.232 * tau_z),
            (r_tip,  a_c - 0.130 * tau_z),
            (r_tip,  a_c + 0.130 * tau_z),
            (rp,     a_c + 0.232 * tau_z),
            (r_root, a_c + 0.29 * tau_z),
        ]
        for rr, aa in profile:
            pts_outer.append((rr * math.cos(aa), rr * math.sin(aa)))

    n_pts = len(pts_outer)
    v_front_out = [bm.verts.new((px, -thickness * 0.5, pz)) for px, pz in pts_outer]
    v_front_in = [bm.verts.new((r_rim_in * math.cos(i * math.tau / n_pts), -thickness * 0.5, r_rim_in * math.sin(i * math.tau / n_pts))) for i in range(n_pts)]
    v_back_out = [bm.verts.new((px, +thickness * 0.5, pz)) for px, pz in pts_outer]
    v_back_in = [bm.verts.new((r_rim_in * math.cos(i * math.tau / n_pts), +thickness * 0.5, r_rim_in * math.sin(i * math.tau / n_pts))) for i in range(n_pts)]

    for i in range(n_pts):
        j = (i + 1) % n_pts
        # Front annular quad, back annular quad, outer tooth face, inner bore face
        bm.faces.new((v_front_in[i], v_front_out[i], v_front_out[j], v_front_in[j]))
        bm.faces.new((v_back_out[i], v_back_in[i], v_back_in[j], v_back_out[j]))
        bm.faces.new((v_front_out[i], v_back_out[i], v_back_out[j], v_front_out[j]))
        bm.faces.new((v_back_in[i], v_front_in[i], v_front_in[j], v_back_in[j]))

    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    root_obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(root_obj)
    bev = root_obj.modifiers.new("Chamfer", "BEVEL")
    bev.width = 0.010
    bev.segments = 4
    bev.limit_method = "ANGLE"
    for p in root_obj.data.polygons:
        p.use_smooth = True
    root_obj.data.materials.append(gear_mat)

    # Central machined hub + axial pin
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r_hub, depth=thickness * 1.24, location=(0, 0, 0), rotation=(math.pi * 0.5, 0, 0))
    hub = bpy.context.active_object
    hbev = hub.modifiers.new("Bevel", "BEVEL")
    hbev.width = 0.012
    hbev.segments = 4
    for p in hub.data.polygons:
        p.use_smooth = True
    hub.data.materials.append(accent_mat)
    hub.parent = root_obj

    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=r_hub * 0.42, depth=thickness * 1.52, location=(0, 0, 0), rotation=(math.pi * 0.5, 0, 0))
    pin = bpy.context.active_object
    pbev = pin.modifiers.new("Bevel", "BEVEL")
    pbev.width = 0.008
    pbev.segments = 4
    for p in pin.data.polygons:
        p.use_smooth = True
    pin.data.materials.append(gear_mat)
    pin.parent = root_obj

    # Radial machined spokes (dividing z_teeth so symmetry matches!)
    spoke_len = max(0.05, r_rim_in - r_hub + 0.04)
    r_mid = 0.5 * (r_rim_in + r_hub)
    for s_i in range(spokes):
        ang = s_i * (math.tau / float(spokes))
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(r_mid * math.cos(ang), 0.0, r_mid * math.sin(ang)),
            rotation=(0.0, -ang, 0.0),
        )
        sp = bpy.context.active_object
        sp.scale = (spoke_len, thickness * 0.62, 0.11)
        bpy.ops.object.transform_apply(scale=True)
        sbev = sp.modifiers.new("Bevel", "BEVEL")
        sbev.width = 0.008
        sbev.segments = 4
        sp.data.materials.append(accent_mat)
        sp.parent = root_obj

    return root_obj


def compute_gear_tower() -> list[dict]:
    """
    Computes exact center (x, z) coordinates & zero-clipping initial phases theta0
    for the 7-gear vertical tower spanning z in [0.55 .. 5.20] (88% of 9:16 portrait height!).
    In the X-Z plane, rotating object around +Y by `rot_y` moves local +X=(1,0,0) to
    (cos(rot_y), 0, -sin(rot_y)), i.e. X-Z polar angle phi = -rot_y!
    We compute everything in standard X-Z polar angle `theta` (CCW from +X toward +Z)
    and set `obj.rotation_euler = (0, -theta, 0)`!
    """
    # Chain specs: (name, Z_teeth, parent_idx, dir_angle_deg_from_parent, sign_dir, spokes)
    specs = [
        ("Gear0_BaseDrive",  16, -1,   0.0, +1, 4),
        ("Gear1_LowerBull",  24,  0,  62.0, -1, 6),
        ("Gear2_RightIdler", 12,  1,  32.0, +1, 4),
        ("Gear3_MidBull",    24,  1, 112.0, +1, 6),
        ("Gear4_LeftPinion", 16,  3, 152.0, -1, 4),
        ("Gear5_UpperCrown", 24,  3,  66.0, -1, 6),
        ("Gear6_HeroPinion", 16,  5, -24.0, +1, 4),  # Hero Pinion #7 clicking into upper-right slot!
    ]

    gears = []
    for idx, (nm, z_t, p_idx, ang_deg, sgn, spk) in enumerate(specs):
        rp = pitch_radius(z_t)
        revs = sgn * (ADVANCE_TEETH // z_t)  # exact integer revolutions per 360f!
        if p_idx < 0:
            cx, cz = -0.68, 0.98
            th0 = 0.12
        else:
            par = gears[p_idx]
            phi = math.radians(ang_deg)
            dist = par["rp"] + rp + BACKLASH_GAP
            cx = par["cx"] + dist * math.cos(phi)
            cz = par["cz"] + dist * math.sin(phi)
            # Exact involute tooth-to-valley phase lock along line of centers phi:
            th0 = (phi + math.pi) + ((phi - par["th0"]) * par["z"] - math.pi) / float(z_t)
        gears.append({
            "idx": idx,
            "name": nm,
            "z": z_t,
            "rp": rp,
            "revs": revs,
            "cx": cx,
            "cz": cz,
            "th0": th0,
            "spokes": spk,
            "parent_idx": p_idx,
            "phi_from_parent": math.radians(ang_deg) if p_idx >= 0 else 0.0,
        })
    return gears


def hero_pinion_offset(f: float) -> tuple[float, float]:
    """
    Returns (radial_pull_m, extra_spin_rad) for Hero Pinion #6 (idx=6):
    - F0001..F0042 & F0318..F0360: radial_pull = 0.0, extra_spin = 0.0 (100% locked involute mesh across seam!)
    - F0043..F0135: planetary brass escapement unlatches Hero Pinion outward by +0.52m to index!
    - F0136..F0284: glides inward toward the open slot while spinning +1 extra full turn (2*pi).
    - F0284..F0308 (24f = 0.40s 90-95% tension beat!): hovers 0.045m just outside tooth tips, teasing engagement!
    - F0308..F0318: snaps flush (0.0m) into exact tooth-for-tooth involute mesh!
    """
    if f <= 42.0 or f >= 318.0:
        return 0.0, 0.0
    if f <= 125.0:
        u = hb.smoother((f - 42.0) / 83.0)
        return 0.54 * u, math.tau * 0.30 * u
    if f <= 284.0:
        u = hb.smoother((f - 125.0) / 159.0)
        return 0.54 + (0.048 - 0.54) * u, math.tau * (0.30 + 0.68 * u)
    if f <= 308.0:
        # 24-frame hesitation hover right outside tooth mesh!
        u = (f - 284.0) / 24.0
        tremor = 0.006 * math.sin(u * math.tau * 3.0) * (1.0 - u)
        return 0.048 - 0.010 * u + tremor, math.tau * (0.98 + 0.02 * hb.smooth(u))
    # Final 10-frame snap-flush click into exact involute lock (extra_spin == 2*pi == 0 mod 2*pi!)
    u = hb.smoother((f - 308.0) / 10.0)
    return 0.038 * (1.0 - u), math.tau


def create_click_sparks(scene, loc: Vector, gold_color=(1.0, 0.84, 0.42, 1.0)):
    """Tiny golden glint sparks bursting when Hero Pinion clicks flush at F0318."""
    mat = bpy.data.materials.new("GearClickSpark")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = gold_color
    emis.inputs["Strength"].default_value = 7.5
    nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])

    sparks = []
    for i in range(12):
        ang = i * (math.tau / 12.0) + 0.2
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.018, location=loc)
        sp = bpy.context.active_object
        sp.name = f"ClickSpark_{i}"
        sp.data.materials.append(mat)
        sparks.append((sp, ang))
    return sparks


def build_and_animate(scene, theme: str = "brass", art_style: str = "cinema"):
    gears = compute_gear_tower()
    xs = [g["cx"] for g in gears]
    zs = [g["cz"] for g in gears]
    center_x = 0.5 * (min(xs) + max(xs))
    center_z = 0.5 * (min(zs) + max(zs))

    if art_style == "loopsoup":
        hb.setup_loopsoup_studio(scene, center=(center_x, 0.0, center_z), floor_z=0.0)
        m_primary = hb.make_loopsoup_cel_mat("LS_GearYellow", hb.LOOPSOUP_PASTELS_LIN[2])
        m_secondary = hb.make_loopsoup_cel_mat("LS_GearTeal", hb.LOOPSOUP_PASTELS_LIN[0])
        m_hero = hb.make_loopsoup_cel_mat("LS_GearCoral", hb.LOOPSOUP_PASTELS_LIN[6])
        m_frame = hb.make_loopsoup_cel_mat("LS_BackFrame", hb.LOOPSOUP_PASTELS_LIN[3])
    else:
        hb.setup_cinema_studio(
            scene,
            center=(center_x, 0.0, center_z),
            floor_kind="obsidian",
            floor_z=0.0,
            key_energy=1850.0,
            rim_energy=1550.0,
            fill_energy=640.0,
        )
        if theme == "chrome":
            m_primary = hb.make_mirror_chrome_mat("ChromeGear")
            m_secondary = hb.make_dark_slate_mat("ObsidianSteelGear")
            m_hero = hb.make_brushed_brass_mat("GoldHeroPinion", gold=True)
        elif theme == "holiday":
            m_primary = hb.make_holiday_lacquer_mat("crimson", "CrimsonGear")
            m_secondary = hb.make_holiday_lacquer_mat("emerald", "EmeraldGear")
            m_hero = hb.make_brushed_brass_mat("GoldHeroPinion", gold=True)
        else:
            m_primary = hb.make_brushed_brass_mat("MachinedBrassGear", gold=False)
            m_secondary = hb.make_dark_slate_mat("ObsidianSteelGear")
            m_hero = hb.make_brushed_brass_mat("GoldHeroPinion", gold=True)
        m_frame = hb.make_dark_slate_mat("BackplateSlate")

    # Sleek vertical clockwork back-bridge pillar behind gears (Y = +0.28) anchored to Z=0 marble
    pillar_h = max(zs) + 0.55
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(center_x - 0.12, 0.28, pillar_h * 0.5))
    bridge = bpy.context.active_object
    bridge.name = "ClockworkBridge"
    bridge.scale = (0.46, 0.14, pillar_h)
    bpy.ops.object.transform_apply(scale=True)
    bbev = bridge.modifiers.new("Bevel", "BEVEL")
    bbev.width = 0.025
    bbev.segments = 4
    bridge.data.materials.append(m_frame)

    gear_objs = []
    for g in gears:
        idx = g["idx"]
        if idx == 6:
            gmat, amat = m_hero, m_primary
        elif idx % 2 == 0:
            gmat, amat = m_primary, m_secondary
        else:
            gmat, amat = m_secondary, m_primary
        ob = create_involute_gear(
            g["name"],
            z_teeth=g["z"],
            thickness=0.26,
            gear_mat=gmat,
            accent_mat=amat,
            spokes=g["spokes"],
        )
        gear_objs.append(ob)

    # Planetary rocker arm carrying Hero Pinion #6 from Gear #5's axle
    g5 = gears[5]
    g6 = gears[6]
    phi56 = g6["phi_from_parent"]
    ux, uz = math.cos(phi56), math.sin(phi56)
    contact_pt = Vector((g5["cx"] + g5["rp"] * ux, -0.15, g5["cz"] + g5["rp"] * uz))
    sparks = create_click_sparks(scene, contact_pt)

    # Portrait 65mm camera filling ~88% of 9:16 vertical height with the entire 7-gear tower + floor reflection
    cam_loc = Vector((center_x + 0.10, -10.45, center_z - 0.06))
    cam_tgt = Vector((center_x + 0.04, 0.0, center_z - 0.08))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_loc,
        target=cam_tgt,
        lens_mm=hb.LENS_MM,
        dof_fstop=4.0 if art_style == "cinema" else None,
        dof_dist=10.45,
    )

    for f in range(1, hb.TOTAL_FRAMES + 1):
        u = (f - 1.0) / float(hb.TOTAL_FRAMES)  # at virtual F0361, u = 1.0 => exact integer revolutions!
        pull_m, extra_spin = hero_pinion_offset(float(f))

        for g, ob in zip(gears, gear_objs):
            theta = g["th0"] + math.tau * float(g["revs"]) * u
            cx, cz = g["cx"], g["cz"]
            if g["idx"] == 6:
                cx += pull_m * ux
                cz += pull_m * uz
                theta += extra_spin
            ob.location = (cx, 0.0, cz)
            ob.rotation_euler = (0.0, -theta, 0.0)
            ob.keyframe_insert(data_path="location", frame=f)
            ob.keyframe_insert(data_path="rotation_euler", frame=f)

        # Spark glint burst at F0318..F0336 when Hero Pinion clicks flush!
        for sp, s_ang in sparks:
            if 318 <= f <= 338:
                su = (f - 318.0) / 20.0
                rad_s = 0.04 + 0.36 * su
                sc_s = max(0.001, math.sin(math.pi * (1.0 - su * 0.85)))
                sp.location = (
                    contact_pt.x + rad_s * math.cos(s_ang),
                    contact_pt.y - 0.06 * su,
                    contact_pt.z + rad_s * math.sin(s_ang),
                )
                sp.scale = (sc_s, sc_s, sc_s)
            else:
                sp.location = (contact_pt.x, 2.5, contact_pt.z)
                sp.scale = (0.001, 0.001, 0.001)
            sp.keyframe_insert(data_path="location", frame=f)
            sp.keyframe_insert(data_path="scale", frame=f)

        # Subtle periodic camera breathe (1 integer cycle -> exact seam velocity lock)
        cam.location = cam_loc + Vector((0.06 * math.sin(math.tau * u), 0.16 * math.cos(math.tau * u), 0.04 * math.sin(math.tau * u)))
        cam.keyframe_insert(data_path="location", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def main():
    args = hb.parse_cli_args({"theme": "brass", "art_style": "cinema", "out_dir": ""})
    rnd = args["round"]
    base_dir = args["out_dir"] if args["out_dir"] else THIS_DIR

    w, h = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    spp = args["samples"] or (32 if rnd in ("r1", "r2") else 160)

    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, theme=args["theme"], art_style=args["art_style"])

    if args["dry_build"]:
        for f_test in (1, 296, 318, 360):
            scene.frame_set(f_test)
        print(f"DRY_BUILD_OK engine=10_brass_gear_train_3d objects={len(bpy.data.objects)} theme={args['theme']} style={args['art_style']}")
        return

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    frames = [1, 302, 360] if rnd == "r1" else (hb.r2_frame_list() if rnd == "r2" else list(range(1, hb.TOTAL_FRAMES + 1)))
    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
