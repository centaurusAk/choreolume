#!/usr/bin/env python3
"""ChoreoLume portable diagnostics, reference resolver, safe downstream installer, and smoke verifier.

Runs cleanly on Python 3.11+ stdlib without mutating global config, downloading large weights,
launching heavy GPU inference, or spending Google Flow credits.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = REPO_ROOT / ".agents" / "skills"
DEPS_FILE = REPO_ROOT / "DEPENDENCIES.json"


def _read_deps() -> dict[str, Any]:
    return json.loads(DEPS_FILE.read_text(encoding="utf-8"))


def _toolkit_version() -> str:
    try:
        return str(_read_deps().get("version", "0.0.0"))
    except Exception:
        return "0.0.0"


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


def resolve_upstream_root(explicit_dir: Path | None = None) -> Path:
    if explicit_dir is not None:
        return explicit_dir.expanduser().resolve()
    env_dir = os.environ.get("CHOREOLUME_UPSTREAM_DIR")
    if env_dir:
        return Path(env_dir).expanduser().resolve()
    return REPO_ROOT / "upstream"


_TRANSIENT_GIT_MARKERS = (
    "could not resolve host",
    "temporary failure",
    "connection reset",
    "connection refused",
    "connection timed out",
    "operation timed out",
    "timed out",
    "ssl",
    "tls",
    "gnutls",
    "schannel",
    "rpc failed",
    "recv failure",
    "early eof",
    "http/2",
    "returned error: 500",
    "returned error: 502",
    "returned error: 503",
    "returned error: 504",
    "the requested url returned error: 5",
    "failed to connect",
    "network is unreachable",
)


def _rmtree_force(path: Path) -> None:
    if not path.exists():
        return

    def _on_error(func: Any, p: str, _exc_info: Any) -> None:
        try:
            os.chmod(p, stat.S_IWRITE | stat.S_IREAD)
        except OSError:
            pass
        func(p)

    shutil.rmtree(path, onerror=_on_error)


def _git_output(repo_dir: Path, args: list[str], *, timeout: int = 15) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    return subprocess.run(
        ["git", "-C", str(repo_dir), *args],
        capture_output=True,
        text=True,
        timeout=timeout,
        env=env,
    )


def _is_transient_git_error(stderr: str, *, timed_out: bool = False) -> bool:
    if timed_out:
        return True
    low = (stderr or "").lower()
    if any(perm in low for perm in ("not our ref", "repository not found", "authentication failed", "not a valid object")):
        return False
    return any(marker in low for marker in _TRANSIENT_GIT_MARKERS)


def _run_git_with_retry(
    git_args: list[str],
    *,
    cwd: Path | None = None,
    timeout: int = 300,
    max_retries: int = 2,
    retry_backoff: float = 1.5,
    on_before_retry: Any = None,
) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, "GIT_TERMINAL_PROMPT": "0"}
    last_err = ""
    for attempt in range(max_retries + 1):
        timed_out = False
        try:
            proc = subprocess.run(
                ["git", *git_args],
                cwd=str(cwd) if cwd else None,
                capture_output=True,
                text=True,
                timeout=timeout,
                env=env,
            )
            if proc.returncode == 0:
                return proc
            last_err = (proc.stderr or proc.stdout or f"git exited {proc.returncode}").strip()
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            last_err = f"git timed out after {timeout}s: {exc.cmd}"

        if attempt < max_retries and _is_transient_git_error(last_err, timed_out=timed_out):
            if on_before_retry is not None:
                on_before_retry()
            if retry_backoff > 0:
                time.sleep(retry_backoff * (attempt + 1))
            continue
        raise RuntimeError(last_err)
    raise RuntimeError(last_err)


def _inspect_upstream_checkout(sdir: Path, expected_sha: str) -> dict[str, Any]:
    if not sdir.exists():
        return {
            "exists": False,
            "is_git_repo": False,
            "actual_commit": None,
            "commit_matches": False,
            "dirty": False,
            "has_tracked_files": False,
            "status": "missing",
        }
    if not sdir.is_dir() or not (sdir / ".git").exists():
        return {
            "exists": True,
            "is_git_repo": False,
            "actual_commit": None,
            "commit_matches": False,
            "dirty": False,
            "has_tracked_files": False,
            "status": "incomplete_or_non_git",
        }

    top_proc = _git_output(sdir, ["rev-parse", "--show-toplevel"])
    if top_proc.returncode != 0 or Path(top_proc.stdout.strip()).resolve() != sdir.resolve():
        return {
            "exists": True,
            "is_git_repo": False,
            "actual_commit": None,
            "commit_matches": False,
            "dirty": False,
            "has_tracked_files": False,
            "status": "incomplete_or_non_git",
        }

    head_proc = _git_output(sdir, ["rev-parse", "--verify", "HEAD"])
    if head_proc.returncode != 0:
        return {
            "exists": True,
            "is_git_repo": True,
            "actual_commit": None,
            "commit_matches": False,
            "dirty": False,
            "has_tracked_files": False,
            "status": "incomplete_or_non_git",
        }
    actual_head = head_proc.stdout.strip()
    ls_proc = _git_output(sdir, ["ls-files"])
    has_files = ls_proc.returncode == 0 and bool(ls_proc.stdout.strip())
    status_proc = _git_output(sdir, ["status", "--porcelain"])
    dirty = status_proc.returncode == 0 and bool(status_proc.stdout.strip())
    commit_matches = actual_head == expected_sha

    if not has_files:
        status = "incomplete_or_non_git"
    elif not commit_matches:
        status = "wrong_commit"
    elif dirty:
        status = "available_modified"
    else:
        status = "available"

    return {
        "exists": True,
        "is_git_repo": True,
        "actual_commit": actual_head,
        "commit_matches": commit_matches,
        "dirty": dirty,
        "has_tracked_files": has_files,
        "status": status,
    }


def check_references(upstream_dir: Path | None = None) -> dict[str, Any]:
    """Audit skill reference links and upstream creative bundles (verifying git integrity and pinned HEAD)."""
    deps = _read_deps()
    up_root = resolve_upstream_root(upstream_dir)
    sources_status = {}
    for src in deps.get("upstream_skill_sources", []):
        sid = src["name"]
        sdir = up_root / sid
        expected_sha = src["commit"]
        info = _inspect_upstream_checkout(sdir, expected_sha)
        if not info["exists"]:
            if src.get("status") == "core_imaging_vendored_with_upstream_optional":
                status = "vendored_core_optional_upstream"
            else:
                status = "missing_optional"
        else:
            status = info["status"]
        sources_status[sid] = {
            "status": status,
            "license": src.get("license"),
            "pinned_commit": expected_sha,
            "actual_commit": info["actual_commit"],
            "commit_matches": info["commit_matches"],
            "dirty": info["dirty"],
            "path": str(sdir),
            "acquire_cmd": f"python scripts/choreolume_ctl.py fetch-upstream --sources {sid}",
        }

    broken_required_links: list[dict[str, str]] = []
    skill_refs: dict[str, list[dict[str, Any]]] = {}
    for s in discover_skills():
        sm_path = REPO_ROOT / s["path"]
        txt = sm_path.read_text(encoding="utf-8")
        entries = []
        for _label, link in re.findall(r"\[([^\]]+)\]\(([^)#]+)\)", txt):
            if link.startswith(("http://", "https://", "customization://")):
                continue
            target = (sm_path.parent / link).resolve()
            is_upstream = link.startswith("../../../upstream/")
            if is_upstream:
                rel_up = link[len("../../../upstream/"):]
                resolved = (up_root / rel_up).resolve()
                sid = rel_up.split("/", 1)[0] if rel_up else ""
                src_info = sources_status.get(sid)
                src_valid = src_info is None or src_info["status"] in ("available", "available_modified")
                exists = resolved.exists() and src_valid
                entries.append({
                    "link": link,
                    "kind": "optional_upstream",
                    "available": exists,
                    "source_status": src_info["status"] if src_info else None,
                    "resolved": str(resolved),
                })
            else:
                exists = target.exists()
                entries.append({
                    "link": link,
                    "kind": "required_local",
                    "available": exists,
                    "resolved": str(target),
                })
                if not exists:
                    broken_required_links.append({"skill": s["id"], "link": link, "resolved": str(target)})
        skill_refs[s["id"]] = entries

    return {
        "upstream_root": str(up_root),
        "upstream_root_exists": up_root.exists(),
        "broken_required_links": broken_required_links,
        "upstream_sources": sources_status,
        "skill_references": skill_refs,
    }


def _has_commit(repo_dir: Path, sha: str) -> bool:
    return _git_output(repo_dir, ["cat-file", "-e", f"{sha}^{{commit}}"]).returncode == 0


def _ensure_pinned_commit(
    repo_dir: Path,
    url: str,
    expected_sha: str,
    *,
    timeout: int,
    max_retries: int,
    retry_backoff: float,
) -> None:
    if _has_commit(repo_dir, expected_sha):
        return

    ls_proc = _run_git_with_retry(
        ["ls-remote", url],
        timeout=min(timeout, 60),
        max_retries=max_retries,
        retry_backoff=retry_backoff,
    )
    matching_refs = [
        line.split("\t", 1)[1].strip()
        for line in ls_proc.stdout.splitlines()
        if "\t" in line and line.split("\t", 1)[0].strip() == expected_sha
    ]
    for ref_name in matching_refs:
        if ref_name == "HEAD":
            continue
        clean_ref = ref_name[:-3] if ref_name.endswith("^{}") else ref_name
        _run_git_with_retry(
            ["-C", str(repo_dir), "fetch", "--depth", "1", "origin", clean_ref],
            timeout=timeout,
            max_retries=max_retries,
            retry_backoff=retry_backoff,
        )
        if _has_commit(repo_dir, expected_sha):
            return

    fetch_err: str | None = None
    try:
        _run_git_with_retry(
            ["-C", str(repo_dir), "fetch", "--depth", "1", "origin", expected_sha],
            timeout=timeout,
            max_retries=max_retries,
            retry_backoff=retry_backoff,
        )
    except RuntimeError as exc:
        fetch_err = str(exc)

    if _has_commit(repo_dir, expected_sha):
        return

    # Fallback when remote disallows raw unadvertised SHA wants: fetch shallow commit graph with lazy blobs.
    is_shallow = (repo_dir / ".git" / "shallow").exists()
    unshallow_args = ["fetch", "--filter=blob:none", "--unshallow", "origin"] if is_shallow else ["fetch", "--filter=blob:none", "origin"]
    try:
        _run_git_with_retry(
            ["-C", str(repo_dir), *unshallow_args],
            timeout=timeout,
            max_retries=max_retries,
            retry_backoff=retry_backoff,
        )
    except RuntimeError:
        fallback_args = ["fetch", "--unshallow", "origin"] if is_shallow else ["fetch", "origin"]
        try:
            _run_git_with_retry(
                ["-C", str(repo_dir), *fallback_args],
                timeout=timeout,
                max_retries=max_retries,
                retry_backoff=retry_backoff,
            )
        except RuntimeError as exc2:
            if fetch_err:
                raise RuntimeError(f"Pinned commit {expected_sha} unavailable ({fetch_err}; {exc2})") from exc2
            raise

    if not _has_commit(repo_dir, expected_sha):
        detail = f" ({fetch_err})" if fetch_err else ""
        raise RuntimeError(
            f"Pinned commit {expected_sha} was not found or is not fetchable from {url}{detail}; "
            "refusing to substitute latest commit."
        )


def _acquire_repo(
    entry: dict[str, Any],
    target: Path,
    *,
    timeout: int,
    max_retries: int,
    retry_backoff: float,
    existing_clean_repo: bool = False,
) -> None:
    url = entry["url"]
    expected_sha = entry["commit"]
    if existing_clean_repo:
        _ensure_pinned_commit(
            target,
            url,
            expected_sha,
            timeout=timeout,
            max_retries=max_retries,
            retry_backoff=retry_backoff,
        )
        _run_git_with_retry(
            ["-C", str(target), "checkout", "--detach", expected_sha],
            timeout=min(timeout, 120),
            max_retries=0,
            retry_backoff=0.0,
        )
        verified = _inspect_upstream_checkout(target, expected_sha)
        if not verified["commit_matches"] or not verified["has_tracked_files"]:
            raise RuntimeError(f"Post-checkout verification failed for {target}: actual={verified['actual_commit']}, expected={expected_sha}")
        return

    target.parent.mkdir(parents=True, exist_ok=True)
    stage_parent = Path(tempfile.mkdtemp(prefix=f".tmp-{target.name}-", dir=str(target.parent)))
    stage_repo = stage_parent / "repo"
    try:
        _run_git_with_retry(
            ["clone", "--depth", "1", "--single-branch", "--no-checkout", url, str(stage_repo)],
            timeout=timeout,
            max_retries=max_retries,
            retry_backoff=retry_backoff,
            on_before_retry=lambda: _rmtree_force(stage_repo),
        )
        _ensure_pinned_commit(
            stage_repo,
            url,
            expected_sha,
            timeout=timeout,
            max_retries=max_retries,
            retry_backoff=retry_backoff,
        )
        _run_git_with_retry(
            ["-C", str(stage_repo), "checkout", "--detach", expected_sha],
            timeout=min(timeout, 120),
            max_retries=0,
            retry_backoff=0.0,
        )
        verified = _inspect_upstream_checkout(stage_repo, expected_sha)
        if not verified["commit_matches"] or not verified["has_tracked_files"]:
            raise RuntimeError(
                f"Staged checkout verification failed for {entry['name']}: actual={verified['actual_commit']}, expected={expected_sha}"
            )
        shutil.move(str(stage_repo), str(target))
    finally:
        _rmtree_force(stage_parent)


def fetch_upstream(
    sources: list[str],
    *,
    dest: Path | None = None,
    dry_run: bool = False,
    max_retries: int = 2,
    retry_backoff: float = 1.5,
    timeout: int = 300,
) -> dict[str, Any]:
    """Selectively acquire pinned MIT/Apache-2.0 upstream creative resources with pin verification and safe recovery."""
    deps = _read_deps()
    by_id = {s["name"]: s for s in deps.get("upstream_skill_sources", [])}
    if sources == ["all"]:
        chosen = list(by_id.keys())
    else:
        unknown = [s for s in sources if s not in by_id]
        if unknown:
            raise ValueError(f"Unknown upstream source(s): {unknown}. Available: {sorted(by_id)}")
        chosen = sources

    up_root = resolve_upstream_root(dest)
    actions: list[dict[str, Any]] = []
    acquired_ids: list[str] = []
    already_ids: list[str] = []
    preserved_ids: list[str] = []
    failed_ids: list[str] = []

    for sid in chosen:
        entry = by_id[sid]
        target = up_root / sid
        expected_sha = entry["commit"]
        info = _inspect_upstream_checkout(target, expected_sha)

        action: dict[str, Any] = {
            "id": sid,
            "url": entry["url"],
            "commit": expected_sha,
            "license": entry["license"],
            "destination": str(target),
            "actual_commit": info["actual_commit"],
            "commit_matches": info["commit_matches"],
            "dirty": info["dirty"],
        }

        if not info["exists"]:
            if dry_run:
                action["state"] = "planned_clone"
            else:
                try:
                    _acquire_repo(
                        entry,
                        target,
                        timeout=timeout,
                        max_retries=max_retries,
                        retry_backoff=retry_backoff,
                        existing_clean_repo=False,
                    )
                    post = _inspect_upstream_checkout(target, expected_sha)
                    action["state"] = "cloned"
                    action["actual_commit"] = post["actual_commit"]
                    action["commit_matches"] = post["commit_matches"]
                    acquired_ids.append(sid)
                except Exception as exc:
                    action["state"] = "failed"
                    action["error"] = str(exc)
                    failed_ids.append(sid)
        elif info["status"] == "incomplete_or_non_git":
            action["state"] = "blocked_incomplete_or_non_git" if dry_run else "failed"
            action["error"] = (
                f"Existing path '{target}' is incomplete or not an independent git checkout; "
                "preserved untouched (remove or move it before retrying)."
            )
            failed_ids.append(sid)
        elif info["dirty"]:
            action["state"] = "would_preserve_modified" if dry_run else "preserved_modified"
            action["note"] = "Existing upstream checkout has local modifications; preserved untouched."
            preserved_ids.append(sid)
        elif info["commit_matches"]:
            action["state"] = "already_at_pin"
            already_ids.append(sid)
        else:
            if dry_run:
                action["state"] = "would_update_to_pin"
            else:
                try:
                    _acquire_repo(
                        entry,
                        target,
                        timeout=timeout,
                        max_retries=max_retries,
                        retry_backoff=retry_backoff,
                        existing_clean_repo=True,
                    )
                    post = _inspect_upstream_checkout(target, expected_sha)
                    action["state"] = "updated_to_pin"
                    action["previous_commit"] = info["actual_commit"]
                    action["actual_commit"] = post["actual_commit"]
                    action["commit_matches"] = post["commit_matches"]
                    acquired_ids.append(sid)
                except Exception as exc:
                    action["state"] = "failed"
                    action["error"] = str(exc)
                    failed_ids.append(sid)

        actions.append(action)

    return {
        "dry_run": dry_run,
        "upstream_root": str(up_root),
        "ok": len(failed_ids) == 0,
        "summary": {
            "requested": len(chosen),
            "acquired": len(acquired_ids),
            "already_at_pin": len(already_ids),
            "preserved_modified": len(preserved_ids),
            "failed": len(failed_ids),
            "acquired_ids": acquired_ids,
            "already_at_pin_ids": already_ids,
            "preserved_modified_ids": preserved_ids,
            "failed_ids": failed_ids,
        },
        "actions": actions,
    }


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


def _probe_cli_version(exe: str | None, args: list[str]) -> dict[str, Any]:
    if not exe:
        return {"executable": None, "executable_detected": False, "cli_verified": False, "version_line": None}
    try:
        proc = subprocess.run([exe, *args], capture_output=True, text=True, timeout=6)
        first_line = (proc.stdout or proc.stderr or "").strip().splitlines()[0] if (proc.stdout or proc.stderr) else ""
        return {
            "executable": exe,
            "executable_detected": True,
            "cli_verified": proc.returncode == 0,
            "version_line": first_line[:160],
        }
    except Exception as exc:
        return {"executable": exe, "executable_detected": True, "cli_verified": False, "error": str(exc)}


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
    ffmpeg_exe = _detect_executable("FFMPEG_BIN", ["ffmpeg"], [wangp_root / "ffmpeg_bins" / "ffmpeg.exe"])

    pillow_ok = importlib.util.find_spec("PIL") is not None
    numpy_ok = importlib.util.find_spec("numpy") is not None
    playwright_ok = importlib.util.find_spec("playwright") is not None

    skills = discover_skills()
    deps_valid = DEPS_FILE.exists()
    if deps_valid:
        try:
            json.loads(DEPS_FILE.read_text(encoding="utf-8"))
        except Exception:
            deps_valid = False

    refs = check_references()
    up_available = [k for k, v in refs["upstream_sources"].items() if v["status"] in ("available", "available_modified")]
    up_invalid = [k for k, v in refs["upstream_sources"].items() if v["status"] in ("wrong_commit", "incomplete_or_non_git")]
    up_missing = [k for k, v in refs["upstream_sources"].items() if v["status"] not in ("available", "available_modified")]

    blender_probe = _probe_cli_version(blender_exe, ["--version"])
    blender_probe["mcp_note"] = "Verify live blender-mcp addon separately via get_addon_status."
    ffmpeg_probe = _probe_cli_version(ffmpeg_exe, ["-version"])

    wangp_script = wangp_root / "wgp.py"
    wangp_venv_py = wangp_root / ".venv" / "Scripts" / "python.exe"
    wangp_ckpts = wangp_root / "ckpts"

    return {
        "repo_root": str(REPO_ROOT),
        "version": _toolkit_version(),
        "git_head": _git_head(),
        "python": sys.version.split()[0],
        "core_toolkit_ready": bool(
            skills
            and deps_valid
            and not refs["broken_required_links"]
            and (REPO_ROOT / "creative-pack" / "scripts" / "image_sanity_check.py").exists()
        ),
        "skills_count": len(skills),
        "skills": [s["id"] for s in skills],
        "references": {
            "upstream_root": refs["upstream_root"],
            "broken_required_links": len(refs["broken_required_links"]),
            "upstream_available": up_available,
            "upstream_invalid": up_invalid,
            "upstream_missing_or_optional": up_missing,
        },
        "runtime_capabilities": {
            "python_imaging": {"pillow": pillow_ok, "numpy": numpy_ok, "working": pillow_ok and numpy_ok},
            "playwright_package_installed": playwright_ok,
            "git_cli": _probe_cli_version(shutil.which("git"), ["--version"]),
            "node_cli": _probe_cli_version(shutil.which("node"), ["--version"]),
            "blender_cli": blender_probe,
            "ffmpeg_cli": ffmpeg_probe,
            "wangp_external": {
                "wgp_root_present": wangp_script.exists(),
                "venv_python_present": wangp_venv_py.exists(),
                "ckpts_dir_present": wangp_ckpts.exists(),
                "inference_verified_by_doctor": False,
                "note": "Doctor does not launch GPU inference or load checkpoints.",
            },
            "google_flow": {
                "kind": "cloud_web_service",
                "credits_consumed_by_doctor": 0,
                "note": "Manual Start upload required in browser UI; check credits explicitly before running.",
            },
        },
    }


def _load_and_validate_lock(lock_path: Path) -> dict[str, Any] | None:
    if not lock_path.exists():
        return None
    try:
        data = json.loads(lock_path.read_text(encoding="utf-8"))
    except Exception as exc:
        raise ValueError(f"Invalid lockfile JSON at {lock_path}: {exc}") from exc
    if not isinstance(data, dict) or data.get("toolkit") != "choreolume":
        raise ValueError(f"Unrecognized or invalid lockfile ownership at {lock_path}: expected toolkit='choreolume'.")
    mf = data.get("managed_files")
    if not isinstance(mf, list) or any(
        not isinstance(e, dict) or not isinstance(e.get("path"), str) or not isinstance(e.get("sha256"), str)
        for e in mf
    ):
        raise ValueError(f"Malformed managed_files records in {lock_path}.")
    return data


def _collect_downstream_files(selected_skills: list[str], *, include_scripts: bool, include_refs: bool) -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []
    for skill in selected_skills:
        src_dir = SKILLS_DIR / skill
        for src_file in sorted(src_dir.rglob("*")):
            if src_file.is_file():
                rel = src_file.relative_to(src_dir).as_posix()
                items.append((src_file, f".agents/skills/{skill}/{rel}"))

    if include_scripts:
        script_pairs = [
            (REPO_ROOT / "creative-pack" / "scripts" / "image_sanity_check.py", ".agents/choreolume/scripts/image_sanity_check.py"),
            (REPO_ROOT / "creative-pack" / "scripts" / "vendor" / "__init__.py", ".agents/choreolume/scripts/vendor/__init__.py"),
            (REPO_ROOT / "creative-pack" / "scripts" / "vendor" / "imaging.py", ".agents/choreolume/scripts/vendor/imaging.py"),
            (REPO_ROOT / "creative-pack" / "scripts" / "vendor" / "LICENSE", ".agents/choreolume/scripts/vendor/LICENSE"),
            (REPO_ROOT / "THIRD_PARTY_NOTICES.md", ".agents/choreolume/THIRD_PARTY_NOTICES.md"),
            (REPO_ROOT / "DEPENDENCIES.json", ".agents/choreolume/DEPENDENCIES.json"),
        ]
        items.extend(script_pairs)

    if include_refs:
        ref_pairs = [
            (REPO_ROOT / "creative-pack" / "CAPABILITY_INDEX.md", ".agents/choreolume/references/CAPABILITY_INDEX.md"),
            (REPO_ROOT / "creative-pack" / "references" / "threshold-dolly-production-recipe.md", ".agents/choreolume/references/threshold-dolly-production-recipe.md"),
            (REPO_ROOT / "creative-pack" / "references" / "creative-media-production-brief.md", ".agents/choreolume/references/creative-media-production-brief.md"),
        ]
        items.extend(ref_pairs)

    return items


def init_downstream(
    dest: Path,
    selected_skills: list[str],
    *,
    include_scripts: bool,
    include_refs: bool = True,
    force: bool = False,
    dry_run: bool = False,
) -> dict[str, Any]:
    dest = dest.resolve()
    available = {s["id"] for s in discover_skills()}
    unknown = [s for s in selected_skills if s not in available]
    if unknown:
        raise ValueError(f"Unknown skill(s): {unknown}. Available: {sorted(available)}")

    lock_path = dest / ".agents" / "choreolume-lock.json"
    existing_lock = _load_and_validate_lock(lock_path)
    prev_managed: dict[str, str] = (
        {e["path"]: e["sha256"] for e in existing_lock.get("managed_files", [])}
        if existing_lock
        else {}
    )
    prev_skills: list[str] = list(existing_lock.get("installed_skills", [])) if existing_lock else []

    planned = _collect_downstream_files(selected_skills, include_scripts=include_scripts, include_refs=include_refs)

    conflicts: list[dict[str, str]] = []
    actions: list[dict[str, str]] = []
    new_managed_map: dict[str, str] = dict(prev_managed)

    for src_file, rel_str in planned:
        dst_file = dest / rel_str
        src_sha = _sha256_file(src_file)
        if dst_file.exists():
            cur_sha = _sha256_file(dst_file)
            recorded_sha = prev_managed.get(rel_str)
            if recorded_sha is None:
                conflicts.append({"path": rel_str, "reason": "unmanaged_file_exists"})
                if not force:
                    continue
            elif cur_sha != recorded_sha:
                conflicts.append({"path": rel_str, "reason": "user_modified_file"})
                if not force:
                    continue
            act_kind = "overwrite_forced" if (recorded_sha is None or cur_sha != recorded_sha) else "update"
        else:
            act_kind = "create"
        actions.append({"action": act_kind, "from": str(src_file), "to": rel_str})
        new_managed_map[rel_str] = src_sha

    if conflicts and not force:
        raise FileExistsError(
            json.dumps({
                "error": "Downstream installation aborted due to file conflicts (pass --force to overwrite).",
                "dry_run": dry_run,
                "destination": str(dest),
                "conflicts": conflicts,
            }, indent=2)
        )

    merged_skills = list(dict.fromkeys([*prev_skills, *selected_skills]))
    lock_payload = {
        "toolkit": "choreolume",
        "version": _toolkit_version(),
        "source_commit": _git_head() or "local-uncommitted",
        "installed_skills": merged_skills,
        "include_scripts": bool(include_scripts or (existing_lock.get("include_scripts") if existing_lock else False)),
        "include_refs": bool(include_refs or (existing_lock.get("include_refs") if existing_lock else False)),
        "managed_files": [{"path": k, "sha256": v} for k, v in sorted(new_managed_map.items())],
    }

    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
        for act in actions:
            dst_file = dest / act["to"]
            dst_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(act["from"], dst_file)
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        lock_path.write_text(json.dumps(lock_payload, indent=2) + "\n", encoding="utf-8")

    return {
        "dry_run": dry_run,
        "destination": str(dest),
        "lock_file": str(lock_path),
        "version": lock_payload["version"],
        "skills_installed_now": selected_skills,
        "all_managed_skills": merged_skills,
        "actions_count": len(actions),
        "conflicts": conflicts,
    }


def remove_downstream(dest: Path, *, force: bool = False, dry_run: bool = False) -> dict[str, Any]:
    dest = dest.resolve()
    lock_path = dest / ".agents" / "choreolume-lock.json"
    lock = _load_and_validate_lock(lock_path)
    if lock is None:
        raise FileNotFoundError(f"No choreolume lock file found at {lock_path}")

    removed: list[str] = []
    skipped_modified: list[str] = []
    remaining_entries: list[dict[str, str]] = []

    for entry in lock.get("managed_files", []):
        p = dest / entry["path"]
        if not p.exists():
            continue
        if not force and _sha256_file(p) != entry["sha256"]:
            skipped_modified.append(entry["path"])
            remaining_entries.append(entry)
            continue
        removed.append(entry["path"])
        if not dry_run:
            p.unlink()

    if not dry_run:
        if remaining_entries:
            lock["managed_files"] = remaining_entries
            lock_path.write_text(json.dumps(lock, indent=2) + "\n", encoding="utf-8")
        else:
            lock_path.unlink()
        for skill in lock.get("installed_skills", []):
            sdir = dest / ".agents" / "skills" / skill
            if sdir.exists() and not any(sdir.rglob("*")):
                sdir.rmdir()
        for d in [
            dest / ".agents" / "choreolume" / "references",
            dest / ".agents" / "choreolume" / "scripts" / "vendor",
            dest / ".agents" / "choreolume" / "scripts",
            dest / ".agents" / "choreolume",
            dest / ".agents" / "skills",
        ]:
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
    ap = argparse.ArgumentParser(description="ChoreoLume environment doctor, reference resolver, downstream installer, and smoke tool")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("doctor", help="Diagnose ChoreoLume toolkit, references, and external runtime capabilities")
    sub.add_parser("list-skills", help="List available project-scoped ChoreoLume skills")
    sub.add_parser("smoke", help="Run zero-cost deterministic image sanity verification")

    p_refs = sub.add_parser("check-refs", help="Check local & optional upstream creative reference availability")
    p_refs.add_argument("--upstream-dir", type=Path, default=None)

    p_fetch = sub.add_parser("fetch-upstream", help="Selectively clone pinned MIT/Apache-2.0 upstream resources")
    p_fetch.add_argument("--sources", required=True, help="Comma-separated upstream IDs from DEPENDENCIES.json, or 'all'")
    p_fetch.add_argument("--dest", type=Path, default=None)
    p_fetch.add_argument("--retries", type=int, default=2, help="Bounded retries for transient git network errors")
    p_fetch.add_argument("--timeout", type=int, default=300, help="Per-git-command timeout in seconds")
    p_fetch.add_argument("--dry-run", action="store_true")

    p_init = sub.add_parser("init-downstream", help="Safely install selected ChoreoLume skills into a downstream repo")
    p_init.add_argument("--dest", type=Path, required=True)
    p_init.add_argument("--skills", required=True, help="Comma-separated skill IDs")
    p_init.add_argument("--include-scripts", action="store_true", help="Also install image_sanity_check, vendor/LICENSE, and notices")
    p_init.add_argument("--no-refs", action="store_true", help="Skip installing creative-pack references alongside skills")
    p_init.add_argument("--force", action="store_true", help="Overwrite conflicting user-modified or unmanaged files")
    p_init.add_argument("--dry-run", action="store_true")

    p_rm = sub.add_parser("remove-downstream", help="Cleanly roll back ChoreoLume-managed downstream files")
    p_rm.add_argument("--dest", type=Path, required=True)
    p_rm.add_argument("--force", action="store_true")
    p_rm.add_argument("--dry-run", action="store_true")

    args = ap.parse_args()
    try:
        if args.cmd == "doctor":
            print(json.dumps(run_doctor(), indent=2))
        elif args.cmd == "list-skills":
            print(json.dumps(discover_skills(), indent=2))
        elif args.cmd == "check-refs":
            res = check_references(args.upstream_dir)
            print(json.dumps(res, indent=2))
            return 0 if not res["broken_required_links"] else 2
        elif args.cmd == "fetch-upstream":
            srcs = [s.strip() for s in args.sources.split(",") if s.strip()]
            res = fetch_upstream(
                srcs,
                dest=args.dest,
                dry_run=args.dry_run,
                max_retries=args.retries,
                timeout=args.timeout,
            )
            print(json.dumps(res, indent=2))
            return 0 if res["ok"] else 2
        elif args.cmd == "smoke":
            res = run_smoke()
            print(json.dumps(res, indent=2))
            return 0 if res["ok"] else 2
        elif args.cmd == "init-downstream":
            skills = [s.strip() for s in args.skills.split(",") if s.strip()]
            res = init_downstream(
                args.dest,
                skills,
                include_scripts=args.include_scripts,
                include_refs=not args.no_refs,
                force=args.force,
                dry_run=args.dry_run,
            )
            print(json.dumps(res, indent=2))
        elif args.cmd == "remove-downstream":
            print(json.dumps(remove_downstream(args.dest, force=args.force, dry_run=args.dry_run), indent=2))
    except (FileExistsError, ValueError, KeyError, FileNotFoundError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
