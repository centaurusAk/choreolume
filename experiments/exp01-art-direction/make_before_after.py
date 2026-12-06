#!/usr/bin/env python3
"""Create a labeled 2-up before/after comparison sheet for a direction directory."""
from __future__ import annotations

import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


def build_sheet(dir_path: Path, title: str) -> Path:
    init_p = dir_path / "initial.png"
    fin_p = dir_path / "final.png"
    im_a = Image.open(init_p).convert("RGB")
    im_b = Image.open(fin_p).convert("RGB")

    target_w, target_h = 960, 540
    im_a = im_a.resize((target_w, target_h), Image.Resampling.LANCZOS)
    im_b = im_b.resize((target_w, target_h), Image.Resampling.LANCZOS)

    pad = 24
    header_h = 64
    canvas = Image.new("RGB", (target_w * 2 + pad * 3, target_h + header_h + pad * 2), (18, 19, 22))
    draw = ImageDraw.Draw(canvas)
    try:
        font_lg = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 22)
        font_sm = ImageFont.truetype("C:/Windows/Fonts/segoeui.ttf", 16)
    except Exception:
        font_lg = ImageFont.load_default()
        font_sm = font_lg

    draw.text((pad, 18), f"{title} — Before (Initial) vs After (Final)", fill=(238, 234, 226), font=font_lg)
    canvas.paste(im_a, (pad, header_h))
    canvas.paste(im_b, (pad * 2 + target_w, header_h))
    draw.text((pad, header_h + target_h + 10), f"INITIAL ({Image.open(init_p).size[0]}x{Image.open(init_p).size[1]})", fill=(185, 182, 175), font=font_sm)
    draw.text((pad * 2 + target_w, header_h + target_h + 10), f"FINAL ({Image.open(fin_p).size[0]}x{Image.open(fin_p).size[1]})", fill=(215, 195, 150), font=font_sm)

    out = dir_path / "before_after_sheet.png"
    canvas.save(out)
    print(f"Saved {out}")
    return out


if __name__ == "__main__":
    p = Path(sys.argv[1])
    t = sys.argv[2] if len(sys.argv) > 2 else p.name
    build_sheet(p, t)
