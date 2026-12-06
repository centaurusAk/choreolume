#!/usr/bin/env python3
"""Fetch a curated, compact set of CC0 Poly Haven visual references (thumbnails + 1K PBR/HDRIs)
for Experiment 1 Directions A, B, C and record exact provenance.
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent / "references"
ROOT.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "creative-dev-lab-exp01/1.0"}


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def download(url: str, dest: Path) -> None:
    if dest.exists() and dest.stat().st_size > 0:
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=45) as resp:
        dest.write_bytes(resp.read())


def pick_assets():
    hdris = fetch_json("https://api.polyhaven.com/assets?t=hdris")
    textures = fetch_json("https://api.polyhaven.com/assets?t=textures")

    def find_first(catalog, keywords):
        for k in keywords:
            if k in catalog:
                return k
        for slug, meta in catalog.items():
            name = (slug + " " + " ".join(meta.get("tags", []))).lower()
            if all(kw in name for kw in keywords):
                return slug
        return None

    chosen = {
        "A_monumental": {
            "hdri": find_first(hdris, ["studio_small_09"]) or find_first(hdris, ["dark", "studio"]) or "studio_small_09",
            "tex": find_first(textures, ["concrete_layers_02"]) or find_first(textures, ["dark", "concrete"]) or find_first(textures, ["slate"]),
        },
        "B_editorial": {
            "hdri": find_first(hdris, ["brown_photostudio_02"]) or find_first(hdris, ["loft"]) or find_first(hdris, ["studio"]),
            "tex": find_first(textures, ["plastered_wall_04"]) or find_first(textures, ["plaster"]) or find_first(textures, ["travertine"]),
        },
        "C_optical": {
            "hdri": find_first(hdris, ["studio_small_08"]) or find_first(hdris, ["studio_small_03"]) or find_first(hdris, ["studio"]),
            "tex": find_first(textures, ["brushed_metal"]) or find_first(textures, ["metal_plate"]) or find_first(textures, ["granite"]),
        },
    }
    return chosen, hdris, textures


def main() -> None:
    chosen, hdris, textures = pick_assets()
    provenance = []
    for direction, slugs in chosen.items():
        ddir = ROOT / direction
        ddir.mkdir(parents=True, exist_ok=True)

        for kind, slug in [("hdri", slugs["hdri"]), ("texture", slugs["tex"])]:
            if not slug:
                continue
            thumb_url = f"https://cdn.polyhaven.com/asset_img/thumbs/{slug}.png?width=768"
            thumb_path = ddir / f"ref_{kind}_{slug}.png"
            download(thumb_url, thumb_path)

            files_meta = fetch_json(f"https://api.polyhaven.com/files/{slug}")
            downloaded_files = []
            if kind == "hdri":
                exr_info = files_meta.get("hdri", {}).get("1k", {}).get("exr") or files_meta.get("hdri", {}).get("1k", {}).get("hdr")
                if exr_info:
                    ext = "exr" if "exr" in files_meta["hdri"]["1k"] else "hdr"
                    fpath = ddir / f"{slug}_1k.{ext}"
                    download(exr_info["url"], fpath)
                    downloaded_files.append(str(fpath))
            else:
                for map_name in ("Diffuse", "Rough", "nor_gl"):
                    info = files_meta.get(map_name, {}).get("1k", {}).get("jpg") or files_meta.get(map_name, {}).get("1k", {}).get("png")
                    if info:
                        ext = "jpg" if "jpg" in files_meta[map_name]["1k"] else "png"
                        fpath = ddir / f"{slug}_{map_name}_1k.{ext}"
                        download(info["url"], fpath)
                        downloaded_files.append(str(fpath))

            provenance.append({
                "direction": direction,
                "kind": kind,
                "slug": slug,
                "license": "CC0 1.0 Universal (Poly Haven)",
                "source_url": f"https://polyhaven.com/a/{slug}",
                "thumbnail": str(thumb_path),
                "files": downloaded_files,
            })

    (ROOT / "provenance.json").write_text(json.dumps(provenance, indent=2), encoding="utf-8")
    print(json.dumps(provenance, indent=2))


if __name__ == "__main__":
    main()
