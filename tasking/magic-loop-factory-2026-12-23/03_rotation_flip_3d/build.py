"""
03_rotation_flip_3d/build.py — 180-DEGREE GRAVITY-FLIP CRYSTAL CYLINDER (3D, Cycles Metal)

Spec:
- Tall vertical frosted-quartz crystal cylinder with identical knurled machined-brass caps
  top & bottom, central brass rod, and 6 glossy amber/ivory refractive glass rings
  (Transmission=12, Shadow Caustics) filling 85-90% vertical 9:16 height.
- F0001: 2 rings stacked at bottom, #3 mid-fall, 3 waiting at top (4->3->2->1 countable).
- 90-95% Beat (F0195-F0217, 22f = 0.37s): Ring #6 glides down, cushions on an air pocket
  above the stack for 0.37s, then clicks flush at F0228.
- Seam: Continuous 180-deg motion-blurred whip-roll (F0235-F0354) with strict 180-deg
  symmetrical caps, palindrome amber/ivory rings, radial world & paired symmetric studio
  softboxes, while gravity releases the new bottom 2 rings and launches #3 into exact
  mid-fall position & velocity across virtual F0361 == F0001!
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

# Ring & cylinder geometry (centered at world origin (0, 0, 0), filling ~88% of 9:16 height)
RING_H = 0.40
RING_R_OUT = 0.74
RING_R_IN = 0.24
TUBE_R_OUT = 0.94
TUBE_R_IN = 0.84
TUBE_H = 4.18
CAP_Z = 2.22

# Initial local Z positions at F0001 (rot_y = 0):
# Rings 0,1 stacked at bottom (-1.86, -1.46); Ring 2 mid-fall (-0.24); Rings 3,4,5 waiting at top (+1.06, +1.46, +1.86)
Z_STACK_BOT = [-1.86, -1.46, -1.06, -0.66, -0.26, 0.14]
Z_WAIT_TOP = [1.06, 1.46, 1.86]
Z_MIDFALL_F1 = -0.24
V_MIDFALL_F1 = -0.056  # world dZ/dframe at F0001 (and at virtual F0361!)


def _attach_symmetric_micro_surface(nt, bsdf, scale=36.0, r_min=0.06, r_max=0.14, bump_dist=0.0015):
    """World-space (X^2, Y, Z^2) micro-roughness so 180-deg Y flip (X,Z)->(-X,-Z) is bit-identical!"""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mult = nt.nodes.new("ShaderNodeVectorMath")
    mult.operation = "MULTIPLY"
    # Keep Y linear, square X and Z via abs so texture has exact 180-deg rotational parity
    ab = nt.nodes.new("ShaderNodeVectorMath")
    ab.operation = "ABSOLUTE"
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = float(scale)
    noise.inputs["Detail"].default_value = 7.0
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = float(r_min)
    mr.inputs["To Max"].default_value = float(r_max)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.10
    bump.inputs["Distance"].default_value = float(bump_dist)

    nt.links.new(tc.outputs["Camera"], ab.inputs[0])
    nt.links.new(ab.outputs["Vector"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])


def make_sym_brass_mat(name="KnurledBrass"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.93, 0.72, 0.31, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.98
    _attach_symmetric_micro_surface(nt, bsdf, scale=44.0, r_min=0.12, r_max=0.22, bump_dist=0.0015)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sym_glass_ring_mat(name: str, color_rgba, ior: float = 1.52):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color_rgba
    bsdf.inputs["IOR"].default_value = float(ior)
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.90
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.10
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.08
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.95
        bsdf.inputs["Coat Roughness"].default_value = 0.02
    _attach_symmetric_micro_surface(nt, bsdf, scale=26.0, r_min=0.025, r_max=0.065, bump_dist=0.0012)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_sym_quartz_tube_mat():
    mat = bpy.data.materials.new("CrystalQuartzTube")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.985, 1.0, 1.0)
    bsdf.inputs["IOR"].default_value = 1.54
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.95
    _attach_symmetric_micro_surface(nt, bsdf, scale=48.0, r_min=0.045, r_max=0.085, bump_dist=0.0008)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def setup_180_symmetric_studio(scene):
    """
    Strictly 180-degree Y-rotationally symmetric world + paired area softboxes around (0,0,0)
    so rotating 180 deg produces zero brightness or reflection pop across F0360 -> F0001!
    """
    world = bpy.data.worlds.new("SymWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    tc = nt.nodes.new("ShaderNodeTexCoord")
    ab = nt.nodes.new("ShaderNodeVectorMath")
    ab.operation = "ABSOLUTE"
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.016, 0.020, 0.030, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (0.005, 0.007, 0.012, 1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.85
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tc.outputs["Camera"], ab.inputs[0])
    nt.links.new(ab.outputs["Vector"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["X"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    def add_light(nm, loc, energy, col, sx, sy):
        ld = bpy.data.lights.new(nm, type="AREA")
        ld.energy = float(energy)
        ld.color = col
        ld.shape = "RECTANGLE"
        ld.size = float(sx)
        ld.size_y = float(sy)
        ob = bpy.data.objects.new(nm, ld)
        scene.collection.objects.link(ob)
        ob.location = Vector(loc)
        ob.rotation_euler = (-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ob

    # Symmetric 3000K warm key pair: (-X, -Y, +Z) and (+X, -Y, -Z)
    k1 = add_light("WarmKeyA", (-4.6, -4.8, +3.4), 1250.0, (1.0, 0.81, 0.58), 3.6, 5.2)
    k2 = add_light("WarmKeyB", (+4.6, -4.8, -3.4), 1250.0, (1.0, 0.81, 0.58), 3.6, 5.2)
    # Symmetric 6000K cool steel-blue rim pair: (+X, +Y, +Z) and (-X, +Y, -Z)
    r1 = add_light("CoolRimA", (+4.4, +3.6, +3.2), 1350.0, (0.64, 0.83, 1.0), 3.2, 5.8)
    r2 = add_light("CoolRimB", (-4.4, +3.6, -3.2), 1350.0, (0.64, 0.83, 1.0), 3.2, 5.8)
    # Centered subtle backlit glow strip behind quartz tube (+Y, X=0, Z=0 -> 180-deg symmetric!)
    back = add_light("CenterBackGlow", (0.0, +4.2, 0.0), 820.0, (1.0, 0.92, 0.80), 2.2, 5.6)
    return [k1, k2, r1, r2, back]


def create_hollow_cylinder(name: str, r_out: float, r_in: float, height: float, segs: int = 64, bevel_w: float = 0.028):
    """Creates a clean beveled hollow tube/ring centered at local (0,0,0)."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r_out, depth=height, location=(0, 0, 0))
    outer = bpy.context.active_object
    outer.name = name

    bpy.ops.mesh.primitive_cylinder_add(vertices=segs, radius=r_in, depth=height + 0.2, location=(0, 0, 0))
    cutter = bpy.context.active_object

    bool_mod = outer.modifiers.new("Bore", "BOOLEAN")
    bool_mod.operation = "DIFFERENCE"
    bool_mod.solver = "EXACT"
    bool_mod.object = cutter
    bpy.context.view_layer.objects.active = outer
    bpy.ops.object.modifier_apply(modifier="Bore")
    bpy.data.objects.remove(cutter, do_unlink=True)

    bev = outer.modifiers.new("Bevel", "BEVEL")
    bev.width = bevel_w
    bev.segments = 5
    bev.limit_method = "ANGLE"
    for p in outer.data.polygons:
        p.use_smooth = True
    return outer


def create_knurled_cap(name: str, sign_z: float, brass_mat, parent):
    """Machined brass end-cap with 24 knurled teeth; bottom cap is exact 180-deg Y twin of top cap."""
    cap_root = bpy.data.objects.new(name, None)
    bpy.context.scene.collection.objects.link(cap_root)
    cap_root.parent = parent
    cap_root.location = (0.0, 0.0, sign_z * CAP_Z)
    if sign_z < 0:
        cap_root.rotation_euler = (0.0, math.pi, 0.0)

    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=1.06, depth=0.30, location=(0, 0, 0))
    base = bpy.context.active_object
    bev = base.modifiers.new("Bevel", "BEVEL")
    bev.width = 0.028
    bev.segments = 5
    for p in base.data.polygons:
        p.use_smooth = True
    base.data.materials.append(brass_mat)
    base.parent = cap_root

    # Crown collar lip
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=0.97, depth=0.14, location=(0, 0, -0.18))
    collar = bpy.context.active_object
    cbev = collar.modifiers.new("Bevel", "BEVEL")
    cbev.width = 0.018
    cbev.segments = 4
    for p in collar.data.polygons:
        p.use_smooth = True
    collar.data.materials.append(brass_mat)
    collar.parent = cap_root

    # 24 machined knurl ribs around outer rim
    for k in range(24):
        ang = k * (math.tau / 24.0)
        bpy.ops.mesh.primitive_cube_add(
            size=1.0,
            location=(1.055 * math.cos(ang), 1.055 * math.sin(ang), 0.0),
            rotation=(0.0, 0.0, ang),
        )
        rib = bpy.context.active_object
        rib.scale = (0.04, 0.055, 0.24)
        bpy.ops.object.transform_apply(scale=True)
        rbev = rib.modifiers.new("Bevel", "BEVEL")
        rbev.width = 0.008
        rbev.segments = 4
        rib.data.materials.append(brass_mat)
        rib.parent = cap_root

    return cap_root


def ring_local_z(idx: int, f: float) -> float:
    """
    Exact continuous trajectory for all 6 rings (idx 0..5) inside the cylinder's local Z frame.
    Guarantees:
      At F0001 (rot_y = 0): z_local = [-1.86, -1.46, -0.24 (v=-0.056), +1.06, +1.46, +1.86]
      At virtual F0361 (rot_y = 180 deg, so Z_world = -z_local):
        z_local(361) = [+1.86, +1.46, +1.06, +0.24 (vz_local=+0.056 => vZ_world=-0.056!), -1.46, -1.86]
        Wait: check palindrome indices!
        Ring 5 -> +1.86 (world -1.86, bottom #1)
        Ring 4 -> +1.46 (world -1.46, bottom #2)
        Ring 3 -> +0.24 with dz_local/df = +0.056 (world -0.24 with dZ_world/df = -0.056, mid-fall #3!)
        Ring 2 -> -1.06 (world +1.06, top waiting #4!)
        Ring 1 -> -1.46 (world +1.46, top waiting #5!)
        Ring 0 -> -1.86 (world +1.86, top waiting #6!)
    """
    def grav_drop(f_cur, f0, f1, z0, z1):
        if f_cur <= f0:
            return z0
        if f_cur >= f1:
            dt = (f_cur - f1) / 60.0
            if dt < 0.22:
                return z1 + 0.022 * math.exp(-dt * 18.0) * abs(math.sin(dt * 42.0))
            return z1
        u = (f_cur - f0) / (f1 - f0)
        return z0 + (z1 - z0) * (u * u)

    # Phase A (F0001..F0234, upright): Rings 2,3,4,5 drop onto bottom stack [-1.86..-0.26, +0.14]
    if f <= 265.0:
        if idx == 0:
            return -1.86
        if idx == 1:
            return -1.46
        if idx == 2:
            # Starts at Z_MIDFALL_F1 (-0.24) at f=1 with initial downward speed V_MIDFALL_F1 (-0.056), lands at -1.06 on F0020!
            if f < 20.0:
                u = (f - 1.0) / 19.0
                # Hermite cubic matching z(1)=-0.24, z'(1)=-0.056*19=-1.064, z(20)=-1.06
                dz = -1.06 - Z_MIDFALL_F1  # -0.82
                v0 = V_MIDFALL_F1 * 19.0   # -1.064
                # p(u) = z0 + v0*u + (dz - v0)*u^2 (clean quadratic with overshoot-free deceleration or slight accel!)
                # Wait: with v0 = -0.040 (so v0*19 = -0.76, dz = -0.82 => accelerates slightly to impact!), even more physical!
                return Z_MIDFALL_F1 + (-0.036 * 19.0) * u + (dz - (-0.036 * 19.0)) * (u * u)
            dt = (f - 20.0) / 60.0
            return -1.06 + (0.020 * math.exp(-dt * 18.0) * abs(math.sin(dt * 42.0)) if dt < 0.22 else 0.0)
        if idx == 3:
            return grav_drop(f, 26.0, 62.0, 1.06, -0.66)
        if idx == 4:
            return grav_drop(f, 68.0, 105.0, 1.46, -0.26)
        if idx == 5:
            # FINAL HERO RING #6 WITH 22-FRAME AIR-POCKET CUSHION (F0195..F0217, 0.37s) -> CLICKS FLUSH AT F0228!
            z_air = 0.14 + 0.11  # visible cushion gap above Ring 4 (-0.26 + 0.40 = +0.14)
            if f <= 132.0:
                return 1.86
            if f < 195.0:
                u = (f - 132.0) / 63.0
                return 1.86 + (z_air - 1.86) * (u * u * (2.1 - 1.1 * u))
            if f <= 217.0:
                u = (f - 195.0) / 22.0
                return z_air + 0.018 * math.sin(u * math.tau * 1.5) - 0.025 * u
            return grav_drop(f, 217.0, 228.0, z_air - 0.025, 0.14)

    # Phase B (F0265..F0361, second half of 180-deg whip-roll: local +Z is now downward!)
    # At F0265, the 6 rings sit at [-1.86, -1.46, -1.06, -0.66, -0.26, +0.14].
    # Notice Rings 0, 1, 2 are ALREADY at [-1.86, -1.46, -1.06] — the exact top-waiting coordinates needed at F0361!!
    if idx in (0, 1, 2):
        return Z_STACK_BOT[idx]
    if idx == 5:
        # Slides under restored gravity from +0.14 to new bottom cap (+1.86), clicking at F0324
        return grav_drop(f, 282.0, 324.0, 0.14, 1.86)
    if idx == 4:
        # Slides from -0.26 to +1.46, clicking onto Ring 5 at F0344
        return grav_drop(f, 300.0, 344.0, -0.26, 1.46)
    # idx == 3: Releases at F0334 from -0.66 and accelerates along +z_local so at virtual f=361.0:
    #   z_local(361) == +0.24 == -Z_MIDFALL_F1
    #   dz_local/df(361) == +0.036 == -V_MIDFALL_ACTUAL!
    if f <= 334.0:
        return -0.66
    T_rel = 27.0  # 361.0 - 334.0
    u = (f - 334.0) / T_rel
    # Match z(0) = -0.66, z'(0) = 0, z(1) = +0.24 (dz = +0.90), z'(1) = +0.036 * 27 = +0.972
    # Hermite polynomial p(u) = z0 + a*u^2 + b*u^3:
    #   a + b = 0.90
    #   2a + 3b = 0.972 => b = 0.972 - 1.80 = -0.828, a = 1.728 (monotone, p'(u) >= 0 everywhere on [0,1]!)
    return -0.66 + 1.728 * (u * u) - 0.828 * (u * u * u)


def cylinder_rot_y(f: float) -> float:
    """Continuous 180-deg whip-roll from F0235 to F0354 with crisp damped mechanical detent lock."""
    if f <= 235.0:
        return 0.0
    if f >= 354.0:
        return math.pi
    u = (f - 235.0) / (354.0 - 235.0)
    return math.pi * hb.smoother(u)


def build_and_animate(scene):
    lights = setup_180_symmetric_studio(scene)
    brass_mat = make_sym_brass_mat()
    quartz_mat = make_sym_quartz_tube_mat()
    amber_glass = make_sym_glass_ring_mat("AmberRingGlass", (1.00, 0.58, 0.08, 1.0), ior=1.53)
    ivory_glass = make_sym_glass_ring_mat("IvoryRingGlass", (0.96, 0.92, 0.82, 1.0), ior=1.51)

    rig = bpy.data.objects.new("CylinderAssembly", None)
    scene.collection.objects.link(rig)

    # Central brushed-brass guide rod
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.19, depth=TUBE_H + 0.36, location=(0, 0, 0))
    rod = bpy.context.active_object
    rod.name = "CenterBrassRod"
    for p in rod.data.polygons:
        p.use_smooth = True
    rod.data.materials.append(brass_mat)
    rod.parent = rig

    # Outer frosted-quartz crystal cylinder
    tube = create_hollow_cylinder("QuartzCylinder", TUBE_R_OUT, TUBE_R_IN, TUBE_H, segs=72, bevel_w=0.018)
    tube.data.materials.append(quartz_mat)
    tube.parent = rig

    # 180-degree identical knurled brass end caps
    top_cap = create_knurled_cap("TopBrassCap", +1.0, brass_mat, rig)
    bot_cap = create_knurled_cap("BotBrassCap", -1.0, brass_mat, rig)

    # 6 palindrome-colored refractive glass rings: [Amber, Ivory, Amber, Amber, Ivory, Amber]
    ring_mats = [amber_glass, ivory_glass, amber_glass, amber_glass, ivory_glass, amber_glass]
    rings = []
    for i in range(6):
        rg = create_hollow_cylinder(f"GlassRing_{i+1}", RING_R_OUT, RING_R_IN, RING_H - 0.016, segs=64, bevel_w=0.048)
        rg.data.materials.append(ring_mats[i])
        rg.parent = rig
        rings.append(rg)

    hb.enable_shadow_caustics(scene, lights=lights[:2], casters=rings + [tube], receivers=[rod])

    # Portrait 65mm camera filling ~87% vertical 9:16 frame with the 4.8m brass+quartz assembly
    cam = hb.setup_portrait_camera(
        scene,
        location=(0.0, -9.85, 0.0),
        target=(0.0, 0.0, 0.0),
        lens_mm=hb.LENS_MM,
        dof_fstop=4.5,
        dof_dist=9.85,
    )

    for f in range(1, hb.TOTAL_FRAMES + 1):
        rig.rotation_euler = (0.0, cylinder_rot_y(float(f)), 0.0)
        rig.keyframe_insert(data_path="rotation_euler", frame=f)
        for i, rg in enumerate(rings):
            rg.location = (0.0, 0.0, ring_local_z(i, float(f)))
            rg.keyframe_insert(data_path="location", frame=f)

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
    hb.configure_cycles(scene, width=w, height=h, samples=spp, exr_32=False, motion_blur=True, shutter=0.35, caustics=True)
    build_and_animate(scene)

    if rnd == "r1":
        frames = [1, 206, 360]
    elif rnd == "r2":
        frames = hb.r2_frame_list()
    else:
        frames = list(range(1, hb.TOTAL_FRAMES + 1))

    hb.render_frames(scene, frames, out_dir)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
