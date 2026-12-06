#!/usr/bin/env python3
"""Run upstream flicker_check.py cleanly on the rendered sequential animatic frames."""
from __future__ import annotations

import json
import sys
from pathlib import Path

EXP_DIR = Path(__file__).resolve().parent
REPO_ROOT = EXP_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT / "creative-pack" / "scripts"))
from blender_mcp_shim import run_skill_script  # noqa: E402

SEQ_DIR = EXP_DIR / "A_monumental" / "animatic_seq"
res = run_skill_script("flicker_check", {"dir": str(SEQ_DIR)}, emit_json=False)
out_file = EXP_DIR / "A_monumental" / "flicker_check_result.json"
out_file.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "frames"}, indent=2, default=str))
