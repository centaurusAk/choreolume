# Creative lab handoff · 6 December 2026

**Objective.** Develop an extraordinary, animation-heavy, cinematic personal branding website for a senior professional uniting spatial architectural depth (Experiment 1), human-centered photographic storytelling (Experiment 2), and repeatable generative media production (Experiment 3). Actual subject photographs and biography remain deferred pending authorization.

| Work | Status and evidence |
| --- | --- |
| Creative capability pack & index | Six workspace skills, adapters and unified project capability index. [Pack](../creative-pack/README.md) · [Capability Index](../creative-pack/CAPABILITY_INDEX.md) · [Media Brief](../creative-pack/references/creative-media-production-brief.md) |
| Experiment 0B | Preserved untouched. [Parity results](../experiments/exp0b-camera-parity/parity_report.json) |
| Experiment 1 | Preserved untouched. [Gallery](../experiments/exp01-art-direction/gallery.html) |
| Experiment 2 — *Stillroom* | **Passed human artistic review (preserved untouched).** [Site](../experiments/exp02-cinematic-vertical-slice/index.html) · [Review ledger](../experiments/exp02-cinematic-vertical-slice/visual_review_ledger.md) |
| Experiment 3 — Generative Media | **Concluded (`WanGP` + `Flow` Phase 1/`S03_v2`/`S01_roomB_v1` + Recipe Preserved)** | [Evaluation](../experiments/exp03-generative-media/evaluation.md) · [Room B Review](../experiments/exp03-generative-media/flow_batch/S01_roomB_review.md) · [Threshold-Dolly Recipe](../creative-pack/references/threshold-dolly-production-recipe.md) |

## Decisions and next gate
- **Local production (`19.25 GB` total):** `fun_camera_1.3B` INT8 works reliably for axial architectural `zoom_in` (`S01` `848×480` `65f` in `344.6s`, `4,396 MiB` sampled VRAM, `0.0` reverse scrub error at `0.7/0.35`), while `pan_right` (`S03`) and `arc_left_45` (`S02`) expose 1.3B INT8 limits on foreground occlusion/large arcs without end-frame guidance.
- **Cloud production (`flow.google.com`, `1,000` cr remaining):** `50` credits spent across `5` × `Veo 3.1 - Lite` `720p · 8s · 16:9 · x1` outputs: Phase 1 (`S01_v1`, `S02_v1`, `S03_v1`), `S03_v2` Start-only lateral parallax master, and `S01_roomB_v1` ceramics-studio threshold-dolly repeatability pass (`usable hero` across both `16:9` desktop and centered `9:16` portrait crops; see [S01_roomB_review.md](../experiments/exp03-generative-media/flow_batch/S01_roomB_review.md)).
- **Next human production gate (Personal Branding Website Pre-Production):** Experiment 3 is concluded (`1,000` Flow credits held in reserve; no additional test clips or downloads planned). Next step is pre-production for the actual site:
  1. Authorize actual biography, positioning copy, and portrait/environment photography (or approve non-private Blender/synthetic stand-ins).
  2. Lock the production beat ledger (`art-direction-planning`) routing beats cleanly between Three.js/Blender `5.3.0` spatial geometry (Exp 1), Blender-to-Veo `Veo 3.1 - Lite` hero reveals using [threshold-dolly-production-recipe.md](../creative-pack/references/threshold-dolly-production-recipe.md) (`promising in 2 examples, not universally reliable`), and local `WanGP` (`848×480` framing/timing studies).
  3. Enforce `3–4s` trimmed / lightweight scrub-tested encodes (`verify_scrub.py`), `16:9` + centered `9:16` responsive framing margins away from Flow's bottom-right watermark, and `S03_v2` (`1.50–7.00s`) site-crop sign-off if selected.

See root [PROJECT-STATE.md](../PROJECT-STATE.md) for full hardware preflight metrics and cross-agent resume details.

- **Experiment 3 concluded and codified:** Preserved the `S01` + `S01_roomB` (`usable hero`, `1,000` credits left) findings and **Blender `5.3.0` → Veo** hybrid workflow in [threshold-dolly-production-recipe.md](../creative-pack/references/threshold-dolly-production-recipe.md) alongside explicit limitations for `S02_v1`, `S03_v1`/`S03_v2`, and local `WanGP`. Ready for personal branding website pre-production upon human brief and asset authorization. See [cinematic production notes](cinematic-production-notes.md) and [S01_roomB_review.md](../experiments/exp03-generative-media/flow_batch/S01_roomB_review.md).
