---
name: visual-critic
description: >-
  Run deterministic image/render sanity gates followed by blind multimodal visual inspection and gated aesthetic critique (composition, lighting, materiality, detail, continuity, restraint). Use whenever inspecting Blender renders, viewport captures, or browser screenshots.
license: MIT
---

# Visual Criticism & Iterative Refinement

Never accept tool execution or code edits as visual proof. Judge only inspected pixels paired with deterministic metrics.

## Mandatory Two-Stage Gate

### Stage 1 — Deterministic Technical Pre-Gates (Run Before Aesthetic Review)
- **Render / screenshot sanity:** Run `python ../../../creative-pack/scripts/image_sanity_check.py <images...>` *(or in a downstream project: `python .agents/choreolume/scripts/image_sanity_check.py <images...>`)*. Catches black frames, clipped white frames, empty alpha, zero edges, and optionally computes SSIM & frame delta vs reference.
- **Reference colour drift (when `style_bible.json` exists):** Run `compare_to_refs.py` via [blender_mcp_shim.py](../../../creative-pack/scripts/blender_mcp_shim.py) (requires `blender-ai-plugin`).
- **Runtime / web gates:** Check zero browser console/WebGL errors, `renderer.info` draw calls & texture counts, WCAG 2.2 contrast/reflow, and `prefers-reduced-motion` behaviour.

### Stage 2 — Multimodal Pixel Inspection & Gated Critique Ladder
1. **Load actual pixels:** Call `read_file` on every target PNG/contact sheet (including offloaded Blender `look` `media_*.png` paths). An unviewed image is `NOT_CHECKED`. For headless WebGL captures, confirm first-draw sync (`calls > 0` + 2 `rAF` ticks) so blank pre-swap buffers are rejected immediately.
2. **Score gates in strict order** (a fail at gate $N$ blocks higher gates):
   1. **Composition & Framing:** Focal point, subject placement, safe margins, edge crops, distractors, balance.
   2. **Lighting & Exposure:** Motivated key direction, highlight clipping vs controlled rolloff, shadow legibility vs crushed blacks.
   3. **Colour & Continuity:** Colour temperature intent, saturation discipline vs hyper-saturation slop, palette consistency.
   4. **Materiality & Craft Detail:** Specular/roughness separation, geometry bevels/grounding, typography hierarchy & contrast.
   5. **Identity & Restraint:** Fits the user-approved artistic register (`style_bible.json`); distinguishes intentional style from visual defects.
3. **Separate defects from style:** Explicitly classify observations as `DEFECT` (broken hierarchy, clipping, unwanted crop, distractor, contrast failure) vs `INTENTIONAL_STYLE` before proposing at most 1–3 targeted fixes per round.
4. **Fresh-context review & ledger:** For major milestones, invoke a fresh-context `reviewer` subagent with only the rubric, target images, and reference—never builder self-rationalization—and record rounds honestly in `visual_review_ledger.md`.

## Reusable References (Resolve via `choreolume_ctl.py check-refs`)

Optional upstream sources (fetch selectively with `fetch-upstream --sources blender-agent-skills,taste-skills,impeccable,mengto-skills`, or set `$CHOREOLUME_UPSTREAM_DIR`):
- **Gated visual ladder & ledger (`blender-agent-skills`, MIT):** [concept-target-visual-gate](../../../upstream/blender-agent-skills/concept-target-visual-gate/SKILL.md).
- **Rapid & surgical UI critique (`taste-skills` MIT / `impeccable` Apache-2.0):** [screenshot-surgery](../../../upstream/taste-skills/skills/perception/screenshot-surgery/SKILL.md), [visual-audit](../../../upstream/taste-skills/skills/perception/visual-audit/SKILL.md), [craft-floor.md](../../../upstream/impeccable/.agents/skills/impeccable/reference/craft-floor.md), and [critique-rubric.md](../../../upstream/impeccable/.agents/skills/impeccable/reference/critique-rubric.md).
- **Round-by-round scoring (`mengto-skills`, MIT):** [workflow-score-to-target](../../../upstream/mengto-skills/agent-skills/workflow/workflow-score-to-target/SKILL.md).
