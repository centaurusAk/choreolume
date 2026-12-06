# Downstream Project Integration Guide

A neighbouring `choreolume` clone directory does **not** automatically expose `.agents/skills/` to agents running inside a separate downstream repository (such as `D:/3DxPortfolio/sister-profile`). Choose one of the two explicit, reversible patterns below.

---

## Option A — Selective Project-Scoped Installation (Recommended for Autonomous Downstream Workspaces)

Copy only the ChoreoLume skills you actually need into `<downstream-repo>/.agents/skills/` using `scripts/choreolume_ctl.py`, tracked cleanly by `.agents/choreolume-lock.json` (pinned commit + SHA-256 checksums):

```powershell
# 1. Preview without writing
python <path-to-choreolume>\scripts\choreolume_ctl.py init-downstream `
  --dest D:\3DxPortfolio\sister-profile `
  --skills art-direction-planning,cinematography-camera,creative-web-motion,visual-critic `
  --include-scripts `
  --dry-run

# 2. Install selected skills + lightweight MIT image sanity gate
python <path-to-choreolume>\scripts\choreolume_ctl.py init-downstream `
  --dest D:\3DxPortfolio\sister-profile `
  --skills art-direction-planning,cinematography-camera,creative-web-motion,visual-critic `
  --include-scripts
```

### Rollback / Removal (Preserves User Edits)
```powershell
python <path-to-choreolume>\scripts\choreolume_ctl.py remove-downstream `
  --dest D:\3DxPortfolio\sister-profile
```

---

## Option B — Shared Reference Without Copying (Antigravity `--add-dir` / Codex Explicit Reference)

Keep the downstream repo untouched and mount ChoreoLume read-only beside it:
- **Antigravity:** Run CLI with `--add-dir <path-to-choreolume>` or register specific skill folders via `include_only` in `.agents/skills.json` (Windows requires explicit forward-slash absolute paths).
- **Codex & Antigravity `AGENTS.md` pointer:** Reference `<tooling>/choreolume/creative-pack/CAPABILITY_INDEX.md` and `creative-pack/references/threshold-dolly-production-recipe.md` in your project's `AGENTS.md` and read selected `.agents/skills/<name>/SKILL.md` files on demand.

---

## Reusing Shared Host Tools (`C:` Blender & WanGP from `D:`)

Never duplicate the `~19.25 GB` `WanGP` environment or `Blender 5.3.0` installation inside downstream repos. Export environment variables in your shell/session instead:

```powershell
$env:WANGP_ROOT = "C:\ai-tools\WanGP"
$env:BLENDER_EXE = "D:\Games\Blender Foundation\Blender 5.3\blender.exe"
$env:FFMPEG_BIN  = "C:\ai-tools\WanGP\ffmpeg_bins\ffmpeg.exe"
python <path-to-choreolume>\scripts\choreolume_ctl.py doctor
```
