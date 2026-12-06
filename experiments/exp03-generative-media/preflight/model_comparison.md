# Local Generative Media Backend & Model Selection (RTX 4070 Laptop 8 GB)

**Measured Host Baseline (2026-12-06):**
- **GPU:** NVIDIA GeForce RTX 4070 Laptop GPU (`8,188 MiB` VRAM total; `3,871 MiB` free under active IDE/Browser/Blender desktop session; ~`5.5–6.5 GB` free when background GPU apps are minimized), Driver `591.59`, CUDA `13.1`.
- **System RAM:** `31.69 GB` total, **`12.00 GB` free** at baseline.
- **Storage:** `C:\` (`SKHynix NVMe`, **`212.52 GB` free**), `D:\` (`SKHynix NVMe`, `108.87 GB` free).
- **Existing Installations:** No prior WanGP, ComfyUI, FramePack, or HuggingFace model cache. Pinned `deepbeepmeep/WanGP` source at `C:\ai-tools\WanGP` (`5c3d1d9eff572128397cd26bcc5d6adaca38549a`).
- **Python Environment:** System Python `3.11.0` (`torch 2.11.0+cpu`), `uv 0.13.13`. Isolated virtualenv planned at `C:\ai-tools\WanGP\.venv` (`Python 3.11`, `torch==2.10.0+cu130` + `wgpkernels 1.5.1+cu130`).

## Candidate Comparison (Measured HuggingFace Sizes & Memory Fit)

| Model Configuration | Primary Checkpoint (Quantized) | Shared Encoder + VAE Downloads | Total Model Download | Estimated Runtime Fit (3.9–6.5 GB free VRAM / 12 GB free RAM) | Camera Control | License Notes | Decision |
| --- | --- | --- | --- | --- | --- | --- | --- |
| **`fun_camera_1.3B` (Wan2.1 Fun Control-Camera 1.3B INT8 ConvRot)** | `1.59 GB` (`int8_convrot`) | UMT5-XXL INT8 `6.27 GB` + CLIP bf16 `2.22 GB` + Wan2.1 VAE `0.47 GB` + VAE 2x `0.47 GB` | **`11.02 GB`** | **Best fit (`Profile 4`).** DiT (`1.59 GB`) + activations fit comfortably even under multitasking; UMT5 (`6.27 GB`) fits cleanly in `12 GB` free RAM. Fast iteration at `832x480` / `640x360`. | **Native Plücker 3D camera ray trajectories** (`arc_left_45`, `orbit`, `zoom`, custom paths) | WanGP Community License 2.0 (free internal/eval/client production; no SaaS/resale of WanGP) + Alibaba PAI Wan 2.1 Apache-2.0 | **Selected Primary** |
| **`ti2v_2_2` / `ti2v_2_2_fastwan` (Wan 2.2 TI2V 5B INT8)** | `4.87 GB` (`quanto_mbf16_int8`) (+ optional FastWan LoRA) | UMT5-XXL INT8 `6.27 GB` + Wan2.2 VAE `2.63 GB` (reuses UMT5) | **`13.77 GB`** (`+7.50 GB` if Fun Camera already present) | **Tight fit (`Profile 4/5`).** `4.87 GB` DiT + `2.63 GB` VAE exceeds `3.87 GB` multitask free VRAM unless desktop GPU apps are closed (`~5.5+ GB` free) or aggressive MMGP sequential layer offload is used. | Prompt-driven camera motion (no explicit Plücker ray control) | WanGP Community License 2.0 + Wan 2.2 Apache-2.0 | **Selected Secondary (once weights approved & desktop GPU apps minimized)** |
| **`ltxv_distilled` (LTX-Video 0.9.8 Distilled 13B INT8)** | `12.30 GB` (`quanto_bf16_int8`) | LTXV VAE `2.32 GB` + T5-XXL `~5–10 GB` | **`~20+ GB`** | **Over RAM budget.** `12.30 GB` DiT exceeds `12.00 GB` free system RAM, causing heavy SSD page-file thrashing during offload. | Text prompt only in 0.9.8 | LTX-Video Open Rail / Community License | **Rejected for initial 8 GB slice** |
| **`i2v_2_2_Enhanced_Lightning_v2` (Wan 2.2 14B Dual FP8)** | `26.62 GB` (`13.31` HIGH + `13.31` LOW) | UMT5 `6.27 GB` + CLIP `2.22 GB` + VAE `0.47 GB` | **`~35.6 GB`** | **Infeasible without swap thrashing.** Dual 14B FP8 experts exceed physical free RAM more than 2x. | Prompt / step distilled | Wan 2.2 Apache-2.0 + custom merge | **Rejected** |
| **FramePack (`lllyasviel/FramePack`)** | `~13–17 GB` (HunyuanVideo FP8/NF4 chunked) | Shared encoders/VAE | **`~13–17 GB`** | Slower chunked inference on 6–8 GB GPUs; separate bespoke Gradio repo without native WanGP `--mcp-webui` / `--process` CLI contract. | Temporal extension focus | Apache-2.0 code + HunyuanVideo Tencent Community License | **Deferred Fallback Only** |

## Storage & Download Approval Summary (Unexecuted Pending Approval)
- **Isolated Python Environment (`C:\ai-tools\WanGP\.venv`):** ~`6.5 GB` (`torch==2.10.0+cu130` + `requirements.txt` + `wgpkernels 1.5.1+cu130`). Leaves system Python (`3.11.0`), Blender `5.3.0`, and global `~/.gemini/` completely untouched.
- **Primary Model Weights (`fun_camera_1.3B` INT8 + shared Wan 2.1 encoders/VAE):** **`11.02 GB`** on `C:\` (`212.52 GB` free).
- **Combined Primary + Secondary Model Weights (`fun_camera_1.3B` + `ti2v_2_2` INT8 sharing UMT5-XXL):** **`18.52 GB`** total weights + `~6.5 GB` venv = **`~25.0 GB`** total on `C:\`.
