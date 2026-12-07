# Third-Party Notices, Asset Rights & Provenance

ChoreoLume separates original toolkit engineering (`MIT License`, see `LICENSE`) from third-party skills, fonts, archival photographs, CC0 assets, and external generative runtimes.

## 1. Upstream Skill & Script Adaptations (Not Redistributed in Full)

All upstream clones remain outside Git history (`upstream/` in `.gitignore`) and are tracked via pinned commit SHAs in `DEPENDENCIES.json` and `creative-pack/LICENSE_AND_ATTRIBUTION.md`:

- **`HabrielStark/brilliant-blender-skill`** (`be86c7813c7bb5c10d666888ee72e6d2f3cd0c11`, **MIT**): `creative-pack/scripts/vendor/imaging.py` bundles `blender_cinematic/imaging.py` (`Copyright (c) 2026 blender-cinematic-agent-skill contributors`) so `image_sanity_check.py` runs cleanly out of the box without cloning `upstream/`.
- **`proyecto26/blender-ai-plugin`** (`2075bdaec0cf5e788dc2be07b5f1d6c1b8e054be`, **MIT**): Invoked externally via `creative-pack/scripts/blender_mcp_shim.py` when `upstream/blender-ai-plugin` or `$CHOREOLUME_UPSTREAM_DIR` is present.
- **Experiment 0B Web Packages (`exp0b-camera-parity/web/package.json`):** `node_modules/` are not redistributed. Running `npm install` fetches `three` (**MIT**), `vite` (**MIT**), and `gsap` (**Standard "No Charge" Webflow/GreenSock License** — review GSAP terms separately for commercial client work).
- **Additional MIT/Apache-2.0 Skill Inspiration & Markdown Playbooks:** `cc-blender-skill` (`a2634b58`, MIT), `oh-ashen-one/blender-agent-skills` (`e45ebb2b`, MIT), `DenisHumen/cinema-skills` (`cb163e2e`, MIT), `Benitoow/cinema-skills` (`b3d96caa`, MIT), `greensock/gsap-skills` (`aed9cfd3`, MIT — skill markdown only; see separate GSAP JS runtime license above), `CloudAI-X/threejs-skills` (`0e181866`, MIT), `MengTo/skills` (`2f8cb461`, MIT), `pbakaus/impeccable` (`fd00b34e`, **Apache-2.0** pure-markdown playbooks only), `dragoon0x/taste-skills` (`bb8bf6b8`, MIT), and `skinnye/3d-web-pack` (`cabd2213`, MIT).

## 2. Experiment Assets, Typography & Generated Media Provenance

| Category | Asset / Directory | Rights & Attribution | Distribution Status |
| --- | --- | --- | --- |
| **Historical Archive Prints (Exp 2 *Stillroom*)** | `experiments/exp02-cinematic-vertical-slice/assets/{camera,sitting,studio}.webp` | Library of Congress, Frances Benjamin Johnston Collection (`LC-USZ62-120455`, `LC-DIG-ppmsca-38981`, `LC-DIG-ppmsc-04831`). Catalogue advisory: *"No known restrictions on publication."* See `sources/SOURCES.md`. | Compact `.webp` plates included so *Stillroom* launches offline; large `.jpg` TIFF masters excluded (`SOURCES.md` gives exact LoC download URLs). |
| **Display Typography (Exp 2 *Stillroom*)** | `experiments/exp02-cinematic-vertical-slice/assets/InstrumentSerif-*.ttf` | SIL Open Font License (`assets/OFL.txt` preserved alongside fonts). | Included with `OFL.txt`. |
| **Poly Haven HDRIs & PBR Textures (Exp 1)** | `experiments/exp01-art-direction/references/` | **CC0 1.0 Universal** (Poly Haven; exact URLs in `references/provenance.json`). | `.exr` HDRIs and `*_1k.*` maps excluded from Git; reproducible via `fetch_cc0_refs.py`. |
| **Blender 5.3 Procedural Renders & Scripts** | `exp01`, `exp0b`, `S01_roomB_start.png` | Original scene scripts & renders authored locally in **Blender 5.3.0** (`Blender` runtime itself is external GPL-3.0-or-later, not bundled). | Scene `.py` scripts and selected PNG sheets included; `.blend`/`.blend1` backups and raw sequence frames excluded. |
| **Generated Still & Video Media (Exp 3)** | `experiments/exp03-generative-media/` | Non-private synthetic assets generated via Antigravity `image-generator` and **Google Flow (`Veo 3.1 - Lite`)**; Flow frames retain original subtle `"Veo"` corner mark and omit private Flow project IDs. Zero personal photos or private likenesses included. | Comparison PNG sheets (`S01_vs_roomB_pairs.png`, `S01_roomB_crops.png`, `S03_v1_vs_v2_pairs.png`, `reference_contact_sheet.png`, `S01_roomB_start.png`) included; large `.mp4`/`.webm` video binaries remain in local archive. |
| **External Local Inference Runtime (`WanGP`)** | External `$WANGP_ROOT` (`C:\ai-tools\WanGP`, commit `5c3d1d9eff572128397cd26bcc5d6adaca38549a`) | **WanGP Community License 2.0** (no SaaS/resale of WanGP) + **Alibaba PAI Wan 2.1 Apache-2.0** weights (`DeepBeepMeep/Wan2.1`). | Strictly external (`19.25 GB` never copied into ChoreoLume Git); documented in `DEPENDENCIES.json`. |
| **Private Research Reports** | `3dxPortfolio/` | Local design research notes mentioning deferred personal context. | Excluded via `.gitignore`; never committed or distributed. |
