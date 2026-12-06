# Creative media production — verified starting brief
**Research date:** 2026-12-06. **Workspace target:** `creative-development-lab/creative-pack/references/creative-media-production-brief.md`.

## Decision
Continue Experiment 2; do not restart the harness. Use Google Flow for high-quality reference-based shots now, and evaluate one isolated WanGP local backend for repeatable agent-controlled production. Defer broad integrations. Reuse the six creative skills, Blender, Three.js and existing browser verification. This is a research brief, not evidence of local installation or account access.

## Prioritised capability index
| Capability | Documented access | Status and routing |
|---|---|---|
| Google Flow | https://labs.google/fx/tools/flow | First cloud route. Google documents 50 credits/day and extra 1,000/month for AI Pro. Check active subscription and actual balance. Native Flow Agent supports batch variations and persistent instructions. No external MCP or free API access established. |
| WanGP | https://github.com/deepbeepmeep/WanGP | First local candidate. Official repo documents local WebUI, queue, CLI, API and MCP. Selected models support low VRAM; actual 8 GB performance unknown. Isolate environment, select one small model, validate RAM/disk/VRAM and model license. |
| Google Vids | https://vids.new | Secondary cloud route. Google help lists 500 video seconds/month for AI Pro. Verify remaining entitlement, export workflow, and whether usage overlaps with other services. |
| ComfyUI | https://comfy.org/mcp | Specialist local workflow engine with official local MCP. Defer until a concrete missing capability; local nodes only are quota-free, partner/cloud nodes can cost credits. |
| FramePack | https://github.com/lllyasviel/FramePack | Backup local image-to-video candidate, upstream documents 6 GB minimum VRAM. Actual latency, output quality and licensing need validation. |
| PixVerse | https://docs.pixverse.ai/FAQ-PixVerse-App-1533e99bf35080888cb5effee85f8289?pvs=25 | Documents 30 daily credits for non-members. Secondary trials; confirm account rights and watermark before public use. |
| Higgsfield | https://higgsfield.ai/creator-hub/help-center/credits/how-credits-work | Not a high-volume free production route: free plan lacks recurring credits and MCP/CLI consume credits. |
| Dreamina | https://dreamina.capcut.com/ai-video/free-ai-video-credits-limits-exports | Advertises 120 daily credits in US, not verified for India. Do not build dependency on it. |
| Bing Video Creator | https://www.microsoft.com/en-us/bing/features/Bing-video-creator | Free standard mode documented historically; current account availability and model/limits need a live check. Optional only. |

## Cloud generation budget (proposal, not permission to spend)
Initial batch: 3 shots x 3 variants = 9 clips. Veo 3.1 Lite 720p, 4/6/8 seconds, 10 credits per generation for non-Ultra accounts: 90 credits. Reserve 60 credits for six additional attempts. Confirm actual model/rate in UI and obtain user approval before cloud generation; no paid top-up. Credits are per output, not per prompt. Keep Flow Agent's confirmation enabled. Do not sum daily balances as banked credits. For alternative 4-second Omni Flash 1.2 drafts at 360p, published rate is 4 credits per output; 720p costs 12 for 4 seconds. Choose quality based on actual visual review.

## Local integration: avoid duplicate model instances
- Inventory GPU idle VRAM (`nvidia-smi`), physical RAM, available disk, Python and existing installations. Do not stop unrelated processes automatically.
- WanGP upstream original Wan2.2 5B workflow is not equivalent to a low-memory quantized setup: the original Wan project documents a 24 GB GPU for its command. Choose a supported low-memory variant based on measured resources. Candidate families: Wan 2.2 TI2V 5B, a small distilled video model or LTX-Video 0.9.8. Do not install all; check specific checkpoint/license/download sizes first.
- Review the official repository, pin commit and dependencies. Obtain approval before large downloads. Use one isolated environment on a suitable drive; preserve existing Blender and Python configurations.
- CLI: after exporting a valid queue from installed WanGP, `python wgp.py --process my_queue.zip --output-dir ./batch_outputs` (upstream documented syntax). Do not invent model IDs or settings; export from installed version or use its discovery contracts.
- MCP: `python wgp.py --mcp-webui` enables the existing web UI's shared queue; default documented loopback endpoint `http://127.0.0.1:8000/mcp`. Verify actual startup output and client compatibility. Standalone headless MCP loads a separate model instance, so do not run both simultaneously on 8 GB VRAM. Keep file access scoped; do not enable broad filesystem access or public exposure.
- Run one 3–4 second synthetic 480p-class image-to-video probe with a supported model/settings, then a second queue task if successful. Record peak VRAM/RAM, elapsed time, actual output and visual defects. These are suggested test targets, not verified model settings.
- License: WanGP's current Community License permits internal local/headless production but has restricted commercialization terms. Check the separate model and output licenses before public release. Do not label all weights as unrestricted open source.

## Portable shot manifest template
Use this as a human/agent interchange record, NOT a provider API payload. Replace placeholders with the current Experiment 2 storyboard and approved references.

```json
{
  "shot_id": "S01",
  "intent": "one meaningful discovery or transformation",
  "start_frame": "relative/path/to/approved-start.png",
  "end_frame": null,
  "reference_asset_ids": [],
  "prompt": "describe exact subject, camera movement, lighting, continuity, and ending",
  "duration_seconds": 6,
  "aspect_ratio": "16:9",
  "variants": 3,
  "provider": "to_be_selected",
  "model": "verify_in_runtime",
  "estimated_credits": null,
  "output_paths": [],
  "license_status": "unverified",
  "quality_review": "pending",
  "fallback": "deterministic compositing or pre-rendered Blender"
}
```

## Example batch direction for Flow Agent
Use only synthetic or approved non-private reference images. Adapt to current storyboard rather than replacing it. Ask for three variations per selected shot, changing only one material cinematic variable (e.g. camera path or lighting). Preserve subject identity, clothing, framing boundaries and visual world across clips; use supplied start/end frames when supported. No generated text/logos. Reject facial drift, sudden geometry changes, excessive motion, inconsistent illumination, flicker and abrupt endings. Keep confirmation on and verify the estimated cost. Select outputs before requesting refinements. Download and name accepted footage by shot ID, retain originals and record model/settings/rights. Use actual visual inspection, not prompt compliance claims alone.

## Official sources
- Flow credit schedule: https://support.google.com/flow/answer/16526234?hl=en
- Flow Agent: https://support.google.com/flow/answer/17093911?hl=en
- Flow country availability (India listed): https://support.google.com/flow/answer/16353544?hl=en
- Vids account entitlements: https://support.google.com/docs/answer/15609411?hl=en
- WanGP CLI: https://github.com/deepbeepmeep/WanGP/blob/main/docs/CLI.md
- WanGP API/MCP: https://github.com/deepbeepmeep/WanGP/blob/main/docs/API.md
- WanGP models: https://github.com/deepbeepmeep/WanGP/blob/main/docs/MODELS.md
- WanGP license: https://github.com/deepbeepmeep/WanGP/blob/main/LICENSE.txt
- Original Wan2.2 requirements: https://github.com/Wan-Video/Wan2.2
- Comfy local MCP: https://blog.comfy.org/p/open-sourcing-comfy-mcp-on-local
- Higgsfield free plan: https://higgsfield.ai/creator-hub/help-center/plans/what-does-the-free-plan-include

## Unknowns
No access to the user's current Windows filesystem, active provider accounts, remaining balances, current Experiment 2 outputs, installed local video models, physical RAM or free storage. No generation, installation, registration or benchmark has been executed in that environment. Actual compatibility and availability must be established by the local agent.
