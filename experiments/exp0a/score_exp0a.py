#!/usr/bin/env python3
"""Score Experiment 0A Native vs Enhanced blind visual reviews against private ground truth."""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
FIELDS = [
    "subject_placement",
    "light_direction",
    "highlight_clipping",
    "shadow_detail",
    "color_temperature",
    "saturation",
    "perspective",
    "visual_distraction",
    "composition_imbalance",
]


def extract_json_blocks(md_path: Path) -> dict[str, dict]:
    text = md_path.read_text(encoding="utf-8")
    blocks = re.findall(r"```json\s*(\{.*?\})\s*```", text, re.S)
    out = {}
    for b in blocks:
        d = json.loads(b)
        out[d["id"]] = d
    return out


def main() -> None:
    summary = {}
    for mode in ("native", "enhanced"):
        gt_list = json.loads((ROOT / mode / "private_manifest" / "ground_truth.json").read_text(encoding="utf-8"))
        gt = {x["id"]: x for x in gt_list}
        pred = extract_json_blocks(ROOT / mode / "review_response.md")

        total = 0
        correct = 0
        per_field = {f: [0, 0] for f in FIELDS}
        per_image = {}

        for img_id, g in sorted(gt.items()):
            p = pred.get(img_id, {})
            mismatches = []
            img_total = 0
            img_correct = 0
            for f in FIELDS:
                total += 1
                img_total += 1
                per_field[f][1] += 1
                if p.get(f) == g.get(f):
                    correct += 1
                    img_correct += 1
                    per_field[f][0] += 1
                else:
                    mismatches.append({"field": f, "predicted": p.get(f), "ground_truth": g.get(f)})
            per_image[img_id] = {
                "channel": g["channel"],
                "accuracy": f"{img_correct}/{img_total}",
                "mismatches": mismatches,
            }

        summary[mode] = {
            "overall_accuracy": f"{correct}/{total} ({100 * correct / total:.1f}%)",
            "per_field": {f: f"{c}/{t} ({100 * c / t:.0f}%)" for f, (c, t) in per_field.items()},
            "per_image": per_image,
            "viewport_02_present_in_review": "viewport_02" in pred,
        }

    (ROOT / "exp0a_scoring_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
