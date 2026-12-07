---
name: cinematography-camera
description: >-
  Author filmic framing, focal lengths, sensor gates, dolly/orbit camera paths, independent look-target tracking, depth of field, and Blender-to-Three.js camera parity. Use when designing shots, camera splines, occlusion transitions, or matching Blender cameras in WebGL.
license: MIT
---

# Cinematography & Camera Direction

Camera motion is not object motion. Every lens choice, framing angle, and dolly move must carry an artistic or functional justification.

## Core Discipline

1. **Dolly vs Zoom:** Prefer physical dolly translation for portrait/architectural parallax; reserve focal-length changes for deliberate perspective compression or match cuts.
2. **Decouple position and orientation:** Drive camera position along an arc-length-parameterized spline $C(p)$ (`getPointAt(p)`), and interpolate a separate `lookAt` target $T(p)$ or quaternion.
3. **Sensor-gate FOV parity:** Convert Blender focal length $f$ and sensor height $h_s$ to Three.js vertical FOV via $\text{fov}_y = 2 \arctan(h_s / (2f)) \cdot \frac{180}{\pi}$, and convert Blender Z-up ($+Z$ up, $-Y$ forward) to Three.js Y-up ($+Y$ up, $-Z$ forward) via $R_x(-90^\circ)$ (i.e. $(x, y, z)_{\text{Blender}} \to (x, z, -y)_{\text{Three}}$).
4. **Portrait-aspect camera framing guard:** Strict `VERTICAL` sensor fit narrows horizontal FOV on portrait viewports (`aspect < 1`, e.g. `390×844`) and crops subjects horizontally. When `aspect < 1`, expand `fovY` via horizontal-fit clamping (`2 * atan(tan(fovY_ref / 2) * (refAspect / max(aspect, 0.45)))`) or apply authored mobile camera/target offsets, and verify a portrait capture.
5. **Occlusion & safe margins:** Verify `occluded_by == []` and keep `subject_screen_coverage` within brief bounds unless intentionally executing a foreground occlusion wipe.

## Reusable Procedures & Scripts (Resolve via `choreolume_ctl.py check-refs`)

Core rules above apply immediately. Optional deep-dive references (fetch selectively with `fetch-upstream --sources denishumen-cinema-skills,mengto-skills,blender-ai-plugin`, or set `$CHOREOLUME_UPSTREAM_DIR`):
- **Shot framing & continuity (180°/30° rules, `denishumen-cinema-skills`, MIT):** [camera-framing](../../../upstream/denishumen-cinema-skills/skills/cinematography/camera-framing/SKILL.md) *(ignore repo update/star footer)*.
- **Lens language & movement (`denishumen-cinema-skills` / `mengto-skills`, MIT):** [camera-lens-and-movement](../../../upstream/denishumen-cinema-skills/skills/cinematography/camera-lens-and-movement/SKILL.md) and [control-camera-lenses](../../../upstream/mengto-skills/agent-skills/3d/control-camera-lenses/SKILL.md).
- **Threshold-dolly recipe & Blender→Veo conditioning:** [threshold-dolly-production-recipe.md](../../../creative-pack/references/threshold-dolly-production-recipe.md) *(downstream: `.agents/choreolume/references/threshold-dolly-production-recipe.md`)*.
- **Executable Blender camera rig & shot list (`blender-ai-plugin`, MIT):** `camera_rig.py` and `shot_list.py` via [blender_mcp_shim.py](../../../creative-pack/scripts/blender_mcp_shim.py).
