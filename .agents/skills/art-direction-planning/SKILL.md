---
name: art-direction-planning
description: >-
  Define user-adaptive creative direction, tailored narrative structures, style bibles, shot lists, lightweight creative approval gates, and privacy boundaries before building 3D scenes or cinematic web experiences. Use when shaping a creative brief, visual world, moodboard, colour script, or content structure.
license: MIT
---

# Art Direction & User-Adaptive Creative Planning

Shape one coherent visual world derived from the user's preferences, desired experience, personality, approved content, and visual feedback—never from a canned template.

## Core Principles

1. **Discover before imposing:** Elicit the user's preferred mood, references, aesthetic register, and boundaries first. Options include tactile architectural minimalism, kinetic spatial storytelling, documentary studio craft, playful interactive experiments, or **optional** *editorial restraint* (suitable when a calm, human-centered monograph fits the subject—never a universal default).
2. **Justified creative decisions:** Every substantial choice (theme, composition, typeface, colour system, camera path, lighting mood, shader/VFX, transition, or scroll behaviour) must have a clear **artistic or functional justification** tied to the user's goals.
3. **Flexible narrative structure:** Derive chapter count, cadence, scroll density, and copy length from the subject's story and approved content—do not enforce fixed beat counts or arbitrary word-count quotas unless the chosen direction calls for brief captions.
4. **Coherent style bible before implementation:** Lock palette, light direction, contrast curve, lens character, material motifs, typography, and motion rules into `style_bible.json` (or explicit project tokens) + an exclusions list before authoring 3D scenes or motion code.

## Lightweight Creative Discovery & Approval Gates

Align with the user iteratively (concise checkpoints—no heavy forms) across these creative dimensions before committing heavy production effort:
- **Theme & artistic direction:** Visual world thesis, tone, conceptual metaphors, and explicit exclusions.
- **Graphic composition:** Layout geometry, focal hierarchy, negative space, and desktop vs portrait crop safety.
- **Typography & colour:** Type pairing rationale, scale rhythm, surface/ink contrast, and colour script.
- **Cinematography:** Rectilinear focal length, framing intent, camera tracks, and subject coverage.
- **Lighting & visual effects:** Key:fill ratios, natural vs dramatic motivation, shaders, and restraint on post-effects.
- **Animation & transition design:** Continuity hooks, easing feel, match cuts, and state changes.
- **Scroll choreography:** Scroll pacing, pinned stages vs free flow, and reduced-motion fallbacks.
- **Visual prototyping & refinement:** Low-cost still/animatic probes and iterative pixel critique rounds.

## Privacy & External AI Processing Gates

- **Explicit content permission:** Personal details, photographs, biographical history, employer references, and previously known user context require explicit user permission before inclusion in any copy, prompt, scene, or repository asset.
- **Separate external AI permission:** Sending user assets, likenesses, or personal text to external AI services (e.g., cloud image/video generators or Google Flow) requires separate explicit user approval.

## Reusable References (Resolve via `choreolume_ctl.py check-refs`)

Core rules above work immediately without upstream checkouts. Optional deep-dive references (relative inside ChoreoLume; or `$CHOREOLUME_UPSTREAM_DIR` downstream — acquire selectively with `python scripts/choreolume_ctl.py fetch-upstream --sources <repo>`):
- **World creation & anti-cliché discipline (`impeccable`, Apache-2.0):** [new-work-world.md](../../../upstream/impeccable/.agents/skills/impeccable/reference/new-work-world.md) *(pure methodology; skip CLI steps)*.
- **Narrative & chapter pacing (`mengto-skills`, MIT):** [scroll-world-storytelling](../../../upstream/mengto-skills/agent-skills/web-design/scroll-world-storytelling/SKILL.md) and [editorial-portfolio-chapters](../../../upstream/mengto-skills/agent-skills/web-design/editorial-portfolio-chapters/SKILL.md).
- **Color script & shot/cut structure (`benitoow-cinema-skills` / `denishumen-cinema-skills`, MIT):** [color-script](../../../upstream/benitoow-cinema-skills/skills/color-script/SKILL.md), [shot-list](../../../upstream/benitoow-cinema-skills/skills/shot-list/SKILL.md), and [direct-scene-breakdown](../../../upstream/denishumen-cinema-skills/skills/directing/direct-scene-breakdown/SKILL.md).
- **Threshold-dolly recipe (promising in 2 examples, not universally reliable):** [threshold-dolly-production-recipe.md](../../../creative-pack/references/threshold-dolly-production-recipe.md) *(downstream: `.agents/choreolume/references/threshold-dolly-production-recipe.md`)*.
- **Quantitative reference board (`blender-ai-plugin`, MIT):** `ref_board.py` via [blender_mcp_shim.py](../../../creative-pack/scripts/blender_mcp_shim.py) to emit `style_bible.json`.
