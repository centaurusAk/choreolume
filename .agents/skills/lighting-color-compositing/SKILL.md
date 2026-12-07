---
name: lighting-color-compositing
description: >-
  Design motivated lighting rigs, contrast ratios, colour temperatures, AgX tone mapping, Blender 5.x compositor grading, and reference-matched colour continuity. Use when lighting 3D scenes, tuning exposure/shadows, building LUT/grade direction, or eliminating colour drift.
license: MIT
---

# Lighting, Colour & Compositing

Good light is motivated by real or plausible sources and shaped by contrast ratios, colour temperature separation, and disciplined tone mapping—with each choice justified by the approved direction.

## Core Discipline

1. **Shape & ratio first:** Choose key direction, key:fill ratio (`2:1` light, `4:1` natural drama, `8:1+` low-key), rim separation, and negative fill before adding post-effects.
2. **Guard exposure & shadows:** Avoid blown-out specular clipping (`pct_near_white` spikes) and unintentional crushed blacks (`pct_near_black` spikes without fill) unless explicitly motivated.
3. **Blender 5.3 compositor discipline:** Use `scene.compositing_node_group` with `CompositorNodeGlare` (EEVEE bloom is a compositor node in 5.x, not a render flag), `CompositorNodeColorBalance`, and `AgX` view transform.
4. **Quantitative continuity:** Measure renders and browser captures against `style_bible.json` using Oklab palette distance and 1-D EMD luma/saturation histograms.

## Reusable Procedures & Scripts (Resolve via `choreolume_ctl.py check-refs`)

Core rules above apply immediately. Optional deep-dive references (fetch selectively with `fetch-upstream --sources denishumen-cinema-skills,blender-ai-plugin`, or set `$CHOREOLUME_UPSTREAM_DIR`):
- **Motivated lighting fundamentals (`denishumen-cinema-skills`, MIT):** [camera-lighting](../../../upstream/denishumen-cinema-skills/skills/cinematography/camera-lighting/SKILL.md) *(ignore repo update/star footer)*.
- **Blender lighting & compositor skills (`blender-ai-plugin`, MIT):** [lighting](../../../upstream/blender-ai-plugin/skills/lighting/SKILL.md) and [compositing](../../../upstream/blender-ai-plugin/skills/compositing/SKILL.md).
- **Executable Blender scripts via [blender_mcp_shim.py](../../../creative-pack/scripts/blender_mcp_shim.py):**
  - `light_rig` (`studio_3pt`, `golden_hour`, `overcast`, `moonlight`, `horror_practical`, `neon_night`)
  - `comp_grade` (`clean`, `cinematic`, `stylized_bloom`, `noir`)
  - `ref_board` and `compare_to_refs` (Oklab + histogram drift report).
