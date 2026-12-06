#!/usr/bin/env python3
"""ChoreoLume portable diagnostics, skill discovery, downstream setup, and smoke verifier.

Runs cleanly on Python 3.11+ stdlib without mutating global config, downloading weights,
starting heavy GPU models, or spending Google Flow credits.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
DEPS_FILE = REPO_ROOT / "DEPENDENCIES.json"


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _parse_frontmatter(skill_md: Path) -> dict[str, str]:
    text = skill_md.read_text(encoding="utf-8")
    if not text.startswith("---"):
        return {"name": skill_md.parent.name, "description": ""}
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {"name": skill_md.parent.name, "description": ""}
    meta: dict[str, str] = {}
    lines = parts[1].splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            k = k.strip()
            v = v.strip()
            if v in (">-", "|", ">"):
                block: list[str] = []
                i += 1
                while i < len(lines) and (lines[i].startswith("  ") or lines[i].strip() == ""):
                    block.append(lines[i].strip())
                    i += 1
                meta[k] = " ".join(x for x in block if x)
                continue
            meta[k] = v.strip("'\"")
        i += 1
    meta.setdefault("name", skill_md.parent.name)
    meta.setdefault("description", "")
    return meta


def discover_skills() -> list[dict[str, str]]:
    out = []
    if not SKILLS_DIR.exists():
        return out
    for child in sorted(SKILLS_DIR.iterdir()):
        sm = child / "SKILL.md"
        if child.is_dir() and sm.exists():
            meta = _parse_frontmatter(sm)
            out.append({
                "id": child.name,
                "name": meta["name"],
                "description": meta["description"],
                "path": sm.relative_to(REPO_ROOT).as_posix(),
            })
    return out


def _detect_executable(env_var: str, which_names: list[str], extra_candidates: list[Path]) -> str | None:
    val = os.environ.get(env_var)
    if val and Path(val).expanduser().exists():
        return str(Path(val).expanduser().resolve())
    for name in which_names:
        found = shutil.which(name)
        if found:
            return found
    for cand in extra_candidates:
        if cand.exists():
            return str(cand)
    return None


def _git_head() -> str | None:
    if not (REPO_ROOT / ".git").exists():
        return None
    proc = subprocess.run(["git", "-C", str(REPO_ROOT), "rev-parse", "HEAD"], capture_output=True, text=True)
    return proc.stdout.strip() if proc.returncode == 0 else None


def run_doctor() -> dict[str, Any]:
    wangp_root = Path(os.environ.get("WANGP_ROOT", r"C:\ai-tools\WanGP")).expanduser()
    blender_exe = _detect_executable(
        "BLENDER_EXE",
        ["blender"],
        [
            Path(r"D:\Games\Blender Foundation\Blender 5.3\blender.exe"),
            Path(r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"),
            Path(r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"),
        ],
    )
    ffmpeg_exe = _detect_executable(
        "FFMPEG_BIN",
        ["ffmpeg"],
        [wangp_root / "ffmpeg_bins" / "ffmpeg.exe"],
    )
    pillow_ok = False
    numpy_ok = False
    try:
        import PIL  # noqa: F401
        pillow_ok = True
    except Exception:
        pass
    try:
        import numpy  # noqa: F401
        numpy_ok = True
    except Exception:
        pass

    skills = discover_skills()
    deps_valid = DEPS_FILE.exists()
    if deps_valid:
        try:
            json.loads(DEPS_FILE.read_text(encoding="utf-8"))
        except Exception:
            deps_valid = False

    return {
        "repo_root": str(REPO_ROOT),
        "git_head": _git_head(),
        "python": sys.version.split()[0],
        "core_toolkit_ready": bool(skills and deps_valid and (REPO_ROOT / "creative-pack" / "scripts" / "image_sanity_check.py").exists()),
        "skills_count": len(skills),
        "skills": [s["id"] for s in skills],
        "python_imaging": {"pillow": pillow_ok, "numpy": numpy_ok},
        "dependencies_manifest_valid": deps_valid,
        "external_tools": {
            "git": shutil.which("git"),
            "node": shutil.which("node"),
            "blender": blender_exe,
            "ffmpeg": ffmpeg_exe,
            "wangp_root": str(wangp_root) if (wangp_root / "wgp.py").exists() else None,
            "wangp_python": str(wangp_root / ".venv" / "Scripts" / "python.exe")
            if (wangp_root / ".venv" / "Scripts" / "python.exe").exists()
            else None,
            "upstream_dir_present": (REPO_ROOT / "upstream").exists(),
        },
    }


def init_downstream(dest: Path, selected_skills: list[str], *, include_scripts: bool, dry_run: bool) -> dict[str, Any]:
    dest = dest.resolve()
    available = {s["id"] for s in discover_skills()}
    unknown = [s for s in selected_skills if s not in available]
    if unknown:
        raise ValueError(f"Unknown skill(s): {unknown}. Available: {sorted(available)}")

    lock_path = dest / ".agents" / "choreolume-lock.json"
    actions: list[dict[str, str]] = []
    managed_files: list[dict[str, str]] = []

    for skill in selected_skills:
        src_dir = SKILLS_DIR / skill
        dst_dir = dest / ".agents" / "skills" / skill
        for src_file in sorted(src_dir.rglob("*")):
            if not src_file.is_file():
                continue
            rel = src_file.relative_to(src_dir)
            dst_file = dst_dir / rel
            if dst_file.exists() and not lock_path.exists():
                raise FileExistsError(f"Refusing to overwrite existing project file: {dst_file}")
            actions.append({"action": "copy", "from": str(src_file), "to": str(dst_file)})
            managed_files.append({
                "path": dst_file.relative_to(dest).as_posix(),
                "sha256": _sha256_file(src_file),
            })

    if include_scripts:
        script_files = [
            (REPO_ROOT / "creative-pack" / "scripts" / "image_sanity_check.py", dest / ".agents" / "choreolume" / "scripts" / "image_sanity_check.py"),
            (REPO_ROOT / "creative-pack" / "scripts" / "vendor" / "__init__.py", dest / ".agents" / "choreolume" / "scripts" / "vendor" / "__init__.py"),
            (REPO_ROOT / "creative-pack" / "scripts" / "vendor" / "imaging.py", dest / ".agents" / "choreolume" / "scripts" / "vendor" / "imaging.py"),
        ]
        for src_file, dst_file in script_files:
            actions.append({"action": "copy", "from": str(src_file), "to": str(dst_file)})
            managed_files.append({
                "path": dst_file.relative_to(dest).as_posix(),
                "sha256": _sha256_file(src_file),
            })

    lock_payload = {
        "toolkit": "choreolume",
        "version": "0.1.0",
        "source_commit": _git_head() or "local-uncommitted",
        "installed_skills": selected_skills,
        "include_scripts": include_scripts,
        "managed_files": managed_files,
    }

    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
        for act in actions:
            dst_file = Path(act["to"])
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(act["from"], dst_file)
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path.write_text(json.dumps(lock_payload, indent=2) + "\n", encoding="utf-8")

    return {"dry_run": dry_run, "destination": str(dest), "lock_file": str(lock_path), "files_count": len(actions), "skills": selected_skills}


def remove_downstream(dest: Path, *, force: bool, dry_run: bool) -> dict[str, Any]:
    dest = dest.resolve()
    lock_path = dest / ".agents" / "choreolume-lock.json"
    if not lock_path.exists():
        raise FileNotFoundError(f"No choreolume lock file found at {lock_path}")
    lock = json.loads(lock_path.read_text(encoding="utf-8"))
    removed: list[str] = []
    skipped_modified: list[str] = []

    for entry in lock.get("managed_files", []):
        p = dest / entry["path"]
        if not p.exists():
            continue
        if not force and _sha256_file(p) != entry["sha256"]:
            skipped_modified.append(entry["path"])
            continue
        removed.append(entry["path"])
        if not dry_run:
            p.unlink()

    if not dry_run and not skipped_modified:
        lock_path.unlink()
        for skill in lock.get("installed_skills", []):
            sdir = dest / ".agents" / "skills" / skill
            if sdir.exists() and not any(sdir.rglob("*")):
                sdir.rmdir()
        for d in [dest / ".agents" / "choreolume" / "scripts" / "vendor", dest / ".agents" / "choreolume" / "scripts", dest / ".agents" / "choreolume", dest / ".agents" / "skills"]:
            if d.exists() and not any(d.iterdir()):
                d.rmdir()

    return {"dry_run": dry_run, "removed": removed, "skipped_modified": skipped_modified}


def run_smoke() -> dict[str, Any]:
    sample = REPO_ROOT / "experiments" / "exp03-generative-media" / "references" / "S01_roomB_start.png"
    script = REPO_ROOT / "creative-pack" / "scripts" / "image_sanity_check.py"
    temp_ctx = None
    if not sample.exists():
        from PIL import Image, ImageDraw
        temp_ctx = tempfile.TemporaryDirectory()
        sample = Path(temp_ctx.name) / "smoke.png"
        im = Image.new("RGB", (320, 180), (48, 56, 64))
        d = ImageDraw.Draw(im)
        d.rectangle([40, 20, 280, 160], fill=(180, 170, 150))
        d.ellipse([110, 50, 210, 140], fill=(95, 130, 110))
        im.save(sample)
    try:
        proc = subprocess.run([sys.executable, str(script), str(sample)], capture_output=True, text=True, check=True)
        parsed = json.loads(proc.stdout)
        return {"ok": bool(parsed.get("ok")), "sample": str(sample), "sanity_source": parsed.get("source")}
    finally:
        if temp_ctx is not None:
            temp_ctx.cleanup()


def main() -> int:
    ap = argparse.ArgumentParser(description="ChoreoLume environment doctor, downstream installer, and smoke tool")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Diagnose ChoreoLume toolkit, Python imaging, and optional external tools")
    sub.add_parser("list-skills", help="List available project-scoped ChoreoLume skills")
    sub.add_parser("smoke", help="Run zero-cost deterministic image sanity & manifest verification")

    p_init = sub.add_parser("init-downstream", help="Selectively install ChoreoLume skills into a downstream repo")
    p_init.add_argument("--dest", type=Path, required=True)
    p_init.add_argument("--skills", required=True, help="Comma-separated skill IDs")
    p_init.add_argument("--include-scripts", action="store_true", help="Also vendor MIT image_sanity_check helper")
    p_init.add_argument("--dry-run", action="store_true")

    p_rm = sub.add_parser("remove-downstream", help="Cleanly roll back ChoreoLume-managed downstream files")
    p_rm.add_argument("--dest", type=Path, required=True)
    p_rm.add_argument("--force", action="store_true")
    p_rm.add_argument("--dry-run", action="store_true")

    args = ap.parse_args()
    if args.cmd == "doctor":
        print(json.dumps(run_doctor(), indent=2))
    elif args.cmd == "list-skills":
        print(json.dumps(discover_skills(), indent=2))
    elif args.cmd == "smoke":
        res = run_smoke()
        print(json.dumps(res, indent=2))
        return 0 if res["ok"] else 2
    elif args.cmd == "init-downstream":
        skills = [s.strip() for s in args.skills.split(",") if s.strip()]
        print(json.dumps(init_downstream(args.dest, skills, include_scripts=args.include_scripts, dry_run=args.dry_run), indent=2))
    elif args.cmd == "remove-downstream":
        print(json.dumps(remove_downstream(args.dest, force=args.force, dry_run=args.dry_run), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
