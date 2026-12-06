#!/usr/bin/env python3
"""Strongest-Direction Camera Animatic (Direction A — Monumental Cinema).

Builds an editable 120-frame @ 24fps animated .blend (A_monumental/animatic_scene.blend) featuring:
  1. Establishing wide view behind left foreground architectural occlusion gate (frame 1-24)
  2. Smooth controlled forward dolly past occlusion edge + focus rack onto hero stele (frame 25-60)
  3. Threshold passage + gentle lateral/elevation perspective shift revealing portal height (frame 61-92)
  4. Settled flagship hero framing (frame 93-120)

Outputs:
  - A_monumental/animatic_scene.blend (full 120-frame @ 24fps editable timeline)
  - A_monumental/animatic_keyframes/frame_001.png .. frame_120.png (6 representative 960x540 frames @ 72 spp)
  - A_monumental/animatic_seq/seq_XXXX.png (48 sequential frames stepping 1..120 for flicker_check & VSE mp4)
  - A_monumental/animatic_preview.mp4 (H.264 preview video encoded directly via Blender)
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector

EXP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EXP_DIR))

import build_a_monumental as base  # noqa: E402

OUT_DIR = EXP_DIR / "A_monumental"
KF_DIR = OUT_DIR / "animatic_keyframes"
SEQ_DIR = OUT_DIR / "animatic_seq"
KF_DIR.mkdir(parents=True, exist_ok=True)
SEQ_DIR.mkdir(parents=True, exist_ok=True)


def set_bezier_fcurves(obj, data_path_prefix: str = "") -> None:
    if not obj.animation_data or not obj.animation_data.action:
        return
    act = obj.animation_data.action
    # Blender 5.0 layered actions vs legacy fcurves compatibility
    fcurves = getattr(act, "fcurves", None)
    if fcurves is None and hasattr(act, "layers"):
        fcurves = []
        for lyr in act.layers:
            for strip in getattr(lyr, "strips", []):
                if hasattr(strip, "channelbags"):
                    for cb in strip.channelbags:
                        fcurves.extend(cb.fcurves)
    if not fcurves:
        return
    for fc in fcurves:
        if data_path_prefix and not fc.data_path.startswith(data_path_prefix):
            continue
        for kp in fc.keyframe_points:
            kp.interpolation = "BEZIER"
            kp.handle_left_type = "AUTO_CLAMPED"
            kp.handle_right_type = "AUTO_CLAMPED"


def build_and_render_animatic() -> dict:
    # Start from the clean final Direction A setup without immediately rendering
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    base.setup_cycles_optix(sc, samples=72, res_x=960, res_y=540)
    sc.cycles.volume_bounces = 0

    col_arch = bpy.data.collections.new("COL_Architecture")
    col_hero = bpy.data.collections.new("COL_Hero")
    col_lgt = bpy.data.collections.new("COL_Lights")
    for c in (col_arch, col_hero, col_lgt):
        sc.collection.children.link(c)

    # World
    world = bpy.data.worlds.new("W_Monumental")
    sc.world = world
    world.use_nodes = True
    wt = world.node_tree; wt.nodes.clear()
    wout = wt.nodes.new("ShaderNodeOutputWorld")
    bg = wt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.05
    env = wt.nodes.new("ShaderNodeTexEnvironment")
    env.image = bpy.data.images.load(str(base.REF_DIR / "studio_small_09_1k.exr"), check_existing=True)
    wt.links.new(env.outputs["Color"], bg.inputs["Color"])
    wt.links.new(bg.outputs["Background"], wout.inputs["Surface"])

    # Materials
    mat_dark_stone = base.make_concrete_mat("M_DarkBasalt", tint=(0.065, 0.068, 0.075), rough_mult=0.88, tex_scale=0.55, norm_strength=0.35)
    mat_floor_stone = base.make_honed_slate_mat("M_HonedSlateFloor", base_rgb=(0.024, 0.026, 0.030), rough_lo=0.14, rough_hi=0.26)
    mat_mid_stone = base.make_concrete_mat("M_PortalConcrete", tint=(0.115, 0.118, 0.126), rough_mult=0.85, tex_scale=0.45, norm_strength=0.32)
    mat_bronze = base.make_metal_mat("M_DarkBronze", (0.62, 0.43, 0.25), rough=0.21, metal=0.96, brushed_axis="Z")
    mat_ivory_stone = base.make_concrete_mat("M_TravertineFocus", tint=(0.56, 0.51, 0.45), rough_mult=0.68, tex_scale=0.65, norm_strength=0.28)

    # Architecture (including reviewer fix: close lower-right ledge cleanly with no stray background sliver)
    base.add_beveled_box("SM_Floor", (26.0, 40.0, 0.3), (0.0, 5.0, -0.15), bevel_w=0.0, mat=mat_floor_stone, col=col_arch)
    base.add_beveled_box("SM_BackWall", (24.0, 0.8, 14.0), (0.0, 18.5, 7.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)
    base.add_beveled_box("SM_OuterWallL", (0.8, 30.0, 12.0), (-5.8, 4.0, 6.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)
    base.add_beveled_box("SM_OuterWallR", (0.8, 30.0, 12.0), (5.8, 4.0, 6.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)

    # Foreground occlusion fin + subtle inner architectural concrete texture & bronze edge line
    base.add_beveled_box("SM_FG_OcclusionFin", (1.28, 0.88, 8.5), (-2.38, -3.2, 4.25), bevel_w=0.03, mat=mat_dark_stone, col=col_arch)
    base.add_beveled_box("SM_FG_FinTrim", (0.032, 0.04, 8.5), (-1.735, -3.60, 4.25), bevel_w=0.005, mat=mat_bronze, col=col_arch)
    base.add_beveled_box("SM_Mid_RightPillar", (1.65, 1.45, 9.0), (3.45, 0.9, 4.5), bevel_w=0.03, mat=mat_dark_stone, col=col_arch)

    # Extended continuous side benches & portal wings sealing the lower-right perimeter cleanly
    base.add_beveled_box("SM_SideBenchL", (4.2, 24.0, 0.18), (-4.1, 4.5, 0.09), bevel_w=0.015, mat=mat_mid_stone, col=col_arch)
    base.add_beveled_box("SM_SideBenchR", (4.2, 24.0, 0.18), (4.1, 4.5, 0.09), bevel_w=0.015, mat=mat_mid_stone, col=col_arch)
    base.add_beveled_box("SM_WingBaffleR", (3.2, 0.9, 6.0), (4.3, 4.2, 3.0), bevel_w=0.02, mat=mat_dark_stone, col=col_arch)
    base.add_beveled_box("SM_FloorDatumLine", (0.045, 16.0, 0.012), (-0.42, -0.5, 0.006), bevel_w=0.003, mat=mat_bronze, col=col_arch)

    # Nested Monumental Portals
    portals = [(2.0, 4.5, 5.5, 1.25), (5.2, 3.7, 4.85, 1.0), (8.4, 2.95, 4.25, 0.85), (11.6, 2.35, 3.75, 0.75)]
    for idx, (y_pos, w_in, h_in, thick) in enumerate(portals):
        base.add_beveled_box(f"SM_PortalL_{idx}", (thick, 0.9, h_in), (-w_in / 2 - thick / 2, y_pos, h_in / 2), bevel_w=0.025, mat=mat_mid_stone, col=col_arch)
        base.add_beveled_box(f"SM_PortalR_{idx}", (thick, 0.9, h_in), (w_in / 2 + thick / 2, y_pos, h_in / 2), bevel_w=0.025, mat=mat_mid_stone, col=col_arch)
        base.add_beveled_box(f"SM_Lintel_{idx}", (w_in + thick * 2, 0.9, 1.35), (0.0, y_pos, h_in + 0.675), bevel_w=0.025, mat=mat_mid_stone, col=col_arch)
        base.add_beveled_box(f"SM_PortalRevealL_{idx}", (0.14, 0.55, h_in), (-w_in / 2 + 0.06, y_pos + 0.15, h_in / 2), bevel_w=0.01, mat=mat_dark_stone, col=col_arch)
        base.add_beveled_box(f"SM_PortalRevealR_{idx}", (0.14, 0.55, h_in), (w_in / 2 - 0.06, y_pos + 0.15, h_in / 2), bevel_w=0.01, mat=mat_dark_stone, col=col_arch)

    # Hero Sculpture
    base.add_beveled_box("SM_Hero_PlinthSub", (2.4, 1.75, 0.16), (0.22, 6.95, 0.08), bevel_w=0.012, mat=mat_dark_stone, col=col_hero)
    base.add_beveled_box("SM_Hero_PlinthCollar", (2.18, 1.56, 0.06), (0.22, 6.95, 0.19), bevel_w=0.006, mat=mat_bronze, col=col_hero)
    base.add_beveled_box("SM_Hero_PlinthTop", (2.26, 1.62, 0.24), (0.22, 6.95, 0.34), bevel_w=0.016, mat=mat_dark_stone, col=col_hero)
    base.add_beveled_box("SM_Hero_BackSlab", (0.72, 0.34, 3.10), (-0.12, 7.12, 2.01), bevel_w=0.014, mat=mat_dark_stone, col=col_hero)
    base.add_beveled_box("SM_Hero_Stele", (0.86, 0.30, 2.75), (0.34, 6.82, 1.83), bevel_w=0.014, mat=mat_ivory_stone, col=col_hero)
    base.add_beveled_box("SM_Hero_BronzeSpine", (0.055, 0.36, 3.14), (-0.09, 6.79, 2.03), bevel_w=0.006, mat=mat_bronze, col=col_hero)
    base.add_beveled_box("SM_Hero_DatumBar", (0.87, 0.04, 0.035), (0.34, 6.67, 2.18), bevel_w=0.004, mat=mat_bronze, col=col_hero)

    # Atmospheric Haze Box
    import bmesh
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
    pvol.inputs["Density"].default_value = 0.0072
    pvol.inputs["Anisotropy"].default_value = 0.62
    vnt.links.new(pvol.outputs["Volume"], vout.inputs["Volume"])
    vol_obj.data.materials.append(vol_mat)

    # Lights
    def add_area(name, energy, col_rgb, loc, tgt, sx, sy, spread_deg=90.0):
        ld = bpy.data.lights.new(name, type="AREA")
        ld.shape = "RECTANGLE"; ld.size = sx; ld.size_y = sy
        ld.energy = energy; ld.color = col_rgb
        if hasattr(ld, "spread"):
            ld.spread = math.radians(spread_deg)
        lo = bpy.data.objects.new(name, ld); col_lgt.objects.link(lo); lo.location = loc
        lo.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
        return ld, lo

    add_area("LGT_SanctuarySlit", 1450.0, (1.0, 0.84, 0.65), (-2.3, 4.9, 6.7), (0.32, 6.82, 1.85), 0.48, 2.2, spread_deg=54.0)
    add_area("LGT_ThresholdSlit", 390.0, (1.0, 0.88, 0.74), (1.35, 0.6, 5.9), (-0.35, 2.2, 1.4), 0.7, 2.6, spread_deg=80.0)
    add_area("LGT_CoolFill", 180.0, (0.58, 0.74, 1.0), (2.9, -3.2, 2.4), (-0.4, 2.0, 2.0), 4.8, 3.0, spread_deg=125.0)
    add_area("LGT_FG_Graze", 95.0, (0.76, 0.86, 1.0), (0.9, -2.5, 3.0), (-1.85, -3.4, 2.4), 0.9, 2.6, spread_deg=70.0)
    add_area("LGT_BackRim", 310.0, (0.82, 0.88, 1.0), (0.5, 10.6, 5.2), (0.25, 6.9, 2.1), 1.6, 0.9, spread_deg=54.0)

    # Independent Camera Look Target & DOF Focus Target
    cam_target = bpy.data.objects.new("EMP_CamTarget", None)
    sc.collection.objects.link(cam_target)
    focus_target = bpy.data.objects.new("EMP_Focus", None)
    sc.collection.objects.link(focus_target)

    cdata = bpy.data.cameras.new("CAM_Animatic")
    cdata.sensor_width = 36.0
    cdata.sensor_fit = "HORIZONTAL"
    cdata.dof.use_dof = True
    cdata.dof.focus_object = focus_target
    cdata.dof.aperture_fstop = 4.5
    cam = bpy.data.objects.new("CAM_Animatic", cdata)
    sc.collection.objects.link(cam)
    sc.camera = cam

    tt = cam.constraints.new("TRACK_TO")
    tt.target = cam_target
    tt.track_axis = "TRACK_NEGATIVE_Z"
    tt.up_axis = "UP_Y"

    # Timeline 1..120 @ 24fps (5.0 seconds)
    sc.frame_start = 1
    sc.frame_end = 120
    sc.render.fps = 24

    # Keyframe beats: (frame, cam_loc, look_loc, focus_loc, lens_mm)
    beats = [
        (1,   (-1.34, -7.25, 1.44), (0.06, 6.90, 2.02), (-1.10, -1.80, 1.85), 34.0),  # 1: Establishing behind FG occlusion fin (~18% left gate)
        (28,  (-1.02, -5.35, 1.38), (0.14, 6.90, 2.00), (0.22, 6.85, 1.90),  35.0),  # 2: Smooth dolly past occlusion edge + rack focus to stele
        (58,  (-0.46, -3.45, 1.28), (0.18, 6.90, 1.98), (0.24, 6.85, 1.90),  36.0),  # 3: Threshold reveal with full floor reflection & portals
        (88,  (0.36,  -1.90, 1.14), (0.22, 6.88, 2.08), (0.24, 6.85, 1.94),  36.0),  # 4: Low lateral perspective shift across floor datum line
        (120, (-0.16, -2.65, 1.26), (0.20, 6.88, 1.96), (0.24, 6.85, 1.92),  37.0),  # 5: Settled calm monumental hero framing (full stele + plinth)
    ]
    for f, cloc, lloc, floc, flen in beats:
        sc.frame_set(f)
        cam.location = cloc
        cam.keyframe_insert("location", frame=f)
        cdata.lens = flen
        cdata.keyframe_insert("lens", frame=f)
        cam_target.location = lloc
        cam_target.keyframe_insert("location", frame=f)
        focus_target.location = floc
        focus_target.keyframe_insert("location", frame=f)

    for obj in (cam, cam_target, focus_target):
        set_bezier_fcurves(obj)
    set_bezier_fcurves(cdata)

    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    sc.view_settings.exposure = 0.20

    # Compositor subtle bloom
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

    # Save editable animatic .blend
    sc.frame_set(1)
    bpy.ops.file.pack_all()
    blend_path = OUT_DIR / "animatic_scene.blend"
    bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))

    # 1. Render 6 representative high-quality keyframes (960x540 @ 72 spp)
    rep_frames = [1, 24, 48, 72, 96, 120]
    kf_paths = []
    t_kf0 = time.perf_counter()
    for f in rep_frames:
        sc.frame_set(f)
        p = KF_DIR / f"frame_{f:03d}.png"
        sc.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        kf_paths.append(str(p))
    kf_elapsed = round(time.perf_counter() - t_kf0, 2)

    # 2. Render 48 sequential preview frames (640x360 @ 28 spp, step across 1..120) for flicker_check & VSE .mp4
    base.setup_cycles_optix(sc, samples=28, res_x=640, res_y=360)
    sc.cycles.adaptive_threshold = 0.03
    seq_frames = [round(1 + i * (119 / 47)) for i in range(48)]
    seq_paths = []
    t_seq0 = time.perf_counter()
    for idx, f in enumerate(seq_frames, start=1):
        sc.frame_set(f)
        p = SEQ_DIR / f"seq_{idx:04d}.png"
        sc.render.filepath = str(p)
        bpy.ops.render.render(write_still=True)
        seq_paths.append(str(p))
    seq_elapsed = round(time.perf_counter() - t_seq0, 2)

    # 3. Assemble preview H.264 .mp4 via Blender VSE image sequence (12 fps * 4s = 48 frames = smooth 4.0s clip)
    mp4_path = OUT_DIR / "animatic_preview.mp4"
    vse_sc = bpy.data.scenes.new("VSE_Assemble")
    bpy.context.window.scene = vse_sc
    vse_sc.render.resolution_x = 640
    vse_sc.render.resolution_y = 360
    vse_sc.render.resolution_percentage = 100
    vse_sc.render.fps = 12
    vse_sc.frame_start = 1
    vse_sc.frame_end = len(seq_paths)
    vse_sc.sequence_editor_create()
    seq_ed = vse_sc.sequence_editor
    seq_coll = seq_ed.strips if hasattr(seq_ed, "strips") else seq_ed.sequences
    strip = seq_coll.new_image(name="AnimaticSeq", filepath=seq_paths[0], channel=1, frame_start=1)
    for sp in seq_paths[1:]:
        strip.elements.append(Path(sp).name)
    if hasattr(vse_sc.render.image_settings, "media_type"):
        vse_sc.render.image_settings.media_type = "VIDEO"
    vse_sc.render.image_settings.file_format = "FFMPEG"
    vse_sc.render.ffmpeg.format = "MPEG4"
    vse_sc.render.ffmpeg.codec = "H264"
    vse_sc.render.ffmpeg.constant_rate_factor = "MEDIUM"
    vse_sc.render.filepath = str(mp4_path)
    bpy.ops.render.render(animation=True)

    summary = {
        "blend": str(blend_path),
        "keyframes": kf_paths,
        "keyframes_render_seconds": kf_elapsed,
        "seq_frames_count": len(seq_paths),
        "seq_render_seconds": seq_elapsed,
        "mp4_preview": str(mp4_path),
    }
    (OUT_DIR / "animatic_meta.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    build_and_render_animatic()
