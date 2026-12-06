# Phase 3.2 — Creative Capability Integration & Foundational Validation Report

**Date:** 2026-12-05  
**Workspace:** `C:/Users/Lenovo/AI-Harness-Lab/creative-development-lab`

## 1. Creative Pack & Adapted Tooling Summary

- **Project-Scoped 6-Skill Pack (`.agents/skills/`):** `art-direction-planning`, `cinematography-camera`, `lighting-color-compositing`, `blender-production-tech-art`, `creative-web-motion`, `visual-critic`.
- **Index & Attribution:** [creative-pack/README.md](../creative-pack/README.md), [creative-pack/LICENSE_AND_ATTRIBUTION.md](../creative-pack/LICENSE_AND_ATTRIBUTION.md), [docs/phase-3.2-reconciliation.md](phase-3.2-reconciliation.md).
- **Adapted Scripts Verified Live on Blender `5.3.0` via `blender_mcp_shim.py` (`execute_blender_code`):**
  - Executed `13/13` adapted `proyecto26/blender-ai-plugin` scripts in live Blender `5.3.0`: `setup_collections`, `scene_audit`, `light_rig` (`studio_3pt`), `camera_rig` (`CAM_Hero`), `comp_grade` (`cinematic`), `validate_asset` (flagged un-unwrapped empty UV map as `FAIL`, confirming check integrity), `clash_audit` (`PASS`), `capture_views` (`contact_sheet=True`), `shot_list`, `preview_frames`, `flicker_check` (`pass` when `sheet=False` / isolated frames dir), `ref_board`, `compare_to_refs` (`match`).
  - Executed `creative-pack/scripts/image_sanity_check.py` (wrapping `brilliant-blender-skill/blender_cinematic/imaging.py`) on Exp 0A renders and browser captures (`Exit=2` on low-detail/flat synthetic test frames, `Exit=0` on clean frames).
- **Important Runtime Caveats Discovered During Testing:**
  1. `blender-mcp` `look` offloads PNGs to `.system_generated/steps/*/media_0.png` — Hydrogen does **not** see pixels until `read_file` is called on that path.
  2. `bpy.ops.wm.read_factory_settings()` is blocked by `mcp-for-blender` (protects addon preferences); disposable scenes must use `bpy.ops.wm.read_homefile(use_empty=True)` or collection isolation.
  3. `bpy.context.active_object` can be missing inside MCP socket callbacks; build geometry directly via `bmesh` + `bpy.data.objects.new()`.
  4. `preview_frames.py` writes `contact_sheet.png` in the same `out_dir`, causing `flicker_check.py` (`dir=...`) to raise `ValueError("all frames must have the same size")` unless `sheet=False` or frames are separated.

---

## 2. Experiment 0A — Native vs Creative-Pack Blind Visual Perception

Both reviews used fresh-context `reviewer` subagents (`Model: inherit`, zero shell/edit tools) with no access to `private_manifest/ground_truth.json` (generated at runtime via `secrets.SystemRandom()`).

| Metric | Native Baseline (`exp0a/native`) | Enhanced Pack (`exp0a/enhanced`) |
|---|---|---|
| **Subagent** | `ea74862d-b3b8-466b-9f7d-90dd4b1f41e0` | `66ce59f1-635b-42fc-be42-4df3a729a843` |
| **Overall Enum Classification** | `48/63` (**76.2%**) | `47/63` (**74.6%**) |
| `subject_placement` | `6/7` (86%) | `7/7` (100%) |
| `light_direction` | `5/7` (71%) | `4/7` (57%) |
| `highlight_clipping` | `7/7` (100%) | `6/7` (86%) |
| `shadow_detail` | `5/7` (71%) | `6/7` (86%) |
| `color_temperature` | `6/7` (86%) | `6/7` (86%) |
| `saturation` | `4/7` (57%) | `2/7` (29%) |
| `perspective` | `4/7` (57%) | `6/7` (86%) |
| `visual_distraction` | `6/7` (86%) | `5/7` (71%) |
| `composition_imbalance` | `5/7` (71%) | `5/7` (71%) |

**Honest Interpretation:**
- **Direct pixel perception is verified in Native Hydrogen** across headless Blender renders, `look` viewport captures, and browser screenshots (e.g., Native read exact verbatim page copy, identified yellow `"NEW!"`/`"CLICK"` clutter, cylinder faceting, raytracing shadow noise, and viewport gizmos without any metadata).
- **Raw enum accuracy did NOT improve** with the creative pack (`74.6%` vs `76.2%`), partly due to synthetic generator interactions (`tele_120mm` cropping out `magenta_floating_cube` in `enhanced/render_01`, `AgX` tone mapping compressing `blown_clip` below `0.96` in `enhanced/render_02`, and `blown_clip` overriding background/ink colors in `enhanced/browser_01`).
- **Where the Creative Pack added real, observable value:**
  1. **Quantitative pre-gate grounding:** Citing `image_sanity_check.py` caught flat wash-out (`contrast=0.0455`, `edge_density=0.00025`), crushed blacks (`pct_near_black=0.1047`), and WCAG contrast failure (`pct_near_white=0.9562`, ~1.1:1 contrast).
  2. **Gated hierarchy & Defect-vs-Style discipline:** Explicitly blocked downstream gates when Gate 1 (`Composition`) failed, separated `INTENTIONAL_STYLE` from `DEFECT`, and flagged `craft-floor.md` violations (zero-offset glowing halo, geometry tangents).
  3. **Overhead cost:** Enhanced loaded 5 reference files + `pregate_sanity.json` and produced longer structured critiques (~2.5x output volume), confirming progressive on-demand loading is essential.

---

## 3. Experiment 0B — Blender-to-Web Camera Parity

**Scene & Sequence:** Simple placeholder architectural threshold (`SM_Floor`, `SM_BackWall`, `SM_Portal_*`, `SM_Occlusion_Pillar`, `SM_Hero_Pedestal`, `SM_Hero_Orb`, `SM_Marker_Right`), 101-frame sequence (`28mm → 65mm` focal-length ramp, dolly, lateral sweep behind foreground occlusion pillar at `p=0.50`, independent `EMP_CamTarget`, settled hero composition at `p=1.00`).

| Checkpoint `p` | Pos Error (m) | Quat Angle Err | FOV Error (deg) | SSIM (Blender vs Three.js) | Structural Edge IoU | Draw Calls / Tris |
|---|---:|---:|---:|---:|---:|---:|
| `0.00` | `0.000000` | `0.000000` | `0.00000` | `0.8656` | `0.5018` | `9` / `416` |
| `0.25` | `0.000000` | `0.000000` | `0.00000` | `0.8067` | `0.3997` | `9` / `416` |
| `0.50` *(occlusion)* | `0.000000` | `0.000001` | `0.00000` | `0.6851` | `0.4664` | `9` / `416` |
| `0.75` | `0.000000` | `0.000001` | `0.00000` | `0.9057` | `0.5568` | `9` / `416` |
| `1.00` *(settled)* | `0.000000` | `0.000000` | `0.00000` | `0.8003` | `0.5540` | `9` / `416` |

- **Reverse Scroll (`0.75 → 0.50 → 0.25 → 0.00`):** `0.0` m position error, `0.0°` FOV error.
- **Console / Page Errors:** `0` console errors, `0` page errors.
- **Resource Cleanup (`destroy()`):** `geometries` dropped `9 → 0`, `destroyed: true`.
- **Reduced Motion (`prefers-reduced-motion: reduce`):** Input `p=0.38` snapped cleanly to discrete stop `p=0.50`.
- **Mobile Viewport (`390×844`):** Cleanly rendered (`p=1.0`, `aspect=0.46209`), **exposing a real responsive-framing limitation**: strict `VERTICAL` sensor fit (`fovY=17.71°`) shrinks horizontal FOV on portrait phones and crops the left/right sides of the hero sphere and accent marker.

---

## 4. Known Limitations

1. **Responsive Portrait Framing:** Strict Blender `VERTICAL` sensor-fit crops horizontally on `9:19.5` phones; Experiment 1/2 must add aspect-aware FOV scaling or portrait-specific camera framing offsets.
2. **Shading/Shadow Parity:** Three.js lighting in Exp 0B deliberately used directional + hemisphere fill without shadow maps (camera/projection parity test), yielding visual contrast differences vs Blender EEVEE area-light soft shadows.
3. **Unverified Native `browser` Subagent Capture vs Headless Playwright:** Exp 0B browser screenshots were captured deterministically via Python Playwright; Antigravity's `browser` subagent path was not used for pixel-timed scroll capture (Playwright gives tighter rAF synchronization).
4. **Unverified Production Capabilities Deferred to Later Experiments:** SAM 2 matting, Depth Anything V2 Small displacement, KTX2/Draco compression, real portrait identity preservation, and physical mobile Safari/Android scroll feel remain untested.

---

## 5. Reproduction Instructions

```powershell
# 1. Verify Blender 5.3 + adapted scripts (requires Blender open with MCP server started)
# Or run Exp 0A blind image sanity pre-gate:
python experiments/exp0a/generate_exp0a.py
python experiments/exp0a/score_exp0a.py

# 2. Rebuild Exp 0B Blender scene, GLB, camera export, and 5 reference PNGs:
& "D:\Games\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python experiments/exp0b-camera-parity/blender/build_parity_scene.py
Copy-Item experiments/exp0b-camera-parity/exported/scene.glb experiments/exp0b-camera-parity/web/public/assets/scene.glb -Force
Copy-Item experiments/exp0b-camera-parity/exported/camera_sequence.json experiments/exp0b-camera-parity/web/public/assets/camera_sequence.json -Force

# 3. Build web bundle & run Playwright parity suite:
cd experiments/exp0b-camera-parity/web
npm install
npm run build
cd ..
python verify_parity.py
```
