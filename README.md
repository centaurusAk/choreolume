<p align="center">
  <img src="assets/choreolume-mark.svg" alt="ChoreoLume emblem" width="72" height="72" />
</p>

<h1 align="center">ChoreoLume</h1>
<p align="center"><strong>Intelligence in motion.</strong></p>
<p align="center">A model-independent agentic creative engineering toolkit for art direction, cinematic experiences, 3D production, generative media, and evidence-driven visual refinement.</p>

> **What ChoreoLume is — and is not:** ChoreoLume is an extensible, file-first creative engineering toolkit for **Antigravity** and **Codex** agents (`Python`, `.agents/skills/`, Blender `5.3.0` bridges, media verification gates, and documented workflows). It is **not** a foundation model, a video-generation model, or a fully autonomous creative studio.

---

## 1. Architecture Overview

ChoreoLume separates lightweight portable intelligence (`<= ~15–20 MB` clean clone) from multi-GB runtimes and proprietary assets:

```text
choreolume/
├── .agents/skills/           # 6 portable project-scoped skills (Antigravity & Codex)
├── creative-pack/
│   ├── CAPABILITY_INDEX.md   # Routing directory for skills, Blender, WebGL, WanGP, Flow
│   ├── references/           # Production recipes (threshold-dolly + Blender->Veo) & media brief
│   └── scripts/              # image_sanity_check.py (standalone MIT vendor) & blender_mcp_shim.py
├── scripts/choreolume_ctl.py # Environment doctor, skill listing, downstream init/rollback, smoke gate
├── DEPENDENCIES.json         # Machine-readable pinned upstream & external tool manifest
├── docs/                     # State conventions, downstream integration, Experiment 3 notes
├── experiments/              # Reproducible Exp 0A, Exp 0B, Exp 1, Exp 2 (Stillroom), Exp 3 records
└── tests/                    # Portability, manifest, downstream install/rollback & smoke tests
```

---

## 2. Why This Toolkit Exists

Generative models, 3D DCC tools, and scroll-driven frontend frameworks fail in predictable ways when agents treat prompts or library defaults as guarantees:
- Telephoto `zoom_in` presets fail to cross architectural thresholds (`S01` local vs Flow comparison).
- Mismatched end keyframes pull lighting temperature out of continuity (`S03_v1` ivory → gold drift).
- Browser video scrubgers stall or return stale reverse frames without All-Intra / short-GOP tuning and `seeked`-gated `requestVideoFrameCallback`.
- Desktop `16:9` compositions clip centered subjects when cropped to `9:16` mobile viewports (`Exp 0B`).

ChoreoLume codifies hard-won recipes, deterministic pre-gates, and honest failure boundaries so downstream projects do not re-learn those lessons at production cost.

### Original Contributions vs. Integrated Ecosystem Components

| Component | Classification | Description & Attribution |
| --- | --- | --- |
| Six creative skills (`art-direction-planning`, `cinematography-camera`, `lighting-color-compositing`, `blender-production-tech-art`, `creative-web-motion`, `visual-critic`) | **INTEGRATION / ORIGINAL** | Original synthesis, domain gates, portrait framing guards, and Blender `5.3.0` rules routing selectively to curated MIT / Apache-2.0 upstream references without cloning full upstreams into every project. |
| `scripts/choreolume_ctl.py`, `CAPABILITY_INDEX.md`, Blender→Veo threshold-dolly recipe, `verify_scrub.py`, `verify_parity.py`, `render_deterministic_dolly.py`, `wangp_batch.py`, `mcp_smoke.py`, `Stillroom` (`Exp 2`) | **ORIGINAL** | Authored directly in this project (scene scripts, portability CLI, downstream skill lock/rollback, browser scrub & parity harnesses, and experimental evaluations). |
| `creative-pack/scripts/blender_mcp_shim.py` & `image_sanity_check.py` | **INTEGRATION / ADAPTED** | Thin compatibility wrappers (`blender_mcp_shim.py` adapts `proyecto26/blender-ai-plugin`; `image_sanity_check.py` wraps MIT-vendored `vendor/imaging.py` from `HabrielStark/brilliant-blender-skill`). |
| External tools & upstream skills (`Blender`, `mcp-for-blender`, `Three.js`, `GSAP`, `WanGP`, `Google Flow`, 12 skill repos) | **UPSTREAM** | Retained under their original upstream identities and licenses; never claimed as ChoreoLume inventions. |

---

## 3. Quick Start (Core Toolkit — Zero Downloads, Zero Credits)

Requires **Windows 10/11 (tested)**, **Git**, **Python 3.11+**, plus `Pillow` and `numpy` for image sanity gates (`pip install pillow numpy`):

```powershell
git clone <choreolume-repo-url> choreolume
Set-Location choreolume

python scripts\choreolume_ctl.py doctor
python scripts\choreolume_ctl.py check-refs
python scripts\choreolume_ctl.py list-skills
python scripts\choreolume_ctl.py smoke
python -m unittest discover -s tests -v
```

This core quick start **never** downloads model weights, installs GPU runtimes, registers global MCP servers, or spends Google Flow credits.

---

## 4. Available Project-Scoped Skills

All six skills live under `.agents/skills/` and load progressively (`name` + `description` upfront; `SKILL.md` read on task match):

| Skill | Focus |
| --- | --- |
| `art-direction-planning` | Narrative beat ledgers, style bibles, exclusions, editorial restraint |
| `cinematography-camera` | Rectilinear focal length math, camera tracks, Blender↔Three.js parity, portrait guards |
| `lighting-color-compositing` | Motivated key:fill ratios, colour temperature, Blender `5.3` AgX & compositor grading |
| `blender-production-tech-art` | Headless/MCP Blender `5.3.0`, `bmesh` builds, flicker-check separation, asset gates |
| `creative-web-motion` | Semantic HTML + WebGL2 / GSAP ScrollTrigger + `prefers-reduced-motion` fallbacks |
| `visual-critic` | Deterministic `image_sanity_check.py` pre-gates + direct pixel inspection & review ledgers |

---

## 5. Supported Creative Workflows

- **Architectural Lookdev & Animatics (`Exp 1`):** Headless Blender `5.3.0` (`Cycles`/`EEVEE`) + lookdev refinement + blind multi-candidate review + `flicker_check`.
- **Blender-to-Web Camera Parity (`Exp 0B`):** Export `camera_sequence.json` + `.glb` from Blender and verify browser match in Three.js + Playwright (`verify_parity.py`).
- **Editorial Scroll Narrative (`Exp 2 — Stillroom`):** Static semantic HTML/CSS/JS chapter progression with zero frameworks (`launchable offline directly from experiments/exp02-cinematic-vertical-slice/index.html`).
- **Blender-to-Veo Hybrid Dolly Workflow (`Exp 3`):** Render controlled `1280×720` architectural Start stills in Blender Cycles OPTIX (`AgX`) → generate `Veo 3.1 - Lite` (`Start-only`) threshold crossings in Google Flow → verify `16:9` desktop + `9:16` portrait crops + All-Intra/trimmed browser scrubbing. See [threshold-dolly-production-recipe.md](creative-pack/references/threshold-dolly-production-recipe.md).

---

## 6. Optional Media Production Backends

| Backend | Purpose | Status & Boundary |
| --- | --- | --- |
| **Blender `5.3.0` + `mcp-for-blender`** | Deterministic 3D geometry, Cycles/EEVEE renders, `.glb` & spline export | Optional external desktop install (`BLENDER_EXE`). Addon `v2.2` (`protocol 18`); external cloud generators in addon remain `"off"`. |
| **Google Flow (`Veo 3.1 - Lite`)** | Cloud `720p · 8s · 16:9` I2V (`10` credits/take) | Optional PRO web workflow. Sandbox blocks automated `setInputFiles` (user uploads Start still manually in UI picker). |
| **WanGP (`fun_camera_1.3B` INT8)** | Local offline `848×480` camera-controlled prototyping (`RTX 4070 8 GB`) | Optional external install (`$WANGP_ROOT`, `19.25 GB` external footprint); **not** bundled. Supports `--mcp-webui` (`127.0.0.1:8000/mcp`) & `--process` CLI queues. |
| **Antigravity `image-generator`** | Rapid concept stills & non-private reference edits | Optional native Antigravity subagent; subject to server capacity. |

---

## 7. Antigravity Integration

- ChoreoLume is automatically workspace-scoped when opened as an Antigravity workspace via [AGENTS.md](AGENTS.md) and `.agents/skills/`.
- Compatible with **Native**, **Enhanced** (`dev-harness`), and optional **HarnessForge** modes in `antigravity-harness` without requiring global plugin edits.
- For interactive Blender inspection, verify `blender-mcp_blender` (`get_addon_status`) before relying on `execute_blender_code` / `look`, and offload multi-sample Cycles renders to CLI (`blender -b --python ...`).

---

## 8. Codex Integration

- Codex reads root [AGENTS.md](AGENTS.md) and workspace-scoped `.agents/skills/*/SKILL.md` directly.
- Non-MCP CLI fallbacks exist for every core pipeline step (`scripts/choreolume_ctl.py`, `creative-pack/scripts/image_sanity_check.py`, headless `blender -b`, and `experiments/exp03-generative-media/tools/wangp_batch.py`).
- Cross-agent continuation between Astra and Hydrogen was validated in `Exp 2` and `Exp 3` using persisted `PROJECT-STATE.md` / `docs/project-state.md` checkpoints.

---

## 9. Downstream-Project Integration

Do **not** copy the entire `choreolume` repo into client or portfolio workspaces. Select and track only needed skills:

```powershell
python <path-to-choreolume>\scripts\choreolume_ctl.py init-downstream `
  --dest D:\path\to\downstream-repo `
  --skills art-direction-planning,cinematography-camera,creative-web-motion,visual-critic `
  --include-scripts
```

Full setup, rollback (`remove-downstream`), and `C:`/`D:` drive sharing instructions: [docs/DOWNSTREAM_INTEGRATION.md](docs/DOWNSTREAM_INTEGRATION.md).

---

## 10. Reproducible Experiments (Distributed vs Local Archive)

Large `.blend`/HDRI binaries, raw per-frame dumps, `node_modules`, and generated `.mp4`/`.webm` binaries stay in the local archive (`C:/Users/Lenovo/AI-Harness-Lab/creative-development-lab/`) and are excluded via `.gitignore`. Clean clones retain all scripts, manifests, evaluation reports, `Stillroom` runtime assets, and representative PNG evidence:

| Experiment | Focus | Key Evidence Retained |
| --- | --- | --- |
| **Exp 0A & 0B** | Blind visual perception & Blender↔Three.js camera parity | `experiments/exp0a/exp0a_scoring_report.json`, `experiments/exp0b-camera-parity/parity_comparison_sheet.png`, `verify_parity.py` |
| **Exp 1** | Three architectural lookdev studies + `flicker_check` | `experiments/exp01-art-direction/gallery.html`, `*/before_after_sheet.png`, `build_*.py` |
| **Exp 2 (*Stillroom*)** | Human-centred scroll storytelling & offline launch | `experiments/exp02-cinematic-vertical-slice/index.html` + `assets/` (`OFL.txt` + LoC `.webp`) + `visual_review_ledger.md` |
| **Exp 3** | Native image, Google Flow (`S01..S03`, `S03_v2`, `S01_roomB_v1`), `WanGP` MCP/API, browser scrub | `evaluation.md`, `S01_vs_roomB_pairs.png`, `S01_roomB_crops.png`, `S03_v1_vs_v2_pairs.png`, `scrub_validation.json` |

---

## 11. Demonstrated Capabilities vs Operational Reality

- **Threshold Dolly (`S01_v1` & `S01_roomB_v1`):** Classified honestly as **promising and demonstrated in two examples, not universally reliable**. Both crossed doorway thresholds cleanly (`3.50s–4.83s` in `S01_v1`; `2.25s–3.50s` in `S01_roomB_v1`) under `Start-only` `Veo 3.1 - Lite` and preserved centered `9:16` hero detail.
- **Blender-to-Veo Hybrid Workflow:** Proved fast (`~9.5s` Cycles render @ `192` samples on RTX 4070 → `10` credit `Veo 3.1 - Lite` generation) for exact threshold/window lighting geometry.
- **Deterministic Browser Scrubbing:** All-Intra (`gop=1`) transcodes achieved `seek_error: 0.0s` and `0.0` reverse pixel diff at `35%`/`70%` scroll across `1440×900` and `390×844` viewports (`verify_scrub.py`).

---

## 12. Known Limitations

- **`S02_v1` (Cyanotype Studio):** Dissolved center suspended sheet early with minimal parallax (`~1–4s` atmospheric insert only).
- **`S03_v1` & `S03_v2` (Optical Portrait Reveal):** `S03_v1` (`Start + End` mismatched warm frame) shifted the glass pane (`~130 px`) faster than head motion (`~25 px`), introduced milky mid-clip smear (`~66%`), and drifted warm (full take rejected). `S03_v2` (`Start-only` + revised prompt) restored neutral daylight (`f086` eye clear, `1.50–7.00s` usable), though prompt vs End-frame causality remains coupled and awaits page-crop sign-off.
- **`WanGP` `fun_camera_1.3B` INT8 (`848×480`):** Start-only (`TS`); `zoom_in` stays outside the doorway through `4.0s`; `arc_left_45` (`S02`) wiped foreground curtains across the frame; `pan_right` (`S03`) smeared fluted glass over the face. Suitable for zero-cost framing/timing tests only.
- **Delivery & Platform Constraints:** Full `8s` `gop=1` `720p` MP4s weigh `~7.32 MiB` (`S01_v1_scrub.mp4`), requiring `3–4s` trims or GOP tuning for production bandwidth; Flow downloads retain a subtle bottom-right `"Veo"` watermark; all verification was performed on **Windows** (`Linux`/`macOS` portability is untested).

---

## 13. Hardware Requirements

- **Core Toolkit (`skills`, `doctor`, `smoke`, Web frontend):** Any modern Windows PC with Python `3.11+` (`Pillow`, `numpy`) and Git (plus Node.js `20+` for `exp0b` Vite builds).
- **Optional Blender Cycles / Local WanGP (`fun_camera_1.3B` INT8):** Tested on NVIDIA GeForce RTX 4070 Laptop GPU (`8,188 MiB` VRAM, CUDA `13.1`), `32 GB` system RAM (`12+ GB` free), and `~19.25 GB` free SSD space for `WanGP`.

---

## 14. Dependency Provenance & Licensing

- **Machine-Readable Pins:** See [DEPENDENCIES.json](DEPENDENCIES.json).
- **License Separation:** Original ChoreoLume code, skills, and documentation are licensed under **MIT** ([LICENSE](LICENSE)). Third-party adapted scripts (`vendor/imaging.py` + `vendor/LICENSE`), `Apache-2.0` markdown playbooks, resolved `exp0b` npm packages (`three@0.174.0` MIT, `vite@6.4.6` MIT, `gsap@3.15.1` under GreenSock/Webflow Standard `"no charge"` license `https://gsap.com/standard-license` — not bundled), `OFL` fonts (`InstrumentSerif`), `CC0` Poly Haven metadata, Library of Congress public-domain photography, `Google Flow` watermarked outputs, and external `WanGP Community License 2.0` runtimes remain under their own licenses in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

---

## 15. Contribution Guidelines

- Keep `AGENTS.md` concise and project-scoped; do not inject global rules or force unrelated capabilities on downstream workspaces.
- Preserve failing experiments alongside passing ones (`visual_review_ledger.md`, `evaluation.md`), never commit credentials, private likenesses, model weights, or unreviewed large binaries, and validate portability cleanly via `python -m unittest discover -s tests -v` before proposing changes.
