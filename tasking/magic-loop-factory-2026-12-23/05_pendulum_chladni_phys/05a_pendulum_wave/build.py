"""
05_pendulum_chladni_phys/05a_pendulum_wave/build.py — 15-SPHERE PENDULUM WAVE CORRIDOR (3D, Cycles Metal)

Spec:
- 15 alternating mirror-chrome & brushed-24k-gold spheres suspended by taut metallic V-filaments
  from an overhead machined-brass gantry in a dramatic chiaroscuro 9:16 down-the-barrel corridor
  over reflective veined obsidian marble.
- Exact harmonic integer period math: N_i = 6 + i oscillations per 6.000s (360 frames, i = 0..14),
  guaranteeing bit-exact phase & velocity lock at virtual F0361 == F0001.
- F0001 opens mid-chaos (double-helix wave); F0280-F0320 builds intense near-alignment tension;
  F0325 snaps all 15 spheres into one razor-straight illuminated line wave at peak velocity
  that fans smoothly back into Frame 1 across the seam!
"""

import math
import os
import sys
import bpy
from mathutils import Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(os.path.dirname(THIS_DIR))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

N_BALLS = 15
U_ALIGN = 0.90  # F0325 grand straight-line wave snap!
THETA_MAX = math.radians(23.5)


def build_and_animate(scene):
    studio = hb.setup_cinema_studio(
        scene,
        center=(0.0, 2.5, 2.15),
        floor_kind="obsidian",
        floor_z=0.0,
        key_energy=2100.0,
        rim_energy=1850.0,
        fill_energy=680.0,
        world_color=(0.006, 0.008, 0.014),
    )

    chrome_mat = hb.make_mirror_chrome_mat("PendulumMirrorChrome")
    gold_mat = hb.make_brushed_brass_mat("PendulumBrushedGold", gold=True)
    brass_frame_mat = hb.make_dark_slate_mat("GantryAnodizedSlate")
    wire_mat = hb.make_mirror_chrome_mat("TautFilament")

    # Overhead machined gantry rails along +Y (down-the-barrel corridor)
    z_top = 4.55
    rail_x = 1.48
    for sgn in (-1.0, 1.0):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(sgn * rail_x, 3.2, z_top))
        rail = bpy.context.active_object
        rail.name = f"GantryRail_{'L' if sgn < 0 else 'R'}"
        rail.scale = (0.14, 11.5, 0.14)
        bpy.ops.object.transform_apply(scale=True)
        bev = rail.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.02
        bev.segments = 4
        rail.data.materials.append(brass_frame_mat)

    # Subtle glowing golden center-plane laser strip inlaid in obsidian floor (X = 0)
    # so every harmonic center-crossing & the F0325 15-ball straight-line snap reads immediately!
    line_mat = bpy.data.materials.new("CenterHarmonicLine")
    line_mat.use_nodes = True
    nt = line_mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Color"].default_value = (1.0, 0.78, 0.34, 1.0)
    emis.inputs["Strength"].default_value = 2.4
    nt.links.new(emis.outputs["Emission"], out.inputs["Surface"])
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 3.2, 0.004))
    strip = bpy.context.active_object
    strip.scale = (0.028, 10.8, 0.008)
    bpy.ops.object.transform_apply(scale=True)
    strip.data.materials.append(line_mat)

    pendulums = []
    # In real physics L_i ~ 1 / N_i^2, which we compress slightly aesthetically so all 15 spheres
    # fill 86% of the 9:16 vertical corridor cleanly from foreground (i=0, N=6, lowest/largest arc)
    # to background (i=14, N=20, highest/fastest)
    for i in range(N_BALLS):
        y_i = -1.35 + i * 0.62
        # Foreground pendulums hang lower (L = 3.62 -> z_eq = 0.93), back pendulums hang higher (L = 2.15 -> z_eq = 2.40)
        frac = i / float(N_BALLS - 1)
        length_i = 3.62 - 1.48 * (frac ** 0.78)
        pivot_z = z_top

        # Pivot empty at (0, y_i, pivot_z) rotating around Y axis!
        piv = bpy.data.objects.new(f"Pivot_{i:02d}", None)
        scene.collection.objects.link(piv)
        piv.location = (0.0, y_i, pivot_z)

        # Sleek dark anodized crossbar so overhead ceiling stays dark chiaroscuro
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.016, depth=rail_x * 2.0, location=(0.0, y_i, pivot_z), rotation=(0.0, math.pi * 0.5, 0.0))
        bar = bpy.context.active_object
        bar.data.materials.append(brass_frame_mat)

        # Sphere at local (0, 0, -length_i) under pivot
        rad = 0.235 - 0.035 * frac
        bpy.ops.mesh.primitive_uv_sphere_add(segments=56, ring_count=28, radius=rad, location=(0.0, 0.0, -length_i))
        sph = bpy.context.active_object
        sph.name = f"PendulumSphere_{i:02d}"
        for p in sph.data.polygons:
            p.use_smooth = True
        sph.data.materials.append(gold_mat if (i % 2 == 0) else chrome_mat)
        sph.parent = piv

        # Small brass crown eyelet on top of sphere
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.042, depth=0.08, location=(0.0, 0.0, -length_i + rad))
        cap = bpy.context.active_object
        cap.data.materials.append(gold_mat)
        cap.parent = piv

        # Taut V-filament pair from (-rail_x*0.72, 0, 0) & (+rail_x*0.72, 0, 0) to (0, 0, -length_i + rad)
        # Wait: when rotating around Y at (0, y_i, pivot_z), a single central taut filament or narrow V-pair
        # attached to the pivot bar rotates cleanly without detaching! Let's use a narrow taut twin-wire from +-0.12m
        for sgn in (-1.0, 1.0):
            p_top = Vector((sgn * 0.10, 0.0, 0.0))
            p_bot = Vector((0.0, 0.0, -length_i + rad))
            d = p_bot - p_top
            bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0085, depth=d.length, location=(p_top + p_bot) * 0.5)
            wire = bpy.context.active_object
            wire.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
            wire.data.materials.append(wire_mat)
            wire.parent = piv

        pendulums.append((piv, 6 + i))

    # Down-the-barrel dramatic 9:16 portrait camera framing all 15 spheres + obsidian floor reflections (87% height, zero side clip)
    cam_loc = Vector((0.0, -9.15, 2.34))
    cam_tgt = Vector((0.0, 2.35, 1.78))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_loc,
        target=cam_tgt,
        lens_mm=58.0,
        dof_fstop=3.6,
        dof_dist=9.5,
    )

    for f in range(1, hb.TOTAL_FRAMES + 1):
        # u in [0, 359/360]; at virtual f = 361, u = 1.0 -> identical phase & velocity to f = 1 (u = 0.0)!
        u = (f - 1.0) / float(hb.TOTAL_FRAMES)
        for piv, n_osc in pendulums:
            theta = THETA_MAX * math.sin(math.tau * n_osc * (u - U_ALIGN))
            piv.rotation_euler = (0.0, theta, 0.0)
            piv.keyframe_insert(data_path="rotation_euler", frame=f)

        # Subtle periodic camera breathe (1 integer cycle per 360f -> exact match at F0361!)
        cam.location = cam_loc + Vector((0.08 * math.sin(math.tau * u), 0.14 * math.cos(math.tau * u), 0.0))
        cam.keyframe_insert(data_path="location", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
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
        frames = [1, 323, 360]
    elif rnd == "r2":
        frames = hb.r2_frame_list()
    else:
        frames = list(range(1, hb.TOTAL_FRAMES + 1))

    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
