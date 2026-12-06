# Experiment 3 — Generative Media Production Pipeline

Repeatable local (`WanGP`) + cloud (`Google Flow`) AI-assisted image-to-video pipeline prepared to fuse **Experiment 1's spatial depth & camera architecture** with **Experiment 2's editorial storytelling** (*Stillroom* itself remains preserved untouched).

## Key Artifacts
- **Comparative Evaluation Report:** [evaluation.md](evaluation.md)
- **Capability Index (Project-Scoped):** [creative-pack/CAPABILITY_INDEX.md](../../creative-pack/CAPABILITY_INDEX.md)
- **Hardware Preflight & Model Selection:** [preflight/hardware_preflight.json](preflight/hardware_preflight.json) · [preflight/model_comparison.md](preflight/model_comparison.md)
- **Approved Non-Private 16:9 References (`1280×720`) + Deterministic Fallback:** [reference_contact_sheet.png](references/reference_contact_sheet.png) · [provenance.json](references/provenance.json) · [S01_fallback.mp4](references/S01_fallback.mp4)
- **Portable Shot Manifest & WanGP Queues:** [shots/shot_manifest.json](shots/shot_manifest.json) · [shots/wangp_queue_fun_camera_1.3B.json](shots/wangp_queue_fun_camera_1.3B.json)
- **Generated Cloud & Local Outputs + Inspected Frames:** [outputs/wangp_local/](outputs/wangp_local/) · [outputs/flow_cloud/](outputs/flow_cloud/) · [flow_batch/phase1_run_log.json](flow_batch/phase1_run_log.json)
- **Isolated Browser Scrub Probe:** [scrub-demo/index.html](scrub-demo/index.html) · [scrub-demo/verify_scrub.py](scrub-demo/verify_scrub.py)
- **Agent-Controlled Tools:** [tools/wangp_batch.py](tools/wangp_batch.py) · [tools/mcp_smoke.py](tools/mcp_smoke.py) · [tools/download_fun_camera_ckpts.py](tools/download_fun_camera_ckpts.py) · [tools/render_deterministic_dolly.py](tools/render_deterministic_dolly.py)
- **Google Flow Batch Package (`<=150` cr):** [flow_batch/FLOW_BATCH_GUIDE.md](flow_batch/FLOW_BATCH_GUIDE.md) · [flow_batch/flow_shots.json](flow_batch/flow_shots.json) · [flow_batch/balance_log.txt](flow_batch/balance_log.txt)

## Current Installation & Execution State
- **WanGP Source & Isolated Venv:** `C:\ai-tools\WanGP` (`5c3d1d9eff572128397cd26bcc5d6adaca38549a`), isolated `C:\ai-tools\WanGP\.venv` (`Python 3.11.0`, `torch==2.10.0+cu130`, `wgpkernels==1.5.1+cu130`, `triton-windows==3.7.1.post27`, `mcp==1.30.0`, `gyan.dev` `ffmpeg/ffprobe/ffplay` in `ffmpeg_bins/`). System Python (`2.11.0+cpu`), Blender `5.3.0`, and global `~/.gemini/config` untouched.
- **Approved Model Checkpoints (`11.06 GiB`, SHA-256 verified):** `fun_camera_1.3B` INT8 ConvRot + `umt5-xxl` INT8 + `xlm-roberta-large` CLIP bf16 + `Wan2.1_VAE` + `Wan2.1_VAE_upscale2x`. Total footprint: `17.36 GB` (`WanGP`) + `1.89 GB` (`wheels`) = **`19.25 GB`** (inside `30 GB` ceiling).
- **Local GPU & MCP Validation Complete:**
  - `S01` `zoom_in` (`640×368`, `49f`): `124.59s`, peak VRAM `6,466 MiB`, RAM `9.47 GB`.
  - `S03` `pan_right` (`640×368`, `49f`) via `--mcp-webui` (`127.0.0.1:8000/mcp`): `99.9s`.
  - `S02` `arc_left_45` (`640×368`, `49f`) warm via `--mcp-webui`: `86.0s`.
  - `S01` `zoom_in` (`848×480`, `65f`, `4.062s`, `25` steps) warm via `--mcp-webui`: `344.6s` (`4,396 MiB` used / `3,553 MiB` free sampled).
  - Re-encoded `S01_fun_camera_480p_scrub.mp4` (`1.69 MiB`, `gop=1`) passed `scrub-demo/verify_scrub.py` on desktop (`1440×900`) and mobile (`390×844`) with `0` console/page errors, `0` overflow, `seek_error_s: 0.0`, and `0.0` reverse-seek pixel diff at `0.7` and `0.35`.
- **Google Flow Cloud Production & Repeatability (`flow.google.com` Concluded):** PRO tier (`1,050 -> 1,000` credits remaining, `50` credits spent across `5` × `Veo 3.1 - Lite` `720p · 8s · 16:9 · x1` outputs @ `10` cr/shot). Phase 1 produced [S01_v1.mp4](outputs/flow_cloud/S01_v1.mp4), [S02_v1.mp4](outputs/flow_cloud/S02_v1.mp4), and [S03_v1.mp4](outputs/flow_cloud/S03_v1.mp4); `S03_v2` Start-only retake produced [S03_v2.mp4](outputs/flow_cloud/S03_v2.mp4) (`1,934,061` B, preferred lateral portrait candidate); and Room B repeatability test (`Blender 5.3 Cycles` start -> Flow Veo 3.1 Lite) produced **`usable hero`** [S01_roomB_v1.mp4](outputs/flow_cloud/S01_roomB_v1.mp4) (`1,925,444` B, `1280×720`, `24 fps`, `190f`). Re-encoded [S01_v1_scrub.mp4](outputs/flow_cloud/S01_v1_scrub.mp4) (`7.32 MiB`, `gop=1`) passed `verify_scrub.py` with `seek_error_s: 0.0` and `0.0` reverse diff at `0.7/0.35`. Reusable recipe and all observed `S02`/`S03`/`WanGP` limits are preserved in [threshold-dolly-production-recipe.md](../../creative-pack/references/threshold-dolly-production-recipe.md). See [flow_batch/balance_log.txt](flow_batch/balance_log.txt), [flow_batch/S01_roomB_review.md](flow_batch/S01_roomB_review.md), and [flow_batch/phase1_run_log.json](flow_batch/phase1_run_log.json).

## Repeatable Startup / Invocation / Shutdown Commands
```powershell
# 1. Start single shared WebUI + MCP server on loopback (zero duplicate GPU instances)
Set-Location C:\ai-tools\WanGP
$env:PYTHONIOENCODING = "utf-8"
C:\ai-tools\WanGP\.venv\Scripts\python.exe wgp.py --mcp-webui --profile 4 --attention sdpa --mcp-async --mcp-allow-read-file-system --offline

# 2. Validate & generate over http://127.0.0.1:8000/mcp
C:\ai-tools\WanGP\.venv\Scripts\python.exe experiments\exp03-generative-media\tools\mcp_smoke.py --image-start experiments\exp03-generative-media\references\S01_start_stillroom_threshold.png --camera-mode zoom_in --resolution 832x480 --video-length 65 --steps 25 --generate

# 3. Clean headless batch dry-run or API run (from workspace root; terminate server PID/task cleanly when done)
python experiments\exp03-generative-media\tools\wangp_batch.py --mode cli-dry-run --resolution 832x480 --video-length 65 --steps 25

# 4. Verify scroll-scrub parity on All-Intra MP4
python experiments\exp03-generative-media\scrub-demo\verify_scrub.py --clip-rel "../outputs/wangp_local/S01_fun_camera_480p_scrub.mp4"
```
