#!/usr/bin/env python3
"""Reusable agent-controlled WanGP runner & contract validator (shared by Codex & Antigravity).

Supports:
  --mode dry-run      : Builds/validates a WanGP queue JSON from shots/shot_manifest.json without downloading weights.
  --mode cli-dry-run  : Invokes `wgp.py --process <queue.json> --dry-run` using C:/ai-tools/WanGP/.venv.
  --mode mcp-probe    : Queries a running `wgp.py --mcp-webui` endpoint (default http://127.0.0.1:8000/mcp) cleanly.
  --mode run-api      : Runs generation via `shared.api.init()` + submits queue tasks with peak VRAM/RAM telemetry.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

EXP3_DIR = Path(__file__).resolve().parents[1]
MANIFEST_PATH = EXP3_DIR / "shots" / "shot_manifest.json"
DEFAULT_WANGP_ROOT = Path(os.environ.get("WANGP_ROOT", r"C:\ai-tools\WanGP")).expanduser()


def build_wangp_queue(
    manifest_path: Path,
    model_type: str,
    resolution: str,
    video_length: int,
    steps: int,
    shot_ids: set[str] | None = None,
) -> list[dict]:
    data = json.loads(manifest_path.read_text(encoding="utf-8"))
    queue = []
    for shot in data.get("shots", []):
        if shot_ids and shot.get("shot_id") not in shot_ids:
            continue
        start_img = str((EXP3_DIR / shot["start_frame"]).resolve())
        task = {
            "model_type": model_type,
            "prompt": shot["prompt"],
            "image_start": start_img,
            "image_prompt_type": "S",
            "resolution": resolution,
            "video_length": video_length,
            "num_inference_steps": steps,
            "guidance_scale": 6.0 if "fun_camera" in model_type else 5.0,
            "flow_shift": 3.0 if "fun_camera" in model_type else 5.0,
            "output_filename": f"{shot['shot_id']}_{model_type}",
        }
        if shot.get("wangp_camera_mode") and "fun_camera" in model_type:
            task["model_mode"] = shot["wangp_camera_mode"]
            task["custom_settings"] = {"camera_strength": 85.0}
        queue.append(task)
    return queue


def get_gpu_mem_mib() -> int | None:
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True,
            timeout=5,
        ).strip()
        return int(out.splitlines()[0])
    except Exception:
        return None


def probe_mcp_endpoint(url: str) -> dict:
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "exp03-probe", "version": "1.0"},
        },
    }).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=payload,
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return {
            "status": resp.status,
            "headers": dict(resp.headers),
            "body_preview": resp.read(2048).decode("utf-8", errors="replace"),
        }


def run_api_queue(wangp_root: Path, queue_path: Path, output_dir: Path, profile: int = 4) -> dict:
    sys.path.insert(0, str(wangp_root))
    import psutil  # type: ignore
    from shared.api import init  # type: ignore

    output_dir.mkdir(parents=True, exist_ok=True)
    tasks = json.loads(queue_path.read_text(encoding="utf-8"))
    proc = psutil.Process()
    t0 = time.perf_counter()
    peak_vram = get_gpu_mem_mib() or 0
    peak_ram_gb = proc.memory_info().rss / (1024**3)
    stop_monitor = False

    import threading

    def _sample_usage() -> None:
        nonlocal peak_vram, peak_ram_gb
        while not stop_monitor:
            v = get_gpu_mem_mib() or 0
            if v > peak_vram:
                peak_vram = v
            r = proc.memory_info().rss / (1024**3)
            if r > peak_ram_gb:
                peak_ram_gb = r
            time.sleep(0.5)

    monitor = threading.Thread(target=_sample_usage, daemon=True)
    monitor.start()

    session = init(
        root=wangp_root,
        output_dir=output_dir,
        cli_args=["--attention", "sdpa", "--profile", str(profile)],
    )
    results = []
    try:
        for task in tasks:
            t_start = time.perf_counter()
            job = session.submit_task(task)
            for _ev in job.events.iter(timeout=0.5):
                pass
            res = job.result()
            results.append({
                "output_filename": task.get("output_filename"),
                "success": res.success,
                "generated_files": [str(p) for p in getattr(res, "generated_files", [])],
                "errors": [str(getattr(e, "message", e)) for e in getattr(res, "errors", [])],
                "elapsed_seconds": round(time.perf_counter() - t_start, 2),
            })
    finally:
        stop_monitor = True
        monitor.join(timeout=2.0)
    return {
        "total_elapsed_seconds": round(time.perf_counter() - t0, 2),
        "peak_gpu_vram_used_mib": peak_vram,
        "peak_process_ram_gb": round(peak_ram_gb, 2),
        "tasks": results,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["build-queue", "cli-dry-run", "mcp-probe", "run-api"], default="build-queue")
    ap.add_argument("--wangp-root", type=Path, default=DEFAULT_WANGP_ROOT)
    ap.add_argument("--model-type", default="fun_camera_1.3B")
    ap.add_argument("--resolution", default="832x480")
    ap.add_argument("--video-length", type=int, default=65, help="65 frames ~= 4.0s @ 16fps")
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--profile", type=int, default=4)
    ap.add_argument("--shots", default="", help="Comma-separated shot IDs to filter (e.g. S01)")
    ap.add_argument("--mcp-url", default="http://127.0.0.1:8000/mcp")
    args = ap.parse_args()

    shot_filter = {s.strip() for s in args.shots.split(",") if s.strip()} if args.shots else None
    queue_file = EXP3_DIR / "shots" / f"wangp_queue_{args.model_type}.json"
    if args.mode in ("build-queue", "cli-dry-run", "run-api"):
        q = build_wangp_queue(
            MANIFEST_PATH, args.model_type, args.resolution, args.video_length, args.steps, shot_ids=shot_filter
        )
        queue_file.parent.mkdir(parents=True, exist_ok=True)
        queue_file.write_text(json.dumps(q, indent=2), encoding="utf-8")
        print(f"Wrote queue manifest: {queue_file} ({len(q)} tasks)")

    if args.mode == "cli-dry-run":
        py_bin = args.wangp_root / ".venv" / "Scripts" / "python.exe"
        if not py_bin.exists():
            raise FileNotFoundError(f"Isolated WanGP python missing at {py_bin}. Run venv setup first.")
        cmd = [str(py_bin), str(args.wangp_root / "wgp.py"), "--process", str(queue_file), "--dry-run"]
        res = subprocess.run(cmd, cwd=str(args.wangp_root), text=True, capture_output=True)
        print(res.stdout)
        print(res.stderr)
        sys.exit(res.returncode)
    elif args.mode == "mcp-probe":
        print(json.dumps(probe_mcp_endpoint(args.mcp_url), indent=2))
    elif args.mode == "run-api":
        out = run_api_queue(args.wangp_root, queue_file, EXP3_DIR / "outputs" / "wangp_local", profile=args.profile)
        (EXP3_DIR / "outputs" / "wangp_local" / "run_telemetry.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
        print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
