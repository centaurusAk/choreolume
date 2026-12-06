# Creative Capability Pack — Provenance, Attribution & Licensing

This project-scoped extension inside `creative-development-lab` reuses and adapts open-source skills, playbooks, and scripts from the pinned upstream repositories under `upstream/`. Original upstream clones and global `dev-harness` remain unmodified.

| Upstream Repository | Pinned Commit SHA | License | Reused / Adapted Components |
|---|---|---|---|
| `proyecto26/blender-ai-plugin` | `2075bdaec0cf5e788dc2be07b5f1d6c1b8e054be` | MIT | `camera_rig.py`, `light_rig.py`, `comp_grade.py`, `ref_board.py`, `compare_to_refs.py`, `capture_views.py`, `scene_audit.py`, `validate_asset.py`, `preview_frames.py`, `flicker_check.py` |
| `HabrielStark/brilliant-blender-skill` | `be86c7813c7bb5c10d666888ee72e6d2f3cd0c11` | MIT | `imaging.py` (`image_sanity`, `ssim`, `salient_palette`, `frame_visual_delta`), `web_validate_asset.ts` pattern |
| `RobLe3/cc-blender-skill` | `a2634b588e80265e796aa53f8ab178d75105c2af` | MIT | Dual-MCP backend compatibility pattern (`mcp-backends.md`) |
| `oh-ashen-one/blender-agent-skills` | `e45ebb2b4ef29eace83572f083daff94c10215a1` | MIT | `concept-target-visual-gate` gated ladder & `visual_review_ledger` pattern; `from_pydata` checkpointing |
| `DenisHumen/cinema-skills` | `cb163e2e4f806b8fd64faad5229dc71a7c08a6e1` | MIT | `camera-framing`, `camera-lens-and-movement`, `camera-lighting`, `direct-scene-breakdown` (repo-star/update footers stripped) |
| `Benitoow/cinema-skills` | `b3d96caaf90729f086ce8bfa96654f40fd98e4e5` | MIT | `color-script`, `shot-list`, `cut-list` |
| `greensock/gsap-skills` | `aed9cfd3277740755f6bfc1155c7aa645403b760` | MIT | `gsap-scrolltrigger`, `gsap-timeline`, `gsap-performance` |
| `CloudAI-X/threejs-skills` | `0e181866f095b5f06d005133876e926515390d95` | MIT | `threejs-shaders`, `threejs-postprocessing`, `threejs-performance`, `threejs-asset-pipeline` |
| `MengTo/skills` | `2f8cb46167bec49ee3c4a6ca37972fc065b6b47e` | MIT | `control-camera-lenses`, `scroll-world-storytelling`, `editorial-portfolio-chapters`, `workflow-score-to-target` (paid Seedream/Fil steps excluded) |
| `pbakaus/impeccable` | `fd00b34ef636a3b69b82e500b18370664dc9274e` | Apache-2.0 | Pure-markdown playbooks (`craft-floor.md`, `critique-rubric.md`, `animate.md`, `overdrive.md`, `new-work-world.md`); compiled CLI/hooks excluded |
| `dragoon0x/taste-skills` | `bb8bf6b8bb0b56160ca34846158286855c6f091d` | MIT | `screenshot-surgery`, `visual-audit` |
| `skinnye/3d-web-pack` | `cabd2213daf6cbcc4a6d371d20dfdba0329cee49` | MIT | Layer separation & perf budget checklist (updated for WebGL2 baseline & `lenis`) |
