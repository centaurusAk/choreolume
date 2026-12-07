# ChoreoLume

Creative engineering toolkit for AI coding agents (**Antigravity** and **Codex**). Start with [project state](docs/project-state.md) for current experiment status, evidence, and open production gates. Put downstream work in its own repository rather than modifying completed experiment archives (`experiments/`).

## Selecting a Capability

| Task | Project Skill | Path |
| --- | --- | --- |
| Set visual world, beat ledger, style bible | `art-direction-planning` | `.agents/skills/art-direction-planning/SKILL.md` |
| Choose focal length, camera track, spatial parallax | `cinematography-camera` | `.agents/skills/cinematography-camera/SKILL.md` |
| Shape motivated lighting, exposure, AgX grading | `lighting-color-compositing` | `.agents/skills/lighting-color-compositing/SKILL.md` |
| Build, inspect, render, or export Blender 5.3 scenes | `blender-production-tech-art` | `.agents/skills/blender-production-tech-art/SKILL.md` |
| Build semantic DOM + WebGL2/GSAP + scroll choreography | `creative-web-motion` | `.agents/skills/creative-web-motion/SKILL.md` |
| Run sanity gates and inspect actual output pixels | `visual-critic` | `.agents/skills/visual-critic/SKILL.md` |

## Portability & Runtime Rules

- **Cross-agent discovery:** Read `.agents/skills/<name>/SKILL.md` selectively when needed; do not pre-load every skill upfront. For downstream projects, follow [docs/DOWNSTREAM_INTEGRATION.md](docs/DOWNSTREAM_INTEGRATION.md) (`choreolume_ctl.py init-downstream`) rather than copying the full repository.
- **Tool & reference verification:** Check live tool availability and optional upstream references (`python scripts/choreolume_ctl.py doctor`, `python scripts/choreolume_ctl.py check-refs`, or `get_addon_status` for `blender-mcp_blender`) before assuming Blender, FFmpeg, external `WanGP` (`$WANGP_ROOT`), or optional `upstream/` resources are active. Distinguish detected binaries from working runtime capabilities.
- **Visual verification:** Run `python creative-pack/scripts/image_sanity_check.py <png...>` first, then inspect actual pixels (`read_file` / visual image viewer) before accepting renders, crops, or browser captures.
- **Privacy & rights:** Keep private subject photography and personal biographical files in external authorized workspaces only; preserve attribution and provenance records ([THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)).
