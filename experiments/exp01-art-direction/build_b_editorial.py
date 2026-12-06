#!/usr/bin/env python3
"""Direction B — Editorial Sophistication (Sunlit Architectural Gallery).
Stages:
  initial : initial blockout (preserved in B_editorial/initial.png)
  refine1 : refined architectural colonnade, real limestone, deep oxblood & natural sun bands (960x540, 84 spp)
  final   : presentation render (1440x810, 144 spp) + saved .blend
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
OUT_DIR = EXP_DIR / "B_editorial"
REF_DIR = EXP_DIR / "references" / "B_editorial"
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
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 4
    scene.cycles.glossy_bounces = 4
    scene.render.resolution_x = res_x
    scene.render.resolution_y = res_y
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = "PNG"


def finish_mesh_obj(name: str, me, loc, rot=(0, 0, 0), bevel_w=0.012, mat=None, col=None):
    uv = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        n = poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if ax == 0:
                u, v = co.y * 0.35, co.z * 0.35
            elif ax == 1:
                u, v = co.x * 0.35, co.z * 0.35
            else:
                u, v = co.x * 0.35, co.y * 0.35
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
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    wn = obj.modifiers.new("WeightedNormal", "WEIGHTED_NORMAL")
    wn.keep_sharp = True
    if mat:
        obj.data.materials.append(mat)
    return obj


def add_beveled_box(name: str, size_xyz, loc, rot=(0, 0, 0), bevel_w=0.012, mat=None, col=None):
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


def add_cylinder(name: str, radius: float, depth: float, loc, rot=(0, 0, 0), segs=64, bevel_w=0.008, mat=None, col=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=radius, radius2=radius, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish_mesh_obj(name, me, loc, rot=rot, bevel_w=bevel_w, mat=mat, col=col)


def add_brass_ring(name: str, major_r: float, minor_r: float, loc, rot=(0, 0, 0), segs_u=80, segs_v=28, mat=None, col=None):
    bm = bmesh.new()
    rings = []
    for i in range(segs_u):
        theta = (i / segs_u) * 2.0 * math.pi
        ct, st = math.cos(theta), math.sin(theta)
        loop = []
        for j in range(segs_v):
            phi = (j / segs_v) * 2.0 * math.pi
            cp, sp = math.cos(phi), math.sin(phi)
            x = (major_r + minor_r * cp) * ct
            y = minor_r * sp
            z = (major_r + minor_r * cp) * st
            loop.append(bm.verts.new((x, y, z)))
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


def add_curved_gallery_wall(name: str, radius: float, height: float, thick: float, angle_start_deg: float, angle_end_deg: float, segs: int, loc, mat=None, col=None):
    bm = bmesh.new()
    verts_in_bot, verts_in_top, verts_out_bot, verts_out_top = [], [], [], []
    for i in range(segs + 1):
        t = i / segs
        ang = math.radians(angle_start_deg + t * (angle_end_deg - angle_start_deg))
        cx, cy = math.cos(ang), math.sin(ang)
        verts_in_bot.append(bm.verts.new((cx * radius, cy * radius, 0.0)))
        verts_in_top.append(bm.verts.new((cx * radius, cy * radius, height)))
        verts_out_bot.append(bm.verts.new((cx * (radius + thick), cy * (radius + thick), 0.0)))
        verts_out_top.append(bm.verts.new((cx * (radius + thick), cy * (radius + thick), height)))
    for i in range(segs):
        bm.faces.new((verts_in_bot[i], verts_in_bot[i + 1], verts_in_top[i + 1], verts_in_top[i]))
        bm.faces.new((verts_out_bot[i + 1], verts_out_bot[i], verts_out_top[i], verts_out_top[i + 1]))
        bm.faces.new((verts_in_top[i], verts_in_top[i + 1], verts_out_top[i + 1], verts_out_top[i]))
        bm.faces.new((verts_out_bot[i], verts_out_bot[i + 1], verts_in_bot[i + 1], verts_in_bot[i]))
    bm.faces.new((verts_in_bot[0], verts_in_top[0], verts_out_top[0], verts_out_bot[0]))
    bm.faces.new((verts_out_bot[-1], verts_out_top[-1], verts_in_top[-1], verts_in_bot[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return finish_mesh_obj(name, me, loc, bevel_w=0.0, mat=mat, col=col)


def make_plaster_mat(name: str, tint=(0.66, 0.60, 0.52), rough_mult=0.95, tex_scale=0.45, norm_strength=0.22):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (tex_scale, tex_scale, tex_scale)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def load_img(fname, cs="sRGB"):
        img = bpy.data.images.load(str(REF_DIR / fname), check_existing=True)
        img.colorspace_settings.name = cs
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = img
        tex.projection = "BOX"
        tex.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], tex.inputs["Vector"])
        return tex

    diff = load_img("plastered_wall_04_Diffuse_1k.jpg", "sRGB")
    rough = load_img("plastered_wall_04_Rough_1k.jpg", "Non-Color")
    norm_img = load_img("plastered_wall_04_nor_gl_1k.jpg", "Non-Color")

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


def make_limestone_mat(name: str, col_a=(0.56, 0.50, 0.42), col_b=(0.44, 0.39, 0.33), rough=0.44):
    """Organic honed travertine/limestone using multi-octave noise (no synthetic stripe aliasing)."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["IOR"].default_value = 1.52
    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.8, 1.8, 3.2)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 2.8
    noise.inputs["Detail"].default_value = 8.0
    noise.inputs["Roughness"].default_value = 0.65
    noise.inputs["Distortion"].default_value = 0.55
    nt.links.new(mp.outputs["Vector"], noise.inputs["Vector"])

    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.28
    ramp.color_ramp.elements[0].color = (*col_b, 1.0)
    ramp.color_ramp.elements[1].position = 0.78
    ramp.color_ramp.elements[1].color = (*col_a, 1.0)
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])

    rramp = nt.nodes.new("ShaderNodeValToRGB")
    rramp.color_ramp.elements[0].position = 0.25
    rramp.color_ramp.elements[0].color = (max(0.18, rough - 0.08),) * 3 + (1.0,)
    rramp.color_ramp.elements[1].position = 0.8
    rramp.color_ramp.elements[1].color = (min(0.85, rough + 0.12),) * 3 + (1.0,)
    nt.links.new(noise.outputs["Fac"], rramp.inputs["Fac"])
    nt.links.new(rramp.outputs["Color"], bsdf.inputs["Roughness"])

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.09
    bump.inputs["Distance"].default_value = 0.004
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def make_satin_material(name: str, rgb, metallic=0.0, rough=0.30, spec=0.45):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*rgb, 1.0)
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["Roughness"].default_value = rough
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = spec
    return mat


def build_editorial(stage: str) -> dict:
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

    # Daylight HDRI kept gentle so directional architectural window sun dominates shadow modeling
    world = bpy.data.worlds.new("W_Editorial")
    sc.world = world
    world.use_nodes = True
    wt = world.node_tree
    wt.nodes.clear()
    wout = wt.nodes.new("ShaderNodeOutputWorld")
    bg = wt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.22
    tc = wt.nodes.new("ShaderNodeTexCoord")
    mp = wt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0.0, 0.0, math.radians(-42.0))
    env = wt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(REF_DIR / "brown_photostudio_02_1k.exr"), check_existing=True)
    wt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    wt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
    wt.links.new(env.outputs["Color"], bg.inputs["Color"])
    wt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    # Calibrated Editorial Executive Materials (warm sunlit ivory plaster + honed limestone + deep oxblood)
    mat_plaster_wall = make_plaster_mat("M_IvoryPlaster", tint=(1.12, 1.04, 0.93), rough_mult=0.92, tex_scale=0.38, norm_strength=0.18)
    mat_plaster_deep = make_plaster_mat("M_WarmPlasterShadow", tint=(0.88, 0.81, 0.71), rough_mult=0.95, tex_scale=0.38, norm_strength=0.22)
    mat_travertine = make_limestone_mat("M_HonedTravertine", col_a=(0.66, 0.60, 0.51), col_b=(0.52, 0.46, 0.39), rough=0.40)
    mat_floor = make_limestone_mat("M_SalonFloor", col_a=(0.58, 0.52, 0.44), col_b=(0.46, 0.41, 0.35), rough=0.26)
    # Deep Editorial Oxblood (#6E2938 sRGB -> ~0.10, 0.017, 0.029 linear) matte/satin clay-lacquer
    mat_oxblood = make_satin_material("M_OxbloodCeramic", (0.105, 0.015, 0.026), metallic=0.0, rough=0.32, spec=0.34)
    mat_brass = make_satin_material("M_ChampagneBrass", (0.76, 0.60, 0.37), metallic=0.96, rough=0.21)
    mat_ink = make_satin_material("M_DeepWalnutInk", (0.052, 0.047, 0.044), metallic=0.0, rough=0.44, spec=0.35)

    # Architectural Room: Seamless sweeping curved limestone gallery rotunda wall + upper shadow cornice
    add_beveled_box("SM_SalonFloor", (22.0, 22.0, 0.25), (0.0, 2.0, -0.125), bevel_w=0.0, mat=mat_floor, col=col_arch)
    # Recessed brass gallery floor seams forming clean perspective grid
    for gx in (-2.2, -0.4, 1.4, 3.2):
        add_beveled_box(f"SM_FloorInlayX_{gx}", (0.014, 14.0, 0.006), (gx, 2.5, 0.003), bevel_w=0.002, mat=mat_brass, col=col_arch)
    for gy in (-1.2, 1.4, 4.0):
        add_beveled_box(f"SM_FloorInlayY_{gy}", (14.0, 0.014, 0.006), (0.0, gy, 0.003), bevel_w=0.002, mat=mat_brass, col=col_arch)

    add_beveled_box("SM_Ceiling", (22.0, 22.0, 0.4), (0.0, 2.0, 5.4), bevel_w=0.0, mat=mat_plaster_wall, col=col_arch)
    # Continuous broad sweeping gallery wall spanning full frame width
    add_curved_gallery_wall(
        "SM_GalleryRotunda", radius=7.5, height=5.8, thick=0.5,
        angle_start_deg=25.0, angle_end_deg=155.0, segs=72, loc=(0.4, -1.5, 0.0),
        mat=mat_plaster_wall, col=col_arch,
    )
    # Subtle stepped upper gallery cornice rib framing the curved rotunda ceiling junction
    add_curved_gallery_wall(
        "SM_GalleryCornice", radius=7.25, height=0.42, thick=0.35,
        angle_start_deg=25.0, angle_end_deg=155.0, segs=72, loc=(0.4, -1.5, 3.35),
        mat=mat_plaster_deep, col=col_arch,
    )

    # Architectural fluted stone piers & low travertine gallery bench on left (calm negative space rhythm)
    add_beveled_box("SM_LeftGalleryBench", (2.6, 0.65, 0.36), (-1.75, 4.4, 0.18), bevel_w=0.012, mat=mat_travertine, col=col_arch)
    for i, (px, py) in enumerate([(-2.85, 4.8), (-2.10, 5.2), (-1.35, 5.5)]):
        add_beveled_box(f"SM_GalleryRib_{i}", (0.24, 0.42, 3.45), (px, py, 1.725), bevel_w=0.015, mat=mat_plaster_deep, col=col_arch)

    # Foreground right warm stone architectural column softly grazing the right margin out of focus
    add_cylinder("SM_FG_ColumnR", radius=0.40, depth=5.8, loc=(2.32, -1.95, 2.9), segs=64, bevel_w=0.012, mat=mat_travertine, col=col_arch)

    # Window Mullions off-camera left (-X) casting soft diagonal afternoon sun strips across the curved wall
    for i in range(7):
        add_beveled_box(
            f"SM_WindowLouver_{i}", (0.14, 0.72, 6.2), (-4.6, -2.0 + i * 1.35, 2.9),
            rot=(0.0, 0.0, math.radians(12.0)), bevel_w=0.0, mat=mat_plaster_deep, col=col_arch,
        )

    # Hero Asymmetric Ensemble (grounded fully inside frame on right third, generous negative space on left)
    add_beveled_box("SM_Hero_InkBase", (1.76, 0.98, 0.09), (0.92, 2.35, 0.045), bevel_w=0.006, mat=mat_ink, col=col_hero)
    add_beveled_box("SM_Hero_Plinth", (1.92, 1.10, 0.68), (0.92, 2.35, 0.43), bevel_w=0.016, mat=mat_travertine, col=col_hero)
    add_beveled_box("SM_Hero_BrassLip", (1.94, 1.12, 0.022), (0.92, 2.35, 0.78), bevel_w=0.004, mat=mat_brass, col=col_hero)

    # Stepped architectural sculpture ensemble atop plinth:
    # 1. Stepped limestone arch pair with subtle recessed shadow cleft & brass datum inlay
    add_beveled_box("SM_Hero_LimestoneBack", (0.58, 0.22, 0.84), (1.20, 2.42, 1.21), rot=(0.0, 0.0, math.radians(8.0)), bevel_w=0.014, mat=mat_travertine, col=col_hero)
    add_beveled_box("SM_Hero_LimestoneStep", (0.34, 0.18, 0.62), (1.06, 2.24, 1.10), rot=(0.0, 0.0, math.radians(8.0)), bevel_w=0.012, mat=mat_travertine, col=col_hero)
    add_beveled_box("SM_Hero_LimestoneInlay", (0.35, 0.03, 0.018), (1.06, 2.155, 1.28), rot=(0.0, 0.0, math.radians(8.0)), bevel_w=0.002, mat=mat_brass, col=col_hero)
    # 2. Deep editorial Oxblood slender vertical monolith (tilted thoughtfully toward left open space)
    add_beveled_box("SM_Hero_OxbloodStele", (0.10, 0.48, 1.18), (0.62, 2.28, 1.38), rot=(0.0, 0.0, math.radians(-16.0)), bevel_w=0.010, mat=mat_oxblood, col=col_hero)
    # 3. Sculpted hollow Champagne Brass Meridian Ring bridging both stones
    add_brass_ring("SM_Hero_BrassRing", major_r=0.41, minor_r=0.023, loc=(0.86, 2.52, 1.48), rot=(0.0, math.radians(10.0), math.radians(-10.0)), mat=mat_brass, col=col_hero)
    # 4. Grounded ink-stone counterweight cylinder at front-left of plinth top
    add_cylinder("SM_Hero_InkWeight", radius=0.14, depth=0.15, loc=(0.34, 2.08, 0.865), segs=48, bevel_w=0.008, mat=mat_ink, col=col_hero)

    # Lighting: Sculptural late-afternoon sun raking from high left + open luminous window bounce + cool sky fill
    sun_d = bpy.data.lights.new("LGT_SunAfternoon", type="SUN")
    sun_d.energy = 5.2
    sun_d.angle = math.radians(2.8)
    sun_d.color = (1.0, 0.91, 0.77)
    sun_o = bpy.data.objects.new("LGT_SunAfternoon", sun_d)
    col_lgt.objects.link(sun_o)
    sun_o.location = (-7.0, -1.8, 3.6)
    sun_o.rotation_euler = (Vector((0.8, 2.4, 1.1)) - sun_o.location).to_track_quat("-Z", "Y").to_euler()

    def add_area(name, energy, col_rgb, loc, tgt, sx, sy, spread_deg=110.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"
        ld.size = sx; ld.size_y = sy
        ld.energy = energy; ld.color = col_rgb
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld); col_lgt.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ld, lo

    # Controlled architectural window diffuse fill from front-left (lifts ivory room airiness without flattening sun stripes)
    add_area("LGT_WindowDiffuse", 340.0, (1.0, 0.96, 0.90), (-3.6, -2.8, 3.2), (0.3, 2.8, 1.4), 3.8, 3.0, spread_deg=120.0)
    # Cool north-sky architectural fill from right-front so warm ivory shadows stay open and luminous
    add_area("LGT_SkyFill", 280.0, (0.84, 0.91, 1.0), (4.4, -3.2, 2.8), (-0.5, 3.2, 1.6), 4.8, 3.6, spread_deg=140.0)

    # Camera: 45mm editorial architectural shot
    focus = bpy.data.objects.new("EMP_Focus", None)
    sc.collection.objects.link(focus)
    focus.location = (0.82, 2.38, 1.25)

    cdata = bpy.data.cameras.new("CAM_Editorial")
    cdata.lens = 45.0
    cdata.sensor_width = 36.0
    cdata.sensor_fit = "HORIZONTAL"
    cdata.dof.use_dof = True
    cdata.dof.focus_object = focus
    cdata.dof.aperture_fstop = 3.5
    cam = bpy.data.objects.new("CAM_Editorial", cdata)
    sc.collection.objects.link(cam)
    cam.location = (-0.95, -4.65, 1.44)
    cam.rotation_euler = (Vector((0.22, 2.45, 1.32)) - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.camera = cam

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.28

    out_png = OUT_DIR / f"{stage}.png"
    sc.render.filepath = str(out_png)
    t0 = time.perf_counter()
    bpy.ops.render.render(write_still=True)
    elapsed = round(time.perf_counter() - t0, 2)

    if stage == "final":
        bpy.ops.file.pack_all()
        bpy.ops.wm.save_as_mainfile(filepath=str(OUT_DIR / "scene_b_editorial.blend"))

    meta = {"direction": "B_editorial", "stage": stage, "resolution": [rx, ry], "samples": samples, "render_seconds": elapsed, "output": str(out_png)}
    print(json.dumps(meta, indent=2))
    return meta


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["initial", "refine1", "final"], default="initial")
    args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    build_editorial(args.stage)
