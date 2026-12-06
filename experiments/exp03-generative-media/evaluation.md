# Experiment 3 — Generative Media Production Evaluation

**Date:** 2026-12-06  
**Scope Preserved Untouched:** Experiment 1 (`exp01-art-direction/`) and Experiment 2 (*Stillroom*, `exp02-cinematic-vertical-slice/`) remain untouched.

## 1. Installed Runtime & Storage Footprint (Option A Approved)

| Component | Path | Observed State / Size |
| --- | --- | --- |
| Pinned WanGP Source | `C:\ai-tools\WanGP` (`5c3d1d9eff572128397cd26bcc5d6adaca38549a`) | Active (`wgp.py`, `--mcp-webui`, `--process`) |
| Isolated Python `.venv` | `C:\ai-tools\WanGP\.venv` | Python `3.11.0`, `torch==2.10.0+cu130`, `wgpkernels==1.5.1+cu130`, `triton-windows==3.7.1.post27`, `diffusers==0.36.0`, `transformers==4.54.0`, `mcp==1.30.0` |
| FFmpeg Binaries | `C:\ai-tools\WanGP\ffmpeg_bins` | `ffmpeg.exe`, `ffprobe.exe`, `ffplay.exe` (`gyan.dev 9.1-essentials`) |
| `fun_camera_1.3B` INT8 Checkpoints | `C:\ai-tools\WanGP\ckpts` | `13/13` SHA-256 verified files (`11.06 GiB`): `wan2.1_fun_control_camera_1.3B_int8_convrot.safetensors`, `umt5-xxl` INT8, `xlm-roberta-large` CLIP bf16, `Wan2.1_VAE`, `Wan2.1_VAE_upscale2x` |
| Local Wheel Staging | `C:\ai-tools\wheels` | `1.89 GB` (resumable `torch` & `wgpkernels` cache) |
| **Total `C:` Footprint** | `WanGP + wheels` | **`19.25 GB`** (`17.36 GB` WanGP + `1.89 GB` wheel cache, inside `<=30 GB` ceiling) |
| System Python / Blender | `python` (`2.11.0+cpu`), Blender `5.3.0` | Verified untouched (`cuda: False` on system Python) |

## 2. Empirical Local Inference Telemetry (`RTX 4070 Laptop GPU`, `8,188 MiB` VRAM, `--profile 4 --attention sdpa`)

| Run | Mode / Transport | Resolution & Length | Steps | Elapsed | Observed GPU / RAM | Camera Mode | Frame Inspection Findings |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`S01` 368p Cold API** (`S01_fun_camera_1.mp4`) | Python `shared.api.init()` (`wangp_batch.py`) | `640×368`, `49f` (`3.06s`), `1.73 MiB` | `20` | `124.59s` (`128.21s` total) | Peak VRAM `6,466 MiB`, Process RAM `9.47 GB` | `zoom_in` (`strength=85`) | Strong axial dolly; masonry, doors, light beam rigid; mild 368p softening on distant bellows/books |
| **`S03` 368p via MCP** (`S03_fun_camera_pan_right.mp4`) | `--mcp-webui` (`127.0.0.1:8000/mcp`) | `640×368`, `49f` (`3.06s`), `1.14 MiB` | `20` | `99.9s` (`101.05s` client) | Single shared `wgp.py` process | `pan_right` (`strength=85`) | **Deficiency found:** `pan_right` pushed foreground fluted glass ribs across the portrait rather than clearing them; background gallery blurred (`edge_density 0.059 -> 0.019`) without end-frame guidance |
| **`S02` 368p Warm MCP** (`S02_fun_camera_arc_left_45.mp4`) | Warm `--mcp-webui` | `640×368`, `49f` (`3.06s`), `1.62 MiB` | `20` | `86.0s` (`86.69s` client) | `4,009 MiB` used / `3,940 MiB` free sampled | `arc_left_45` (`strength=85`) | **Deficiency found:** `45°` leftward arc at strength 85 swung into and wiped the left skylight curtain across the entire frame (`edge_density 0.043 -> 0.014`) |
| **`S01` 480p Warm MCP** (`S01_fun_camera_480p_zoom_in.mp4`) | Warm `--mcp-webui` | `848×480`, `65f` (`4.06s`), `3.71 MiB` | `25` | `344.6s` (`346.62s` client) | `4,396 MiB` used / `3,553 MiB` free sampled | `zoom_in` (`strength=85`) | **Best local result:** Crisp architectural masonry, wood grain, bellows folds, sunlit beams, coherent forward parallax across all `4` inspected frames (`ok: true`, `0` sanity issues) |

## 3. Browser Scrubbing & Deterministic Comparison (`scrub-demo/verify_scrub.py`)

| Clip | Size | Dimensions / GOP | Desktop (`1440×900`) Reverse Parity (`0.7 / 0.35 / 0.0`) | Mobile (`390×844`) Reverse Parity (`0.7 / 0.35 / 0.0`) | Notes |
| --- | --- | --- | --- | --- | --- |
| Blender `S01_fallback.mp4` | `2.70 MiB` (`2,765.8 KB`) | `1280×720`, `96f` (`4.00s`), `gop=1` | `seek_error: 0.0s`, `diff: 0.0` at `0.7/0.35` | `seek_error: 0.0s`, `diff: 0.0` at `0.7/0.35` | Rendered in `23.5s` via Blender 5.3 EEVEE; 100% deterministic camera geometry, zero diffusion hallucination, crisp edges |
| WanGP `S01_fun_camera_480p_scrub.mp4` | **`1.69 MiB` (`1,734.9 KB`)** | `848×480`, `65f` (`4.062s`), `gop=1` | `seek_error: 0.0s`, **`diff: 0.0` (`0.7/0.35`)**, `2.52` (`0.0` poster vs frame0) | `seek_error: 0.0s`, **`diff: 0.0` (`0.7/0.35`)**, `1.05` (`0.0` poster vs frame0) | Re-encoded `gopsize=1` (`libx264 -crf 20`); `0` console/page errors, `0` horizontal overflow; requires HTTP `206 Partial Content` + `seeked`-gated `requestVideoFrameCallback` |
| Google Flow `S01_v1_scrub.mp4` | `7.32 MiB` (`7,491.3 KB`) | `1280×720`, `190f` (`7.917s`), `gop=1` | `seek_error: 0.0s`, **`diff: 0.0` (`0.7/0.35`)**, `1.43` (`0.0`) | `seek_error: 0.0s`, **`diff: 0.0` (`0.7/0.35`)**, `0.74` (`0.0`) | True `720p` (`Veo 3.1 - Lite`) re-encoded `gop=1` (`3,062.1 KB` original); `0` errors, `0` overflow; All-Intra weight (`7.32 MiB` @ 8s) favors shorter `4s` beats or WebCodecs/GOP-tuned segments in production |

## 4. Provider Comparison: Local `fun_camera_1.3B` vs Deterministic Blender vs Google Flow (`Veo 3.1 - Lite`)

- **Local `Wan2.1 Fun Control-Camera 1.3B INT8` (`fun_camera_1.3B`):**
  - *Strengths:* Zero marginal cost, repeatable local CLI/MCP automation (`14` MCP tools validated cleanly on `127.0.0.1:8000/mcp` in ~`86–345s`), reliable on **axial architectural moves (`zoom_in`) at `848×480`** (`S01`).
  - *Observed Limits:* No `end_frame` anchoring (`image_prompt_types_allowed = "TS"` only); struggles when strong camera presets (`arc_left_45` at `85`) meet large foreground curtains (`S02`) or when occlusion-clearing (`S03` fluted glass reveal) requires reasoning around refractive foreground layers and crisp human facial identity. `848×480` requires spatial upscaling or restrained viewport framing for flagship 1080p/4K hero displays.
- **Deterministic Blender 5.3 + Three.js (`S01_fallback.mp4` / Exp 1 approach):**
  - *Strengths:* `23.5s` EEVEE render at true `1280×720`, pixel-accurate geometry, exact spline parity with Three.js camera tracks, zero identity or curtain hallucination. Best used for architectural thresholds, 3D glass refraction dividers, and camera-locked parallax plates.
- **Google Flow `Veo 3.1 - Lite` (`outputs/flow_cloud/`):**
  - *Verified Execution:* Executed Phase 1 (`S01_v1`, `S02_v1`, `S03_v1`), `S03_v2` Start-only retake, and `S01_roomB_v1` ceramics studio repeatability test (**`50` credits spent**, `1,050 -> 1,000` remaining on PRO tier) at `1280×720` (`24 fps`, `190` frames / `7.92s`, `10` credits/shot).
  - *Strengths:* **`S01_v1`** and **`S01_roomB_v1`** (`Blender 5.3 Cycles -> Veo`) both execute clean doorway threshold crossings onto rigid hero objects under steady daylight and preserve centered `9:16` portrait framing (`usable hero` across two distinct architectural rooms; promising, not universally reliable); **`S03_v2`** (Start-only) holds neutral daylight and clears the portrait cleanly at `3.58s` (`f086`, usable `1.50s–7.00s`).
  - *Observed Limitations:* **`S02_v1`** dissolves the suspended center sheet early with minimal rightward camera drift (`~1–4s` atmospheric still animation only); **`S03_v1`** (Start+End with mismatched warm End frame) read visually as a sliding glass pane (`~130 px` pane shift vs `~25 px` head shift) with milky mid-clip smear (`~66%`) and golden light drift, leading the director to reject the full take; **`S03_v2`** changed both End-frame omission and prompt wording together, leaving individual causality unresolved; bottom-right `"Veo"` watermark sits in the `16:9` corner; `8s` `gop=1` transcodes weigh `7.32 MiB`, requiring `3–4s` trimming or tuned GOP for production delivery. See [threshold-dolly-production-recipe.md](../../creative-pack/references/threshold-dolly-production-recipe.md).

## 5. Experiment 3 Conclusion & Next Production Readiness

- **Experiment 3 Concluded (No Further Test Footage or Model Downloads Needed):** Preserve the verified hybrid pipeline: **Blender `5.3.0` / Three.js** (`Exp 1`, `S01_fallback.mp4`, and `Blender -> Veo` start plates), **Google Flow `Veo 3.1 - Lite` (`1,000` credits reserved)** following [threshold-dolly-production-recipe.md](../../creative-pack/references/threshold-dolly-production-recipe.md), and local **`WanGP fun_camera_1.3B` (`848×480`)** strictly for zero-cost axial `zoom_in` framing/timing studies (keep `ti2v_2_2` `+7.50 GB` deferred unless offline 720p local parity is later required).
