---
name: art-direction-planning
description: >-
  Define creative direction, 6-beat narrative arcs, style bibles, shot lists, and editorial personal-brand restraint before building 3D scenes or cinematic web experiences. Use when planning a cinematic scroll story, mood/world thesis, color script, or creative brief.
license: MIT
---

# Art Direction & Creative Planning

Establish one coherent visual universe before modeling, shading, or writing animation code.

## Core Principles

1. **Identity before spectacle:** For senior personal branding, maintain an *Editorial Executive* foundation (clarity, restraint, real portraiture, zero employer trademark borrowing, zero invented metrics or testimonials).
2. **One world, six controlled attributes:** Lock palette, lighting direction, contrast curve, lens language, material motifs, and typography in a `style_bible.json` + narrative beat ledger before generating assets.
3. **Beat ledger before code:** Define 5–7 beats mapping scroll progress $p \in [0, 1]$ to scene, camera intent, focal copy (headline $\le 8$ words, body $\le 24$ words), and transition mechanism.

## Reusable Procedures (Load On Demand)

- **World creation & anti-cliché discipline:** Read [new-work-world.md](../../upstream/impeccable/.agents/skills/impeccable/reference/new-work-world.md) (skipping any CLI/binary steps; use pure methodology).
- **Narrative & editorial pacing:** Read [scroll-world-storytelling](../../upstream/mengto-skills/agent-skills/web-design/scroll-world-storytelling/SKILL.md) and [editorial-portfolio-chapters](../../upstream/mengto-skills/agent-skills/web-design/editorial-portfolio-chapters/SKILL.md).
- **Color script & shot/cut structure:** Read [color-script](../../upstream/benitoow-cinema-skills/skills/color-script/SKILL.md), [shot-list](../../upstream/benitoow-cinema-skills/skills/shot-list/SKILL.md), and [direct-scene-breakdown](../../upstream/denishumen-cinema-skills/skills/directing/direct-scene-breakdown/SKILL.md).
- **Quantitative reference board:** Run `ref_board.py` via `creative-pack/scripts/blender_mcp_shim.py` on approved reference imagery to emit `style_bible.json` (Oklab palette, luma/saturation histograms, warm/cool balance).

## Gate

Do not start modeling or WebGL implementation until the beat ledger, exclusions list, and `style_bible.json` (or explicit palette/type tokens) are written and verified against project constraints.
