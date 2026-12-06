# Phase 3.2 Step 1 — Environment & Upstream Reconciliation

**Date:** 2026-12-05  
**Workspace:** `C:/Users/Lenovo/AI-Harness-Lab/creative-development-lab`

## 1. Blender MCP & Local Toolchain Verification

- **Installed Blender:** `Blender 5.3.0` at `D:\Games\Blender Foundation\Blender 5.3\blender.exe`.
- **Installed MCP Server:** `mcp-for-blender` v`2.5.0` (invoked via `uvx mcp-for-blender --host localhost --port 9876`).
- **Installed Blender Addon:** `"Interface: Blender MCP"` (`C:\Users\Lenovo\AppData\Roaming\Blender Foundation\Blender\5.3\scripts\addons\blender_mcp.py`), addon version `(2, 2)`, protocol version `18` (`up_to_date: true`, `telemetry_consent: false`).
- **Resolution of `ahujasid/blender-mcp` vs `mcp-for-blender`:** They are the **same upstream project**. `mcp-for-blender` is Siddharth Ahuja's PyPI distribution (`2.5.0`) that connects to the `MCP for Blender` v`2.2` addon (`SPDX-License-Identifier: GPL-3.0-or-later`).
- **External Libraries/Generators Status (all `off`):** `polyhaven: off`, `sketchfab: off`, `polypizza: off`, `tripo: off`, `hunyuan3d: off`, `hyper3d: off`, `meshy: off`, `worldlabs: off`, `media.image: off`, `media.video: off`.
- **Addon Socket Capabilities (13):** `bpy_api_lookup`, `describe_node_type`, `drain_human_activity`, `execute_code`, `get_addon_info`, `get_object_info`, `get_scene_info`, `get_telemetry_consent`, `get_viewport_screenshot`, `get_world_state_snapshot`, `list_scene_items`, `pick_viewport_object`, `set_telemetry_consent`.
- **MCP Tools Exposed to Antigravity (12):**
  - Active/Local: `get_addon_status`, `disable_telemetry`, `get_scene_info`, `execute_blender_code`, `look`, `record_trajectory_feedback`
  - External/Optional (disabled/off in addon): `search_assets`, `import_asset`, `generate_3d`, `generate_gaussian_world`, `generate_image`, `generate_video`
- **Local Web/Imaging Runtime:** Python `3.11.0` (`Pillow 12.2.0`, `numpy 2.4.2`), Node `v24.13.1`, Google Chrome (`chrome.exe`), Microsoft Edge (`msedge.exe`), plus built-in Antigravity `browser` subagent and `chrome-devtools-plugin`.

### Tooling Compatibility Distinction vs `proyecto26/blender-ai-plugin`

| Capability | `blender-ai-plugin` (Official Blender Lab MCP) | Local `mcp-for-blender` (`2.5.0` / Addon `2.2`) | Adapter Strategy |
|---|---|---|---|
| Execute `bpy` | `execute_blender_code` (expects returned `result` dict) | `execute_blender_code` (captures `stdout`, requires `print(json.dumps(...))`) | Thin runner wrapper calls `runpy.run_path(..., init_globals={"ARGS": ...})["result"]` and prints JSON to stdout |
| Scene inspection | `get_objects_summary`, `get_object_detail_summary` | `get_scene_info(fields=...)`, or `execute_blender_code` | Map via adapter doc + `scene_audit.py` |
| Viewport / camera capture | `get_screenshot_of_area_as_image` / `render_viewport_to_path` | `look(mode=..., shading=..., max_size=...)` / `capture_views.py` | Use `look` for interactive inspection; use `capture_views.py` / `blender -b` for deterministic saved PNGs & contact sheets |
| Blender 5.x API | Targets Blender `5.2+` | Running Blender `5.3.0` | Compatible (`scene.render.engine` enum under-reports `CYCLES` statically; assign inside `try/except TypeError`) |

---

## 2. Final Repository Inventory & Inspection Status

### A. 12 Candidate Creative Repositories (`upstream/`)

| Repository | Commit SHA | License | Inspection Depth | Scripts Inspected vs Tested | Notes / Gaps |
|---|---|---|---|---|---|
| `HabrielStark/brilliant-blender-skill` | `be86c7813c7bb5c10d666888ee72e6d2f3cd0c11` | MIT | Full shallow clone; inspected `SKILL.md`, `STATUS.md`, `imaging.py`, `visual_eval.py`, `preflight_hardware.py`, `web_validate_asset.ts` | Inspected only in Phase 3.1; `imaging.py` / `web_validate_asset` patterns reused/tested in Phase 3.2 | Custom MCP/addon not installed (would conflict with `mcp-for-blender`) |
| `MengTo/skills` | `2f8cb46167bec49ee3c4a6ca37972fc065b6b47e` | MIT | **Partial (sparse clone)**: `--filter=blob:limit=100k` checked out all `.md`/`.yaml` & `LICENSE`; 135 MB binary demos/images skipped | Inspected `SKILL.md` & demos metadata; no central test suite | `workflow-progress-screenshots` references missing `scripts/capture.mjs` & `scripts/compare.py`; portrait relight skill relies on paid `Seedream 5.5` / `Fil` |
| `proyecto26/blender-ai-plugin` | `2075bdaec0cf5e788dc2be07b5f1d6c1b8e054be` | MIT | Full shallow clone; inspected agent, director, camera, qa-review, film, ai-handoff, `ref_board.py`, `compare_to_refs.py`, `capture_views.py` | Inspected in 3.1; adapted & **runtime-tested on Blender 5.3** in 3.2 Step 4 | Targets Official MCP tool names; adapted via project shim |
| `DenisHumen/cinema-skills` | `cb163e2e4f806b8fd64faad5229dc71a7c08a6e1` | MIT | Full shallow clone; inspected framing, lens/movement, lighting, roadmap folders | Inspected only (0 runtime tests upstream) | **7 planned folders (`color-grading`, `editing`, etc.) have no `SKILL.md`**; skills contain repo-star/update-check footers stripped in reuse |
| `RobLe3/cc-blender-skill` | `a2634b588e80265e796aa53f8ab178d75105c2af` | MIT | Full shallow clone; inspected `quality-refinement-autoloop`, `v1.4.0-integration.md` | Inspected only (upstream tested on Blender 5.1.1) | Useful dual-MCP adapter reference (`mcp-backends.md`) |
| `oh-ashen-one/blender-agent-skills` | `e45ebb2b4ef29eace83572f083daff94c10215a1` | MIT | Full shallow clone; inspected `concept-target-visual-gate`, `blender-staged-scene-construction` | Inspected only (0 upstream tests) | Strong governance & `from_pydata` staged build pattern |
| `greensock/gsap-skills` | `aed9cfd3277740755f6bfc1155c7aa645403b760` | MIT | Full shallow clone; inspected `gsap-scrolltrigger`, `gsap-performance`, `AGENTS.md` | Inspected in 3.1; applied in Exp 0B | Zero upstream test suite |
| `CloudAI-X/threejs-skills` | `0e181866f095b5f06d005133876e926515390d95` | MIT | Full shallow clone; inspected `threejs-shaders`, `threejs-performance` | Inspected in 3.1; applied in Exp 0B | Targets r186; large (~24 KB/file) markdown; 0 upstream scripts/tests |
| `pbakaus/impeccable` | `fd00b34ef636a3b69b82e500b18370664dc9274e` | Apache-2.0 | Full shallow clone; inspected `SKILL.md`, `craft-floor.md`, `critique-rubric.md`, `animate.md`, `overdrive.md`, `new-work-world.md`, `crates/detect` | Playbooks reused as markdown only; compiled Rust CLI **not executed/installed** | Binary download & hooks excluded per Phase 3.2 decision |
| `skinnye/3d-web-pack` | `cabd2213daf6cbcc4a6d371d20dfdba0329cee49` | MIT | Full shallow clone; inspected `README.md`, `scroll-3d-scene`, `webgl-perf-auditor`, `assets/main.js` | Inspected only (0 upstream tests) | Russian defaults in `webgl-perf-auditor.md`; deprecated `@studio-freight/lenis` package name |
| `Benitoow/cinema-skills` | `b3d96caaf90729f086ce8bfa96654f40fd98e4e5` | MIT | Full shallow clone; inspected `color-script` and skill catalog | Inspected only (0 scripts, 0 tests) | Pure markdown workflow templates |
| `dragoon0x/taste-skills` | `bb8bf6b8bb0b56160ca34846158286855c6f091d` | MIT | Full shallow clone; inspected `screenshot-surgery`, `visual-audit` | Inspected only (0 tests) | Conceptual checklists only |

### B. 6 ComfyUI Evaluation Repositories (`upstream/comfy-eval/`)

Inspected from source only (ComfyUI not installed, weights not downloaded, MCPs not registered):
- `Comfy-Org/comfy-mcp` (`42cf0d1ccec128c9c4c2056b8efa0317d30dc73e`, `AGPL-3.0-or-later OR LicenseRef-Comfy-Commercial`) — 44 tools
- `Comfy-Org/comfy-skills` (`d870a775e9379aa4cd34015b777d6bb022a00b48`, MIT) — 14 skills, cloud + local
- `artokun/comfyui-mcp` (`40f3003620357f67d3fa45ed36c8fbe9ba695d66`, MIT) — 50 `server.tool()` handlers
- `dreamrec/ComfyPilot` (`feeed7c5db549989114405486e0ecc7bacbfabf7`, MIT) — 96 `@tool` definitions
- `SlavaSexton/ComfyUI-Agent-Kit` (`0d259059b55b0cc57ae45b232dbc03281621de35`, Apache-2.0) — 8 GB vs 24 GB model/VRAM reference
- `BuffMcBigHuge/Comfiest` (`55e1715cd7d6fa3364143f5517dcf0339b0d6047`, MIT) — 24 GB baseline, incompatible locally
