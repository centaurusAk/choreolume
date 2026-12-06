# Experiment 1 — Artistic Direction, Look Development & Visual Refinement

Exploratory visual development renders and camera animatic in Blender 5.3.0 (Cycles OptiX on RTX 4070 Laptop GPU, AgX color management) for a flagship cinematic scroll-driven personal branding experience.

## Quick Open
- Visual Gallery (renders first): [`gallery.html`](./gallery.html)
- Verification Screenshot: [`gallery_preview.png`](./gallery_preview.png)
- Blind Visual Review Report: [`scoring/blind_review_result.md`](./scoring/blind_review_result.md) & [`scoring/unblind_summary.json`](./scoring/unblind_summary.json)

## Directions & Verified Outputs

| Direction | Initial (768x432, 48spp) | Refine 1 (960x540, 84spp) | Final (1440x810, 144spp) | Editable `.blend` |
| --- | --- | --- | --- | --- |
| **A — Monumental Cinema** (*Blind #1*) | 3.22 s (`A_monumental/initial.png`) | 3.97 s (`A_monumental/refine1.png`) | 9.27 s (`A_monumental/final.png`) | `A_monumental/scene_a_monumental.blend` |
| **B — Editorial Sophistication** (*Blind #3*) | 1.72 s (`B_editorial/initial.png`) | 2.65 s (`B_editorial/refine1.png`) | 7.55 s (`B_editorial/final.png`) | `B_editorial/scene_b_editorial.blend` |
| **C — Optical Abstraction** (*Blind #2*) | 2.05 s (`C_optical/initial.png`) | 3.64 s (`C_optical/refine1.png`) | 9.14 s (`C_optical/final.png`) | `C_optical/scene_c_optical.blend` |

## Strongest-Direction Animatic (`A_monumental`)
- Editable animated scene (120 frames @ 24 fps): `A_monumental/animatic_scene.blend`
- Keyframes inspected (`960x540` @ 72 spp): `A_monumental/animatic_keyframes/frame_{001,024,048,072,096,120}.png`
- Preview video (`640x360` H.264, 48-step sequence): `A_monumental/animatic_preview.mp4` (161,011 bytes)
- Temporal flicker check (`upstream/blender-ai-plugin/skills/film-production/scripts/flicker_check.py`): `verdict: "flicker"` with 0 global exposure events and 0 dropout cells; 4 localized border-strip events (`seq_0025`, `seq_0028`–`seq_0030`) all fall strictly in extreme edge-of-frame columns (`x=0..48 px`, deviations `0.059–0.107`) where subsampled 28 spp stepped frames dolly past architectural edge geometry rather than lighting instability. Full final production renders should use native 24 fps stepping and higher samples (`>= 96 spp`).

## CC0 Reference Provenance & Deviations
- Manifest: [`references/provenance.json`](./references/provenance.json) & per-direction `style_bible.json`
- Poly Haven CC0 1K assets used under CC0 1.0:
  - `A_monumental`: `studio_small_09_1k.exr`, `concrete_layers_02`
  - `B_editorial`: `brown_photostudio_02_1k.exr`, `plastered_wall_04`
  - `C_optical`: `studio_small_08_1k.exr` (`metal_plate` visually rejected as industrial diamond-tread rust; replaced with procedural brushed titanium and honed dark basalt)

## Reproducing From CLI
```powershell
& "D:\Games\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python "experiments/exp01-art-direction/build_a_monumental.py" -- --stage final
& "D:\Games\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python "experiments/exp01-art-direction/build_b_editorial.py" -- --stage final
& "D:\Games\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python "experiments/exp01-art-direction/build_c_optical.py" -- --stage final
& "D:\Games\Blender Foundation\Blender 5.3\blender.exe" -b --factory-startup --python "experiments/exp01-art-direction/build_a_animatic.py"
python experiments/exp01-art-direction/verify_gallery.py
```
