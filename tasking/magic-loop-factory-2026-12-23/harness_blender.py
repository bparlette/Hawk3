"""
harness_blender.py — Cinema-Grade Shared Blender 5.x Cycles METAL Harness
for the Magic Loop Factory (1080x1920, true 60fps, 360 frames, virtual F0361 == F0001).

Enforces:
- Cycles METAL GPU-only (with OPTIX/CUDA/CPU fallback for Colab/Linux) + MetalRT
- AgX + "AgX - Punchy" look
- Flicker-Free Animation Denoising: OpenImageDenoise (RGB_ALBEDO_NORMAL, Accurate, High) + Animated Seed
- Final Sampling: Adaptive (threshold 0.02, max 160 spp), Clamp Indirect 10.0, Filter Glossy 1.0
- Light Paths: Max 12, Diffuse 4, Glossy 6, Transmission 12 + Shadow Caustics helper
- Cinematic Motion Blur: shutter 0.35, position CENTER
- 32-bit float OpenEXR (Linear Rec.709) 2-Pass Droste Lock helper
- Tactile Procedural Luxury Shaders (micro-roughness, micro-bump, subsurface, clearcoat)
"""

import math
import os
import sys
import bpy
from mathutils import Vector, Euler

TOTAL_FRAMES = 360
FPS = 60
LENS_MM = 65.0
SENSOR_H_MM = 36.0


def camera_lock_distance(target_h: float, lens_mm: float = LENS_MM, sensor_h_mm: float = SENSOR_H_MM) -> float:
    """Exact distance from camera to flat 9:16 target height so it fills 100% vertical frame."""
    return float(target_h) * (float(lens_mm) / float(sensor_h_mm))


def clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return lo if v < lo else (hi if v > hi else v)


def smooth(t: float) -> float:
    x = clamp(t)
    return x * x * (3.0 - 2.0 * x)


def smoother(t: float) -> float:
    x = clamp(t)
    return x * x * x * (x * (x * 6.0 - 15.0) + 10.0)


def reset_scene(total_frames: int = TOTAL_FRAMES, fps: int = FPS):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = total_frames
    scene.render.fps = fps
    scene.render.fps_base = 1.0
    return scene


def configure_cycles(
    scene,
    width: int = 1080,
    height: int = 1920,
    samples: int = 160,
    exr_32: bool = False,
    motion_blur: bool = True,
    shutter: float = 0.35,
    caustics: bool = False,
):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences

    backend_used = "CPU"
    if "--dry-build" not in sys.argv:
        for backend in ("METAL", "OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = backend
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == backend]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == backend)
                    backend_used = backend
                    break
            except Exception:
                continue

    if backend_used == "METAL":
        for attr in ("metalrt", "use_metalrt"):
            if hasattr(prefs, attr):
                try:
                    val = getattr(prefs, attr)
                    setattr(prefs, attr, True if isinstance(val, bool) else "ON")
                except Exception:
                    pass

    c = scene.cycles
    c.device = "GPU" if backend_used != "CPU" else "CPU"
    c.samples = int(samples)
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_animated_seed = True
    c.sample_clamp_indirect = 10.0
    c.blur_glossy = 1.0

    # Flicker-free OIDN Accurate / High
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.denoising_prefilter = "ACCURATE"
    if hasattr(c, "denoising_quality"):
        c.denoising_quality = "HIGH"
    if hasattr(c, "denoising_use_gpu"):
        c.denoising_use_gpu = (c.device == "GPU")

    # Max-effort light paths so refractive glass & jelly never turn dark
    c.max_bounces = 12
    c.diffuse_bounces = 4
    c.glossy_bounces = 6
    c.transmission_bounces = 12
    c.transparent_max_bounces = 8
    c.volume_bounces = 2
    c.caustics_reflective = bool(caustics)
    c.caustics_refractive = bool(caustics)

    # Cinematic motion blur
    r = scene.render
    r.use_motion_blur = bool(motion_blur)
    r.motion_blur_shutter = float(shutter)
    r.motion_blur_position = "CENTER"
    r.resolution_x = int(width)
    r.resolution_y = int(height)
    r.resolution_percentage = 100
    r.use_persistent_data = True

    # AgX - Punchy color management
    scene.view_settings.view_transform = "AgX"
    for lk in ("AgX - Punchy", "AgX - Medium High Contrast", "None"):
        try:
            scene.view_settings.look = lk
            break
        except Exception:
            continue
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    if exr_32:
        r.image_settings.file_format = "OPEN_EXR"
        r.image_settings.color_depth = "32"
        r.image_settings.color_mode = "RGBA"
        r.image_settings.exr_codec = "ZIP"
    else:
        r.image_settings.file_format = "PNG"
        r.image_settings.color_depth = "8"
        r.image_settings.color_mode = "RGB"


def enable_shadow_caustics(scene, lights=(), casters=(), receivers=()):
    scene.cycles.caustics_reflective = True
    scene.cycles.caustics_refractive = True
    for l_obj in lights:
        if hasattr(l_obj.data, "cycles") and hasattr(l_obj.data.cycles, "is_caustics_light"):
            l_obj.data.cycles.is_caustics_light = True
    for obj in casters:
        if hasattr(obj, "cycles") and hasattr(obj.cycles, "is_caustics_caster"):
            obj.cycles.is_caustics_caster = True
    for obj in receivers:
        if hasattr(obj, "cycles") and hasattr(obj.cycles, "is_caustics_receiver"):
            obj.cycles.is_caustics_receiver = True


def setup_portrait_camera(
    scene,
    location=(0.0, -6.0, 3.0),
    target=(0.0, 0.0, 1.0),
    lens_mm: float = LENS_MM,
    dof_fstop: float | None = 2.8,
    dof_dist: float | None = None,
    ortho_scale: float | None = None,
):
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = SENSOR_H_MM
    cam_data.clip_start = 0.05
    cam_data.clip_end = 250.0
    if ortho_scale is not None:
        cam_data.type = "ORTHO"
        cam_data.ortho_scale = float(ortho_scale)
    else:
        cam_data.type = "PERSP"
        cam_data.lens = float(lens_mm)

    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = Vector(location)
    direction = Vector(target) - cam_obj.location
    if direction.length > 1e-6:
        cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    if dof_fstop is not None and ortho_scale is None:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = float(dof_fstop)
        cam_data.dof.focus_distance = float(dof_dist) if dof_dist else direction.length
    return cam_obj


def _add_area_light(scene, name, loc, target, energy, color, size_x, size_y):
    ld = bpy.data.lights.new(name, type="AREA")
    ld.energy = float(energy)
    ld.color = color
    ld.shape = "RECTANGLE"
    ld.size = float(size_x)
    ld.size_y = float(size_y)
    ob = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(ob)
    ob.location = Vector(loc)
    d = Vector(target) - ob.location
    if d.length > 1e-6:
        ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return ob


def setup_cinema_studio(
    scene,
    center=(3.0, 0.0, 0.9),
    floor_kind: str = "obsidian",
    floor_z: float = 0.0,
    key_energy: float = 1350.0,
    rim_energy: float = 1050.0,
    fill_energy: float = 480.0,
    world_color=(0.010, 0.013, 0.020),
):
    world = bpy.data.worlds.new("CinemaWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    tex = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (world_color[0] * 0.5, world_color[1] * 0.5, world_color[2] * 0.6, 1.0)
    ramp.color_ramp.elements[1].position = 1.0
    ramp.color_ramp.elements[1].color = (world_color[0] * 1.8, world_color[1] * 1.8, world_color[2] * 2.1, 1.0)
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.75
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(tex.outputs["Generated"], sep.inputs["Vector"])
    nt.links.new(sep.outputs["Z"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bg.inputs["Color"])
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    cx, cy, cz = center
    # Warm 3000K key softbox
    key = _add_area_light(scene, "Key3000K", (cx - 4.8, cy - 5.4, cz + 5.6), center, key_energy, (1.0, 0.81, 0.60), 5.6, 3.8)
    # Cool 6000K steel-blue rim light
    rim = _add_area_light(scene, "Rim6000K", (cx + 5.2, cy + 5.0, cz + 4.2), center, rim_energy, (0.64, 0.82, 1.0), 7.2, 2.6)
    # Overhead specular strip fill
    fill = _add_area_light(scene, "TopStrip", (cx, cy - 0.6, cz + 7.8), center, fill_energy, (0.95, 0.97, 1.0), 10.5, 1.8)

    floor = None
    if floor_kind != "none":
        bpy.ops.mesh.primitive_plane_add(size=70.0, location=(cx, cy, floor_z))
        floor = bpy.context.active_object
        floor.name = "StudioFloor"
        if floor_kind == "walnut":
            floor.data.materials.append(make_satin_walnut_mat())
        elif floor_kind == "slate":
            floor.data.materials.append(make_dark_slate_mat())
        else:
            floor.data.materials.append(make_obsidian_marble_mat())

    return {"key": key, "rim": rim, "fill": fill, "floor": floor}


def _add_micro_surface(nt, bsdf, scale=18.0, r_min=0.08, r_max=0.18, bump_dist=0.004):
    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = float(scale)
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62

    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["To Min"].default_value = float(r_min)
    mr.inputs["To Max"].default_value = float(r_max)

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = float(bump_dist)

    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return tex, noise


def make_obsidian_marble_mat(name="ObsidianMarble"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.54
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.78
        bsdf.inputs["Coat Roughness"].default_value = 0.04

    tex, _ = _add_micro_surface(nt, bsdf, scale=3.2, r_min=0.05, r_max=0.13, bump_dist=0.002)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 0.52
    wave.inputs["Distortion"].default_value = 15.0
    wave.inputs["Detail"].default_value = 7.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.007, 0.009, 0.013, 1.0)
    ramp.color_ramp.elements[1].position = 0.93
    ramp.color_ramp.elements[1].color = (0.024, 0.028, 0.038, 1.0)

    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_satin_walnut_mat(name="SatinWalnut"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.45
        bsdf.inputs["Coat Roughness"].default_value = 0.14
    tex, _ = _add_micro_surface(nt, bsdf, scale=14.0, r_min=0.16, r_max=0.28, bump_dist=0.003)
    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.inputs["Scale"].default_value = 2.4
    wave.inputs["Distortion"].default_value = 8.0
    wave.inputs["Detail"].default_value = 6.0
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.045, 0.022, 0.011, 1.0)
    ramp.color_ramp.elements[1].color = (0.115, 0.062, 0.032, 1.0)
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_dark_slate_mat(name="MachinedSlate"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.028, 0.034, 0.045, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.18
    _add_micro_surface(nt, bsdf, scale=22.0, r_min=0.18, r_max=0.32, bump_dist=0.003)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_pearl_ivory_mat(name="PearlIvory", base_color=(0.94, 0.89, 0.79, 1.0)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["IOR"].default_value = 1.53
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.90
        bsdf.inputs["Coat Roughness"].default_value = 0.035
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.16
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.06
    _add_micro_surface(nt, bsdf, scale=26.0, r_min=0.10, r_max=0.17, bump_dist=0.002)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_holiday_lacquer_mat(kind="crimson", name="HolidayLacquer"):
    col = (0.58, 0.035, 0.055, 1.0) if kind == "crimson" else (0.025, 0.28, 0.13, 1.0)
    return make_pearl_ivory_mat(name=f"{name}_{kind}", base_color=col)


def make_brushed_brass_mat(name="BrushedBrass", gold=False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.96, 0.76, 0.32, 1.0) if gold else (0.88, 0.68, 0.30, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.98
    if "Anisotropic" in bsdf.inputs:
        bsdf.inputs["Anisotropic"].default_value = 0.55
    _add_micro_surface(nt, bsdf, scale=48.0, r_min=0.08 if gold else 0.15, r_max=0.16 if gold else 0.26, bump_dist=0.0015)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_mirror_chrome_mat(name="MirrorChrome"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.92, 0.95, 0.99, 1.0)
    bsdf.inputs["Metallic"].default_value = 1.0
    _add_micro_surface(nt, bsdf, scale=35.0, r_min=0.03, r_max=0.08, bump_dist=0.0008)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_refractive_jelly_mat(name, color_rgba, ior=1.44, sss=0.18):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color_rgba
    bsdf.inputs["IOR"].default_value = float(ior)
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.88
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = float(sss)
        if "Subsurface Scale" in bsdf.inputs:
            bsdf.inputs["Subsurface Scale"].default_value = 0.12
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.95
        bsdf.inputs["Coat Roughness"].default_value = 0.02
    _add_micro_surface(nt, bsdf, scale=16.0, r_min=0.03, r_max=0.08, bump_dist=0.0025)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_frosted_quartz_mat(name="FrostedQuartz", roughness_range=(0.06, 0.11)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.95, 0.98, 1.0, 1.0)
    bsdf.inputs["IOR"].default_value = 1.54
    if "Transmission Weight" in bsdf.inputs:
        bsdf.inputs["Transmission Weight"].default_value = 0.94
    _add_micro_surface(nt, bsdf, scale=42.0, r_min=roughness_range[0], r_max=roughness_range[1], bump_dist=0.001)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_architectural_stone_mat(name, color_rgba, r_min=0.45, r_max=0.65):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color_rgba
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.06
    _add_micro_surface(nt, bsdf, scale=34.0, r_min=r_min, r_max=r_max, bump_dist=0.004)
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_droste_exr_mat(exr_path: str | None, name="DrosteEXR"):
    """32-bit float Linear Rec.709 OpenEXR shader with PBR -> pure Emission(1.0) crossfade."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.inputs["Fac"].default_value = 0.0

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.12
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85
        bsdf.inputs["Coat Roughness"].default_value = 0.03

    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Strength"].default_value = 1.0

    if exr_path and os.path.exists(exr_path):
        tex = nt.nodes.new("ShaderNodeTexImage")
        img = bpy.data.images.load(exr_path, check_existing=True)
        img.colorspace_settings.name = "Linear Rec.709"
        tex.image = img
        tex.extension = "EXTEND"
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(tex.outputs["Color"], emis.inputs["Color"])
    else:
        bsdf.inputs["Base Color"].default_value = (0.94, 0.89, 0.79, 1.0)
        emis.inputs["Color"].default_value = (0.94, 0.89, 0.79, 1.0)
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat, mix


def make_image_face_mat(img_path: str, name="CustomFace"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    _add_micro_surface(nt, bsdf, scale=26.0, r_min=0.10, r_max=0.17, bump_dist=0.0015)
    tex = nt.nodes.new("ShaderNodeTexImage")
    if os.path.exists(img_path):
        tex.image = bpy.data.images.load(img_path, check_existing=True)
    tex.extension = "EXTEND"
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def render_frames(scene, frames, out_dir: str, prefix: str = "frame_"):
    os.makedirs(out_dir, exist_ok=True)
    for f in frames:
        scene.frame_set(int(f))
        scene.render.filepath = os.path.join(out_dir, f"{prefix}{int(f):04d}.png")
        bpy.ops.render.render(write_still=True)


def r2_frame_list(total_frames: int = TOTAL_FRAMES) -> list[int]:
    """Union of 20 contact-sheet frames + 20 seam-strip frames (includes 15-frame seam motion test!)."""
    cs = [int(round(1 + i * ((total_frames - 1) / 19.0))) for i in range(20)]
    seam = list(range(total_frames - 9, total_frames + 1)) + list(range(1, 11))
    return sorted(set(cs + seam))


def parse_cli_args(extra_defaults: dict | None = None) -> dict:
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    args = {"round": "r1", "samples": None, "dry_build": False}
    if extra_defaults:
        args.update(extra_defaults)
    i = 0
    while i < len(argv):
        k = argv[i]
        if k == "--dry-build":
            args["dry_build"] = True
            i += 1
        elif k.startswith("--") and i + 1 < len(argv):
            key = k[2:].replace("-", "_")
            val = argv[i + 1]
            if key == "samples":
                val = int(val)
            args[key] = val
            i += 2
        else:
            i += 1
    return args


# ---------------------------------------------------------------------------
# Loop Soup 3D Cartoon Toon / Freestyle Ink Helpers (--art-style loopsoup)
# Matches bparlette/loop-soup: warm cream parchment backdrop, #1A1822 bold ink
# outlines via Cycles Freestyle + Fresnel silhouette ink, pastel Boggs cel fills.
# ---------------------------------------------------------------------------

def _srgb_to_lin(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def srgb_rgba_to_linear(r: float, g: float, b: float, a: float = 1.0) -> tuple[float, float, float, float]:
    return (_srgb_to_lin(r), _srgb_to_lin(g), _srgb_to_lin(b), a)


LOOPSOUP_INK_LIN = srgb_rgba_to_linear(26 / 255.0, 24 / 255.0, 34 / 255.0)
LOOPSOUP_BG_LIN = srgb_rgba_to_linear(247 / 255.0, 240 / 255.0, 217 / 255.0)
LOOPSOUP_PASTELS_LIN = [
    srgb_rgba_to_linear(0.52, 0.90, 0.88),  # 0: Boggs mint-teal
    srgb_rgba_to_linear(0.98, 0.64, 0.72),  # 1: Wife bubblegum pink
    srgb_rgba_to_linear(0.99, 0.84, 0.32),  # 2: Kid sunny yellow
    srgb_rgba_to_linear(0.72, 0.62, 0.94),  # 3: Boss soft lavender
    srgb_rgba_to_linear(0.98, 0.64, 0.28),  # 4: Cat tangerine orange
    srgb_rgba_to_linear(0.48, 0.78, 0.96),  # 5: Sky blue
    srgb_rgba_to_linear(0.94, 0.36, 0.42),  # 6: Coral red
    srgb_rgba_to_linear(0.54, 0.86, 0.56),  # 7: Mint leaf green
]


def enable_loopsoup_freestyle(scene, line_px: float = 4.2):
    """Enables crisp #1A1822 2D comic ink outlines over Cycles 3D geometry."""
    scene.render.use_freestyle = True
    scene.render.line_thickness_mode = "ABSOLUTE"
    scene.render.line_thickness = float(line_px) * (scene.render.resolution_x / 1080.0)
    try:
        vl = scene.view_layers[0]
        vl.use_freestyle = True
        fs = vl.freestyle_settings
        while len(fs.linesets) == 0:
            fs.linesets.new("LoopSoupInk")
        ls = fs.linesets[0]
        ls.select_silhouette = True
        ls.select_border = True
        ls.select_crease = True
        ls.select_external_contour = True
        fs.crease_angle = math.radians(122.0)
        if ls.linestyle:
            ls.linestyle.color = LOOPSOUP_INK_LIN[:3]
            ls.linestyle.thickness = float(line_px)
            ls.linestyle.caps = "ROUND"
    except Exception:
        pass


def setup_loopsoup_studio(scene, center=(0.0, 0.0, 1.0), floor_z: float | None = 0.0):
    """Warm cream parchment world + optional dotted paper floor + bright even cartoon key lights."""
    enable_loopsoup_freestyle(scene, line_px=4.2)
    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0

    world = bpy.data.worlds.new("LoopSoupWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = LOOPSOUP_BG_LIN
    bg.inputs["Strength"].default_value = 0.92
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    cx, cy, cz = center
    key = _add_area_light(scene, "LSKey", (cx - 4.5, cy - 6.0, cz + 6.0), center, 1650.0, (1.0, 0.98, 0.94), 8.0, 8.0)
    fill = _add_area_light(scene, "LSFill", (cx + 4.5, cy - 5.0, cz + 4.0), center, 950.0, (0.98, 0.97, 1.0), 8.0, 8.0)

    floor = None
    if floor_z is not None:
        bpy.ops.mesh.primitive_plane_add(size=70.0, location=(cx, cy, floor_z))
        floor = bpy.context.active_object
        floor.name = "LoopSoupPaperFloor"
        fmat = bpy.data.materials.new("LoopSoupPaperMat")
        fmat.use_nodes = True
        fnt = fmat.node_tree
        fnt.nodes.clear()
        fout = fnt.nodes.new("ShaderNodeOutputMaterial")
        fbsdf = fnt.nodes.new("ShaderNodeBsdfPrincipled")
        fbsdf.inputs["Roughness"].default_value = 0.95
        tc = fnt.nodes.new("ShaderNodeTexCoord")
        vor = fnt.nodes.new("ShaderNodeTexVoronoi")
        vor.inputs["Scale"].default_value = 3.6
        vor.inputs["Randomness"].default_value = 0.0
        ramp = fnt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.interpolation = "CONSTANT"
        ramp.color_ramp.elements[0].position = 0.0
        ramp.color_ramp.elements[0].color = srgb_rgba_to_linear(230 / 255.0, 219 / 255.0, 190 / 255.0)
        ramp.color_ramp.elements[1].position = 0.16
        ramp.color_ramp.elements[1].color = LOOPSOUP_BG_LIN
        fnt.links.new(tc.outputs["Object"], vor.inputs["Vector"])
        fnt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
        fnt.links.new(ramp.outputs["Color"], fbsdf.inputs["Base Color"])
        fnt.links.new(fbsdf.outputs["BSDF"], fout.inputs["Surface"])
        floor.data.materials.append(fmat)

    return {"key": key, "fill": fill, "floor": floor}


def make_loopsoup_cel_mat(name: str, color_lin: tuple[float, float, float, float], rim_ink: bool = True):
    """2-tone pastel Boggs cel material with crisp white highlight and silhouette ink rim."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = color_lin
    bsdf.inputs["Roughness"].default_value = 0.36
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.55
        bsdf.inputs["Coat Roughness"].default_value = 0.08

    if not rim_ink:
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        return mat

    # Silhouette grazing ink contour so smooth spheres & metaballs also get crisp #1A1822 outlines
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.28
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.interpolation = "LINEAR"
    ramp.color_ramp.elements[0].position = 0.72
    ramp.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1.0)
    ramp.color_ramp.elements[1].position = 0.80
    ramp.color_ramp.elements[1].color = (1.0, 1.0, 1.0, 1.0)

    ink_emis = nt.nodes.new("ShaderNodeEmission")
    ink_emis.inputs["Color"].default_value = LOOPSOUP_INK_LIN
    ink_emis.inputs["Strength"].default_value = 1.0

    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], mix.inputs["Fac"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(ink_emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat


def create_boggs_3d(
    scene,
    name: str = "Boggs",
    art_style: str = "cinema",
    as_ball: bool = False,
    scale: float = 1.0,
) -> dict:
    """
    Canonical 3D Boggs Mascot Rig (matches bparlette/loop-soup cast/cast-lineup-v3.png):
    - Mint-teal body (tapered pill silhouette, or plump sphere when as_ball=True)
    - Brown double-pinch fedora hat + dark chocolate hatband (parented to hat_pivot for tilt gags!)
    - Dark slate-teal necktie on chest
    - Expressive googly white eyes + dark pupils + blink eyelids
    Returns dict: {"root", "body", "hat", "pupil_l", "pupil_r", "eyelid_l", "eyelid_r"}.
    """
    is_ls = (art_style == "loopsoup")
    mint_lin = srgb_rgba_to_linear(0.52, 0.90, 0.88)
    hat_lin = srgb_rgba_to_linear(0.50, 0.37, 0.25)
    band_lin = srgb_rgba_to_linear(0.25, 0.17, 0.11)
    tie_lin = srgb_rgba_to_linear(0.12, 0.28, 0.30)
    white_lin = (0.98, 0.98, 0.98, 1.0)
    ink_lin = LOOPSOUP_INK_LIN

    if is_ls:
        mat_body = make_loopsoup_cel_mat(f"{name}_MintMat", mint_lin)
        mat_hat = make_loopsoup_cel_mat(f"{name}_HatMat", hat_lin)
        mat_band = make_loopsoup_cel_mat(f"{name}_BandMat", band_lin, rim_ink=False)
        mat_tie = make_loopsoup_cel_mat(f"{name}_TieMat", tie_lin)
        mat_white = make_loopsoup_cel_mat(f"{name}_EyeWhite", white_lin)
    else:
        mat_body = make_pearl_ivory_mat(f"{name}_MintPearl", base_color=mint_lin)
        mat_hat = make_architectural_stone_mat(f"{name}_FeltFedora", hat_lin, r_min=0.52, r_max=0.72)
        mat_band = make_architectural_stone_mat(f"{name}_HatBand", band_lin, r_min=0.35, r_max=0.50)
        mat_tie = make_pearl_ivory_mat(f"{name}_SilkTie", base_color=tie_lin)
        mat_white = make_pearl_ivory_mat(f"{name}_EyeSclera", base_color=white_lin)

    mat_pupil = bpy.data.materials.new(f"{name}_PupilInk")
    mat_pupil.use_nodes = True
    pnt = mat_pupil.node_tree
    pnt.nodes.clear()
    pout = pnt.nodes.new("ShaderNodeOutputMaterial")
    pbsdf = pnt.nodes.new("ShaderNodeBsdfPrincipled")
    pbsdf.inputs["Base Color"].default_value = ink_lin
    pbsdf.inputs["Roughness"].default_value = 0.08
    pnt.links.new(pbsdf.outputs["BSDF"], pout.inputs["Surface"])

    root = bpy.data.objects.new(f"{name}_Root", None)
    scene.collection.objects.link(root)

    if as_ball:
        # Plump spherical Boggs-as-the-ball (origin at sphere center!)
        r_b = 0.42 * scale
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, radius=r_b, location=(0, 0, 0))
        body = bpy.context.active_object
        body.name = f"{name}_BallBody"
        for p in body.data.polygons:
            p.use_smooth = True
        body.data.materials.append(mat_body)
        body.parent = root
        eye_z = 0.10 * scale
        eye_y = -r_b * 0.90
        eye_sep = 0.145 * scale
        eye_rad = 0.105 * scale
        hat_z = r_b * 0.92
        tie_z = -0.17 * scale
        tie_y = -r_b * 0.94
        tie_sc = 0.65 * scale
    else:
        # Canonical tall tapered Boggs pill character (origin at feet Z=0, total height ~1.55 * scale)
        bpy.ops.mesh.primitive_cone_add(
            vertices=48,
            radius1=0.38 * scale,
            radius2=0.25 * scale,
            depth=1.18 * scale,
            location=(0, 0, 0.59 * scale),
        )
        trunk = bpy.context.active_object
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=48,
            ring_count=24,
            radius=0.25 * scale,
            location=(0, 0, 1.18 * scale),
        )
        dome = bpy.context.active_object
        bpy.ops.object.select_all(action="DESELECT")
        trunk.select_set(True)
        dome.select_set(True)
        bpy.context.view_layer.objects.active = trunk
        bpy.ops.object.join()
        body = bpy.context.active_object
        body.name = f"{name}_Body"
        bev = body.modifiers.new("SmoothBase", "BEVEL")
        bev.width = 0.03 * scale
        bev.segments = 4
        for p in body.data.polygons:
            p.use_smooth = True
        body.data.materials.append(mat_body)
        body.parent = root
        eye_z = 1.10 * scale
        eye_y = -0.235 * scale
        eye_sep = 0.105 * scale
        eye_rad = 0.088 * scale
        hat_z = 1.38 * scale
        tie_z = 0.66 * scale
        tie_y = -0.32 * scale
        tie_sc = 1.0 * scale

    # Signature dark-teal tie
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, tie_y, tie_z))
    tie = bpy.context.active_object
    tie.name = f"{name}_Tie"
    tie.scale = (0.095 * tie_sc, 0.035 * tie_sc, 0.28 * tie_sc)
    bpy.ops.object.transform_apply(scale=True)
    tbev = tie.modifiers.new("Bevel", "BEVEL")
    tbev.width = 0.014 * tie_sc
    tbev.segments = 3
    tie.data.materials.append(mat_tie)
    tie.parent = body

    # Googly eyes + tracking pupils + blink eyelids
    pupils = []
    eyelids = []
    for side_nm, sgn in (("L", -1.0), ("R", +1.0)):
        ex = sgn * eye_sep
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=eye_rad, location=(ex, eye_y, eye_z))
        ew = bpy.context.active_object
        ew.name = f"{name}_Eye_{side_nm}"
        ew.scale = (1.0, 0.55, 1.15)
        for p in ew.data.polygons:
            p.use_smooth = True
        ew.data.materials.append(mat_white)
        ew.parent = body

        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=24,
            ring_count=12,
            radius=eye_rad * 0.44,
            location=(ex, eye_y - eye_rad * 0.46, eye_z),
        )
        pu = bpy.context.active_object
        pu.name = f"{name}_Pupil_{side_nm}"
        pu.scale = (1.0, 0.45, 1.05)
        for p in pu.data.polygons:
            p.use_smooth = True
        pu.data.materials.append(mat_pupil)
        pu.parent = body
        pupils.append(pu)

        # Blink eyelid cap over top of eye
        bpy.ops.mesh.primitive_uv_sphere_add(
            segments=24,
            ring_count=12,
            radius=eye_rad * 1.06,
            location=(ex, eye_y - 0.004 * scale, eye_z + eye_rad * 0.65),
        )
        lid = bpy.context.active_object
        lid.name = f"{name}_Lid_{side_nm}"
        lid.scale = (1.0, 0.58, 0.12)
        for p in lid.data.polygons:
            p.use_smooth = True
        lid.data.materials.append(mat_body)
        lid.parent = body
        eyelids.append(lid)

    # Signature Brown Fedora Hat on its own pivot empty (for tilt/pop gags!)
    hat_piv = bpy.data.objects.new(f"{name}_HatPivot", None)
    scene.collection.objects.link(hat_piv)
    hat_piv.location = (0.0, 0.0, hat_z)
    hat_piv.parent = body

    hs = 0.82 * scale if as_ball else 1.0 * scale
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.44 * hs, depth=0.036 * hs, location=(0, 0, 0))
    brim = bpy.context.active_object
    bbev = brim.modifiers.new("Bevel", "BEVEL")
    bbev.width = 0.012 * hs
    bbev.segments = 3
    for p in brim.data.polygons:
        p.use_smooth = True
    brim.data.materials.append(mat_hat)
    brim.parent = hat_piv

    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=0.25 * hs, radius2=0.18 * hs, depth=0.26 * hs, location=(0, 0, 0.14 * hs))
    crown = bpy.context.active_object
    cbev = crown.modifiers.new("Bevel", "BEVEL")
    cbev.width = 0.022 * hs
    cbev.segments = 4
    for p in crown.data.polygons:
        p.use_smooth = True
    crown.data.materials.append(mat_hat)
    crown.parent = hat_piv

    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=0.252 * hs, depth=0.048 * hs, location=(0, 0, 0.042 * hs))
    band = bpy.context.active_object
    for p in band.data.polygons:
        p.use_smooth = True
    band.data.materials.append(mat_band)
    band.parent = hat_piv

    return {
        "root": root,
        "body": body,
        "hat": hat_piv,
        "pupil_l": pupils[0],
        "pupil_r": pupils[1],
        "eyelid_l": eyelids[0],
        "eyelid_r": eyelids[1],
    }
