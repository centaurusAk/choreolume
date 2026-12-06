#!/usr/bin/env python3
"""Deterministic render/screenshot sanity pre-gate.

Reuses HabrielStark/brilliant-blender-skill `blender_cinematic/imaging.py`
(MIT, commit be86c7813c7bb5c10d666888ee72e6d2f3cd0c11), resolving local upstream/
when present or falling back cleanly to the bundled MIT vendor module.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
VENDOR_ROOT = Path(__file__).resolve().parent

_env_upstream = os.environ.get("CHOREOLUME_UPSTREAM_DIR")
_bbs_candidates = []
if _env_upstream:
    _bbs_candidates.append(Path(_env_upstream).expanduser() / "brilliant-blender-skill")
_bbs_candidates.append(REPO_ROOT / "upstream" / "brilliant-blender-skill")

_loaded_source = "bundled_vendor_mit"
for cand in _bbs_candidates:
    if (cand / "blender_cinematic" / "imaging.py").exists():
        if str(cand) not in sys.path:
            sys.path.insert(0, str(cand))
        from blender_cinematic.imaging import (  # type: ignore  # noqa: E402
            frame_visual_delta,
            image_sanity,
            render_sanity_issues,
            salient_palette,
            ssim,
        )
        _loaded_source = str(cand)
        break
else:
    if str(VENDOR_ROOT) not in sys.path:
        sys.path.insert(0, str(VENDOR_ROOT))
    from vendor.imaging import (  # type: ignore  # noqa: E402
        frame_visual_delta,
        image_sanity,
        render_sanity_issues,
        salient_palette,
        ssim,
    )


def main() -> int:
    ap = argparse.ArgumentParser(description="Deterministic image sanity & parity pre-gate")
    ap.add_argument("images", nargs="+", help="Image path(s) to evaluate")
    ap.add_argument("--reference", default=None, help="Optional reference image for SSIM/delta")
    args = ap.parse_args()

    results = []
    any_issue = False
    for img in args.images:
        metrics = image_sanity(img)
        issues = render_sanity_issues(metrics)
        if issues:
            any_issue = True
        entry = {
            "image": img,
            "metrics": metrics,
            "sanity_issues": issues,
            "salient_palette_rgb": salient_palette(img, k=5),
        }
        if args.reference:
            entry["ssim_to_reference"] = round(ssim(img, args.reference), 4)
            entry["delta_to_reference"] = frame_visual_delta(img, args.reference)
        results.append(entry)

    print(json.dumps({"ok": not any_issue, "source": _loaded_source, "results": results}, indent=2))
    return 0 if not any_issue else 2


if __name__ == "__main__":
    raise SystemExit(main())
