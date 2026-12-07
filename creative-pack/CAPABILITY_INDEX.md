# Creative Capability Index (Project-Scoped)

Compact routing directory for `creative-development-lab` spanning native capabilities, project skills, creative profiles, plugins, and generative media backends. Read [creative-media-production-brief.md](references/creative-media-production-brief.md) before configuring new media providers, and consult [threshold-dolly-production-recipe.md](references/threshold-dolly-production-recipe.md) for the verified `S01`/`S01_roomB` doorway-dolly & Blender-to-Veo hybrid workflow and known failure modes.

## 1. Creative Direction, 3D & Web Engineering

| Domain | Capability | Status | Invocation / Routing |
| --- | --- | --- | --- |
| Art Direction & Storyboards | `art-direction-planning` | Active (workspace skill) | `.agents/skills/art-direction-planning/SKILL.md` |
| Camera & Portrait Framing | `cinematography-camera` | Active (workspace skill) | `.agents/skills/cinematography-camera/SKILL.md` |
| Lighting & Colour Grading | `lighting-color-compositing` | Active (workspace skill) | `.agents/skills/lighting-color-compositing/SKILL.md` |
| Blender 5.3 Scenes & Export | `blender-production-tech-art` + Headless Blender `5.3.0` | Verified local (OptiX RTX 4070) | Set `BLENDER_EXE` or ensure `blender` is on `PATH`: `blender -b --factory-startup --python ...` |
| Interactive Blender Bridge | `blender-mcp_blender` (`get_scene_info`, `execute_blender_code`, `look`) | Active MCP (`protocol 18`, addon `2.2`); external `generators`/`media`/`libraries` = `"off"` | Verify with `get_addon_status` first; use headless CLI for heavy OptiX renders |
| Web Motion, Scroll & Fallbacks | `creative-web-motion` + GSAP / Three.js / Playwright Chromium `149` | Active (workspace skill) + verified local | `.agents/skills/creative-web-motion/SKILL.md` |
| Visual Inspection & Quality | `visual-critic` + `image_sanity_check.py` + `read_file` PNG inspection | Active (workspace skill) + verified local (MIT-vendored `imaging.py`) | Run `choreolume_ctl.py doctor` / `check-refs`; run deterministic sanity gates first, then inspect actual pixels with `read_file` |

## 2. Generative Image & Video Backends

| Backend | Role | Status & Entitlement | Routing & Constraints |
| --- | --- | --- | --- |
| Built-in `image-generator` subagent | Concept plates, editorial stills, reference-conditioned editing & character-consistent keyframes | Verified active in Antigravity (`generate_image` tool) | Invoke via `invoke_subagent(TypeName="image-generator", ...)`. Supports `Prompt`, `ImageName`, `AspectRatio` (`1:1,2:3,3:2,3:4,4:3,9:16,16:9`), and `ImagePaths` (reference editing/consistency). No seed/pixel-dimension/batch-`n` flags; exports 1 `.jpg` (`1376×768` at 16:9) per call into parent artifact dir (`~6.5 min` observed). Zero private photos. |
| **WanGP** (`deepbeepmeep/WanGP`) | Primary repeatable local CLI/API/MCP video+image generation | **Installed & Verified** (`5c3d1d9eff572128397cd26bcc5d6adaca38549a`) external runtime (`$WANGP_ROOT`, default `C:/ai-tools/WanGP`); `torch==2.10.0+cu130` + `wgpkernels==1.5.1+cu130` + `fun_camera_1.3B` INT8 (`11.06 GiB`, `19.25 GB` total w/ wheel cache) | `RTX 4070 Laptop 8 GB` (`--profile 4 --attention sdpa`): `S01` `848×480` `65f` in `344.6s` (`zoom_in`), `640×368` `49f` in `86–125s`. Shared MCP (`14` tools): `wgp.py --mcp-webui --profile 4 --attention sdpa --mcp-async --mcp-allow-read-file-system --offline` (`127.0.0.1:8000/mcp`). Headless queue: `wgp.py --process <queue.json>` |
| **Google Flow** | Primary cloud image-to-video (`Veo 3.1 - Lite`) & Blender-to-Veo hybrid destination | **Exp 3 Concluded (`1,000` credits left):** PRO tier (`1,050 -> 1,000`, `50` spent across `5` outputs: `S01_v1`, `S02_v1`, `S03_v1`, `S03_v2`, `S01_roomB_v1`); `Veo 3.1 - Lite` (`720p · 8s · 16:9 · x1`) confirmed **`10 cr/output`** | Batch package under `experiments/exp03-generative-media/flow_batch/`; outputs in `outputs/flow_cloud/` (`1280×720`, `24 fps`). Threshold-dolly recipe + Blender-to-Veo workflow & `S02`/`S03` limits documented in [threshold-dolly-production-recipe.md](references/threshold-dolly-production-recipe.md). Sandbox blocks `setInputFiles` (user uploads in UI picker). |
| **Google Vids** | Secondary cloud video allocation | Cloud entitlement (500 s/mo AI Pro documented; unverified in runtime) | Inspect live UI remaining allocation if Flow quota exhausted |
| **FramePack** | Backup local I2V (6 GB min VRAM) | Not installed (fallback only) | Only evaluate if WanGP cannot fit RTX 4070 Laptop 8 GB cleanly |
| **ComfyUI** | Node-graph specialist / local MCP | Not installed (deferred) | Defer until WanGP lacks a required node workflow |
| `kling-ai`, `invideo`, `canva`, `meshy`, `framer`, `stitch-mcp` | External SaaS plugins & cached MCP schemas | Installed under `~/.gemini/config/plugins/` (disabled/unconfigured except active `framer` MCP; **zero live accounts signed in**) | Reference via `profiles/creative/skills.json` only if explicitly authorized; do not assume active quotas |
| `blender-mcp` `generate_image` / `generate_video` | Addon-hosted external generators | **Off** (`media.image: "off"`, `media.video: "off"`) | Requires MCP-for-Blender Premium or user keys; not relied on |

## 3. Rules Summary
- Keep `%USERPROFILE%\.gemini\config\` untouched unless explicitly approved.
- Never download multi-GB model checkpoints without user approval of exact storage requirements.
- Never run multiple heavy GPU models simultaneously on the 8 GB RTX 4070 Laptop GPU.
- Never upload private subject photographs to any external provider without explicit approval.
