#!/usr/bin/env python3
"""Experiment 0B: Build simple architectural parity scene in Blender 5.3,
author multi-beat camera sequence (dolly, lateral, independent look target,
focal-length ramp, foreground occlusion, settled end), export GLB + per-frame
camera transforms/FOV, and render 5 matched reference stills at p = 0..1.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector

OUT_DIR = Path(r"C:\Users\Lenovo\AI-Harness-Lab\creative-development-lab\experiments\exp0b-camera-parity\exported")
OUT_DIR.mkdir(parents=True, exist_ok=True)
FRAMES_DIR = OUT_DIR / "blender_frames"
FRAMES_DIR.mkdir(parents=True, exist_ok=True)

# Coordinate conversion: Blender Z-up -> Three.js Y-up (rotation -90 deg about X)
# (x, y, z)_blender -> (x, z, -y)_three
BL_TO_THREE = Matrix((
    (1.0, 0.0, 0.0, 0.0),
    (0.0, 0.0, 1.0, 0.0),
    (0.0, -1.0, 0.0, 0.0),
    (0.0, 0.0, 0.0, 1.0),
))


def clear_scene() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_mat(name: str, rgb: tuple[float, float, float], rough: float = 0.55, metal: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    return mat


def add_box(name: str, size_xyz: tuple[float, float, float], loc: tuple[float, float, float], mat):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size_xyz[0]
        v.co.y *= size_xyz[1]
        v.co.z *= size_xyz[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.data.materials.append(mat)
    return obj


def add_sphere(name: str, radius: float, loc: tuple[float, float, float], mat):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = loc
    obj.data.materials.append(mat)
    return obj


def set_linear_key(obj_or_data, data_path: str, frame: int, value) -> None:
    if isinstance(value, (tuple, list, Vector)):
        setattr(obj_or_data, data_path, value)
        obj_or_data.keyframe_insert(data_path=data_path, frame=frame)
    else:
        setattr(obj_or_data, data_path, value)
        obj_or_data.keyframe_insert(data_path=data_path, frame=frame)


def build_scene() -> None:
    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 960
    sc.render.resolution_y = 540
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.frame_start = 1
    sc.frame_end = 101

    # World background matching Three.js scene background (#16181c linear approx)
    world = bpy.data.worlds.new("W_Parity")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = (0.025, 0.028, 0.035, 1.0)
    bg.inputs["Strength"].default_value = 1.0

    # Placeholder materials (simple PBR for geometry & parity clarity)
    mat_floor = make_mat("M_Floor", (0.20, 0.19, 0.18), rough=0.75)
    mat_stone = make_mat("M_Stone", (0.36, 0.34, 0.31), rough=0.65)
    mat_pillar = make_mat("M_Occlusion", (0.11, 0.12, 0.14), rough=0.45, metal=0.2)
    mat_hero = make_mat("M_HeroIvory", (0.78, 0.68, 0.52), rough=0.35, metal=0.15)
    mat_accent = make_mat("M_AccentOxblood", (0.43, 0.14, 0.19), rough=0.30, metal=0.35)

    # Architectural threshold geometry
    add_box("SM_Floor", (18.0, 22.0, 0.2), (0.0, 1.0, -0.1), mat_floor)
    add_box("SM_BackWall", (16.0, 0.4, 7.0), (0.0, 7.5, 3.5), mat_stone)
    # Portal threshold at y = 1.5
    add_box("SM_Portal_Left", (1.2, 0.8, 4.2), (-2.1, 1.5, 2.1), mat_stone)
    add_box("SM_Portal_Right", (1.2, 0.8, 4.2), (2.1, 1.5, 2.1), mat_stone)
    add_box("SM_Portal_Lintel", (5.4, 0.8, 0.7), (0.0, 1.5, 4.55), mat_stone)
    # Foreground occlusion pillar at y = -2.1, x = 0.65
    add_box("SM_Occlusion_Pillar", (0.55, 0.55, 3.2), (0.65, -2.1, 1.6), mat_pillar)
    # Hero placeholder monolith + orb at y = 3.2
    add_box("SM_Hero_Pedestal", (0.9, 0.9, 1.25), (0.0, 3.2, 0.625), mat_stone)
    add_sphere("SM_Hero_Orb", 0.52, (0.0, 3.2, 1.85), mat_hero)
    # Secondary spatial marker behind portal
    add_box("SM_Marker_Right", (0.5, 0.5, 2.2), (1.4, 4.4, 1.1), mat_accent)

    # Studio 3-point lighting
    def add_area(name, energy, col, loc, target_loc, size):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.energy = energy
        ld.color = col
        ld.size = size
        lo = bpy.data.objects.new(name, ld)
        sc.collection.objects.link(lo)
        lo.location = loc
        lo.rotation_euler = (Vector(target_loc) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()

    add_area("LGT_Key", 750.0, (1.0, 0.94, 0.86), (-3.8, -1.5, 4.2), (0.0, 3.2, 1.5), 2.2)
    add_area("LGT_Fill", 260.0, (0.78, 0.88, 1.0), (4.2, -2.2, 2.8), (0.0, 2.8, 1.4), 3.0)
    add_area("LGT_Rim", 520.0, (1.0, 0.82, 0.68), (0.5, 5.6, 4.0), (0.0, 3.2, 1.8), 1.5)

    # Camera + Independent Look Target
    target = bpy.data.objects.new("EMP_CamTarget", None)
    sc.collection.objects.link(target)

    cam_data = bpy.data.cameras.new("CAM_Parity")
    cam_data.sensor_fit = "VERTICAL"
    cam_data.sensor_height = 20.25  # 16:9 36mm-equivalent height
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.1
    cam_data.clip_end = 100.0
    cam = bpy.data.objects.new("CAM_Parity", cam_data)
    sc.collection.objects.link(cam)
    sc.camera = cam

    track = cam.constraints.new("TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    # Multi-beat keyframes (frames 1, 26, 51, 76, 101 => p = 0.0, 0.25, 0.5, 0.75, 1.0)
    # p=0.00: Wide establishing far back left
    # p=0.25: Dolly forward approaching occlusion pillar
    # p=0.50: Behind foreground occlusion pillar (x=0.65, y=-2.1) -> wipes frame
    # p=0.75: Emerging past portal threshold, target rises to orb
    # p=1.00: Settled hero composition, 65mm compression
    cam_keyframes = [
        (1, (-1.15, -6.40, 1.90), 28.0),
        (26, (-0.15, -4.40, 1.72), 34.0),
        (51, (0.65, -3.25, 1.62), 42.0),   # Occlusion beat directly behind SM_Occlusion_Pillar
        (76, (1.15, -1.10, 1.48), 52.0),
        (101, (-0.35, -2.05, 1.58), 65.0),
    ]
    target_keyframes = [
        (1, (0.25, 3.20, 1.15)),
        (26, (0.05, 3.20, 1.35)),
        (51, (0.00, 3.20, 1.50)),
        (76, (-0.12, 3.20, 1.65)),
        (101, (0.00, 3.20, 1.52)),
    ]

    for fr, loc, lens in cam_keyframes:
        set_linear_key(cam, "location", fr, loc)
        set_linear_key(cam_data, "lens", fr, lens)
    for fr, tloc in target_keyframes:
        set_linear_key(target, "location", fr, tloc)

    # Smooth bezier interpolation (Blender 5.x compatible via channelbag or legacy fcurves)
    bpy.context.view_layer.update()

    # Export GLB geometry only (no cameras/lights)
    glb_path = OUT_DIR / "scene.glb"
    bpy.ops.export_scene.gltf(
        filepath=str(glb_path),
        export_format="GLB",
        export_yup=True,
        export_apply=True,
        export_cameras=False,
        export_lights=False,
    )

    # Sample all 101 evaluated frames and export Three.js-converted transforms
    frames_out = []
    sample_frames = {1: "p000", 26: "p025", 51: "p050", 76: "p075", 101: "p100"}
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Base Contrast"

    for fr in range(1, 102):
        sc.frame_set(fr)
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        cam_eval = cam.evaluated_get(dg)
        tgt_eval = target.evaluated_get(dg)

        m_three = BL_TO_THREE @ cam_eval.matrix_world
        pos_t = m_three.translation
        quat_t = m_three.to_quaternion()  # w, x, y, z in mathutils -> export [x, y, z, w] for Three.js
        tgt_t = (BL_TO_THREE @ tgt_eval.matrix_world).translation

        lens_mm = float(cam_eval.data.lens)
        fov_y_deg = math.degrees(2.0 * math.atan(cam_eval.data.sensor_height / (2.0 * lens_mm)))
        p = round((fr - 1) / 100.0, 4)

        frames_out.append({
            "frame": fr,
            "p": p,
            "blender_pos": [round(v, 6) for v in cam_eval.matrix_world.translation],
            "blender_target": [round(v, 6) for v in tgt_eval.matrix_world.translation],
            "three_pos": [round(pos_t.x, 6), round(pos_t.y, 6), round(pos_t.z, 6)],
            "three_quat_xyzw": [round(quat_t.x, 6), round(quat_t.y, 6), round(quat_t.z, 6), round(quat_t.w, 6)],
            "three_target": [round(tgt_t.x, 6), round(tgt_t.y, 6), round(tgt_t.z, 6)],
            "lens_mm": round(lens_mm, 4),
            "fov_y_deg": round(fov_y_deg, 5),
        })

        if fr in sample_frames:
            tag = sample_frames[fr]
            sc.render.filepath = str(FRAMES_DIR / f"blender_{tag}.png")
            bpy.ops.render.render(write_still=True)

    seq_manifest = {
        "aspect": "16:9",
        "resolution": [960, 540],
        "sensor_width_mm": float(cam_data.sensor_width),
        "sensor_height_mm": float(cam_data.sensor_height),
        "sensor_fit": cam_data.sensor_fit,
        "clip_start": float(cam_data.clip_start),
        "clip_end": float(cam_data.clip_end),
        "checkpoint_frames": [1, 26, 51, 76, 101],
        "frames": frames_out,
    }
    (OUT_DIR / "camera_sequence.json").write_text(json.dumps(seq_manifest, indent=2), encoding="utf-8")
    bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "parity_scene.blend"))
    print("Exported GLB, camera_sequence.json, and 5 Blender reference renders.")


if __name__ == "__main__":
    build_scene()
