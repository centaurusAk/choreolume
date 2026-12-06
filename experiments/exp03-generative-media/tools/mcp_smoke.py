#!/usr/bin/env python3
"""Minimal MCP v2.1 client smoke probe for WanGP (`http://127.0.0.1:8000/mcp`).

Intended to run using C:/ai-tools/WanGP/.venv/Scripts/python.exe while
`wgp.py --mcp-webui` (or `--mcp`) is listening on loopback.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import time
from pathlib import Path

from mcp.client.session import ClientSession
from mcp.client.streamable_http import streamablehttp_client


def _parse_tool_result(result) -> dict | str:
    sc = getattr(result, "structuredContent", None)
    if isinstance(sc, dict) and sc:
        return sc
    for item in getattr(result, "content", []) or []:
        text = getattr(item, "text", None)
        if text:
            try:
                return json.loads(text)
            except Exception:
                return text
    return {"raw": repr(result)}


async def _run_probe(
    url: str,
    model_type: str,
    image_start: Path | None,
    prompt: str,
    camera_mode: str,
    resolution: str,
    video_length: int,
    steps: int,
    generate: bool,
) -> dict:
    async with streamablehttp_client(url) as (read_stream, write_stream, _):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            tools_resp = await session.list_tools()
            tool_names = [t.name for t in tools_resp.tools]

            models_res = _parse_tool_result(
                await session.call_tool("wangp_models", {"query": model_type})
            )
            out: dict = {
                "url": url,
                "tool_count": len(tool_names),
                "tools": tool_names,
                "models_query": models_res,
            }

            if image_start is not None:
                settings = {
                    "model_type": model_type,
                    "prompt": prompt,
                    "image_start": str(image_start.resolve()),
                    "image_prompt_type": "S",
                    "resolution": resolution,
                    "video_length": video_length,
                    "num_inference_steps": steps,
                    "guidance_scale": 6.0,
                    "flow_shift": 3.0,
                    "model_mode": camera_mode,
                    "custom_settings": {"camera_strength": 85.0},
                }
                val_res = _parse_tool_result(
                    await session.call_tool("wangp_validate", {"settings": settings, "detail": "summary"})
                )
                out["validate"] = val_res

                if generate:
                    t0 = time.perf_counter()
                    gen_res = _parse_tool_result(
                        await session.call_tool("wangp_generate", {"settings": settings, "wait": False})
                    )
                    out["submit"] = gen_res
                    job_id = gen_res.get("job_id") if isinstance(gen_res, dict) else None
                    if job_id:
                        while True:
                            job_state = _parse_tool_result(
                                await session.call_tool(
                                    "wangp_session",
                                    {"action": "get_job", "arguments": {"job_id": job_id, "event_limit": 0}},
                                )
                            )
                            status = job_state.get("status") if isinstance(job_state, dict) else None
                            if status in {"completed", "failed", "cancelled", "done", "error"} or (
                                isinstance(job_state, dict) and job_state.get("done") is True
                            ):
                                out["job"] = job_state
                                break
                            await asyncio.sleep(2.0)
                    out["elapsed_seconds"] = round(time.perf_counter() - t0, 2)
            return out


def main() -> int:
    ap = argparse.ArgumentParser(description="Smoke-test WanGP loopback MCP server.")
    ap.add_argument("--url", default="http://127.0.0.1:8000/mcp")
    ap.add_argument("--model-type", default="fun_camera_1.3B")
    ap.add_argument("--image-start", type=Path, default=None)
    ap.add_argument("--prompt", default="Slow smooth camera pan rightward across daylight architectural studio.")
    ap.add_argument("--camera-mode", default="pan_right")
    ap.add_argument("--resolution", default="640x368")
    ap.add_argument("--video-length", type=int, default=49)
    ap.add_argument("--steps", type=int, default=20)
    ap.add_argument("--generate", action="store_true")
    ap.add_argument("--out-json", type=Path, default=None)
    args = ap.parse_args()

    res = asyncio.run(
        _run_probe(
            url=args.url,
            model_type=args.model_type,
            image_start=args.image_start,
            prompt=args.prompt,
            camera_mode=args.camera_mode,
            resolution=args.resolution,
            video_length=args.video_length,
            steps=args.steps,
            generate=args.generate,
        )
    )
    rendered = json.dumps(res, indent=2, ensure_ascii=True)
    if args.out_json is not None:
        args.out_json.parent.mkdir(parents=True, exist_ok=True)
        args.out_json.write_text(rendered + "\n", encoding="utf-8")
    print(rendered)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
