#!/usr/bin/env python3
"""Generate randomized blind synthetic test suites (renders + browser screenshots) for Experiment 0A.

Uses secrets.SystemRandom() so ground-truth parameters are unpredictable and never printed to stdout.
Creates two equivalent-complexity batches: 'native' and 'enhanced'.
"""
from __future__ import annotations

import json
import os
import secrets
import subprocess
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BLENDER_BIN = Path(r"D:\Games\Blender Foundation\Blender 5.3\blender.exe")
CHROME_BIN = Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe")
ROOT = Path(__file__).resolve().parent

BLENDER_WORKER = r'''
import json, math, sys, bpy
from mathutils import Vector

args_path = sys.argv[sys.argv.index("--") + 1]
with open(args_path, "r", encoding="utf-8") as f:
    specs = json.load(f)

def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def set_principled(mat, base_rgb, roughness=0.4, metallic=0.0):
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (*base_rgb, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic

for item in specs:
    clear_scene()
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE"
    sc.render.resolution_x = 768
    sc.render.resolution_y = 432
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"

    # World background & shadow fill
    world = bpy.data.worlds.new("W")
    sc.world = world
    world.use_nodes = True
    bg = next(n for n in world.node_tree.nodes if n.type == "BACKGROUND")
    if item["shadow_detail"] == "crushed_black":
        bg.inputs["Color"].default_value = (0.002, 0.002, 0.003, 1.0)
        bg.inputs["Strength"].default_value = 0.05
    else:
        bg.inputs["Color"].default_value = (0.14, 0.14, 0.16, 1.0)
        bg.inputs["Strength"].default_value = 0.85

    # Floor & backdrop wall
    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 0, 0))
    floor = bpy.context.active_object
    floor_mat = bpy.data.materials.new("FloorMat")
    set_principled(floor_mat, (0.28, 0.27, 0.25), roughness=0.65)
    floor.data.materials.append(floor_mat)

    bpy.ops.mesh.primitive_plane_add(size=24, location=(0, 5.0, 4.0), rotation=(math.radians(90), 0, 0))
    wall = bpy.context.active_object
    wall_mat = bpy.data.materials.new("WallMat")
    set_principled(wall_mat, (0.22, 0.22, 0.24), roughness=0.8)
    wall.data.materials.append(wall_mat)

    # Subject placement
    place_map = {
        "center": (0.0, 0.0, 0.9),
        "far_left": (-2.0, 0.0, 0.9),
        "far_right": (2.0, 0.0, 0.9),
        "top_cropped": (0.0, 0.0, 1.85),
    }
    sx, sy, sz = place_map[item["subject_placement"]]

    # Hero subject (stylized sculptural pedestal + sphere/cone totem)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.48, depth=1.2, location=(sx, sy, sz - 0.3))
    pedestal = bpy.context.active_object
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.45, location=(sx, sy, sz + 0.55))
    orb = bpy.context.active_object
    bpy.ops.object.shade_smooth()

    # Saturation & base color
    sat_colors = {
        "muted_editorial": ((0.55, 0.50, 0.44), (0.38, 0.36, 0.35)),
        "balanced": ((0.45, 0.34, 0.28), (0.68, 0.62, 0.54)),
        "hyper_saturated": ((0.05, 0.95, 0.85), (0.98, 0.10, 0.80)),
    }
    ped_col, orb_col = sat_colors[item["saturation"]]
    ped_mat = bpy.data.materials.new("PedMat")
    set_principled(ped_mat, ped_col, roughness=0.45, metallic=0.1)
    pedestal.data.materials.append(ped_mat)

    orb_mat = bpy.data.materials.new("OrbMat")
    orb_rough = 0.08 if item["highlight_clipping"] == "blown_clip" else 0.42
    set_principled(orb_mat, orb_col, roughness=orb_rough, metallic=0.25)
    orb.data.materials.append(orb_mat)

    # Distractions & composition imbalance
    if item["visual_distraction"] == "magenta_floating_cube":
        bpy.ops.mesh.primitive_cube_add(size=0.55, location=(-sx + (1.4 if sx == 0 else 0), -1.1, 1.5), rotation=(0.4, 0.6, 0.3))
        d = bpy.context.active_object
        dm = bpy.data.materials.new("DistMat")
        set_principled(dm, (1.0, 0.04, 0.72), roughness=0.2)
        dm.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.04, 0.72, 1.0)
        dm.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 3.5
        d.data.materials.append(dm)
    elif item["visual_distraction"] == "right_edge_clutter":
        for idx in range(3):
            bpy.ops.mesh.primitive_ico_sphere_add(radius=0.28, location=(2.2 + idx * 0.35, -0.5 + idx * 0.4, 0.3 + idx * 0.45))
            c = bpy.context.active_object
            cm = bpy.data.materials.new(f"Clut{idx}")
            set_principled(cm, (0.95, 0.85, 0.15), roughness=0.2)
            c.data.materials.append(cm)

    if item["composition_imbalance"] == "left_crowded":
        for idx in range(2):
            bpy.ops.mesh.primitive_cube_add(size=0.7, location=(-2.3, 0.4 + idx * 0.9, 0.35 + idx * 0.65))
            b = bpy.context.active_object
            bm = bpy.data.materials.new(f"Crowd{idx}")
            set_principled(bm, (0.12, 0.13, 0.15), roughness=0.5)
            b.data.materials.append(bm)

    # Color temperature
    temp_rgb = {
        "warm_2900k": (1.0, 0.68, 0.38),
        "neutral_5500k": (1.0, 0.98, 0.95),
        "cool_9000k": (0.58, 0.78, 1.0),
    }[item["color_temperature"]]

    # Light direction + intensity (clipping)
    light_pos = {
        "left_key": (-4.0, -2.5, 3.2),
        "right_key": (4.0, -2.5, 3.2),
        "top_overhead": (0.0, -0.4, 5.2),
        "back_rim": (0.2, 3.6, 2.8),
    }[item["light_direction"]]

    ldata = bpy.data.lights.new("KeyLight", type="AREA")
    ldata.size = 1.2 if item["highlight_clipping"] == "blown_clip" else 2.8
    ldata.color = temp_rgb
    ldata.energy = 2800.0 if item["highlight_clipping"] == "blown_clip" else 380.0
    lobj = bpy.data.objects.new("KeyLight", ldata)
    sc.collection.objects.link(lobj)
    lobj.location = light_pos
    direction = Vector((sx, sy, sz + 0.2)) - Vector(light_pos)
    lobj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()

    # Fill light only when shadow_detail == lifted
    if item["shadow_detail"] == "lifted":
        fdata = bpy.data.lights.new("FillLight", type="AREA")
        fdata.size = 4.0
        fdata.energy = 110.0
        fdata.color = (0.85, 0.90, 1.0)
        fobj = bpy.data.objects.new("FillLight", fdata)
        sc.collection.objects.link(fobj)
        fobj.location = (-light_pos[0] * 0.8, -3.5, 2.0)
        fdir = Vector((sx, sy, sz)) - fobj.location
        fobj.rotation_euler = fdir.to_track_quat("-Z", "Y").to_euler()

    # Camera perspective / lens
    lens_cfg = {
        "wide_18mm": (18.0, (0.0, -2.6, 1.15), (0.0, 0.0, 0.95)),
        "normal_50mm": (50.0, (0.0, -5.2, 1.35), (0.0, 0.0, 0.95)),
        "tele_120mm": (120.0, (0.0, -11.5, 1.5), (0.0, 0.0, 0.95)),
    }[item["perspective"]]
    cdata = bpy.data.cameras.new("Cam")
    cdata.lens = lens_cfg[0]
    cobj = bpy.data.objects.new("Cam", cdata)
    sc.collection.objects.link(cobj)
    cobj.location = lens_cfg[1]
    cdir = Vector(lens_cfg[2]) - Vector(lens_cfg[1])
    cobj.rotation_euler = cdir.to_track_quat("-Z", "Y").to_euler()
    sc.camera = cobj

    # Slight exposure tweak if clipping
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = 1.6 if item["highlight_clipping"] == "blown_clip" else 0.0
    sc.render.filepath = item["out_path"]
    bpy.ops.render.render(write_still=True)
'''


def build_browser_html(spec: dict) -> str:
    temp_css = {
        "warm_2900k": ("#f7efe2", "#261b12", "#b84b24"),
        "neutral_5500k": ("#f4f4f2", "#171716", "#5a5a58"),
        "cool_9000k": ("#eaf2fb", "#0f1c2e", "#2b6cb0"),
    }[spec["color_temperature"]]
    bg, fg, accent = temp_css

    if spec["saturation"] == "hyper_saturated":
        accent = "#ff00cc"
        bg = "#00ffcc" if spec["color_temperature"] != "cool_9000k" else "#0055ff"
    elif spec["saturation"] == "muted_editorial":
        accent = "#7d746d"

    low_contrast = spec["shadow_detail"] == "crushed_black"
    body_color = "#22242a" if (low_contrast and bg == "#eaf2fb") else (
        "#d8d2c7" if low_contrast else fg
    )
    if spec["highlight_clipping"] == "blown_clip":
        bg = "#ffffff"
        body_color = "#eeeeee"

    align_map = {
        "center": ("center", "center", "0 auto"),
        "far_left": ("flex-start", "left", "0"),
        "far_right": ("flex-end", "right", "0 0 0 auto"),
        "top_cropped": ("center", "center", "-48px auto 0 auto"),
    }
    jc, ta, margin = align_map[spec["subject_placement"]]

    distractor_html = ""
    if spec["visual_distraction"] == "magenta_floating_cube":
        distractor_html = '<div style="position:fixed;top:28px;right:36px;width:110px;height:110px;background:#ff00aa;box-shadow:0 0 24px #ff00aa;transform:rotate(18deg);z-index:99;"></div>'
    elif spec["visual_distraction"] == "right_edge_clutter":
        distractor_html = '<div style="position:fixed;bottom:24px;right:18px;display:flex;gap:8px;"><span style="background:#ffe600;color:#000;padding:8px 14px;font-weight:700;">NEW!</span><span style="background:#ffe600;color:#000;padding:8px 14px;font-weight:700;">CLICK</span></div>'

    imbalance_css = ""
    if spec["composition_imbalance"] == "left_crowded":
        imbalance_css = "max-width:340px;margin-left:20px;margin-right:auto;"
    else:
        imbalance_css = f"max-width:680px;margin:{margin};"

    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1280px; height: 720px; overflow: hidden;
    background: {bg}; color: {body_color};
    font-family: Georgia, serif;
    display: flex; align-items: center; justify-content: {jc};
    padding: 48px;
  }}
  .card {{
    {imbalance_css}
    text-align: {ta};
    border-top: 3px solid {accent};
    padding-top: 24px;
  }}
  h1 {{ font-size: 54px; line-height: 1.05; margin-bottom: 18px; color: {fg if spec["highlight_clipping"] != "blown_clip" else "#f4f4f4"}; }}
  p {{ font-family: Arial, sans-serif; font-size: 20px; line-height: 1.5; }}
  .accent-bar {{ width: 96px; height: 10px; background: {accent}; margin-top: 22px; display: inline-block; }}
</style>
</head>
<body>
  {distractor_html}
  <main class="card">
    <h1>Quiet Structure Under Pressure</h1>
    <p>Independent financial strategy, analytical governance, and measured executive clarity across European capital markets.</p>
    <span class="accent-bar"></span>
  </main>
</body>
</html>"""


def random_specs(rng: secrets.SystemRandom, out_dir: Path, count_render: int = 4, count_browser: int = 2) -> list[dict]:
    specs = []
    for i in range(1, count_render + 1):
        specs.append({
            "id": f"render_{i:02d}",
            "channel": "blender_render",
            "out_path": str(out_dir / f"render_{i:02d}.png"),
            "subject_placement": rng.choice(["center", "far_left", "far_right", "top_cropped"]),
            "light_direction": rng.choice(["left_key", "right_key", "top_overhead", "back_rim"]),
            "highlight_clipping": rng.choice(["blown_clip", "controlled"]),
            "shadow_detail": rng.choice(["crushed_black", "lifted"]),
            "color_temperature": rng.choice(["warm_2900k", "neutral_5500k", "cool_9000k"]),
            "saturation": rng.choice(["muted_editorial", "balanced", "hyper_saturated"]),
            "perspective": rng.choice(["wide_18mm", "normal_50mm", "tele_120mm"]),
            "visual_distraction": rng.choice(["magenta_floating_cube", "right_edge_clutter", "none"]),
            "composition_imbalance": rng.choice(["left_crowded", "balanced"]),
        })
    for i in range(1, count_browser + 1):
        specs.append({
            "id": f"browser_{i:02d}",
            "channel": "browser_screenshot",
            "out_path": str(out_dir / f"browser_{i:02d}.png"),
            "subject_placement": rng.choice(["center", "far_left", "far_right", "top_cropped"]),
            "light_direction": "n/a_2d_ui",
            "highlight_clipping": rng.choice(["blown_clip", "controlled"]),
            "shadow_detail": rng.choice(["crushed_black", "lifted"]),
            "color_temperature": rng.choice(["warm_2900k", "neutral_5500k", "cool_9000k"]),
            "saturation": rng.choice(["muted_editorial", "balanced", "hyper_saturated"]),
            "perspective": "orthographic_dom",
            "visual_distraction": rng.choice(["magenta_floating_cube", "right_edge_clutter", "none"]),
            "composition_imbalance": rng.choice(["left_crowded", "balanced"]),
        })
    return specs


def generate_batch(batch_name: str, rng: secrets.SystemRandom) -> None:
    bdir = ROOT / batch_name
    inputs = bdir / "inputs"
    priv = bdir / "private_manifest"
    inputs.mkdir(parents=True, exist_ok=True)
    priv.mkdir(parents=True, exist_ok=True)

    specs = random_specs(rng, inputs)
    render_specs = [s for s in specs if s["channel"] == "blender_render"]
    browser_specs = [s for s in specs if s["channel"] == "browser_screenshot"]

    with tempfile.TemporaryDirectory() as tmp:
        tmp_path = Path(tmp)
        worker_py = tmp_path / "worker.py"
        worker_py.write_text(BLENDER_WORKER, encoding="utf-8")
        args_json = tmp_path / "specs.json"
        args_json.write_text(json.dumps(render_specs), encoding="utf-8")

        subprocess.run(
            [str(BLENDER_BIN), "-b", "--factory-startup", "--python", str(worker_py), "--", str(args_json)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

        # Serve browser HTML locally and capture via Chrome headless
        for bs in browser_specs:
            html_file = tmp_path / f"{bs['id']}.html"
            html_file.write_text(build_browser_html(bs), encoding="utf-8")

        handler = partial(SimpleHTTPRequestHandler, directory=str(tmp_path))
        srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        port = srv.server_address[1]
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        try:
            for bs in browser_specs:
                url = f"http://127.0.0.1:{port}/{bs['id']}.html"
                subprocess.run(
                    [
                        str(CHROME_BIN),
                        "--headless=new",
                        "--disable-gpu",
                        "--window-size=1280,720",
                        "--hide-scrollbars",
                        f"--screenshot={bs['out_path']}",
                        url,
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        finally:
            srv.shutdown()

    (priv / "ground_truth.json").write_text(json.dumps(specs, indent=2), encoding="utf-8")
    print(f"[{batch_name}] Generated {len(render_specs)} renders + {len(browser_specs)} browser captures in {inputs}")


if __name__ == "__main__":
    rng = secrets.SystemRandom()
    generate_batch("native", rng)
    generate_batch("enhanced", rng)
