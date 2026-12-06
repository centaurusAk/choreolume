#!/usr/bin/env python3
"""Direction C — Optical Abstraction (Refractive Glass & Brushed Titanium Instrument).
Stages:
  initial : initial refractive prism array + dark basalt stage (768x432, 48 samples)
  refine1 : targeted polish pass 1 (960x540, 84 samples)
  final   : presentation render (1440x810, 144 samples) + saved .blend
"""
from __future__ import annotations

import argparse
import json
import math
import sys
import time
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

EXP_DIR = Path(__file__).resolve().parent
OUT_DIR = EXP_DIR / "C_optical"
REF_DIR = EXP_DIR / "references" / "C_optical"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def setup_cycles_optix(scene, samples: int, res_x: int, res_y: int) -> None:
    scene.render.engine = "CYCLES"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    prefs.compute_device_type = "OPTIX"
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == "OPTIX")
    scene.cycles.device = "GPU"
    scene.cycles.samples = samples
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.015
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 12
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 8
    scene.cycles.transmission_bounces = 12
    scene.cycles.transparent_max_bounces = 12
    scene.cycles.caustics_reflective = False
    scene.cycles.caustics_refractive = False
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"


def finish_mesh_obj(name: str, me, loc, rot=(0, 0, 0), bevel_w=0.008, bevel_segs=3, mat=None, col=None):
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, v = co.y * 0.4, co.z * 0.4
            elif ax == 1:
                u, v = co.x * 0.4, co.z * 0.4
            else:
                u, v = co.x * 0.4, co.y * 0.4
            uv.data[li].uv = (u, v)
    obj = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if bevel_w > 0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel_w
        bev.segments = bevel_segs
        bev.limit_method = "ANGLE"
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    wn = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_beveled_box(name: str, size_xyz, loc, rot=(0, 0, 0), bevel_w=0.006, mat=None, col=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size_xyz[0]
        v.co.y *= size_xyz[1]
        v.co.z *= size_xyz[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish_mesh_obj(name, me, loc, rot=rot, bevel_w=bevel_w, mat=mat, col=col)


def add_cylinder(name: str, radius: float, depth: float, loc, rot=(0, 0, 0), segs=96, bevel_w=0.006, mat=None, col=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish_mesh_obj(name, me, loc, rot=rot, bevel_w=bevel_w, mat=mat, col=col)


def add_titanium_ring(name: str, major_r: float, minor_r: float, loc, rot=(0, 0, 0), segs_u=96, segs_v=28, mat=None, col=None):
    bm = bmesh.new()
    rings = []
    for i in range(segs_u):
        theta = (i / segs_u) * 2.0 * math.pi
        ct, st = math.cos(theta), math.sin(theta)
        loop = []
        for j in range(segs_v):
            phi = (j / segs_v) * 2.0 * math.pi
            cp, sp = math.cos(phi), math.sin(phi)
            loop.append(bm.verts.new(((major_r + minor_r * cp) * ct, minor_r * sp, (major_r + minor_r * cp) * st)))
        rings.append(loop)
    for i in range(segs_u):
        ni = (i + 1) % segs_u
        for j in range(segs_v):
            nj = (j + 1) % segs_v
            bm.faces.new((rings[i][j], rings[ni][j], rings[ni][nj], rings[i][nj]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish_mesh_obj(name, me, loc, rot=rot, bevel_w=0.0, mat=mat, col=col)


def make_optical_glass_mat(name: str, surf_rgb=(0.97, 0.985, 1.0), abs_rgb=(0.68, 0.86, 0.96), abs_density=1.8, rough=0.015, ior=1.52):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*surf_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = 1.0
    bsdf.inputs["Coat Weight"].default_value = 0.25
    bsdf.inputs["Coat Roughness"].default_value = 0.01
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    vabs = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vabs.inputs["Color"].default_value = (*abs_rgb, 1.0)
    vabs.inputs["Density"].default_value = abs_density
    nt.links.new(vabs.outputs["Volume"], out.inputs["Volume"])
    return mat


def make_frosted_glass_mat(name: str, surf_rgb=(0.94, 0.97, 1.0), abs_rgb=(0.60, 0.76, 0.92), abs_density=2.0, rough=0.075, ior=1.52):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*surf_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Transmission Weight"].default_value = 0.98
    bsdf.inputs["Coat Weight"].default_value = 0.15
    bsdf.inputs["Coat Roughness"].default_value = 0.02
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    vabs = nt.nodes.new("ShaderNodeVolumeAbsorption")
    vabs.inputs["Color"].default_value = (*abs_rgb, 1.0)
    vabs.inputs["Density"].default_value = abs_density
    nt.links.new(vabs.outputs["Volume"], out.inputs["Volume"])
    return mat


def make_brushed_titanium_mat(name: str, rgb=(0.24, 0.26, 0.29), rough=0.22):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = 0.97

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (24.0, 24.0, 2.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.2
    ramp.color_ramp.elements[0].color = (max(0.08, rough - 0.05),) * 3 + (1.0,)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (min(0.6, rough + 0.06),) * 3 + (1.0,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def make_honed_graphite_mat(name: str, rgb=(0.022, 0.026, 0.034)):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["IOR"].default_value = 1.54
    bsdf.inputs["Coat Weight"].default_value = 0.18
    bsdf.inputs["Coat Roughness"].default_value = 0.12
    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 5.0
    noise.inputs["Detail"].default_value = 4.0
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (0.10,) * 3 + (1.0,)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (0.22,) * 3 + (1.0,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def make_emissive_bar_mat(name: str, rgb, strength: float):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1.0)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs["Emission"], out.inputs["Surface"])
    return mat


def build_optical(stage: str) -> dict:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    res_map = {
        "initial": (768, 432, 48),
        "refine1": (960, 540, 84),
        "final": (1440, 810, 144),
    }
    rx, ry, samples = res_map[stage]
    setup_cycles_optix(sc, samples, rx, ry)

    col_arch = bpy.data.collections.new("COL_Architecture")
    col_hero = bpy.data.collections.new("COL_Hero")
    col_lgt = bpy.data.collections.new("COL_Lights")
    for c in (col_arch, col_hero, col_lgt):
        sc.collection.children.link(c)

    # Studio strip softbox reflection HDRI (studio_small_08_1k.exr)
    world = bpy.data.worlds.new("W_Optical")
    sc.world = world
    world.use_nodes = True
    wt = world.node_tree
    wt.nodes.clear()
    wout = wt.nodes.new("ShaderNodeOutputWorld")
    bg = wt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.16
    tc = wt.nodes.new("ShaderNodeTexCoord")
    mp = wt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(38.0))
    env = wt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(REF_DIR / "studio_small_08_1k.exr"), check_existing=True)
    wt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    wt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    wt.links.new(env.outputs["Color"], bg.inputs["Color"])
    wt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    mat_glass_clear = make_optical_glass_mat("M_StarphireGlass", surf_rgb=(0.97, 0.99, 1.0), abs_rgb=(0.72, 0.89, 0.99), abs_density=1.1, rough=0.012, ior=1.53)
    mat_glass_smoked = make_optical_glass_mat("M_SmokedArchitecturalGlass", surf_rgb=(0.90, 0.93, 0.97), abs_rgb=(0.38, 0.48, 0.62), abs_density=1.6, rough=0.018, ior=1.52)
    mat_glass_amber = make_optical_glass_mat("M_AmberCrownGlass", surf_rgb=(1.0, 0.97, 0.92), abs_rgb=(0.92, 0.72, 0.46), abs_density=1.2, rough=0.016, ior=1.55)
    mat_glass_frosted = make_frosted_glass_mat("M_FrostedArchitecturalGlass", surf_rgb=(0.94, 0.97, 1.0), abs_rgb=(0.60, 0.78, 0.94), abs_density=2.0, rough=0.070, ior=1.52)
    mat_titanium = make_brushed_titanium_mat("M_AnodizedTitanium", rgb=(0.14, 0.16, 0.19), rough=0.24)
    mat_bronze_ti = make_brushed_titanium_mat("M_WarmTitanium", rgb=(0.68, 0.54, 0.38), rough=0.19)
    mat_graphite = make_honed_graphite_mat("M_HonedBasaltFloor", rgb=(0.012, 0.015, 0.020))
    mat_wall_slate = make_honed_graphite_mat("M_DeepNavySlateWall", rgb=(0.024, 0.030, 0.042))
    mat_light_cool = make_emissive_bar_mat("M_CoolLineSource", (0.76, 0.88, 1.0), 4.2)
    mat_light_warm = make_emissive_bar_mat("M_WarmLineSource", (1.0, 0.78, 0.50), 5.2)

    # Architectural chamber stage & deep navy-slate background piers
    add_beveled_box("SM_OpticalFloor", (24.0, 24.0, 0.2), (0.0, 3.0, -0.1), bevel_w=0.0, mat=mat_graphite, col=col_arch)
    add_beveled_box("SM_BackSlateWall", (24.0, 0.5, 11.0), (0.0, 9.2, 5.0), bevel_w=0.0, mat=mat_wall_slate, col=col_arch)
    for fx in (-1.35, -0.45, 0.45, 1.35):
        add_beveled_box(f"SM_FloorRail_{fx}", (0.012, 12.0, 0.006), (fx, 2.5, 0.003), bevel_w=0.002, mat=mat_titanium, col=col_arch)

    # Background vertical architectural stone louvers + crisp light hairlines (refracted smoothly by lenses)
    for idx, x_pos in enumerate([-2.6, -1.75, -0.95, -0.15, 0.65, 1.45, 2.25]):
        add_beveled_box(f"SM_BgSlateFin_{idx}", (0.24, 0.36, 5.6), (x_pos, 6.2, 2.8), rot=(0.0, 0.0, math.radians(20.0)), bevel_w=0.010, mat=mat_wall_slate, col=col_arch)
    # Recessed precision light hairlines behind fins (never overpowering white rectangles)
    add_beveled_box("SM_BgLightSlit_Cool1", (0.026, 0.03, 4.8), (-1.28, 6.85, 2.45), bevel_w=0.0, mat=mat_light_cool, col=col_lgt)
    add_beveled_box("SM_BgLightSlit_Cool2", (0.024, 0.03, 4.8), (1.05, 6.85, 2.45), bevel_w=0.0, mat=mat_light_cool, col=col_lgt)
    add_beveled_box("SM_BgLightSlit_Warm", (0.028, 0.03, 4.4), (0.22, 7.15, 2.35), bevel_w=0.0, mat=mat_light_warm, col=col_lgt)

    # Hero Optical Instrument Assembly grounded cleanly on stepped basalt & brushed titanium plinth
    add_beveled_box("SM_Hero_StagePlinth", (3.2, 1.85, 0.22), (0.15, 2.25, 0.11), bevel_w=0.014, mat=mat_graphite, col=col_hero)
    add_beveled_box("SM_Hero_TitaniumDeck", (2.8, 1.45, 0.036), (0.15, 2.25, 0.238), bevel_w=0.006, mat=mat_titanium, col=col_hero)
    add_beveled_box("SM_Hero_WarmCollar", (0.94, 0.94, 0.028), (0.12, 2.20, 0.270), bevel_w=0.005, mat=mat_bronze_ti, col=col_hero)

    # 1. Central convex optical crystal column + non-intersecting outer suspended warm-titanium ring cradle
    add_cylinder("SM_Hero_OpticalLens", radius=0.33, depth=2.05, loc=(0.12, 2.20, 1.31), segs=96, bevel_w=0.016, mat=mat_glass_clear, col=col_hero)
    # Outer ring diameter 0.56 > lens radius 0.33, tilted cleanly AROUND the crystal without intersecting it
    add_titanium_ring("SM_Hero_TitaniumRing", major_r=0.58, minor_r=0.020, loc=(0.12, 2.20, 1.38), rot=(math.radians(8.0), math.radians(-18.0), math.radians(28.0)), mat=mat_bronze_ti, col=col_hero)

    # 2. Staggered layered bevelled architectural glass blades stepping diagonally in depth (translucent + smoked + amber + frosted)
    blades = [
        ("SM_GlassBlade_L2", (0.055, 0.78, 2.25), (-1.02, 2.85, 1.38), 22.0, mat_glass_smoked),
        ("SM_GlassBlade_L1", (0.060, 0.72, 1.95), (-0.56, 1.78, 1.23), -16.0, mat_glass_frosted),
        ("SM_GlassBlade_R1", (0.055, 0.76, 1.88), (0.76, 1.88, 1.20), 20.0, mat_glass_amber),
        ("SM_GlassBlade_R2", (0.060, 0.84, 2.15), (1.26, 2.72, 1.33), -16.0, mat_glass_clear),
        ("SM_GlassBlade_R3", (0.050, 0.68, 1.62), (1.48, 2.04, 1.07), 10.0, mat_glass_smoked),
    ]
    for bname, sz, loc, yaw, bmat in blades:
        add_beveled_box(bname, sz, loc, rot=(0.0, 0.0, math.radians(yaw)), bevel_w=0.010, mat=bmat, col=col_hero)
        # Subtle recessed titanium base shoe anchoring each glass fin into the plinth deck (no tall white distracting edge strip!)
        add_beveled_box(f"{bname}_Shoe", (sz[0] + 0.028, sz[1] + 0.03, 0.065), (loc[0], loc[1], 0.285), rot=(0.0, 0.0, math.radians(yaw)), bevel_w=0.004, mat=mat_titanium, col=col_hero)

    # Out-of-focus foreground left glass edge creating subtle refractive bokeh border on left ~8% margin
    add_beveled_box("SM_FG_GlassEdgeL", (0.055, 0.70, 3.4), (-1.45, -1.25, 1.55), rot=(0.0, 0.0, math.radians(26.0)), bevel_w=0.012, mat=mat_glass_clear, col=col_arch)

    # Precision Strip Softbox Lighting (hidden from camera & direct refraction so glass reads cleanly without white blobs)
    def add_area(name, energy, col_rgb, loc, tgt, sx, sy, spread_deg=85.0, vis_trans=False):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx; ld.size_y = sy
        ld.energy = energy; ld.color = col_rgb
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld); col_lgt.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        lo.visible_camera = False
        lo.visible_transmission = vis_trans
        return ld, lo

    add_area("LGT_OverheadStrip", 500.0, (0.90, 0.95, 1.0), (0.1, 2.1, 5.2), (0.12, 2.2, 1.1), 0.35, 3.8, spread_deg=65.0, vis_trans=False)
    add_area("LGT_LeftCoolStrip", 420.0, (0.72, 0.86, 1.0), (-3.4, 1.0, 2.1), (0.1, 2.2, 1.3), 0.45, 3.2, spread_deg=65.0, vis_trans=False)
    add_area("LGT_RightWarmKick", 340.0, (1.0, 0.82, 0.62), (3.4, 0.9, 1.8), (0.15, 2.2, 1.3), 0.32, 2.8, spread_deg=55.0, vis_trans=False)
    add_area("LGT_BackHalo", 175.0, (0.64, 0.80, 1.0), (0.0, 5.8, 3.2), (0.1, 2.2, 1.2), 2.8, 2.0, spread_deg=95.0, vis_trans=False)
    # Soft floor graze illuminating brushed titanium plinth edges cleanly without washing dark basalt stage
    add_area("LGT_FrontEdgeFill", 55.0, (0.82, 0.88, 1.0), (-1.4, -2.8, 2.2), (0.15, 2.2, 0.6), 2.2, 1.4, spread_deg=110.0, vis_trans=False)

    # Camera: 42mm optical architectural composition capturing full plinth + breathing margins + refractive depth
    focus = bpy.data.objects.new("EMP_Focus", None)
    sc.collection.objects.link(focus)
    focus.location = (0.12, 2.20, 1.32)

    cdata = bpy.data.cameras.new("CAM_Optical")
    cdata.lens = 42.0
    cdata.sensor_width = 36.0
    cdata.sensor_fit = "HORIZONTAL"
    cdata.dof.use_dof = True
    cdata.dof.focus_object = focus
    cdata.dof.aperture_fstop = 4.5
    cam = bpy.data.objects.new("CAM_Optical", cdata)
    sc.collection.objects.link(cam)
    cam.location = (-0.82, -4.45, 1.42)
    cam.rotation_euler = (Vector((0.14, 2.25, 1.25)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.25

    # Subtle specular bloom on glass speculars in refine/final
    if stage != "initial":
        tree = bpy.data.node_groups.new("Compositing", "CompositorNodeTree")
        sc.compositing_node_group = tree
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        out = tree.nodes.new("NodeGroupOutput")
        glare = tree.nodes.new("CompositorNodeGlare")
        for s in glare.inputs:
            if s.name == "Type" and s.enabled: s.default_value = "Bloom"
            elif s.name == "Threshold" and s.enabled: s.default_value = 1.6
            elif s.name == "Strength" and s.enabled: s.default_value = 0.08
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], out.inputs[0])

    out_png = OUT_DIR / f"{stage}.png"
    sc.render.filepath = str(out_png)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed = round(time.perf_counter() - t0, 2)

    if stage == "final":
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "scene_c_optical.blend"))

    meta = {"direction": "C_optical", "stage": stage, "resolution": [rx, ry], "samples": samples, "render_seconds": elapsed, "output": str(out_png)}
    print(json.dumps(meta, indent=2))
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["initial", "refine1", "final"], default="initial")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build_optical(args.stage)
