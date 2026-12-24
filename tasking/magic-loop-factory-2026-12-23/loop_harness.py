"""
loop_harness.py — Shared Blender 5.2 Cycles METAL (GPU-only + OpenImageDenoise)
studio harness for the 6 Magic Loop Factory (1080x1920, true 60fps, 360 frames).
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


def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.frame_start = 1
    scene.frame_end = TOTAL_FRAMES
    scene.render.fps = FPS
    scene.render.fps_base = 1.0
    return scene


def configure_cycles_metal(scene, width=1080, height=1920, samples=32, exr=False):
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences

    # Auto-detect best hardware backend: METAL (Apple Silicon) -> OPTIX/CUDA (Colab/Linux GPU) -> CPU fallback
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

    scene.cycles.device = "GPU" if backend_used != "CPU" else "CPU"
    print(f"[loop_harness] Cycles backend={backend_used} device={scene.cycles.device} {width}x{height}@{samples}spp")
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPENIMAGEDENOISE"
        scene.cycles.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    except Exception:
        pass

    # Fast clean studio bounces
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 4
    scene.cycles.transparent_max_bounces = 4
    scene.cycles.sample_clamp_indirect = 8.0

    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.use_persistent_data = True

    # AgX color management
    scene.view_settings.view_transform = "AgX"
    try:
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        try:
            scene.view_settings.look = "None"
        except Exception:
            pass
    scene.view_settings.exposure = 0.0
    scene.view_settings.gamma = 1.0

    if exr:
        scene.render.image_settings.file_format = "OPEN_EXR"
        scene.render.image_settings.color_depth = "16"
        scene.render.image_settings.color_mode = "RGBA"
    else:
        scene.render.image_settings.file_format = "PNG"
        scene.render.image_settings.color_depth = "8"
        scene.render.image_settings.color_mode = "RGB"


def setup_portrait_camera(scene, location=(0, -6, 3), target=(0, 0, 1), dof_fstop=2.8, dof_dist=None):
    cam_data = bpy.data.cameras.new("MainCam")
    cam_data.lens = LENS_MM
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = SENSOR_H_MM
    cam_data.clip_start = 0.05
    cam_data.clip_end = 200.0

    cam_obj = bpy.data.objects.new("MainCam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj
    cam_obj.location = Vector(location)
    direction = Vector(target) - cam_obj.location
    cam_obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    if dof_fstop is not None:
        cam_data.dof.use_dof = True
        cam_data.dof.aperture_fstop = dof_fstop
        cam_data.dof.focus_distance = dof_dist if dof_dist else direction.length
    return cam_obj


def setup_luxury_studio(scene, floor_z=0.0):
    # Deep moody slate-obsidian world
    world = bpy.data.worlds.new("StudioWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (0.012, 0.015, 0.022, 1.0)
    bg.inputs["Strength"].default_value = 0.65
    out = nt.nodes.new("ShaderNodeOutputWorld")
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])

    # Warm golden key light (front-left high)
    key_d = bpy.data.lights.new("WarmKey", type="AREA")
    key_d.energy = 1150.0
    key_d.color = (1.0, 0.87, 0.68)
    key_d.shape = "RECTANGLE"
    key_d.size = 5.5
    key_d.size_y = 3.5
    key = bpy.data.objects.new("WarmKey", key_d)
    scene.collection.objects.link(key)
    key.location = Vector((-2.0, -5.2, 6.2))
    key.rotation_euler = (Vector((3.2, 0.0, 0.8)) - key.location).to_track_quat("-Z", "Y").to_euler()

    # Cool steel rim light (back-right)
    rim_d = bpy.data.lights.new("CoolRim", type="AREA")
    rim_d.energy = 900.0
    rim_d.color = (0.68, 0.84, 1.0)
    rim_d.shape = "RECTANGLE"
    rim_d.size = 7.0
    rim_d.size_y = 2.6
    rim = bpy.data.objects.new("CoolRim", rim_d)
    scene.collection.objects.link(rim)
    rim.location = Vector((7.5, 4.8, 4.6))
    rim.rotation_euler = (Vector((3.0, 0.0, 0.8)) - rim.location).to_track_quat("-Z", "Y").to_euler()

    # Overhead soft strip fill so glossy top bevels catch a crisp highlight
    top_d = bpy.data.lights.new("TopStrip", type="AREA")
    top_d.energy = 420.0
    top_d.color = (0.94, 0.96, 1.0)
    top_d.shape = "RECTANGLE"
    top_d.size = 11.0
    top_d.size_y = 1.6
    top = bpy.data.objects.new("TopStrip", top_d)
    scene.collection.objects.link(top)
    top.location = Vector((3.2, -0.5, 8.2))
    top.rotation_euler = (Vector((3.2, 0.0, 0.0)) - top.location).to_track_quat("-Z", "Y").to_euler()

    # Reflective dark obsidian marble floor
    bpy.ops.mesh.primitive_plane_add(size=60.0, location=(3.0, 0.0, floor_z))
    floor = bpy.context.active_object
    floor.name = "ObsidianFloor"
    floor.data.materials.append(make_obsidian_marble_mat())
    return floor


def make_obsidian_marble_mat(name="ObsidianMarble"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.12
    bsdf.inputs["IOR"].default_value = 1.54
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.65
        bsdf.inputs["Coat Roughness"].default_value = 0.05

    tex = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.62

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = "BANDS"
    wave.bands_direction = "DIAGONAL"
    wave.inputs["Scale"].default_value = 0.55
    wave.inputs["Distortion"].default_value = 14.0
    wave.inputs["Detail"].default_value = 6.0

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.0
    ramp.color_ramp.elements[0].color = (0.008, 0.010, 0.014, 1.0)
    ramp.color_ramp.elements[1].position = 0.92
    ramp.color_ramp.elements[1].color = (0.022, 0.026, 0.034, 1.0)

    r_ramp = nt.nodes.new("ShaderNodeMapRange")
    r_ramp.inputs["To Min"].default_value = 0.05
    r_ramp.inputs["To Max"].default_value = 0.13

    nt.links.new(tex.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(tex.outputs["Object"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(noise.outputs["Fac"], r_ramp.inputs["Value"])
    nt.links.new(r_ramp.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_pearl_ivory_mat(name="PearlIvory"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.93, 0.89, 0.80, 1.0)
    bsdf.inputs["Roughness"].default_value = 0.16
    bsdf.inputs["IOR"].default_value = 1.52
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.85
        bsdf.inputs["Coat Roughness"].default_value = 0.04
    if "Subsurface Weight" in bsdf.inputs:
        bsdf.inputs["Subsurface Weight"].default_value = 0.12
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_brass_mat(name="BrushedBrass"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.86, 0.67, 0.30, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.96
    bsdf.inputs["Roughness"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_droste_face_mat(exr_path, name="DrosteFace"):
    """
    UV-mapped 16-bit Linear EXR material that crossfades smoothly from
    glossy PBR to pure Linear Emission (1.0) for bit-exact AgX loop lock.
    """
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    mix = nt.nodes.new("ShaderNodeMixShader")
    mix.name = "DrosteMix"
    mix.inputs["Fac"].default_value = 0.0

    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.14
    if "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.80
        bsdf.inputs["Coat Roughness"].default_value = 0.04

    emis = nt.nodes.new("ShaderNodeEmission")
    emis.inputs["Strength"].default_value = 1.0

    tex = nt.nodes.new("ShaderNodeTexImage")
    if exr_path and os.path.exists(exr_path):
        img = bpy.data.images.load(exr_path, check_existing=True)
        img.colorspace_settings.name = "Linear Rec.709"
        tex.image = img
    tex.extension = "EXTEND"

    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    nt.links.new(tex.outputs["Color"], emis.inputs["Color"])
    nt.links.new(bsdf.outputs["BSDF"], mix.inputs[1])
    nt.links.new(emis.outputs["Emission"], mix.inputs[2])
    nt.links.new(mix.outputs["Shader"], out.inputs["Surface"])
    return mat, mix


def render_frames(scene, frames, out_dir, prefix="frame_"):
    os.makedirs(out_dir, exist_ok=True)
    for f in frames:
        scene.frame_set(f)
        scene.render.filepath = os.path.join(out_dir, f"{prefix}{f:04d}.png")
        bpy.ops.render.render(write_still=True)


def parse_cli_args():
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1:]
    else:
        argv = []
    args = {"round": "r1", "samples": None}
    i = 0
    while i < len(argv):
        if argv[i] == "--round" and i + 1 < len(argv):
            args["round"] = argv[i + 1]
            i += 2
        elif argv[i] == "--samples" and i + 1 < len(argv):
            args["samples"] = int(argv[i + 1])
            i += 2
        else:
            i += 1
    return args
