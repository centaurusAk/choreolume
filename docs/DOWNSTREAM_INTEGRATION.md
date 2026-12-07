# Downstream Project Integration Guide

A neighbouring `choreolume` clone directory does **not** automatically expose `.agents/skills/` to agents running inside a separate downstream repository. Use `scripts/choreolume_ctl.py` for explicit, reversible, collision-checked installation.

---

## Option A — Selective Project-Scoped Installation (Recommended)

`init-downstream` validates `.agents/choreolume-lock.json` ownership and file hashes before writing, **refuses** to overwrite user-modified or unmanaged files (unless `--force`), preserves prior skill management records when adding more skills, and bundles `vendor/LICENSE`, `THIRD_PARTY_NOTICES.md`, and `creative-pack` recipes/references:

```powershell
# 1. Preview safely (no files written; validates conflicts)
python <path-to-choreolume>\scripts\choreolume_ctl.py init-downstream `
  --dest D:\path\to\downstream-repo `
  --skills art-direction-planning,cinematography-camera,creative-web-motion,visual-critic `
  --include-scripts `
  --dry-run

# 2. Install selected skills + scripts + vendor/LICENSE + recipes/references
python <path-to-choreolume>\scripts\choreolume_ctl.py init-downstream `
  --dest D:\path\to\downstream-repo `
  --skills art-direction-planning,cinematography-camera,creative-web-motion,visual-critic `
  --include-scripts
```

### Safe Incremental Updates & Rollback
- Re-run `init-downstream --skills <additional_skill>` anytime to add another skill while preserving prior managed records in `.agents/choreolume-lock.json`.
- Roll back cleanly (`remove-downstream --dest <repo>`) without deleting any user-edited files.

---

## Option B — Selective Upstream Resource Acquisition

Optional deep-dive upstream references (from `impeccable`, `mengto-skills`, `gsap-skills`, `threejs-skills`, `denishumen-cinema-skills`, `benitoow-cinema-skills`, `blender-ai-plugin`, `blender-agent-skills`, etc.) are never blindly vendored. Inspect what is available vs missing and fetch only needed pinned sources:

```powershell
python <path-to-choreolume>\scripts\choreolume_ctl.py check-refs
python <path-to-choreolume>\scripts\choreolume_ctl.py fetch-upstream --sources impeccable,threejs-skills
```

To share fetched upstream references cleanly with a downstream repo without duplicating them, set `$env:CHOREOLUME_UPSTREAM_DIR = "<path-to-choreolume>\upstream"`.

---

## Reusing Shared Host Tools (`C:`/`D:` Drives)

Export host runtime variables rather than duplicating `WanGP` (`19.25 GB`) or Blender:

```powershell
$env:WANGP_ROOT  = "C:\ai-tools\WanGP"
$env:BLENDER_EXE = "D:\Games\Blender Foundation\Blender 5.3\blender.exe"
$env:FFMPEG_BIN  = "C:\ai-tools\WanGP\ffmpeg_bins\ffmpeg.exe"
python <path-to-choreolume>\scripts\choreolume_ctl.py doctor
```
