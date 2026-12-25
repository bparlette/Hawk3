"""
12_concentric_ring_align_3d/build.py — CONCENTRIC NOTCH RING ALIGNMENT (3D Caustics, Cycles Metal)

Spec:
- 5 nested machined-brass & frosted-quartz spinning C-rings with exact coprime integer frequency
  ratios (6 : -5 : 4 : -3 : 2 revolutions per 6.000s cycle, gcd = 1, fastest inside -> slowest outside)
  filling ~88% of 9:16 vertical portrait height.
- All 5 notches converge into ONE single straight vertical chute down the -Z axis ONLY ONCE per
  6.0s cycle (around F0303..F0321), letting a mirror-24k-gold sphere plummet straight through all
  5 rings (5->4->3->2->1 countdown readable muted!) into an obsidian catch basin while a fresh
  identical gold sphere feeds seamlessly from the rear-top brass injector into the inner core's
  exact F0001 rolling position & velocity at virtual F0361 == F0001!
- Shadow Caustics + symmetric 3-point studio lighting + CLI flags:
    --theme <brass|obsidian|crystal>
    --art-style <cinema|loopsoup>
    --out-dir <path>
    --round r1|r2|r3
    --dry-build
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

Z_CENTER = 2.55
BALL_R = 0.145

# 5 concentric rings ordered from innermost (#1, idx=0) to outermost (#5, idx=4):
# (r_in, r_out, integer_revs_per_360f, exact_ball_pass_frame, gap_half_width_m)
RING_SPECS = [
    (0.32, 0.52, +6, 303.0, 0.22),  # Ring #1 (innermost fast core)
    (0.72, 0.94, -5, 307.5, 0.23),  # Ring #2 (frosted quartz)
    (1.14, 1.36, +4, 312.0, 0.24),  # Ring #3 (machined brass)
    (1.56, 1.78, -3, 316.5, 0.25),  # Ring #4 (frosted quartz)
    (1.98, 2.22, +2, 321.0, 0.26),  # Ring #5 (outermost crown)
]


def create_notched_c_ring(
    name: str,
    r_in: float,
    r_out: float,
    depth_y: float,
    gap_half_m: float,
    mat,
) -> bpy.types.Object:
    """
    Builds a beveled C-ring in the X-Z plane centered at local (0,0,0), with its open notch
    pointing straight DOWN (-Z, polar angle = -pi/2) when rotation_euler.y == 0!
    """
    r_mid = 0.5 * (r_in + r_out)
    gap_half_ang = math.asin(min(0.85, gap_half_m / r_mid))
    # Arc runs from (-pi/2 + gap_half_ang) around to (+3*pi/2 - gap_half_ang)
    a_start = -math.pi * 0.5 + gap_half_ang
    a_end = math.pi * 1.5 - gap_half_ang
    n_arc = 88

    bm = bmesh.new()
    front_in, front_out, back_in, back_out = [], [], [], []
    for k in range(n_arc + 1):
        ang = a_start + (a_end - a_start) * (k / float(n_arc))
        ca, sa = math.cos(ang), math.sin(ang)
        front_in.append(bm.verts.new((r_in * ca, -depth_y * 0.5, r_in * sa)))
        front_out.append(bm.verts.new((r_out * ca, -depth_y * 0.5, r_out * sa)))
        back_in.append(bm.verts.new((r_in * ca, +depth_y * 0.5, r_in * sa)))
        back_out.append(bm.verts.new((r_out * ca, +depth_y * 0.5, r_out * sa)))

    for k in range(n_arc):
        kn = k + 1
        bm.faces.new((front_in[k], front_out[k], front_out[kn], front_in[kn]))
        bm.faces.new((back_out[k], back_in[k], back_in[kn], back_out[kn]))
        bm.faces.new((front_out[k], back_out[k], back_out[kn], front_out[kn]))
        bm.faces.new((back_in[k], front_in[k], front_in[kn], back_in[kn]))

    # Close the two notch end-cap faces cleanly
    bm.faces.new((front_in[0], back_in[0], back_out[0], front_out[0]))
    bm.faces.new((front_out[-1], back_out[-1], back_in[-1], front_in[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))

    mesh = bpy.data.meshes.new(f"{name}_Mesh")
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    bev = obj.modifiers.new("Chamfer", "BEVEL")
    bev.width = 0.022
    bev.segments = 5
    bev.limit_method = "ANGLE"
    for p in obj.data.polygons:
        p.use_smooth = True
    obj.data.materials.append(mat)
    return obj


def ring_rot_y(spec_idx: int, f: float) -> float:
    """Exact integer revolutions per 360f locked to 0.0 rad at exact_ball_pass_frame!"""
    _, _, revs, f_pass, _ = RING_SPECS[spec_idx]
    u = (f - 1.0) / float(hb.TOTAL_FRAMES)
    u_pass = (f_pass - 1.0) / float(hb.TOTAL_FRAMES)
    return math.tau * float(revs) * (u - u_pass)


def active_ball_pos(f: float) -> Vector:
    """
    Ball A (starts inside innermost core Ring #1 at F0001):
    - F0001..F0298: orbits/rolls restlessly inside the inner core chamber (r_orbit = 0.165),
      oscillating slightly with rising excitement as the 5 notches converge at F0300!
    - F0299..F0338: plummets straight down -Z through all 5 aligned notches (z = 2.385 -> -1.40,
      cleanly below bottom camera frustum by F0336!).
    """
    r_orb = RING_SPECS[0][0] - BALL_R - 0.012  # 0.163m inside core
    if f <= 298.0:
        u = (f - 1.0) / 297.0
        # Gentle rolling sway around bottom of core chamber; dampens straight to X=0 by F0298!
        damp = 1.0 - hb.smoother((f - 265.0) / 33.0) if f > 265.0 else 1.0
        sway_ang = -math.pi * 0.5 + 0.52 * math.sin(math.tau * 3.0 * ((f - 1.0) / 360.0) + 0.35) * damp
        return Vector((r_orb * math.cos(sway_ang), 0.0, Z_CENTER + r_orb * math.sin(sway_ang)))

    # Gravity drop straight down X=0 through all 5 aligned notches!
    # Check z(f): at f=298, z = Z_CENTER - 0.163 = 2.387; at f=321 (Ring #5 r_out=2.22 -> Z_CENTER-2.22=0.33),
    # we want ball center at z ~ 0.33 at f=321 (dz = -2.057 over 23 frames!)
    dt_f = f - 298.0
    z_drop = (Z_CENTER - r_orb) - 0.022 * dt_f - 0.00295 * (dt_f * dt_f)
    return Vector((0.0, 0.0, z_drop))


def feeder_ball_pos(f: float) -> Vector:
    """
    Ball B (seamless replacement sphere entering after Ball A drops!):
    - F0001..F0322: parked invisibly off-screen above top / behind injector (z = 7.5).
    - F0323..F0361: glides down a sleek rear-center curved brass injector chute from
      (0.0, +0.95, 5.80) into the exact F0001 core position & velocity at virtual F0361!
    """
    if f < 322.0:
        return Vector((0.0, 1.5, 8.5))

    p_f1 = active_ball_pos(1.0)
    p_f2 = active_ball_pos(2.0)
    v_f1 = p_f2 - p_f1  # exact velocity per frame at F0001!

    T = 361.0 - 322.0  # 39 frames
    s = (f - 322.0) / T
    s2 = s * s
    s3 = s2 * s
    h00 = 2 * s3 - 3 * s2 + 1
    h10 = s3 - 2 * s2 + s
    h01 = -2 * s3 + 3 * s2
    h11 = s3 - s2

    p0 = Vector((0.0, 0.88, 5.65))
    v0 = Vector((0.0, -0.02, -0.11))
    return (
        p0 * h00
        + (v0 * T) * h10
        + p_f1 * h01
        + (v_f1 * T) * h11
    )


def build_and_animate(scene, theme: str = "brass", art_style: str = "cinema"):
    if art_style == "loopsoup":
        studio = hb.setup_loopsoup_studio(scene, center=(0.0, 0.0, Z_CENTER), floor_z=-0.35)
        mat_odd = hb.make_loopsoup_cel_mat("LS_RingMint", hb.LOOPSOUP_PASTELS_LIN[0])
        mat_even = hb.make_loopsoup_cel_mat("LS_RingPink", hb.LOOPSOUP_PASTELS_LIN[1])
        ball_mat = hb.make_loopsoup_cel_mat("LS_GoldBall", hb.LOOPSOUP_PASTELS_LIN[2])
        chute_mat = hb.make_loopsoup_cel_mat("LS_Chute", hb.LOOPSOUP_PASTELS_LIN[3])
    else:
        studio = hb.setup_cinema_studio(
            scene,
            center=(0.0, 0.0, Z_CENTER),
            floor_kind="obsidian",
            floor_z=-0.35,
            key_energy=1950.0,
            rim_energy=1750.0,
            fill_energy=720.0,
        )
        if theme == "obsidian":
            mat_odd = hb.make_dark_slate_mat("ObsidianRing")
            mat_even = hb.make_frosted_quartz_mat("QuartzRingObs", roughness_range=(0.02, 0.05))
        elif theme == "crystal":
            mat_odd = hb.make_frosted_quartz_mat("CrystalRingA", roughness_range=(0.01, 0.03))
            mat_even = hb.make_refractive_jelly_mat("AmberCrystalRing", (1.0, 0.62, 0.14, 1.0), ior=1.52, sss=0.06)
        else:
            mat_odd = hb.make_brushed_brass_mat("MachinedBrassRing", gold=False)
            mat_even = hb.make_frosted_quartz_mat("FrostedQuartzRing", roughness_range=(0.018, 0.045))
        ball_mat = hb.make_brushed_brass_mat("MirrorGoldDropBall", gold=True)
        for n in ball_mat.node_tree.nodes:
            if n.type == "MAP_RANGE":
                n.inputs["To Min"].default_value = 0.02
                n.inputs["To Max"].default_value = 0.055
        chute_mat = hb.make_dark_slate_mat("InjectorSlate")

    ring_objs = []
    caustic_casters = []
    for idx, (r_in, r_out, _revs, _fpass, gap_hw) in enumerate(RING_SPECS):
        rmat = mat_odd if (idx % 2 == 0) else mat_even
        ob = create_notched_c_ring(f"ConcentricRing_{idx+1}", r_in, r_out, depth_y=0.42, gap_half_m=gap_hw, mat=rmat)
        ob.location = (0.0, 0.0, Z_CENTER)
        ring_objs.append(ob)
        if idx % 2 == 1 or theme == "crystal":
            caustic_casters.append(ob)

    # Subtle dark rear mounting halo ring behind Y = +0.34
    bpy.ops.mesh.primitive_torus_add(
        major_segments=96,
        minor_segments=16,
        major_radius=2.24,
        minor_radius=0.045,
        location=(0.0, 0.34, Z_CENTER),
        rotation=(math.pi * 0.5, 0.0, 0.0),
    )
    halo = bpy.context.active_object
    for p in halo.data.polygons:
        p.use_smooth = True
    halo.data.materials.append(chute_mat)

    if art_style == "cinema" and caustic_casters:
        receivers = [r for i, r in enumerate(ring_objs) if i % 2 == 0]
        if studio.get("floor"):
            receivers.append(studio["floor"])
        hb.enable_shadow_caustics(scene, lights=[studio["key"]], casters=caustic_casters, receivers=receivers)

    # Two identical mirror-gold spheres (Ball A active -> drops out; Ball B feeds into core seamlessly!)
    balls = []
    for nm in ("GoldSphere_Active", "GoldSphere_Feeder"):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=BALL_R, location=(0, 0, Z_CENTER))
        b = bpy.context.active_object
        b.name = nm
        for p in b.data.polygons:
            p.use_smooth = True
        b.data.materials.append(ball_mat)
        balls.append(b)

    # Portrait 65mm camera filling ~88% vertical height with the 4.44m ring assembly + drop chute
    cam_loc = Vector((0.0, -9.65, Z_CENTER - 0.14))
    cam_tgt = Vector((0.0, 0.0, Z_CENTER - 0.14))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_loc,
        target=cam_tgt,
        lens_mm=hb.LENS_MM,
        dof_fstop=4.2 if art_style == "cinema" else None,
        dof_dist=9.65,
    )

    for f in range(1, hb.TOTAL_FRAMES + 1):
        for idx, ob in enumerate(ring_objs):
            ob.rotation_euler = (0.0, ring_rot_y(idx, float(f)), 0.0)
            ob.keyframe_insert(data_path="rotation_euler", frame=f)

        balls[0].location = active_ball_pos(float(f))
        balls[1].location = feeder_ball_pos(float(f))
        balls[0].keyframe_insert(data_path="location", frame=f)
        balls[1].keyframe_insert(data_path="location", frame=f)

        u = (f - 1.0) / float(hb.TOTAL_FRAMES)
        cam.location = cam_loc + Vector((0.05 * math.sin(math.tau * u), 0.14 * math.cos(math.tau * u), 0.0))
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
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35, caustics=(args["art_style"] == "cinema"))
    build_and_animate(scene, theme=args["theme"], art_style=args["art_style"])

    if args["dry_build"]:
        for f_test in (1, 303, 315, 360):
            scene.frame_set(f_test)
        # Verify exact seam position match between Feeder(361) and Active(1)
        err = (feeder_ball_pos(361.0) - active_ball_pos(1.0)).length
        assert err < 1e-6, f"Feeder seam mismatch: {err}"
        print(f"DRY_BUILD_OK engine=12_concentric_ring_align_3d objects={len(bpy.data.objects)} seam_err={err:.2e} theme={args['theme']} style={args['art_style']}")
        return

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    frames = [1, 308, 360] if rnd == "r1" else (hb.r2_frame_list() if rnd == "r2" else list(range(1, hb.TOTAL_FRAMES + 1)))
    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
