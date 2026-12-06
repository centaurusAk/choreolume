---
name: blender-production-tech-art
description: >-
  Drive local Blender 5.3 safely via mcp-for-blender and headless CLI: bmesh/from_pydata construction, staged checkpoints, Blender 5.x API compatibility, multi-angle contact sheets, frame flicker checks, and GLB/KTX2 asset validation. Use for Blender modeling, lookdev, rendering, or export.
license: MIT
---

# Blender Production & Technical Art

Operate local Blender `5.3.0` reliably through `mcp-for-blender` (`execute_blender_code`, `get_scene_info`, `look`) and background `blender -b`.

## Critical Blender 5.3 + `mcp-for-blender` Rules

1. **Tool mapping (`mcp-for-blender` shim):**
   - Use `execute_blender_code` with `creative-pack/scripts/blender_mcp_shim.py` (`run_skill_script(name, args)`) to run `proyecto26/blender-ai-plugin` `ARGS`->`result` scripts and print JSON to stdout.
   - `look` offloads a PNG path to disk (`media_0.png`)—you **must** call `read_file` on that path to inspect actual pixels.
   - Never call `bpy.ops.wm.read_factory_settings()` in live MCP (it kills the addon); use `bpy.ops.wm.read_homefile(use_empty=True)` only for disposable scratch scenes, or operate inside a dedicated collection when user work is open.
2. **Avoid `bpy.context.active_object` and hot-loop `bpy.ops`:** Build geometry via `bmesh` / `mesh.from_pydata` + `bpy.data.objects.new()`, and look up shader nodes by `node.type == "BSDF_PRINCIPLED"`, never localized names.
3. **Blender 5.x API differences:** Use `shade_auto_smooth` / Smooth by Angle (not removed Auto Smooth), compositor Glare (not EEVEE bloom), `scene.compositing_node_group`, and check `scene.render.engine` via `try/except TypeError` (RNA enum under-reports).
4. **Heavy renders:** Offload multi-frame or high-sample Cycles renders to headless `blender -b scene.blend --python ...` so the live GUI remains responsive.

## Reusable Scripts & References (Load On Demand)

- **Staged large scenes & GLB hygiene:** [blender-staged-scene-construction](../../upstream/blender-agent-skills/blender-staged-scene-construction/SKILL.md).
- **Dual-MCP & Blender 5 API notes:** [blender-5-api-notes.md](../../upstream/blender-ai-plugin/skills/blender-mcp-workflow/references/blender-5-api-notes.md) and [mcp-backends.md](../../upstream/cc-blender-skill/plugin/skills/text-to-blender/references/mcp-backends.md).
- **Executable scripts (via `blender_mcp_shim.py`):** `scene_audit`, `setup_collections`, `validate_asset`, `clash_audit`, `capture_views` (`contact_sheet=True`), `preview_frames`, `flicker_check`.
  - *UV prerequisite:* `validate_asset` requires unwrapped UV polygons (or `allow_overlap=True` when intentional); an empty UV layer still fails.
  - *Flicker separation:* Run `preview_frames` with `sheet=False` (or pass an explicit `files=[...]` list / separate `renders/<shot>/` directory) before `flicker_check`, because `contact_sheet.png` in the same folder triggers `all frames must have the same size`.
  - *Explicit `look` loading:* `blender-mcp` `look` returns an offloaded PNG path; always call `read_file` on that path to load pixels into visual context.
- **GLB structural gate:** `web_validate_asset.ts` pattern from `upstream/brilliant-blender-skill/web/web_validate_asset.ts`.
