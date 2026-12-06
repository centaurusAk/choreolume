#!/usr/bin/env python3
"""Prepare anonymized before/after pairs + anonymized final concepts for blind reviewer inspection."""
from __future__ import annotations

import json
import random
import shutil
from pathlib import Path
from PIL import Image

EXP_DIR = Path(__file__).resolve().parent
BLIND_DIR = EXP_DIR / "blind_review"
SCORING_DIR = EXP_DIR / "scoring"
BLIND_DIR.mkdir(parents=True, exist_ok=True)
SCORING_DIR.mkdir(parents=True, exist_ok=True)

rng = random.Random(20261206)

pairs_info = {}
directions = [
    ("A", EXP_DIR / "A_monumental"),
    ("B", EXP_DIR / "B_editorial"),
    ("C", EXP_DIR / "C_optical"),
]

# Anonymize initial vs final at uniform 960x540 PNG resolution so file size/dimensions don't leak identity!
for key, dpath in directions:
    pdir = BLIND_DIR / f"pair_{key}"
    pdir.mkdir(parents=True, exist_ok=True)
    order = ["initial", "final"]
    rng.shuffle(order)
    mapping = {}
    for idx, stage_name in enumerate(order, start=1):
        cname = f"cand_{idx}.png"
        im = Image.open(dpath / f"{stage_name}.png").convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)
        im.save(pdir / cname, format="PNG")
        mapping[cname] = stage_name
    pairs_info[f"pair_{key}"] = mapping

# Also prepare anonymized 960x540 final candidates for overall direction ranking
final_keys = [k for k, _ in directions]
rng.shuffle(final_keys)
concept_mapping = {}
for idx, k in enumerate(final_keys, start=1):
    dpath = dict(directions)[k]
    cname = f"concept_{idx}.png"
    im = Image.open(dpath / "final.png").convert("RGB").resize((960, 540), Image.Resampling.LANCZOS)
    im.save(BLIND_DIR / cname, format="PNG")
    concept_mapping[cname] = k

manifest = {
    "seed": 20261206,
    "pairs": pairs_info,
    "overall_concepts": concept_mapping,
}
(SCORING_DIR / "blind_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
print("Prepared anonymized blind review assets (dimensions normalized to 960x540 PNG).")
