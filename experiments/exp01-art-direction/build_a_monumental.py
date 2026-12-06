#!/usr/bin/env python3
"""Direction A — Monumental Cinema (Architectural Threshold).
Stages:
  initial : initial blockout + lighting + Cycles OptiX preview (768x432, 48 samples)
  refine1 : targeted refinement pass 1 (960x540, 64 samples)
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
OUT_DIR = EXP_DIR / "A_monumental"
REF_DIR = EXP_DIR / "references" / "A_monumental"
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
    scene.cycles.adaptive_threshold = 0.02
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = "OPENIMAGEDENOISE"
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.volume_bounces = 1
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"


def add_beveled_box(name: str, size_xyz, loc, rot=(0, 0, 0), bevel_w=0.015, mat=None, col=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size_xyz[0]
        v.co.y *= size_xyz[1]
        v.co.z *= size_xyz[2]
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    # Box-project clean UVs
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, v = co.y * 0.25, co.z * 0.25
            elif ax == 1:
                u, v = co.x * 0.25, co.z * 0.25
            else:
                u, v = co.x * 0.25, co.y * 0.25
            uv.data[li].uv = (u, v)

    obj = bpy.data.objects.new(name, me)
    (col or bpy.context.scene.collection).objects.link(obj)
    obj.location = loc
    obj.rotation_euler = rot
    if bevel_w > 0:
        bev = obj.modifiers.new("Bevel", "BEVEL")
        bev.width = bevel_w
        bev.segments = 3
        bev.limit_method = "ANGLE"
    # Smooth shading via polygon flag + weighted normal
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    wn = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    if mat:
        obj.data.materials.append(mat)
    return obj


def make_concrete_mat(name: str, tint=(0.14, 0.14, 0.15), rough_mult=1.0, tex_scale=0.35, norm_strength=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (tex_scale, tex_scale, tex_scale)
    nt.links.new(tex_coord.outputs["Object"], mapping.inputs["Vector"])

    def load_img(fname, colorspace="sRGB"):
        img = bpy.data.images.load(str(REF_DIR / fname), check_existing=True)
        img.colorspace_settings.name = colorspace
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.projection = "BOX"
        tex.projection_blend = 0.25
        nt.links.new(mapping.outputs["Vector"], tex.inputs["Vector"])
        return tex

    diff = load_img("concrete_layers_02_Diffuse_1k.jpg", "sRGB")
    rough = load_img("concrete_layers_02_Rough_1k.jpg", "Non-Color")
    norm_img = load_img("concrete_layers_02_nor_gl_1k.jpg", "Non-Color")

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.blend_type = "MULTIPLY"
    mix.inputs["Factor"].default_value = 1.0
    mix.inputs[7].default_value = (*tint, 1.0)
    nt.links.new(diff.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])

    rmap = nt.nodes.new("ShaderNodeMath")
    rmap.operation = "MULTIPLY"
    rmap.inputs[1].default_value = rough_mult
    nt.links.new(rough.outputs["Color"], rmap.inputs[0])
    nt.links.new(rmap.outputs["Value"], bsdf.inputs["Roughness"])

    nmap = nt.nodes.new("ShaderNodeNormalMap")
    nmap.inputs["Strength"].default_value = norm_strength
    nt.links.new(norm_img.outputs["Color"], nmap.inputs["Color"])
    nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_honed_slate_mat(name: str, base_rgb=(0.032, 0.034, 0.038), rough_lo=0.16, rough_hi=0.30):
    """Clean procedural honed dark slate with subtle micro-roughness variation (avoids blotchy noise)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["IOR"].default_value = 1.54
    bsdf.inputs["Coat Weight"].default_value = 0.12
    bsdf.inputs["Coat Roughness"].default_value = 0.22
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 4.5
    noise.inputs["Detail"].default_value = 5.0
    noise.inputs["Roughness"].default_value = 0.55
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.3
    ramp.color_ramp.elements[0].color = (rough_lo,) * 3 + (1.0,)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (rough_hi,) * 3 + (1.0,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.04
    bump.inputs["Distance"].default_value = 0.005
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_metal_mat(name: str, base_rgb, rough=0.28, metal=0.95, brushed_axis="Z"):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metal

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (18.0, 18.0, 2.2) if brushed_axis == "Z" else (2.2, 18.0, 18.0)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 6.0
    noise.inputs["Detail"].default_value = 3.0
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.25
    ramp.color_ramp.elements[0].color = (max(0.08, rough - 0.04),) * 3 + (1.0,)
    ramp.color_ramp.elements[1].position = 0.85
    ramp.color_ramp.elements[1].color = (min(0.65, rough + 0.05),) * 3 + (1.0,)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Roughness"])
    return mat


def build_monumental(stage: str) -> dict:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    res_map = {
        "initial": (768, 432, 48),
        "refine1": (960, 540, 84),
        "final": (1440, 810, 144),
    }
    rx, ry, samples = res_map[stage]
    setup_cycles_optix(sc, samples, rx, ry)
    if stage != "initial":
        sc.cycles.volume_bounces = 0

    col_arch = bpy.data.collections.new("COL_Architecture")
    col_hero = bpy.data.collections.new("COL_Hero")
    col_lgt = bpy.data.collections.new("COL_Lights")
    for c in (col_arch, col_hero, col_lgt):
        sc.collection.children.link(c)

    # World HDRI at very restrained low strength for cool architectural bounce
    world = bpy.data.worlds.new("W_Monumental")
    sc.world = world
    world.use_nodes = True
    wt = world.node_tree
    wt.nodes.clear()
    wout = wt.nodes.new("ShaderNodeOutputWorld")
    bg = wt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.08 if stage == "initial" else 0.05
    env = wt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(REF_DIR / "studio_small_09_1k.exr"), check_existing=True)
    wt.links.new(env.outputs["Color"], bg.inputs["Color"])
    wt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    if stage == "initial":
        mat_dark_stone = make_concrete_mat("M_DarkBasalt", tint=(0.14, 0.145, 0.16), rough_mult=0.95)
        mat_floor_stone = make_concrete_mat("M_WetSlateFloor", tint=(0.11, 0.115, 0.125), rough_mult=0.62)
        mat_mid_stone = make_concrete_mat("M_PortalConcrete", tint=(0.24, 0.23, 0.22), rough_mult=0.90)
        mat_bronze = make_metal_mat("M_DarkBronze", (0.48, 0.34, 0.21), rough=0.26, metal=0.95)
        mat_ivory_stone = make_concrete_mat("M_TravertineFocus", tint=(0.68, 0.63, 0.56), rough_mult=0.72)
    else:
        mat_dark_stone = make_concrete_mat("M_DarkBasalt", tint=(0.065, 0.068, 0.075), rough_mult=0.88, tex_scale=0.55, norm_strength=0.35)
        mat_floor_stone = make_honed_slate_mat("M_HonedSlateFloor", base_rgb=(0.024, 0.026, 0.030), rough_lo=0.14, rough_hi=0.26)
        mat_mid_stone = make_concrete_mat("M_PortalConcrete", tint=(0.115, 0.118, 0.126), rough_mult=0.85, tex_scale=0.45, norm_strength=0.32)
        mat_bronze = make_metal_mat("M_DarkBronze", (0.62, 0.43, 0.25), rough=0.20, metal=0.96, brushed_axis="Z")
        mat_ivory_stone = make_concrete_mat("M_TravertineFocus", tint=(0.56, 0.51, 0.45), rough_mult=0.68, tex_scale=0.65, norm_strength=0.28)

    # Floor & distant sanctuary back wall
    add_beveled_box("SM_Floor", (24.0, 36.0, 0.3), (0.0, 6.0, -0.15), bevel_w=0.0, mat=mat_floor_stone, col=col_arch)
    back_y = 14.5 if stage == "initial" else 18.5
    add_beveled_box("SM_BackWall", (24.0, 0.8, 14.0), (0.0, back_y, 7.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)

    # Foreground occlusion blade on left
    if stage == "initial":
        add_beveled_box("SM_FG_OcclusionFin", (1.35, 0.75, 8.5), (-2.35, -3.4, 4.25), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)
        add_beveled_box("SM_Mid_RightPillar", (1.6, 1.4, 9.0), (3.4, 1.2, 4.5), bevel_w=0.025, mat=mat_dark_stone, col=col_arch)
    else:
        add_beveled_box("SM_FG_OcclusionFin", (1.25, 0.85, 8.5), (-2.38, -3.2, 4.25), bevel_w=0.03, mat=mat_dark_stone, col=col_arch)
        # Thin bronze edge trim on FG fin to catch delicate grazing specular line
        add_beveled_box("SM_FG_FinTrim", (0.03, 0.04, 8.5), (-1.755, -3.60, 4.25), bevel_w=0.005, mat=mat_bronze, col=col_arch)
        add_beveled_box("SM_Mid_RightPillar", (1.6, 1.4, 9.0), (3.45, 0.9, 4.5), bevel_w=0.03, mat=mat_dark_stone, col=col_arch)
        # Outer architectural side enclosure walls so no bright exterior light gap peeks past the far wings
        add_beveled_box("SM_OuterWallL", (0.8, 28.0, 12.0), (-5.8, 6.0, 6.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)
        add_beveled_box("SM_OuterWallR", (0.8, 28.0, 12.0), (5.8, 6.0, 6.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)
        # Flanking raised architectural walkways along corridor to ground perspective lines
        add_beveled_box("SM_SideBenchL", (3.8, 20.0, 0.18), (-4.0, 5.5, 0.09), bevel_w=0.015, mat=mat_mid_stone, col=col_arch)
        add_beveled_box("SM_SideBenchR", (3.8, 20.0, 0.18), (4.0, 5.5, 0.09), bevel_w=0.015, mat=mat_mid_stone, col=col_arch)
        # Recessed bronze floor datum line guiding eye toward hero plinth
        add_beveled_box("SM_FloorDatumLine", (0.045, 12.5, 0.012), (-0.42, 0.8, 0.006), bevel_w=0.003, mat=mat_bronze, col=col_arch)

    # Stepped Monumental Portal Threshold (nested concrete frames receding in depth)
    portals = (
        [(2.4, 4.2, 5.2, 1.1), (5.6, 3.4, 4.6, 0.9), (8.8, 2.7, 4.1, 0.8)]
        if stage == "initial"
        else [(2.0, 4.5, 5.5, 1.25), (5.2, 3.7, 4.85, 1.0), (8.4, 2.95, 4.25, 0.85), (11.6, 2.35, 3.75, 0.75)]
    )
    for idx, (y_pos, w_in, h_in, thick) in enumerate(portals):
        add_beveled_box(f"SM_PortalL_{idx}", (thick, 0.9, h_in), (-w_in / 2 - thick / 2, y_pos, h_in / 2), bevel_w=0.025, mat=mat_mid_stone, col=col_arch)
        add_beveled_box(f"SM_PortalR_{idx}", (thick, 0.9, h_in), (w_in / 2 + thick / 2, y_pos, h_in / 2), bevel_w=0.025, mat=mat_mid_stone, col=col_arch)
        add_beveled_box(f"SM_Lintel_{idx}", (w_in + thick * 2, 0.9, 1.35), (0.0, y_pos, h_in + 0.675), bevel_w=0.025, mat=mat_mid_stone, col=col_arch)
        if stage != "initial":
            # Subtle inner shadow-reveal piers & bronze transom hairline on main portal
            add_beveled_box(f"SM_PortalRevealL_{idx}", (0.14, 0.55, h_in), (-w_in / 2 + 0.06, y_pos + 0.15, h_in / 2), bevel_w=0.01, mat=mat_dark_stone, col=col_arch)
            add_beveled_box(f"SM_PortalRevealR_{idx}", (0.14, 0.55, h_in), (w_in / 2 - 0.06, y_pos + 0.15, h_in / 2), bevel_w=0.01, mat=mat_dark_stone, col=col_arch)

    # Hero Architectural Centerpiece
    if stage == "initial":
        add_beveled_box("SM_Hero_Plinth", (2.2, 1.6, 0.42), (0.15, 7.2, 0.21), bevel_w=0.015, mat=mat_dark_stone, col=col_hero)
        add_beveled_box("SM_Hero_Stele", (1.05, 0.36, 2.85), (0.15, 7.2, 1.85), bevel_w=0.012, mat=mat_ivory_stone, col=col_hero)
        add_beveled_box("SM_Hero_BronzeSpine", (0.08, 0.40, 2.86), (-0.36, 7.2, 1.85), bevel_w=0.006, mat=mat_bronze, col=col_hero)
    else:
        # Floating double-stepped basalt altar plinth with recessed bronze shadow collar
        add_beveled_box("SM_Hero_PlinthSub", (2.4, 1.75, 0.16), (0.22, 6.95, 0.08), bevel_w=0.012, mat=mat_dark_stone, col=col_hero)
        add_beveled_box("SM_Hero_PlinthCollar", (2.18, 1.56, 0.06), (0.22, 6.95, 0.19), bevel_w=0.006, mat=mat_bronze, col=col_hero)
        add_beveled_box("SM_Hero_PlinthTop", (2.26, 1.62, 0.24), (0.22, 6.95, 0.34), bevel_w=0.016, mat=mat_dark_stone, col=col_hero)
        # Dual-plane architectural stele: dark basalt backing fin + warm travertine offset blade + bronze meridian slit
        add_beveled_box("SM_Hero_BackSlab", (0.72, 0.34, 3.10), (-0.12, 7.12, 2.01), bevel_w=0.014, mat=mat_dark_stone, col=col_hero)
        add_beveled_box("SM_Hero_Stele", (0.86, 0.30, 2.75), (0.34, 6.82, 1.83), bevel_w=0.014, mat=mat_ivory_stone, col=col_hero)
        add_beveled_box("SM_Hero_BronzeSpine", (0.055, 0.36, 3.14), (-0.09, 6.79, 2.03), bevel_w=0.006, mat=mat_bronze, col=col_hero)
        # Delicate horizontal bronze datum notch on travertine blade
        add_beveled_box("SM_Hero_DatumBar", (0.87, 0.04, 0.035), (0.34, 6.67, 2.18), bevel_w=0.004, mat=mat_bronze, col=col_hero)

    # Bounded atmospheric haze volume inside the portal corridor (never blocking whole world)
    bm_v = bmesh.new(); bmesh.ops.create_cube(bm_v, size=1.0)
    for v in bm_v.verts:
        v.co.x *= 12.0; v.co.y *= 18.0; v.co.z *= 7.5
    me_v = bpy.data.meshes.new("FX_AtmosphereBox"); bm_v.to_mesh(me_v); bm_v.free()
    vol_obj = bpy.data.objects.new("FX_AtmosphereBox", me_v)
    col_arch.objects.link(vol_obj); vol_obj.location = (0.0, 7.5, 3.75)
    vol_mat = bpy.data.materials.new("M_AtmoHaze"); vol_mat.use_nodes = True
    vnt = vol_mat.node_tree; vnt.nodes.clear()
    vout = vnt.nodes.new("ShaderNodeOutputMaterial")
    pvol = vnt.nodes.new("ShaderNodeVolumePrincipled")
    pvol.inputs["Color"].default_value = (0.72, 0.76, 0.84, 1.0)
    pvol.inputs["Density"].default_value = 0.018 if stage == "initial" else 0.0075
    pvol.inputs["Anisotropy"].default_value = 0.62
    vnt.links.new(pvol.outputs["Volume"], vout.inputs["Volume"])
    vol_obj.data.materials.append(vol_mat)

    # Motivated Lighting Rig: overhead cathedral light slit + warm grazing key + cool shadow fill
    def add_area(name, energy, col_rgb, loc, tgt, sx, sy, spread_deg=180.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx; ld.size_y = sy
        ld.energy = energy; ld.color = col_rgb
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld); col_lgt.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ld, lo

    if stage == "initial":
        add_area("LGT_SanctuarySlit", 1400.0, (1.0, 0.86, 0.68), (-1.4, 5.4, 7.2), (0.15, 7.2, 1.8), 0.7, 3.2)
        add_area("LGT_ThresholdSlit", 420.0, (1.0, 0.90, 0.78), (1.1, 1.2, 5.8), (-0.4, 2.4, 1.6), 0.8, 2.4)
        add_area("LGT_CoolFill", 140.0, (0.62, 0.76, 1.0), (2.8, -2.5, 2.2), (0.0, 5.5, 1.8), 4.5, 3.0)
        add_area("LGT_BackRim", 500.0, (0.85, 0.90, 1.0), (-0.8, 11.2, 4.0), (0.15, 7.2, 2.0), 2.5, 1.5)
    else:
        # Tightly shaped warm grazing key from high left onto hero stele (dramatic chiaroscuro modeling)
        add_area("LGT_SanctuarySlit", 1450.0, (1.0, 0.84, 0.65), (-2.3, 4.9, 6.7), (0.32, 6.82, 1.85), 0.48, 2.2, spread_deg=54.0)
        # High raking skylight through portal 1 revealing concrete stratification
        add_area("LGT_ThresholdSlit", 390.0, (1.0, 0.88, 0.74), (1.35, 0.6, 5.9), (-0.35, 2.2, 1.4), 0.7, 2.6, spread_deg=80.0)
        # Cool shadow fill lifting dark stone into readable texture without flattening FG occlusion contrast
        add_area("LGT_CoolFill", 180.0, (0.58, 0.74, 1.0), (2.9, -3.2, 2.4), (-0.4, 2.0, 2.0), 4.8, 3.0, spread_deg=125.0)
        # Grazing rim strictly along FG fin's inner edge & bronze hairline
        add_area("LGT_FG_Graze", 95.0, (0.76, 0.86, 1.0), (0.9, -2.5, 3.0), (-1.85, -3.4, 2.4), 0.9, 2.6, spread_deg=70.0)
        # Subtle deep sanctuary rim behind stele (aimed DOWN at stele crown, not flat at back wall)
        add_area("LGT_BackRim", 310.0, (0.82, 0.88, 1.0), (0.5, 10.6, 5.2), (0.25, 6.9, 2.1), 1.6, 0.9, spread_deg=54.0)

    # Camera: low-angle architectural composition looking past FG fin toward hero stele
    focus = bpy.data.objects.new("EMP_Focus", None)
    sc.collection.objects.link(focus)
    focus.location = (0.15, 7.2, 1.9) if stage == "initial" else (0.24, 6.85, 1.9)

    cdata = bpy.data.cameras.new("CAM_Monumental")
    cdata.lens = 35.0 if stage == "initial" else 38.0
    cdata.sensor_width = 36.0
    cdata.sensor_fit = "HORIZONTAL"
    cdata.dof.use_dof = True
    cdata.dof.focus_object = focus
    cdata.dof.aperture_fstop = 4.0 if stage == "initial" else 4.5
    cam = bpy.data.objects.new("CAM_Monumental", cdata)
    sc.collection.objects.link(cam)
    cam.location = (-1.15, -5.8, 1.35) if stage == "initial" else (-0.82, -5.85, 1.30)
    look_tgt = Vector((0.08, 7.2, 2.05)) if stage == "initial" else Vector((0.18, 6.9, 2.00))
    cam.rotation_euler = (look_tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam

    # Color management
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.25 if stage == "initial" else 0.18

    # Subtle compositor glaze (only in refine/final: tiny highlight bloom, never heavy haze)
    if stage != "initial":
        tree = bpy.data.node_groups.new("Compositing", "CompositorNodeTree")
        sc.compositing_node_group = tree
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        rl = tree.nodes.new("CompositorNodeRLayers")
        out = tree.nodes.new("NodeGroupOutput")
        glare = tree.nodes.new("CompositorNodeGlare")
        for s in glare.inputs:
            if s.name == "Type" and s.enabled: s.default_value = "Bloom"
            elif s.name == "Threshold" and s.enabled: s.default_value = 1.4
            elif s.name == "Strength" and s.enabled: s.default_value = 0.14
        tree.links.new(rl.outputs["Image"], glare.inputs["Image"])
        tree.links.new(glare.outputs["Image"], out.inputs[0])

    out_png = OUT_DIR / f"{stage}.png"
    sc.render.filepath = str(out_png)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed = round(time.perf_counter() - t0, 2)

    if stage == "final":
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "scene_a_monumental.blend"))

    meta = {"direction": "A_monumental", "stage": stage, "resolution": [rx, ry], "samples": samples, "render_seconds": elapsed, "output": str(out_png)}
    print(json.dumps(meta, indent=2))
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["initial", "refine1", "final"], default="initial")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build_monumental(args.stage)
