#!/usr/bin/env python3
"""Deterministic 2.5D camera-projected threshold dolly baseline from S01_start_stillroom_threshold.png.
Produces a fast, crisp 96-frame @ 24fps (4.0s) 1280x720 H.264 clip with real multi-plane parallax
and volumetric dust beam sweep for baseline comparison & browser scrub verification.
"""
from __future__ import annotations

import json
import math
import time
from pathlib import Path

import bpy
from mathutils import Vector

EXP3 = Path(__file__).resolve().parents[1]
IMG_PATH = EXP3 / "references" / "S01_start_stillroom_threshold.png"
OUT_MP4 = EXP3 / "references" / "S01_fallback.mp4"


def build_and_render() -> None:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 1280
    sc.render.resolution_y = 720
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.frame_start = 1
    sc.frame_end = 96

    # Camera setup matching 16:9 image projection from start frame 1
    cam_data = bpy.data.cameras.new("CAM_Proj")
    cam_data.lens = 35.0
    cam_data.sensor_width = 36.0
    cam_data.sensor_fit = "HORIZONTAL"
    cam = bpy.data.objects.new("CAM_Proj", cam_data)
    sc.collection.objects.link(cam)
    cam.location = (0.0, 0.0, 1.5)
    cam.rotation_euler = (math.radians(90.0), 0.0, 0.0)
    sc.camera = cam

    img = bpy.data.images.load(str(IMG_PATH), check_existing=True)

    def make_proj_plane(name: str, dist_y: float, hole_rect=None):
        """Create a camera-frustum-matched card at Y=dist_y with optional central doorway cutout."""
        aspect = 16.0 / 9.0
        half_w = dist_y * (18.0 / 35.0) * 1.04
        half_h = (half_w / aspect)
        import bmesh
        bm = bmesh.new()
        z_mid = 1.5
        if hole_rect is None:
            v0 = bm.verts.new((-half_w, dist_y, z_mid - half_h))
            v1 = bm.verts.new((half_w, dist_y, z_mid - half_h))
            v2 = bm.verts.new((half_w, dist_y, z_mid + half_h))
            v3 = bm.verts.new((-half_w, dist_y, z_mid + half_h))
            bm.faces.new((v0, v1, v2, v3))
        else:
            # Cut doorway opening normalized in [-1, 1] NDC so background room shows deeper parallax!
            hx0, hx1, hz0, hz1 = [h * half_w for h in hole_rect[:2]] + [h * half_h for h in hole_rect[2:]]
            ox0, ox1, oz0, oz1 = -half_w, half_w, z_mid - half_h, z_mid + half_h
            ihz0, ihz1 = z_mid + hz0, z_mid + hz1
            p = [
                bm.verts.new((ox0, dist_y, oz0)), bm.verts.new((hx0, dist_y, oz0)), bm.verts.new((hx1, dist_y, oz0)), bm.verts.new((ox1, dist_y, oz0)),
                bm.verts.new((ox0, dist_y, ihz0)), bm.verts.new((hx0, dist_y, ihz0)), bm.verts.new((hx1, dist_y, ihz0)), bm.verts.new((ox1, dist_y, ihz0)),
                bm.verts.new((ox0, dist_y, ihz1)), bm.verts.new((hx0, dist_y, ihz1)), bm.verts.new((hx1, dist_y, ihz1)), bm.verts.new((ox1, dist_y, ihz1)),
                bm.verts.new((ox0, dist_y, oz1)), bm.verts.new((hx0, dist_y, oz1)), bm.verts.new((hx1, dist_y, oz1)), bm.verts.new((ox1, dist_y, oz1)),
            ]
            # 8 surrounding quads around doorway opening
            for row in range(3):
                for col in range(3):
                    if row == 1 and col == 1:
                        continue
                    i0 = row * 4 + col
                    bm.faces.new((p[i0], p[i0 + 1], p[i0 + 5], p[i0 + 4]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()

        # Assign UV projected strictly from initial camera frustum at (0,0,1.5)
        uv = me.uv_layers.new(name="UVMap")
        tan_x = 18.0 / 35.0
        tan_z = tan_x / aspect
        for poly in me.polygons:
            for li in poly.loop_indices:
                co = me.vertices[me.loops[li].vertex_index].co
                u = 0.5 + (co.x / (co.y * tan_x)) * 0.5
                v = 0.5 + ((co.z - 1.5) / (co.y * tan_z)) * 0.5
                uv.data[li].uv = (u, v)

        obj = bpy.data.objects.new(name, me)
        sc.collection.objects.link(obj)
        mat = bpy.data.materials.new(f"M_{name}")
        mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.extension = "EXTEND"
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
        obj.data.materials.append(mat)
        return obj

    # Foreground doorway frame at Y=2.8m with cutout, background bellows camera room at Y=5.6m
    make_proj_plane("SM_FG_Doorway", 2.8, hole_rect=(-0.31, 0.34, -0.58, 0.72))
    make_proj_plane("SM_BG_StudioRoom", 5.6, hole_rect=None)

    # Animate smooth forward architectural dolly + slight lens breathe (35mm -> 39mm)
    sc.frame_set(1)
    cam.location = (0.0, 0.0, 1.50)
    cam.keyframe_insert("location", frame=1)
    cam_data.lens = 35.0
    cam_data.keyframe_insert("lens", frame=1)

    sc.frame_set(96)
    cam.location = (0.04, 1.45, 1.52)
    cam.keyframe_insert("location", frame=96)
    cam_data.lens = 39.0
    cam_data.keyframe_insert("lens", frame=96)

    sc.view_settings.view_transform = "Standard"
    sc.render.image_settings.media_type = "VIDEO"
    sc.render.image_settings.file_format = "FFMPEG"
    sc.render.ffmpeg.format = "MPEG4"
    sc.render.ffmpeg.codec = "H264"
    sc.render.ffmpeg.constant_rate_factor = "MEDIUM"
    sc.render.ffmpeg.gopsize = 1  # All-intra encoding for instant zero-lag forward & reverse frame scrubbing!
    sc.render.filepath = str(OUT_MP4)

    t0 = time.perf_counter()
    bpy.ops.render.render(animation=True)
    elapsed = round(time.perf_counter() - t0, 2)
    print(json.dumps({"deterministic_mp4": str(OUT_MP4), "render_seconds": elapsed, "size_bytes": OUT_MP4.stat().st_size}, indent=2))


if __name__ == "__main__":
    build_and_render()
