# Changelog

## v0.1.5 — 2026-12-08 (Upstream Pin & Acquisition Reliability Patch)
- Fixed typoed `cc-blender-skill` commit pin in `DEPENDENCIES.json` (`a2634b588e80265e796aa35f8ab178d75105c2af` -> genuine upstream `HEAD` / `v1.4.0` commit `a2634b588e80265e796aa53f8ab178d75105c2af`) and verified all 12 upstream pins via live clean GitHub acquisition (`12/12` passing, including historical non-`HEAD` pins `mengto-skills` and `impeccable`).
- Hardened `fetch_upstream` in `scripts/choreolume_ctl.py`: stages fresh clones atomically so partial failures never leave corrupt directories, resolves already-present/advertised/historical commits without substituting `HEAD`, adds bounded retries with backoff for transient network failures, continues acquiring remaining independent repositories on per-repo errors, preserves user-modified and unmanaged checkouts untouched, verifies post-checkout `HEAD`, and emits a structured summary with non-zero exit status on failure.
- Hardened `check_references` and `run_doctor` in `scripts/choreolume_ctl.py` to verify independent `.git` top-level ownership, `HEAD == pinned_commit`, tracked file presence, and dirty state rather than marking incomplete, non-git, or wrong-commit directories as `available`.
- Added offline regression tests in `tests/test_choreolume_portability.py` covering wrong-commit rejection, incomplete non-git rejection, historical pin fidelity without `HEAD` substitution, user modification preservation, partial multi-repo failure continuation, and bounded transient vs permanent retries (`7/7` passing).

## v0.1.4 — 2026-12-08 (Targeted Production Readiness Patch)
- Generalized `art-direction-planning/SKILL.md` to derive direction, chapter cadence, copy length, and 8-area approval gates from real user preferences (making editorial restraint strictly optional) and added explicit permission gates for personal materials and external AI processing.
- Fixed all 29 broken `../../upstream/` links across `.agents/skills/*/SKILL.md` (`../../../upstream/...`), added `check-refs` and selective pinned `fetch-upstream` to `scripts/choreolume_ctl.py`, and distinguished detected executables from verified runtime capabilities in `doctor`.
- Hardened `init_downstream` in `scripts/choreolume_ctl.py`: validates lockfile ownership, verifies current SHA-256 hashes before overwriting, protects user-modified and unmanaged files across skills/scripts/references, preserves prior skill records during incremental installs, reads dynamic version `0.1.4` from `DEPENDENCIES.json`, and copies `vendor/LICENSE`, `THIRD_PARTY_NOTICES.md`, `DEPENDENCIES.json`, and `creative-pack` references cleanly.
- Expanded `tests/test_choreolume_portability.py` with regression coverage for conflict preservation, additional skill installs, dry-run safety, `check-refs`, and vendor license inclusion.

## v0.1.3 — 2026-12-08 (Public Release Candidate)
- Documented exact resolved `exp0b` dependency versions & licenses (`gsap@3.15.1` Standard "no charge" license, `three@0.174.0` MIT, `vite@6.4.6` MIT) and full demonstration image redistribution rights in `THIRD_PARTY_NOTICES.md`, `DEPENDENCIES.json`, and `README.md`.
- Added verbatim MIT `creative-pack/scripts/vendor/LICENSE` alongside bundled `vendor/imaging.py`.
- Confirmed owner MIT licensing approval and prepared `centaurusAk/choreolume` for public GitHub release.

## v0.1.2 — 2026-12-07
- Added explicit Original vs. Integrated Component table in `README.md` and clarified `gsap` / `three` / `vite` package licensing in `THIRD_PARTY_NOTICES.md`.

## v0.1.1 — 2026-12-06
- Replaced local-only `.mp4` relative links in `threshold-dolly-production-recipe.md` with archive paths and distributed PNG evidence links for zero broken links on clean clones.

## v0.1.0 — 2026-12-06 (Initial ChoreoLume Release)
- Established `choreolume` (`Intelligence in motion.`) from the verified `creative-development-lab` experiments (`Exp 0A`, `Exp 0B`, `Exp 1`, `Exp 2 — Stillroom`, and `Exp 3`).
- Packaged six project-scoped agent skills under `.agents/skills/`, `creative-pack/CAPABILITY_INDEX.md`, MIT-vendored `image_sanity_check.py`, `blender_mcp_shim.py`, and the verified [threshold-dolly-production-recipe.md](creative-pack/references/threshold-dolly-production-recipe.md).
- Preserved Blender-to-Veo hybrid workflow, WanGP (`fun_camera_1.3B` INT8) external configuration, and honest quality limitations for `S02`, `S03_v1`/`S03_v2`, and `WanGP`.
- Removed machine-specific hardcoded paths from reusable scripts (`scripts/choreolume_ctl.py`, `creative-pack/scripts/`, `exp01`, `exp0b`, `exp03/tools/`), redacted private Flow project URLs, and excluded private research notes (`3dxPortfolio/`), caches, `upstream/` clones, `.blend`/HDRI binaries, and heavy `.mp4`/`.webm` outputs.
- Added machine-readable `DEPENDENCIES.json`, cross-agent `AGENTS.md`, [docs/DOWNSTREAM_INTEGRATION.md](docs/DOWNSTREAM_INTEGRATION.md), and unit tests (`tests/test_choreolume_portability.py`).
