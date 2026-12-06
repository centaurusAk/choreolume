#!/usr/bin/env python3
"""Verify Blender-to-Web camera parity for Experiment 0B via Playwright."""
from __future__ import annotations

import json
import math
import sys
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

EXP0B = Path(__file__).resolve().parent
DIST_DIR = EXP0B / "web" / "dist"
BLENDER_FRAMES = EXP0B / "exported" / "blender_frames"
CAPTURES_DIR = EXP0B / "browser_frames"
CAPTURES_DIR.mkdir(parents=True, exist_ok=True)

REPO_ROOT = EXP0B.parents[1]
VENDOR_ROOT = REPO_ROOT / "creative-pack" / "scripts"
UPSTREAM_BBS = REPO_ROOT / "upstream" / "brilliant-blender-skill"
if (UPSTREAM_BBS / "blender_cinematic" / "imaging.py").exists():
    sys.path.insert(0, str(UPSTREAM_BBS))
    from blender_cinematic.imaging import ssim  # noqa: E402
else:
    sys.path.insert(0, str(VENDOR_ROOT))
    from vendor.imaging import ssim  # noqa: E402


def quat_dot(a: list[float], b: list[float]) -> float:
    return abs(sum(x * y for x, y in zip(a, b)))


def pos_dist(a: list[float], b: list[float]) -> float:
    return math.sqrt(sum((x - y) ** 2 for x, y in zip(a, b)))


def edge_iou(img_a_path: Path, img_b_path: Path) -> float:
    """Compute structural edge overlap (dilated gradient mask IoU) independent of lighting/material shading."""
    def edge_mask(p: Path) -> np.ndarray:
        with Image.open(p) as im:
            arr = np.asarray(im.convert("L"), dtype=np.float32) / 255.0
        gy, gx = np.gradient(arr)
        g = np.sqrt(gx ** 2 + gy ** 2) > 0.035
        # 1-px dilation to tolerate minor anti-aliasing subpixel shifts
        pad = np.pad(g, 1, mode="constant")
        dil = (
            pad[:-2, 1:-1] | pad[2:, 1:-1] | pad[1:-1, :-2] | pad[1:-1, 2:] | g
        )
        return dil

    ma = edge_mask(img_a_path)
    mb = edge_mask(img_b_path)
    inter = float((ma & mb).sum())
    union = float((ma | mb).sum())
    return round(inter / union, 4) if union > 0 else 1.0


def build_comparison_sheet(pairs: list[tuple[str, Path, Path]], out_path: Path) -> None:
    w, h = 480, 270
    sheet = Image.new("RGB", (w * 2, h * len(pairs)), (20, 22, 26))
    draw = ImageDraw.Draw(sheet)
    for row, (label, bl_p, br_p) in enumerate(pairs):
        with Image.open(bl_p) as ibl, Image.open(br_p) as ibr:
            sheet.paste(ibl.convert("RGB").resize((w, h)), (0, row * h))
            sheet.paste(ibr.convert("RGB").resize((w, h)), (w, row * h))
        draw.rectangle([4, row * h + 4, 210, row * h + 24], fill=(10, 12, 15))
        draw.text((8, row * h + 7), f"Blender {label}", fill=(245, 241, 232))
        draw.rectangle([w + 4, row * h + 4, w + 210, row * h + 24], fill=(10, 12, 15))
        draw.text((w + 8, row * h + 7), f"Three.js {label}", fill=(245, 241, 232))
    sheet.save(out_path)


def main() -> int:
    seq = json.loads((EXP0B / "exported" / "camera_sequence.json").read_text(encoding="utf-8"))
    frames_by_p = {round(f["p"], 2): f for f in seq["frames"]}
    checkpoints = [0.00, 0.25, 0.50, 0.75, 1.00]

    handler = partial(SimpleHTTPRequestHandler, directory=str(DIST_DIR))
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = srv.server_address[1]
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()

    report: dict = {"checkpoints": [], "reverse_scroll": [], "console_errors": [], "page_errors": []}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                headless=True,
                args=["--enable-webgl", "--ignore-gpu-blocklist"],
            )

            # 1. Desktop 960x540 (16:9 matching Blender render aspect)
            ctx = browser.new_context(viewport={"width": 960, "height": 540}, device_scale_factor=1)
            page = ctx.new_page()
            page.on("console", lambda msg: report["console_errors"].append(msg.text) if msg.type == "error" else None)
            page.on("pageerror", lambda err: report["page_errors"].append(str(err)))

            page.goto(f"http://127.0.0.1:{port}/?hud=0", wait_until="networkidle")
            page.wait_for_function("() => window.__parity && window.__parity.getState().ready === true && window.__parity.getState().renderInfo.calls > 0")
            page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")

            pairs = []
            for p in checkpoints:
                page.evaluate("(p) => window.__parity.scrollToProgress(p)", p)
                page.wait_for_function(
                    "(p) => Math.abs(window.__parity.getState().progress - p) < 0.002 && window.__parity.getState().renderInfo.calls > 0", arg=p
                )
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(150)
                st = page.evaluate("() => window.__parity.getState()")
                tag = f"p{int(round(p * 100)):03d}"
                br_png = CAPTURES_DIR / f"browser_{tag}.png"
                bl_png = BLENDER_FRAMES / f"blender_{tag}.png"
                page.screenshot(path=str(br_png))

                expected = frames_by_p[round(p, 2)]
                dp = pos_dist(st["cameraPos"], expected["three_pos"])
                dq = 1.0 - quat_dot(st["cameraQuat"], expected["three_quat_xyzw"])
                dfov = abs(st["fovY"] - expected["fov_y_deg"])
                sim = round(ssim(br_png, bl_png), 4)
                eiou = edge_iou(br_png, bl_png)

                report["checkpoints"].append({
                    "p": p,
                    "pos_error_m": round(dp, 6),
                    "quat_angle_err": round(dq, 6),
                    "fov_error_deg": round(dfov, 5),
                    "aspect": st["aspect"],
                    "ssim": sim,
                    "edge_iou": eiou,
                    "renderInfo": st["renderInfo"],
                })
                pairs.append((tag, bl_png, br_png))

            build_comparison_sheet(pairs, EXP0B / "parity_comparison_sheet.png")

            # 2. Reverse scrolling determinism test
            for p in [0.75, 0.50, 0.25, 0.00]:
                page.evaluate("(p) => window.__parity.scrollToProgress(p)", p)
                page.wait_for_function(
                    "(p) => Math.abs(window.__parity.getState().progress - p) < 0.002", arg=p
                )
                page.wait_for_timeout(80)
                st = page.evaluate("() => window.__parity.getState()")
                expected = frames_by_p[round(p, 2)]
                report["reverse_scroll"].append({
                    "p": p,
                    "pos_error_m": round(pos_dist(st["cameraPos"], expected["three_pos"]), 6),
                    "fov_error_deg": round(abs(st["fovY"] - expected["fov_y_deg"]), 5),
                })

            # 3. Resource cleanup verification
            before_dispose = page.evaluate("() => window.__parity.getState().renderInfo")
            after_dispose = page.evaluate("() => { window.__parity.destroy(); return window.__parity.getState(); }")
            report["cleanup"] = {
                "before": before_dispose,
                "after_destroyed": after_dispose["destroyed"],
                "after_renderInfo": after_dispose["renderInfo"],
            }
            ctx.close()

            # 4. Reduced motion fallback test
            rm_ctx = browser.new_context(viewport={"width": 960, "height": 540}, reduced_motion="reduce")
            rm_page = rm_ctx.new_page()
            rm_page.goto(f"http://127.0.0.1:{port}/?hud=1", wait_until="networkidle")
            rm_page.wait_for_function("() => window.__parity && window.__parity.getState().ready === true")
            rm_page.evaluate("() => window.__parity.scrollToProgress(0.38)")
            rm_page.wait_for_timeout(120)
            rm_state = rm_page.evaluate("() => window.__parity.getState()")
            rm_page.screenshot(path=str(CAPTURES_DIR / "browser_reduced_motion.png"))
            report["reduced_motion"] = {
                "reducedMotionFlag": rm_state["reducedMotion"],
                "input_p": 0.38,
                "snapped_p": rm_state["progress"],
            }
            rm_ctx.close()

            # 5. Mobile viewport (390x844) test
            mob_ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            mob_page = mob_ctx.new_page()
            mob_page.on("console", lambda msg: report["console_errors"].append(msg.text) if msg.type == "error" else None)
            mob_page.goto(f"http://127.0.0.1:{port}/?hud=1&p=1", wait_until="networkidle")
            mob_page.wait_for_function("() => window.__parity && window.__parity.getState().ready === true")
            mob_page.wait_for_timeout(150)
            mob_state = mob_page.evaluate("() => window.__parity.getState()")
            mob_page.screenshot(path=str(CAPTURES_DIR / "browser_mobile_p100.png"))
            report["mobile_viewport"] = {
                "viewport": [390, 844],
                "progress": mob_state["progress"],
                "aspect": mob_state["aspect"],
                "fovY": mob_state["fovY"],
            }
            mob_ctx.close()

            browser.close()
    finally:
        srv.shutdown()

    (EXP0B / "parity_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if not report["console_errors"] and not report["page_errors"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
