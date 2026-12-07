# Project-Scoped Creative Capability Pack

This workspace-scoped extension equips `creative-development-lab` with creative direction, cinematography, Blender 5.3 production tooling, WebGL/GSAP motion engineering, and two-stage visual criticism—without modifying global `dev-harness` or original `upstream/` repositories.

## Discovered Skills (`.agents/skills/`)

| Skill | Responsibility | Primary Upstream Sources |
|---|---|---|
| `art-direction-planning` | User-adaptive creative direction, tailored narrative structures, style bibles, creative approval gates, privacy rules | `impeccable`, `mengto-skills`, `denishumen/cinema-skills`, `benitoow/cinema-skills` |
| `cinematography-camera` | Framing, focal length/sensor-gate math, splines, Blender↔Three.js parity | `denishumen/cinema-skills`, `blender-ai-plugin`, `mengto-skills` |
| `lighting-color-compositing` | Motivated lighting, AgX/compositor grading, Oklab reference continuity | `denishumen/cinema-skills`, `blender-ai-plugin` |
| `blender-production-tech-art` | Blender 5.3 + `mcp-for-blender` adapter, staged `bmesh` builds, contact sheets, flicker/asset gates | `blender-ai-plugin`, `cc-blender-skill`, `blender-agent-skills`, `brilliant-blender-skill` |
| `creative-web-motion` | Hybrid semantic DOM + WebGL2 + GSAP ScrollTrigger choreography & perf/a11y | `gsap-skills`, `threejs-skills`, `impeccable`, `3d-web-pack` |
| `visual-critic` | Deterministic sanity pre-gates + multimodal pixel inspection + gated critique ladder | `brilliant-blender-skill`, `blender-agent-skills`, `blender-ai-plugin`, `impeccable`, `taste-skills`, `mengto-skills` |

## Mode Compatibility

- **Native / Enhanced / HarnessForge:** Skills reside in project `.agents/skills/` and load progressively (discovery metadata only until invoked). Global `~/.gemini/config/` remains untouched.
- **Adapter Scripts:** [creative-pack/scripts/blender_mcp_shim.py](scripts/blender_mcp_shim.py) and [creative-pack/scripts/image_sanity_check.py](scripts/image_sanity_check.py).
- **Capability Index, Brief & Production Recipes:** [CAPABILITY_INDEX.md](CAPABILITY_INDEX.md), [creative-media-production-brief.md](references/creative-media-production-brief.md), and [threshold-dolly-production-recipe.md](references/threshold-dolly-production-recipe.md) (including preserved Blender-to-Veo hybrid workflow and Experiment 3 `S02`/`S03`/`WanGP` limitations).
- **Licensing:** See [LICENSE_AND_ATTRIBUTION.md](LICENSE_AND_ATTRIBUTION.md).
