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
    args = {"round": "r1", "samples": None}
    if extra_defaults:
        args.update(extra_defaults)
    i = 0
    while i < len(argv):
        k = argv[i]
        if k.startswith("--") and i + 1 < len(argv):
            key = k[2:].replace("-", "_")
            val = argv[i + 1]
            if key == "samples":
                val = int(val)
            args[key] = val
            i += 2
        else:
            i += 1
    return args
