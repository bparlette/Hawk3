"""
08_fill_one_hole_25d/build.py — FILL ONE HOLE (2.5D ORTHO, Cycles)

Spec (Magic Loop Factory, 360f / 60fps / 1080x1920 master, virtual F0361 == F0001):
- Strict top-down ORTHO camera over a walnut tray with brass trim holding a 3x3 grid
  of pearl-ivory / emerald-lacquer tiles. Every tile is exactly 9:16 (0.90 x 1.60),
  so the whole 3x3 grid is 9:16 too — that is what makes the closing zoom exact.
- F0001: 4 sockets empty (top-left, top-right, bottom-left, CENTER), 5 tiles seated.
  Countable countdown as tiles slide in hovering, then drop and seat:
  4 -> 3 (F0040) -> 2 (F0085) -> 1 (F0130), center last.
- 90-95% beat F0165-F0189: the center tile hovers offset + rotated over the last
  hole, trembling, dips in a near-miss (F0172-F0180, almost seated but crooked),
  pulls back up, aligns F0189-F0198, then SNAPS home at F0205 (brass socket flash,
  neighbour-tile bounce, 5-frame camera shake that ends before the zoom).
- F0210-F0361: pure ortho zoom (log-interpolated ortho_scale, e=2.2u^2-1.2u^3:
  e(1)=1 exact, e'(1)=0.8 so end velocity is reduced but never zero at the seam;
  a u**1.45 dive measured RMSE(360,1)=26.2 at proof settings, over the R2 gate)
  into the center tile.
  The center tile's top face carries a 2-pass 32-bit float Linear Rec.709 EXR of
  F0001, crossfaded PBR -> pure Emission(1.0) over F0320-F0360 (same lock as
  01_domino_droste_3d #8). At virtual F0361 the center tile's inner flat face
  (0.85 x 1.5111, exact 9:16) fills the frame pixel-for-pixel as F0001.

Rounds (same convention as 01-05b):
  --round r1  540x960,  frames [1, 189, 360]           (beat = tremble peak F0189)
  --round r2  540x960,  contact-sheet + seam-strip set (hb.r2_frame_list())
  --round r3  1080x1920, all 360 frames, 160 adaptive samples + OIDN (harness)
  --samples N / --width W --height H override for low-res CPU proof stills only;
  masters are the M4 overnight job (render_overnight_all.sh), never CPU here.
"""

import math
import os
import sys

import bmesh
import bpy
from mathutils import Vector

THIS_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(THIS_DIR)
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

import harness_blender as hb

BEAT = 189
TILE_W, TILE_H, TILE_T = 0.90, 1.60, 0.16   # exact 9:16 tile
BEVEL = 0.025
INNER_W = TILE_W - 2.0 * BEVEL              # 0.85 flat top face width
INNER_H = INNER_W * (16.0 / 9.0)            # 1.5111 exact 9:16 inner face
PITCH_X, PITCH_Y = 0.96, 1.66
TRAY_W, TRAY_H = 3.24, 5.76                 # exact 9:16 tray
ORTHO_START = 6.00                          # tray fills 96% of frame height
ORTHO_END = INNER_H                         # center inner face fills frame at F0361
REST_Z = 0.04                               # seated tile bottom
HOVER_Z = 0.55

# (col, row): col -1/0/+1 left->right, row +1/0/-1 top->bottom
STATIC_CELLS = [(0, 1), (-1, 0), (1, 0), (0, -1), (1, -1)]
# incoming: cell, land frame, entry point (fully outside the F0001 frame)
INCOMING = [
    {"cell": (-1, 1), "land": 40,  "entry": (-2.30, 2.30)},   # 4 -> 3
    {"cell": (1, 1),  "land": 85,  "entry": (2.30, 2.30)},    # 3 -> 2
    {"cell": (-1, -1), "land": 130, "entry": (-2.30, -2.30)}, # 2 -> 1 (center)
]
CENTER_LAND = 205  # snap frame, 1 -> 0


def cell_xy(cell):
    return (cell[0] * PITCH_X, cell[1] * PITCH_Y)


def beveled_box(name, size, location, mat, bevel=0.02, segments=4):
    mesh = bpy.data.meshes.new(name + "Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]
        v.co.y *= size[1]
        v.co.z *= size[2]
    if bevel > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel,
                        segments=segments, profile=0.5, affect="EDGES")
    for f in bm.faces:
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = location
    if mat is not None:
        obj.data.materials.append(mat)
    return obj


def make_tile(name, body_mat, brass_mat, droste_mat=None):
    """Beveled 9:16 tile, origin at bottom-center. Top flat face gets the Droste
    EXR material (center tile only) with UVs mapping the exact 9:16 inner rect
    to the full F0001 image; bevel ring stays body material."""
    mesh = bpy.data.meshes.new(name + "Mesh")
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= TILE_W
        v.co.y *= TILE_H
        v.co.z = (v.co.z + 0.5) * TILE_T
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=BEVEL, segments=5,
                    profile=0.5, affect="EDGES")
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        if droste_mat is not None and f.normal.z > 0.999:
            f.material_index = 1
            for loop in f.loops:
                co = loop.vert.co
                loop[uv].uv = ((co.x + INNER_W * 0.5) / INNER_W,
                               (co.y + INNER_H * 0.5) / INNER_H)
        else:
            f.material_index = 0
        f.smooth = True
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    obj.data.materials.append(body_mat)
    if droste_mat is not None:
        obj.data.materials.append(droste_mat)
    else:
        # Inlaid brass diamond stud at tile center (never on the Droste tile:
        # it would occlude the exact center of the closing zoom).
        bpy.ops.mesh.primitive_cylinder_add(
            vertices=4, radius=0.105, depth=0.014,
            location=(0.0, 0.0, TILE_T + 0.002))
        stud = bpy.context.active_object
        stud.name = name + "_BrassDiamond"
        stud.scale = (0.72, 1.45, 1.0)
        bpy.ops.object.transform_apply(scale=True)
        bev = stud.modifiers.new("Bevel", "BEVEL")
        bev.width = 0.004
        bev.segments = 3
        stud.data.materials.append(brass_mat)
        stud.parent = obj
    return obj


def make_flash_mat(name):
    """Brass socket frame whose emission is keyframed on each tile landing."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (0.88, 0.68, 0.30, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.98
    bsdf.inputs["Roughness"].default_value = 0.22
    if "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (1.0, 0.72, 0.28, 1.0)
    if "Emission Strength" in bsdf.inputs:
        bsdf.inputs["Emission Strength"].default_value = 0.0
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat, bsdf


def build_tray(scene, mats):
    walnut, slate, brass = mats["walnut"], mats["slate"], mats["brass"]
    # Tray base (walnut) + recessed dark grid panel + brass trim frame
    beveled_box("TrayBase", (TRAY_W, TRAY_H, 0.30), (0, 0, -0.15), walnut, 0.045, 5)
    beveled_box("GridPanel", (2.94, 5.04, 0.06), (0, 0, 0.0), slate, 0.02, 3)
    for sx in (-1, 1):  # brass trim, verticals + horizontals around panel
        beveled_box(f"TrimV{sx}", (0.035, 5.04, 0.025), (sx * 1.487, 0, 0.035), brass, 0.008, 2)
    for sy in (-1, 1):
        beveled_box(f"TrimH{sy}", (3.01, 0.035, 0.025), (0, sy * 2.537, 0.035), brass, 0.008, 2)
    # Brass corner discs on the deep top/bottom walnut rails
    for sx in (-1, 1):
        for sy in (-1, 1):
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=36, radius=0.085, depth=0.03,
                location=(sx * 1.34, sy * 2.68, 0.012))
            disc = bpy.context.active_object
            disc.name = "RailDisc"
            bev = disc.modifiers.new("Bevel", "BEVEL")
            bev.width = 0.006
            bev.segments = 3
            disc.data.materials.append(brass)
    # Sockets: dark well + brass corner studs; incoming sockets get a flash frame
    flash_mats = {}
    incoming_cells = {tuple(d["cell"]) for d in INCOMING} | {(0, 0)}
    for col in (-1, 0, 1):
        for row in (-1, 0, 1):
            cx, cy = cell_xy((col, row))
            beveled_box(f"Socket_{col}_{row}", (0.94, 1.64, 0.05),
                        (cx, cy, 0.012), mats["socket"], 0.015, 2)
            # Brass target disc: reads as "hole" while empty, hidden once seated.
            bpy.ops.mesh.primitive_cylinder_add(
                vertices=32, radius=0.075, depth=0.02, location=(cx, cy, 0.030))
            disc = bpy.context.active_object
            disc.name = "SocketTarget"
            disc.data.materials.append(brass)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    beveled_box("SocketStud", (0.055, 0.055, 0.045),
                                (cx + sx * 0.452, cy + sy * 0.802, 0.045), brass, 0.01, 2)
            if (col, row) in incoming_cells:
                fmat, bsdf = make_flash_mat(f"Flash_{col}_{row}")
                flash_mats[(col, row)] = bsdf
                for sx in (-1, 1):
                    beveled_box("FlashFrameV", (0.03, 1.68, 0.03),
                                (cx + sx * 0.485, cy, 0.045), fmat, 0.006, 2)
                for sy in (-1, 1):
                    beveled_box("FlashFrameH", (1.0, 0.03, 0.03),
                                (cx, cy + sy * 0.835, 0.045), fmat, 0.006, 2)
    return flash_mats


def incoming_pose(spec, f):
    """(x, y, z, rot_z_deg) for a regular incoming tile at frame f."""
    cx, cy = cell_xy(spec["cell"])
    ex, ey = spec["entry"]
    land = spec["land"]
    enter, arrive = land - 32, land - 12
    if f <= enter:
        return ex, ey, HOVER_Z, 0.0
    if f <= arrive:  # hover-slide in from off-frame
        u = hb.smoother((f - enter) / (arrive - enter))
        return ex + (cx - ex) * u, ey + (cy - ey) * u, HOVER_Z, 6.0 * (1.0 - u)
    if f <= land:  # gravity drop, rotation levels out
        u = (f - arrive) / (land - arrive)
        return cx, cy, HOVER_Z + (REST_Z - HOVER_Z) * u * u, 0.0
    if f <= land + 10:  # settle bounce
        u = (f - land) / 10.0
        return cx, cy, REST_Z + 0.030 * math.sin(math.pi * u) * (1.0 - u), 0.0
    return cx, cy, REST_Z, 0.0


def center_pose(f):
    """Center tile: enter F0138, tremble/near-miss F0165-F0189, snap F0205."""
    if f <= 138:
        return 0.0, -3.95, HOVER_Z, 0.0          # parked below frame
    if f <= 165:                                  # slide up to offset hover
        u = hb.smoother((f - 138) / 27.0)
        return 0.22 * u, -3.95 + (-0.16 + 3.95) * u, HOVER_Z, 5.0 * u
    if f <= 189:                                  # tremble + near-miss dip
        t = f - 165
        jx = 0.018 * math.sin(2.0 * math.pi * t / 5.0)
        jy = 0.014 * math.cos(2.0 * math.pi * t / 4.3)
        rot = 5.0 + 1.2 * math.sin(2.0 * math.pi * t / 6.0)
        if f <= 172:
            z = HOVER_Z
        elif f <= 180:                            # near-miss: dips almost home, crooked
            z = HOVER_Z + (0.12 - HOVER_Z) * hb.smooth((f - 172) / 8.0)
        else:                                     # thinks better of it, lifts back
            z = 0.12 + (HOVER_Z - 0.12) * hb.smooth((f - 180) / 9.0)
        return 0.22 + jx, -0.16 + jy, z, rot
    if f <= 198:                                  # align over the hole
        u = hb.smoother((f - 189) / 9.0)
        return 0.22 * (1.0 - u), -0.16 * (1.0 - u), HOVER_Z, 5.0 * (1.0 - u)
    if f <= CENTER_LAND:                          # snap drop
        u = (f - 198) / (CENTER_LAND - 198)
        return 0.0, 0.0, HOVER_Z + (REST_Z - HOVER_Z) * u * u, 0.0
    if f <= CENTER_LAND + 9:                      # tiny settle, seated by F0214
        u = (f - CENTER_LAND) / 9.0
        return 0.0, 0.0, REST_Z + 0.015 * math.sin(math.pi * u) * (1.0 - u), 0.0
    return 0.0, 0.0, REST_Z, 0.0


def ortho_scale_at(f):
    if f <= 210:
        return ORTHO_START
    u = (f - 210.0) / (361.0 - 210.0)             # virtual F0361 == F0001
    e = 2.2 * u * u - 1.2 * u ** 3                # e(1)=1, e'(1)=0.8 (nonzero seam velocity)
    return ORTHO_START * (ORTHO_END / ORTHO_START) ** e


def flash_strength(f, land):
    if f < land or f > land + 18:
        return 0.0
    u = (f - land) / 18.0
    return 2.6 * (1.0 - u) ** 2


def build_and_animate(scene, exr_path):
    hb.setup_cinema_studio(scene, center=(0.0, 0.0, 0.1), floor_kind="walnut",
                           floor_z=-0.30, key_energy=1300.0, rim_energy=560.0,
                           fill_energy=430.0)
    mats = {
        "walnut": hb.make_satin_walnut_mat("TrayWalnut"),
        "slate": hb.make_dark_slate_mat("GridSlate"),
        "socket": hb.make_dark_slate_mat("SocketDark"),
        "brass": hb.make_brushed_brass_mat("TrayBrass"),
        "pearl": hb.make_pearl_ivory_mat("TilePearl"),
        "emerald": hb.make_pearl_ivory_mat("TileEmerald", base_color=(0.006, 0.145, 0.062, 1.0)),
    }
    flash_mats = build_tray(scene, mats)
    droste_mat, droste_mix = hb.make_droste_exr_mat(exr_path, name="CenterDrosteEXR")

    def tile_mat(cell):
        return mats["emerald"] if (cell[0] + cell[1]) % 2 == 0 else mats["pearl"]

    tiles = {}  # cell -> (obj, kind, spec)
    for cell in STATIC_CELLS:
        obj = make_tile(f"Tile_{cell[0]}_{cell[1]}", tile_mat(cell), mats["brass"])
        tiles[cell] = (obj, "static", None)
    for spec in INCOMING:
        cell = tuple(spec["cell"])
        obj = make_tile(f"Tile_{cell[0]}_{cell[1]}", tile_mat(cell), mats["brass"])
        tiles[cell] = (obj, "incoming", spec)
    center = make_tile("Tile_Center", mats["emerald"], mats["brass"],
                       droste_mat=droste_mat)
    tiles[(0, 0)] = (center, "center", None)

    # Strict top-down ORTHO: identity rotation looks down -Z with +Y up-frame.
    cam = hb.setup_portrait_camera(scene, location=(0.0, 0.0, 10.0),
                                   target=(0.0, 0.0, 0.0), dof_fstop=None,
                                   ortho_scale=ORTHO_START)
    cam.rotation_euler = (0.0, 0.0, 0.0)

    land_frames = {tuple(d["cell"]): d["land"] for d in INCOMING}
    land_frames[(0, 0)] = CENTER_LAND

    for f in range(1, hb.TOTAL_FRAMES + 1):
        for cell, (obj, kind, spec) in tiles.items():
            if kind == "static":
                x, y = cell_xy(cell)
                z, rot = REST_Z, 0.0
                # neighbour bounce when the center tile snaps home
                if CENTER_LAND <= f <= CENTER_LAND + 8:
                    dist = math.hypot(cell[0], cell[1])
                    delay = int(round(dist * 2))
                    u = (f - CENTER_LAND - delay) / 6.0
                    if 0.0 <= u <= 1.0:
                        z += 0.020 * math.sin(math.pi * u) / max(1.0, dist)
            elif kind == "incoming":
                x, y, z, rot = incoming_pose(spec, f)
            else:
                x, y, z, rot = center_pose(f)
            obj.location = (x, y, z)
            obj.rotation_euler = (0.0, 0.0, math.radians(rot))
            obj.keyframe_insert(data_path="location", frame=f)
            obj.keyframe_insert(data_path="rotation_euler", frame=f)

        for cell, bsdf in flash_mats.items():
            if "Emission Strength" in bsdf.inputs:
                sock = bsdf.inputs["Emission Strength"]
                sock.default_value = flash_strength(f, land_frames[cell])
                sock.keyframe_insert(data_path="default_value", frame=f)

        # Camera: fixed top-down, 5-frame shake on snap, then pure ortho zoom.
        shake = 0.0
        if CENTER_LAND <= f <= 210:
            shake = 0.012 * math.sin(2.0 * math.pi * (f - CENTER_LAND) / 3.0) \
                * (1.0 - (f - CENTER_LAND) / 5.0)
        cam.location = (shake, 0.0, 10.0)
        cam.rotation_euler = (0.0, 0.0, 0.0)
        cam.data.ortho_scale = ortho_scale_at(f)
        cam.keyframe_insert(data_path="location", frame=f)
        cam.data.keyframe_insert(data_path="ortho_scale", frame=f)

        fac = hb.smooth((f - 320.0) / 40.0) if f >= 320 else 0.0
        droste_mix.inputs["Fac"].default_value = fac
        droste_mix.inputs["Fac"].keyframe_insert(data_path="default_value", frame=f)

    return cam


def main():
    args = hb.parse_cli_args({"out_dir": "", "width": "", "height": ""})
    rnd = args["round"]
    base_dir = os.path.abspath(args["out_dir"]) if args["out_dir"] else THIS_DIR
    if rnd in ("r1", "r2"):
        w, h, spp = 540, 960, args["samples"] or 32
    else:
        w, h, spp = 1080, 1920, args["samples"] or 160
    if args["width"]:
        w = int(args["width"])
    if args["height"]:
        h = int(args["height"])
    if (w, h, spp) != (1080, 1920, 160):
        print(f"PROOF_RENDER {w}x{h} spp={spp} (master spec is 1080x1920 @160spp OIDN)")

    out_dir = os.path.join(base_dir, f"_frames_{rnd}")
    os.makedirs(out_dir, exist_ok=True)
    exr_path = os.path.join(out_dir, "pass1_frame0001.exr")

    # PASS 1: F0001 as 32-bit float Linear OpenEXR for the center-tile Droste lock.
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp,
                        exr_32=True, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=None)
    scene.frame_set(1)
    scene.render.filepath = exr_path
    bpy.ops.render.render(write_still=True)

    # PASS 2: rebuild with the EXR mapped onto the center tile.
    scene = hb.reset_scene()
    hb.configure_cycles(scene, width=w, height=h, samples=spp,
                        exr_32=False, motion_blur=True, shutter=0.35)
    build_and_animate(scene, exr_path=exr_path)

    if rnd == "r1":
        frames = [1, BEAT, 360]
    elif rnd == "r2":
        frames = hb.r2_frame_list()
    else:
        frames = list(range(1, hb.TOTAL_FRAMES + 1))

    for f in frames:
        # Motion blur off in the final emission lock so the EXR maps pixel-sharp.
        scene.render.use_motion_blur = (f < 345)
        scene.frame_set(int(f))
        scene.render.filepath = os.path.join(out_dir, f"frame_{int(f):04d}.png")
        bpy.ops.render.render(write_still=True)
    print(f"DONE_RENDER round={rnd} frames={len(frames)} dir={out_dir}")


if __name__ == "__main__":
    main()
