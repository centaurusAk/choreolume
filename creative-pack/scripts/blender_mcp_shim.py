#!/usr/bin/env python3
"""Thin compatibility adapter for running proyecto26/blender-ai-plugin scripts
via local mcp-for-blender (`execute_blender_code`) or headless Blender CLI.

Maps the Official Blender Lab MCP expectation (returning `result`) onto
mcp-for-blender (which captures stdout) and isolates Blender 5.3 engine checks.
"""
from __future__ import annotations

import json
import os
import runpy
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[2]


def resolve_upstream_skills() -> Path:
    env_dir = os.environ.get("CHOREOLUME_UPSTREAM_DIR")
    candidates = []
    if env_dir:
        candidates.append(Path(env_dir).expanduser() / "blender-ai-plugin" / "skills")
    candidates.append(REPO_ROOT / "upstream" / "blender-ai-plugin" / "skills")
    for cand in candidates:
        if cand.exists():
            return cand
    return candidates[0]


UPSTREAM_SKILLS = resolve_upstream_skills()

SCRIPT_MAP = {
    "scene_audit": "blender-mcp-workflow/scripts/scene_audit.py",
    "validate_asset": "blender-mcp-workflow/scripts/validate_asset.py",
    "capture_views": "blender-mcp-workflow/scripts/capture_views.py",
    "ref_board": "blender-mcp-workflow/scripts/ref_board.py",
    "compare_to_refs": "blender-mcp-workflow/scripts/compare_to_refs.py",
    "clash_audit": "blender-mcp-workflow/scripts/clash_audit.py",
    "setup_collections": "blender-mcp-workflow/scripts/setup_collections.py",
    "camera_rig": "camera-cinematography/scripts/camera_rig.py",
    "light_rig": "lighting/scripts/light_rig.py",
    "comp_grade": "compositing/scripts/comp_grade.py",
    "shot_list": "film-production/scripts/shot_list.py",
    "preview_frames": "film-production/scripts/preview_frames.py",
    "flicker_check": "film-production/scripts/flicker_check.py",
}


def run_skill_script(name: str, args: dict[str, Any] | None = None, *, emit_json: bool = True) -> dict[str, Any]:
    """Execute a vetted blender-ai-plugin script inside Blender and return/print its result dict."""
    if name not in SCRIPT_MAP:
        raise KeyError(f"Unknown script {name!r}; available: {sorted(SCRIPT_MAP)}")
    skills_dir = resolve_upstream_skills()
    script_path = skills_dir / SCRIPT_MAP[name]
    if not script_path.exists():
        raise FileNotFoundError(
            f"Upstream script missing: {script_path}. "
            "Clone proyecto26/blender-ai-plugin (see DEPENDENCIES.json) or set CHOREOLUME_UPSTREAM_DIR."
        )
    ns = runpy.run_path(str(script_path), init_globals={"ARGS": dict(args or {})})
    res = ns.get("result", {})
    if emit_json:
        print(json.dumps(res, indent=2, default=str))
    return res
