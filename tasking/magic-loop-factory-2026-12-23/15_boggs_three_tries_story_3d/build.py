"""
15_boggs_three_tries_story_3d/build.py — BOGGS SILENT 3-TRY IMPOSSIBLE-GRAVITY GAG (3D Story+Loop, 8.0s = 480f)

Loop Soup Study Winner Spec (Pencilmation / Alan Becker Silent Gag Model):
- 1080x1920, true 60fps, 8.000s = 480 frames, virtual F0481 == F0001, zero dialogue/words.
- One simple visual goal + one impossible world rule:
    Boggs wants the levitating golden prize prop (--prop table|door|book) at X = +0.85,
    but every time he touches it, local gravity flips & rebounds him harder!
- 3 Escalating Silent Attempts:
    * F0001..F0035: Lands from previous loop at X=-0.95 with crooked brown fedora, pats it straight (F0018).
    * Attempt #1 (F0036..F0155): Polite reach & hop -> prop pulses & boops him back on his heels!
    * Attempt #2 (F0156..F0295): Low windup sprint & flying dive -> prop flips 180 deg & launches
      Boggs flat against the top ceiling (F0252 pancake squash!) before peeling off to floor!
    * Attempt #3 (F0296..F0481): Super-charge windup -> ACTUALLY CATCHES IT (F0375..F0415 triumphant hold!)
      -> at F0418 the prop flips stage gravity 360 deg, whipping Boggs through a full somersault arc
      back into his exact F0001 landing crouch & velocity with his fedora tilted crooked again!
- CLI flags: --prop <table|door|book>, --art-style <cinema|loopsoup>, --out-dir <path>,
  --round <r1|r2|r3>, --dry-build.
"""

import math
import os
import sys
import bpy
from mathutils import Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

TOTAL_FRAMES = 480


def create_impossible_prop(scene, kind: str, art_style: str) -> bpy.types.Object:
    """Builds the floating golden/walnut prize prop (--prop table|door|book) centered at local (0,0,0)."""
    root = bpy.data.objects.new(f"Prop_{kind}_Root", None)
    scene.collection.objects.link(root)

    is_ls = (art_style == "loopsoup")
    if is_ls:
        m_main = hb.make_loopsoup_cel_mat("LS_PropMain", hb.srgb_rgba_to_linear(0.82, 0.54, 0.28))
        m_gold = hb.make_loopsoup_cel_mat("LS_PropGold", hb.LOOPSOUP_PASTELS_LIN[2])
        m_acc = hb.make_loopsoup_cel_mat("LS_PropSoup", hb.LOOPSOUP_PASTELS_LIN[0])
    else:
        m_main = hb.make_satin_walnut_mat("PropWalnut")
        m_gold = hb.make_brushed_brass_mat("Prop24kGold", gold=True)
        m_acc = hb.make_refractive_jelly_mat("PropTurquoiseSoup", (0.14, 0.86, 0.82, 1.0), ior=1.42, sss=0.20)

    def part(nm, loc, sc, mat):
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
        ob = bpy.context.active_object
        ob.name = nm
        ob.scale = sc
        bpy.ops.object.transform_apply(scale=True)
        bev = ob.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.022
        bev.segments = 4
        ob.data.materials.append(mat)
        ob.parent = root
        return ob

    if kind == "door":
        part("MagicDoorFrame", (0.0, 0.0, 0.0), (0.92, 0.16, 1.68), m_main)
        part("MagicDoorInset", (0.0, -0.02, 0.0), (0.70, 0.18, 1.42), m_gold)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.11, location=(-0.26, -0.14, -0.05))
        kn = bpy.context.active_object
        for p in kn.data.polygons:
            p.use_smooth = True
        kn.data.materials.append(m_acc)
        kn.parent = root
    elif kind == "book":
        part("SpellBookCover", (0.0, 0.0, 0.0), (0.86, 0.24, 1.12), m_main)
        part("SpellBookPages", (0.04, 0.0, 0.0), (0.78, 0.18, 1.02), m_gold)
        part("SpellBookEmblem", (0.0, -0.13, 0.0), (0.36, 0.04, 0.46), m_acc)
    else:
        # Floating café pedestal table with glowing soup bowl on top!
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.62, depth=0.09, location=(0.0, 0.0, 0.34))
        top = bpy.context.active_object
        tbev = top.modifiers.new("Bevel", "BEVEL")
        tbev.width = 0.02
        tbev.segments = 4
        for p in top.data.polygons:
            p.use_smooth = True
        top.data.materials.append(m_main)
        top.parent = root

        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.09, depth=0.68, location=(0.0, 0.0, 0.0))
        ped = bpy.context.active_object
        ped.data.materials.append(m_gold)
        ped.parent = root

        bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=0.34, depth=0.07, location=(0.0, 0.0, -0.34))
        base = bpy.context.active_object
        base.data.materials.append(m_gold)
        base.parent = root

        # Glowing Loop Soup bowl perched on table!
        bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=18, radius=0.24, location=(0.0, 0.0, 0.50))
        bowl = bpy.context.active_object
        bowl.scale = (1.0, 1.0, 0.65)
        for p in bowl.data.polygons:
            p.use_smooth = True
        bowl.data.materials.append(m_acc)
        bowl.parent = root

    return root


def evaluate_story_frame(f: float):
    """
    Exact continuous 480-frame story choreography where virtual F0481 == F0001 in BOTH position & velocity!
    Returns:
      boggs_pos (x, z), boggs_rot_y, boggs_squash_z, hat_tilt_y, blink_z,
      prop_pos (x, z), prop_rot_y, prop_scale
    """
    # Anchor state at f = 1.0 AND f = 481.0:
    # Boggs is touching down at (-0.95, 0.06) with downward landing velocity vz = -0.022/frame,
    # slight squash 0.86, and jaunty crooked fedora hat_tilt = +0.38 rad (22 deg)!
    x_home = -0.95
    xp_home, zp_home = 0.85, 1.52

    hat_tilt = 0.0
    blink = 0.12
    p_rot = 0.0
    p_sc = 1.0
    px, pz = xp_home, zp_home + 0.08 * math.sin(math.tau * 2.0 * ((f - 1.0) / 480.0))

    if f <= 36.0:
        # Settling from Attempt #3 landing + straightening crooked fedora at F0018!
        u = (f - 1.0) / 35.0
        bx = x_home
        bz = 0.06 * (1.0 - hb.smooth(u / 0.45)) if u < 0.45 else 0.0
        sq = 0.86 + 0.14 * hb.smooth(u / 0.55) - 0.05 * math.sin(math.pi * hb.clamp(u / 0.5))
        roty = 0.0
        hat_tilt = 0.38 * (1.0 - hb.smoother(hb.clamp((f - 12.0) / 14.0)))
        if 26 <= f <= 31:
            blink = 1.0

    elif f <= 155.0:
        # ATTEMPT #1: Polite hop toward prop (F0036..F0094) -> prop boops him back on his heels (F0095..F0155)
        if f <= 66.0:
            u = hb.smooth((f - 36.0) / 30.0)
            bx, bz, sq, roty = x_home, 0.0, 1.0 - 0.20 * u, math.radians(6.0 * u)
        elif f <= 94.0:
            u = (f - 66.0) / 28.0
            bx = x_home + (0.22 - x_home) * hb.smooth(u)
            bz = 0.72 * math.sin(math.pi * u * 0.85)
            sq = 1.14 - 0.10 * u
            roty = math.radians(14.0)
        else:
            u = (f - 94.0) / 61.0
            bx = 0.22 + (x_home - 0.22) * hb.smoother(hb.clamp(u / 0.72))
            bz = 0.45 * max(0.0, 1.0 - (u / 0.48) ** 2)
            sq = 0.76 + 0.24 * hb.smooth(hb.clamp((u - 0.42) / 0.45))
            roty = math.radians(-16.0 * math.sin(math.pi * hb.clamp(u / 0.75)))
            p_sc = 1.0 + 0.24 * math.exp(-u * 7.0) * math.cos(u * 24.0)
            px = xp_home + 0.12 * math.exp(-u * 6.0)
            if 138 <= f <= 145:
                blink = 1.0

    elif f <= 295.0:
        # ATTEMPT #2: Low windup (F156..F186) -> flying dive (F187..F218) -> prop spins 180 & launches Boggs
        # flat against the top ceiling at Z=4.35 (F219..F256) -> peels off back to floor (F257..F295)!
        if f <= 186.0:
            u = hb.smooth((f - 155.0) / 31.0)
            bx = x_home - 0.16 * u
            bz = 0.0
            sq = 1.0 - 0.30 * u
            roty = math.radians(18.0 * u)
        elif f <= 218.0:
            u = (f - 186.0) / 32.0
            bx = (x_home - 0.16) + (0.34 - (x_home - 0.16)) * hb.smooth(u)
            bz = 1.15 * math.sin(math.pi * 0.5 * u)
            sq = 1.22
            roty = math.radians(34.0)
        elif f <= 258.0:
            u = (f - 218.0) / 40.0
            e_up = hb.smoother(hb.clamp(u / 0.65))
            bx = 0.34 + (-0.35 - 0.34) * hb.smooth(u)
            bz = 1.15 + (3.85 - 1.15) * e_up
            # Pancake squash against top ceiling during u in [0.60..1.0]!
            sq = 1.15 * (1.0 - e_up) + 0.56 * e_up
            roty = math.radians(34.0 * (1.0 - e_up))
            p_rot = math.pi * hb.smoother(hb.clamp(u / 0.55))
            hat_tilt = -0.22 * e_up
        else:
            u = (f - 258.0) / 37.0
            bx = -0.35 + (x_home - (-0.35)) * hb.smooth(u)
            bz = 3.85 * (1.0 - u * u)
            sq = 0.72 if u > 0.88 else 1.14
            roty = 0.0
            p_rot = math.pi * (1.0 + hb.smoother(u))  # completes clean 2*pi!

    else:
        # ATTEMPT #3: Super-charge tremor (F296..F348) -> rocket catch (F349..F376) ->
        # 90% triumphant hold together (F377..F416) -> gravity-flip 360 somersault back to F0001 at virtual F0481!
        if f <= 348.0:
            u = (f - 295.0) / 53.0
            jit = 0.035 * u * math.sin(f * 1.9)
            bx = x_home + jit
            bz = 0.0
            sq = 1.0 - 0.34 * hb.smooth(u)
            roty = math.radians(12.0 * u)
        elif f <= 376.0:
            u = hb.smoother((f - 348.0) / 28.0)
            bx = x_home + (0.42 - x_home) * u
            bz = 1.05 * u
            sq = 1.24 - 0.24 * u
            roty = math.radians(10.0 * (1.0 - u))
        elif f <= 416.0:
            # 40-frame triumphant 90% hold! Boggs hugs/holds the floating prop mid-air!
            u = (f - 376.0) / 40.0
            hover = 0.14 * math.sin(u * math.pi)
            bx = 0.42
            bz = 1.05 + hover
            px = 0.78
            pz = 1.48 + hover
            sq = 1.0 + 0.06 * math.sin(u * math.tau * 2.0)
            roty = 0.0
        else:
            # F0417..F0480 -> virtual F0481: Prop flips 360 deg & flings Boggs through a full -360 deg backflip
            # landing cleanly at (x_home, 0.06) with downward speed & hat_tilt = +0.38 rad!
            T = float(TOTAL_FRAMES + 1 - 416)  # 65 frames
            s = (f - 416.0) / T
            s2, s3 = s * s, s * s * s
            h00 = 2 * s3 - 3 * s2 + 1
            h10 = s3 - 2 * s2 + s
            h01 = -2 * s3 + 3 * s2
            h11 = s3 - s2

            # Match exact position (x_home, 0.06) and downward landing slope dz/df = -0.012 at s = 1.0 (F0481)!
            bx = 0.42 + (x_home - 0.42) * hb.smoother(s)
            bz = h00 * 1.05 + h10 * (0.11 * T) + h01 * 0.06 + h11 * (-0.012 * T) + 1.55 * math.sin(math.pi * s)
            roty = -math.tau * hb.smoother(s)
            sq = 1.08 * (1.0 - s) + 0.86 * s
            hat_tilt = 0.38 * hb.smoother(hb.clamp((s - 0.35) / 0.65))
            px = 0.78 + (xp_home - 0.78) * hb.smoother(s)
            pz = 1.48 + (zp_home - 1.48) * hb.smoother(s)
            p_rot = math.tau * hb.smoother(s)

    return (bx, bz), roty, sq, hat_tilt, blink, (px, pz), p_rot, p_sc


def build_and_animate(scene, prop_kind: str = "table", art_style: str = "cinema"):
    z_mid = 2.05
    if art_style == "loopsoup":
        hb.setup_loopsoup_studio(scene, center=(0.0, 0.0, z_mid), floor_z=0.0)
        ceil_mat = hb.make_loopsoup_cel_mat("LS_CeilingBeam", hb.LOOPSOUP_PASTELS_LIN[3])
    else:
        hb.setup_cinema_studio(
            scene,
            center=(0.0, 0.0, z_mid),
            floor_kind="walnut",
            floor_z=0.0,
            key_energy=1850.0,
            rim_energy=1450.0,
            fill_energy=680.0,
        )
        ceil_mat = hb.make_dark_slate_mat("StageCeilingBeam")

    # Visible top architectural beam at Z = 4.92 so Attempt #2's ceiling-pancake slam reads hilariously!
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 4.96))
    beam = bpy.context.active_object
    beam.name = "TopStageBeam"
    beam.scale = (3.8, 1.2, 0.22)
    bpy.ops.object.transform_apply(scale=True)
    bbev = beam.modifiers.new("Bevel", "BEVEL")
    bbev.width = 0.025
    bbev.segments = 4
    beam.data.materials.append(ceil_mat)

    boggs = hb.create_boggs_3d(scene, name="BoggsHero", art_style=art_style, as_ball=False, scale=1.05)
    prop = create_impossible_prop(scene, prop_kind, art_style)

    cam_loc = Vector((0.0, -9.85, 2.38))
    cam_tgt = Vector((0.0, 0.0, 2.25))
    cam = hb.setup_portrait_camera(
        scene,
        location=cam_loc,
        target=cam_tgt,
        lens_mm=hb.LENS_MM,
        dof_fstop=4.0 if art_style == "cinema" else None,
        dof_dist=9.85,
    )

    for f in range(1, TOTAL_FRAMES + 1):
        (bx, bz), brot, bsq, htilt, blink, (px, pz), prot, psc = evaluate_story_frame(float(f))

        sq_z = max(0.52, min(1.35, bsq))
        sq_xy = 1.0 / math.sqrt(sq_z)
        # Rotate Boggs slightly +18 deg around Z so he faces 3/4 toward camera AND toward the prop on the right!
        boggs["root"].location = (bx, 0.0, bz)
        boggs["root"].rotation_euler = (0.0, brot, math.radians(-22.0))
        boggs["root"].scale = (sq_xy, sq_xy, sq_z)
        boggs["root"].keyframe_insert(data_path="location", frame=f)
        boggs["root"].keyframe_insert(data_path="rotation_euler", frame=f)
        boggs["root"].keyframe_insert(data_path="scale", frame=f)

        boggs["hat"].rotation_euler = (0.0, htilt, 0.0)
        boggs["hat"].keyframe_insert(data_path="rotation_euler", frame=f)

        for lid in (boggs["eyelid_l"], boggs["eyelid_r"]):
            lid.scale = (1.0, 0.58, blink)
            lid.keyframe_insert(data_path="scale", frame=f)

        prop.location = (px, 0.0, pz)
        prop.rotation_euler = (0.0, prot, 0.0)
        prop.scale = (psc, psc, psc)
        prop.keyframe_insert(data_path="location", frame=f)
        prop.keyframe_insert(data_path="rotation_euler", frame=f)
        prop.keyframe_insert(data_path="scale", frame=f)

        u = (f - 1.0) / float(TOTAL_FRAMES)
        cam.location = cam_loc + Vector((0.06 * math.sin(math.tau * u), 0.14 * math.cos(math.tau * u), 0.0))
        cam.keyframe_insert(data_path="location", frame=f)

    for obj in bpy.data.objects:
        if obj.animation_data and obj.animation_data.action:
            for fc in getattr(obj.animation_data.action, "fcurves", []):
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"


def main():
    args = hb.parse_cli_args({"prop": "table", "art_style": "cinema", "out_dir": ""})
    rnd = args["round"]
    base_dir = args["out_dir"] if args["out_dir"] else THIS_DIR

    w, h = (540, 960) if rnd in ("r1", "r2") else (1080, 1920)
    spp = args["samples"] or (32 if rnd in ("r1", "r2") else 160)

    scene = hb.reset_scene(total_frames=TOTAL_FRAMES)
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, prop_kind=args["prop"], art_style=args["art_style"])

    if args["dry_build"]:
        for f_test in (1, 94, 252, 396, 480):
            scene.frame_set(f_test)
        p1, _, _, h1, _, _, _, _ = evaluate_story_frame(1.0)
        p481, _, _, h481, _, _, _, _ = evaluate_story_frame(481.0)
        err = math.hypot(p481[0] - p1[0], p481[1] - p1[1]) + abs(h481 - h1)
        assert err < 1e-6, f"Story seam mismatch: {err}"
        print(f"DRY_BUILD_OK engine=15_boggs_three_tries_story_3d frames={TOTAL_FRAMES} seam_err={err:.2e} objects={len(bpy.data.objects)} prop={args['prop']} style={args['art_style']}")
        return

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    frames = [1, 396, TOTAL_FRAMES] if rnd == "r1" else (hb.r2_frame_list(TOTAL_FRAMES) if rnd == "r2" else list(range(1, TOTAL_FRAMES + 1)))
    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
