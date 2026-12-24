"""
04_penrose_stair_25d/build.py — ARCHITECTURAL PENROSE STAIR BALL (2.5D ORTHO, Cycles Metal)

Spec:
- Monument-Valley luxury palette: textured warm terracotta plaster pillars, matte cream stone
  treads (>=4 bevel segments), deep teal ambient shadow bounce, brushed-brass handrails.
- 12 countable beveled steps in a 4-flight Penrose impossible loop under strict ORTHO camera
  (rot_x = 54.7356103 deg, rot_z = 45.0 deg).
- Exact isometric ray shift (+2.16, -2.16, +2.16) parallel to camera sightline (-1, +1, -1)/sqrt(3)
  so Step 12 connects seamlessly to Step 1 at identical orthographic scale with zero kink.
- F0001: Mirror-polished gold sphere mid-hop off Step #4 of 12 (8 left) with squash-and-stretch.
- 90-95% Beat (F0270-F0292, 22f): Higher launch + 22-frame slow-mo apex hang-time before Step 12.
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

ISO_X = math.atan(math.sqrt(2.0))  # 54.735610317245346 deg
ISO_Z = math.pi * 0.25             # 45.0 deg
RISE = 0.18                        # 12 * 0.18 = 2.16 exact isometric shift!
SHIFT_VEC = Vector((2.16, -2.16, 2.16))
BALL_R = 0.25


def compute_12_steps() -> list[dict]:
    """
    Returns the 12 ascending steps around the 4-flight Penrose loop:
    - Flight 1 (Steps 1..3): Back-Top (0,0,0) -> Front-Left (0, -4.80, 0.54)
    - Flight 2 (Steps 4..6): Front-Left -> Front-Bottom (4.80, -4.80, 1.08)
    - Flight 3 (Steps 7..9): Front-Bottom -> Right (4.80, -2.16, 1.62)
    - Flight 4 (Steps 10..12): Right -> Back-Top (+2.16, -2.16, +2.16) == (0,0,0) + SHIFT_VEC!
    """
    steps = []
    # Flight 1 (-Y, 3 steps of 1.60)
    for j in range(1, 4):
        steps.append({"pos": Vector((0.0, -1.60 * j, RISE * j)), "sx": 1.08, "sy": 1.54, "flight": 1})
    # Flight 2 (+X, 3 steps of 1.60)
    for j in range(1, 4):
        steps.append({"pos": Vector((1.60 * j, -4.80, 0.54 + RISE * j)), "sx": 1.54, "sy": 1.08, "flight": 2})
    # Flight 3 (+Y, 3 steps of 0.88 -> -4.80 + 2.64 = -2.16)
    for j in range(1, 4):
        steps.append({"pos": Vector((4.80, -4.80 + 0.88 * j, 1.08 + RISE * j)), "sx": 1.08, "sy": 0.84, "flight": 3})
    # Flight 4 (-X, 3 steps of 0.88 -> 4.80 - 2.64 = +2.16)
    for j in range(1, 4):
        steps.append({"pos": Vector((4.80 - 0.88 * j, -2.16, 1.62 + RISE * j)), "sx": 0.84, "sy": 1.08, "flight": 4})
    return steps


def setup_monument_studio(scene):
    """Deep Monument-Valley teal-midnight world + warm 3000K sun-key + teal architectural bounce."""
    world = bpy.data.worlds.new("MonumentWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.018, 0.068, 0.095, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.042, 0.135, 0.175, 1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 1.05
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Window"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Y"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm golden architectural sunlight from upper-left (-X, -Y, +Z) so shadows fall away from the back-top split!
    sun_d = bpy.data.lights.new("WarmSunKey", type="SUN")
    sun_d.energy = 3.85
    sun_d.color = (1.0, 0.86, 0.68)
    sun_d.angle = math.radians(6.5)
    sun = bpy.data.objects.new("WarmSunKey", sun_d)
    scene.collection.objects.link(sun)
    sun.rotation_euler = (Vector((1.0, 0.85, -1.35))).to_track_quat("-Z", "Y").to_euler()

    # Deep teal ambient occlusion bounce fill from lower-right
    fill_d = bpy.data.lights.new("TealBounce", type="AREA")
    fill_d.energy = 920.0
    fill_d.color = (0.28, 0.78, 0.88)
    fill_d.shape = "RECTANGLE"
    fill_d.size = 12.0
    fill_d.size_y = 12.0
    fill = bpy.data.objects.new("TealBounce", fill_d)
    scene.collection.objects.link(fill)
    fill.location = Vector((10.0, 4.0, -3.0))
    fill.rotation_euler = (Vector((2.0, -2.5, 0.5)) - fill.location).to_track_quat("-Z", "Y").to_euler()

    # Overhead warm specular fill so the 24k mirror-gold sphere gleams at every hop apex
    top_d = bpy.data.lights.new("GoldTopSpec", type="AREA")
    top_d.energy = 740.0
    top_d.color = (1.0, 0.94, 0.82)
    top_d.size = 9.0
    top = bpy.data.objects.new("GoldTopSpec", top_d)
    scene.collection.objects.link(top)
    top.location = Vector((2.4, -2.4, 9.5))
    top.rotation_euler = (0.0, 0.0, 0.0)


def build_architecture(scene, steps: list[dict], terra_mat, cream_mat, brass_mat):
    """Builds the 12 beveled architectural columns + treads + brushed-brass handrails with clean apex depth cut."""
    base_z = -4.20
    tread_h = 0.13

    for idx, st in enumerate(steps):
        p = st["pos"]
        sx, sy = st["sx"], st["sy"]

        # Steps 11 & 12 (idx 10, 11) near the Back-Top Apex use shallow upper bridge pillars + shadow-cull
        # so they connect visually flush into Step 1's tall base column without occluding Step 1's cream tread!
        is_apex_bridge = (idx in (9, 10, 11))
        col_bot = (p.z - 0.52) if is_apex_bridge else base_z
        col_h = (p.z - tread_h) - col_bot

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(p.x, p.y, col_bot + col_h * 0.5))
        col = bpy.context.active_object
        col.name = f"Pillar_{idx+1}"
        col.scale = (sx * 0.94, sy * 0.94, col_h)
        bpy.ops.object.transform_apply(scale=True)
        bev = col.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.022
        bev.segments = 4
        col.data.materials.append(terra_mat)
        if is_apex_bridge:
            col.visible_shadow = False

        # Matte cream stone beveled step tread (top surface sits at exact z = p.z)
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(p.x, p.y, p.z - tread_h * 0.5))
        tread = bpy.context.active_object
        tread.name = f"StoneTread_{idx+1}"
        tread.scale = (sx, sy, tread_h)
        bpy.ops.object.transform_apply(scale=True)
        tbev = tread.modifiers.new("Bevel", "BEVEL")
        tbev.width = 0.028
        tbev.segments = 5
        tread.data.materials.append(cream_mat)
        if is_apex_bridge:
            tread.visible_shadow = False

    # Add tall foundational Back-Top corner pillar at (0, 0, 0) behind Step 12's bridge cap!
    p0_top = 0.0 - tread_h
    p0_h = p0_top - base_z
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, base_z + p0_h * 0.5))
    p0 = bpy.context.active_object
    p0.name = "ApexBasePillar"
    p0.scale = (1.02, 1.02, p0_h)
    bpy.ops.object.transform_apply(scale=True)
    p0_bev = p0.modifiers.new("Bevel", "BEVEL")
    p0_bev.width = 0.022
    p0_bev.segments = 4
    p0.data.materials.append(terra_mat)

    # Brushed-brass architectural handrails & posts along outer flights 1 & 2 for luxury detail
    rail_pts = [
        (Vector((-0.56, -0.75, 0.58)), Vector((-0.56, -4.85, 1.12))),
        (Vector((-0.52, -5.36, 1.12)), Vector((4.85, -5.36, 1.66))),
    ]
    for r_i, (a, b) in enumerate(rail_pts):
        mid = (a + b) * 0.5
        d = b - a
        bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.032, depth=d.length, location=mid)
        rail = bpy.context.active_object
        rail.name = f"BrassHandrail_{r_i+1}"
        rail.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        for poly in rail.data.polygons:
            poly.use_smooth = True
        rail.data.materials.append(brass_mat)
        for u_post in (0.04, 0.50, 0.96):
            pt = a.lerp(b, u_post)
            bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.024, depth=0.46, location=(pt.x, pt.y, pt.z - 0.23))
            post = bpy.context.active_object
            for poly in post.data.polygons:
                poly.use_smooth = True
            post.data.materials.append(brass_mat)


def hop_schedule_knots() -> list[tuple[float, int]]:
    """
    Frame knots for the 12-step closed lap starting & ending on Step #4 (idx=3):
    Wait: landing frames for steps [3, 4, 5, 6, 7, 8, 9, 10, 11, 0, 1, 2, 3]:
    Offset by -8 frames so at F0001 the gold sphere is already mid-hop off Step #4 (zero stall at seam!),
    and Hop #11 -> #12 spans F0260..F0298 with 22-frame slow-mo apex hang-time across F0270..F0292!
    """
    # 13 landing knots spanning exactly 360.0 frames (-7.0 -> +353.0, so f=1 is +8f past Step #4 launch,
    # and f=361 is +8f past Step #4 launch = exact cyclic lock!)
    return [
        (-7.0, 3),    # Step #4 (8 steps left to Step #12!)
        (26.0, 4),    # Step #5
        (59.0, 5),    # Step #6 (front-bottom corner)
        (92.0, 6),    # Step #7
        (125.0, 7),   # Step #8
        (158.0, 8),   # Step #9 (right corner)
        (192.0, 9),   # Step #10
        (226.0, 10),  # Step #11 (pre-summit launch pad!)
        (298.0, 11),  # Step #12 (72-frame grand summit hop with slow-mo hang F0270-F0292!)
        (313.0, 0),   # Step #1 (seamless ray-shifted Penrose drop-climb!)
        (327.0, 1),   # Step #2
        (340.0, 2),   # Step #3
        (353.0, 3),   # Step #4 -> continues into (-7 + 360 = 353 -> 386 = 26 + 360)!
        (386.0, 4),   # wrap knot so f in [353..360] interpolates identically to f in [-7..0]!
    ]


def eval_ball_state(f: float, steps: list[dict]) -> tuple[Vector, Vector]:
    knots = hop_schedule_knots()
    # Find active hop interval [f0, f1]
    seg_idx = 0
    for i in range(len(knots) - 1):
        if knots[i][0] <= f <= knots[i + 1][0]:
            seg_idx = i
            break

    f0, idx0 = knots[seg_idx]
    f1, idx1 = knots[seg_idx + 1]
    dur = f1 - f0
    u = hb.clamp((f - f0) / dur)

    p0 = steps[idx0]["pos"].copy()
    p1 = steps[idx1]["pos"].copy()

    # CRITICAL PENROSE SEAM TRICK:
    # When hopping from Step #12 (idx0 == 11, at (2.16, -2.16, 2.16)) to Step #1 (idx1 == 0, at (0, -1.60, 0.18)),
    # shift p0 by -SHIFT_VEC = (-2.16, +2.16, -2.16) -> (0, 0, 0)!
    # Because -SHIFT_VEC is strictly parallel to the ORTHO camera's viewing ray (-1, +1, -1),
    # shifting p0 -> (0, 0, 0) changes ZERO screen pixels at f = f0 while placing the ball
    # cleanly in front/above Step #1's true 3D stone tread!
    # Wait: keep the ball slightly closer to camera (+0.35 * SHIFT_VEC_UNIT) during the first 25% of hop 11->0
    # so it never clips Step 12's tread, then glide along the view ray to 0 offset!
    ray_lift = Vector((0.0, 0.0, 0.0))
    if idx0 == 11 and idx1 == 0:
        p0 = p0 - SHIFT_VEC  # (0, 0, 0), exact screen twin of Step 12!
        # Keep +1.0 * SHIFT_VEC at u=0 (in front of Step 12) and slide cleanly along camera ray to 0 at u=0.55!
        ray_lift = SHIFT_VEC * (1.0 - hb.smooth(u / 0.55))

    is_summit = (idx0 == 10 and idx1 == 11)

    # First 14% of hop interval is juicy impact squash & rebound launch on p0
    if u < 0.14:
        s_imp = u / 0.14
        sq_z = 1.0 - 0.24 * math.sin(math.pi * s_imp)
        sq_xy = 1.0 / math.sqrt(max(0.5, sq_z))
        pos = p0 + Vector((0.0, 0.0, BALL_R * sq_z)) + ray_lift
        return pos, Vector((sq_xy, sq_xy, sq_z))

    u_air = (u - 0.14) / 0.86
    if is_summit:
        # 22-frame slow-mo apex hang-time across F0270..F0292!
        # Time-warp u_air so horizontal & vertical motion linger gracefully near apex (u_air ~ 0.5)
        u_w = u_air + 0.20 * math.sin(math.tau * u_air) / math.tau
        # Wait: at u_air = 0.5, d(u_w)/d(u_air) = 1 + 0.20*cos(pi) = 0.80 -> let's use stronger slow-mo hang:
        u_w = u_air - 0.135 * math.sin(math.tau * u_air)
        # Note: d/du [u - 0.135*sin(2*pi*u)] at u=0.5 is 1 - 0.135*2*pi*(-1)... wait: sin(2*pi*u) has slope -2*pi at u=0.5!
        # So u + 0.115 * sin(2*pi*u) has slope 1 + 0.115*2*pi*cos(pi) = 1 - 0.72 = 0.28x slow-mo right at the apex!!
        u_w = hb.clamp(u_air + 0.115 * math.sin(math.tau * u_air))
        arc_h = 1.38
    else:
        u_w = u_air
        arc_h = 0.58

    pos_lin = p0.lerp(p1, u_w)
    z_arc = arc_h * 4.0 * u_w * (1.0 - u_w)
    stretch_z = 1.0 + (0.14 if is_summit else 0.09) * abs(1.0 - 2.0 * u_w) * math.sin(math.pi * u_w)
    sq_xy = 1.0 / math.sqrt(stretch_z)
    pos = pos_lin + Vector((0.0, 0.0, BALL_R * stretch_z + z_arc)) + ray_lift
    return pos, Vector((sq_xy, sq_xy, stretch_z))


def build_and_animate(scene):
    setup_monument_studio(scene)
    terra_mat = hb.make_architectural_stone_mat("WarmTerracotta", (0.76, 0.33, 0.22, 1.0), r_min=0.50, r_max=0.68)
    cream_mat = hb.make_architectural_stone_mat("MatteCreamStone", (0.95, 0.90, 0.80, 1.0), r_min=0.38, r_max=0.54)
    brass_mat = hb.make_brushed_brass_mat("MonumentBrass", gold=False)
    gold_ball_mat = hb.make_brushed_brass_mat("MirrorGoldSphere", gold=True)
    # Polish the hero gold sphere to mirror finish (r ~ 0.03..0.06)
    for n in gold_ball_mat.node_tree.nodes:
        if n.type == "MAP_RANGE":
            n.inputs["To Min"].default_value = 0.025
            n.inputs["To Max"].default_value = 0.065

    steps = compute_12_steps()
    build_architecture(scene, steps, terra_mat, cream_mat, brass_mat)

    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=BALL_R, location=(0, 0, 2))
    ball = bpy.context.active_object
    ball.name = "HeroGoldSphere"
    for p in ball.data.polygons:
        p.use_smooth = True
    ball.data.materials.append(gold_ball_mat)

    # Strict isometric ORTHO camera: rot_x = 54.7356103 deg, rot_z = 45.0 deg
    # Sightline passes through stair center (2.10, -3.10, 0.45) along (-1, +1, -1)
    center_pt = Vector((2.28, -3.18, 0.42))
    cam_loc = center_pt + Vector((18.0, -18.0, 18.0))
    cam_data = bpy.data.cameras.new("PenroseOrthoCam")
    cam_data.type = "ORTHO"
    cam_data.sensor_fit = "VERTICAL"
    cam_data.ortho_scale = 8.85  # fills ~87% of 9:16 vertical height with architectural tower + apex jump!
    cam_data.clip_start = 0.1
    cam_data.clip_end = 120.0
    cam = bpy.data.objects.new("PenroseOrthoCam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = cam_loc
    cam.rotation_euler = Euler((ISO_X, 0.0, ISO_Z), "XYZ")

    for f in range(1, hb.TOTAL_FRAMES + 1):
        pos, sc = eval_ball_state(float(f), steps)
        ball.location = pos
        ball.scale = sc
        ball.keyframe_insert(data_path="location", frame=f)
        ball.keyframe_insert(data_path="scale", frame=f)

    if ball.animation_data and ball.animation_data.action:
        for fc in getattr(ball.animation_data.action, "fcurves", []):
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"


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
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene)

    if rnd == "r1":
        frames = [1, 281, 360]
    elif rnd == "r2":
        frames = hb.r2_frame_list()
    else:
        frames = list(range(1, hb.TOTAL_FRAMES + 1))

    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
