#!/usr/bin/env python3
"""Resumable multi-stream downloader for strictly approved Exp 3 Option A checkpoints.

Targets DeepBeepMeep/Wan2.1 (`fun_camera_1.3B` INT8 + required shared encoders/VAE)
into C:/ai-tools/WanGP/ckpts with exact layout required by WanGP (`wan_handler.py`).

Uses HF resolve URLs with multi-connection HTTP Range chunks (.part + .chunks.json)
for multi-MB files and Content-Length + ETag/SHA-256 verification before final move.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

BASE_RESOLVE = "https://huggingface.co/DeepBeepMeep/Wan2.1/resolve/main"
USER_AGENT = "WanGP-Exp03-Downloader/1.0"
CHUNK_SIZE = 16 * 1024 * 1024  # 16 MiB per range request

# Ordered smallest -> largest so tokenizers/VAEs land cleanly before multi-GB weights.
APPROVED_FILES: list[tuple[str | None, str]] = [
    ("umt5-xxl", "tokenizer_config.json"),
    ("umt5-xxl", "special_tokens_map.json"),
    ("umt5-xxl", "spiece.model"),
    ("umt5-xxl", "tokenizer.json"),
    ("xlm-roberta-large", "tokenizer_config.json"),
    ("xlm-roberta-large", "special_tokens_map.json"),
    ("xlm-roberta-large", "sentencepiece.bpe.model"),
    ("xlm-roberta-large", "tokenizer.json"),
    (None, "Wan2.1_VAE.safetensors"),
    (None, "Wan2.1_VAE_upscale2x_imageonly_real_v1.safetensors"),
    (None, "wan2.1_fun_control_camera_1.3B_int8_convrot.safetensors"),
    ("xlm-roberta-large", "models_clip_open-clip-xlm-roberta-large-vit-huge-14-bf16.safetensors"),
    ("umt5-xxl", "models_t5_umt5-xxl-enc-quanto_int8.safetensors"),
]


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _urlopen_retry(req_or_url, timeout: int = 45, attempts: int = 5):
    last_err: Exception | None = None
    for i in range(attempts):
        try:
            return urllib.request.urlopen(req_or_url, timeout=timeout)
        except Exception as exc:
            last_err = exc
            time.sleep(min(2 * (i + 1), 10))
    raise RuntimeError(f"Request failed after {attempts} attempts: {last_err}")


def _fetch_hf_sha256_map() -> dict[str, tuple[int, str | None]]:
    """Fetch authoritative size and LFS SHA-256 OIDs from HuggingFace API."""
    out: dict[str, tuple[int, str | None]] = {}
    for prefix in ["", "umt5-xxl", "xlm-roberta-large"]:
        api_url = f"https://huggingface.co/api/models/DeepBeepMeep/Wan2.1/tree/main/{prefix}".rstrip("/")
        req = urllib.request.Request(api_url, headers={"User-Agent": USER_AGENT})
        with _urlopen_retry(req, timeout=45, attempts=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for item in data:
            if item.get("type") == "file":
                path = item.get("path", "")
                lfs = item.get("lfs") or {}
                out[path] = (int(item.get("size", 0)), lfs.get("oid"))
    return out


def _resolve_meta(url: str) -> tuple[str, int]:
    """Follow HF resolve redirect to final CDN URL and return (final_url, size)."""
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": USER_AGENT})
    with _urlopen_retry(req, timeout=45, attempts=5) as resp:
        final_url = resp.geturl()
        length = int(resp.headers.get("Content-Length", "0"))
        return final_url, length


def _sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            buf = f.read(4 * 1024 * 1024)
            if not buf:
                break
            h.update(buf)
    return h.hexdigest()


def _download_single(url: str, target: Path, expected_size: int) -> None:
    tmp = target.with_suffix(target.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=60) as resp, tmp.open("wb") as f:
        while True:
            buf = resp.read(256 * 1024)
            if not buf:
                break
            f.write(buf)
    if expected_size and tmp.stat().st_size != expected_size:
        raise RuntimeError(f"Size mismatch for {target.name}: {tmp.stat().st_size} != {expected_size}")
    tmp.replace(target)


def _download_chunked(url: str, target: Path, total_size: int, etag: str | None, workers: int) -> None:
    part = target.with_suffix(target.suffix + ".part")
    state_file = target.with_suffix(target.suffix + ".chunks.json")

    num_chunks = (total_size + CHUNK_SIZE - 1) // CHUNK_SIZE
    done_chunks: set[int] = set()
    if part.is_file() and part.stat().st_size == total_size and state_file.is_file():
        try:
            saved = json.loads(state_file.read_text(encoding="utf-8"))
            if saved.get("total_size") == total_size and saved.get("chunk_size") == CHUNK_SIZE:
                done_chunks = set(saved.get("done", []))
        except Exception:
            done_chunks = set()
    if not done_chunks:
        with part.open("wb") as f:
            f.truncate(total_size)

    lock = threading.Lock()
    bytes_done = sum(
        min(CHUNK_SIZE, total_size - i * CHUNK_SIZE) for i in done_chunks if 0 <= i < num_chunks
    )
    t_start = time.perf_counter()

    def _save_state() -> None:
        state_file.write_text(
            json.dumps({"total_size": total_size, "chunk_size": CHUNK_SIZE, "done": sorted(done_chunks)}),
            encoding="utf-8",
        )

    def _fetch_chunk(idx: int) -> int:
        start = idx * CHUNK_SIZE
        end = min(total_size - 1, start + CHUNK_SIZE - 1)
        expected = end - start + 1
        last_err: Exception | None = None
        for attempt in range(25):
            try:
                cur_url = _resolve_meta(url)[0]
                req = urllib.request.Request(
                    cur_url,
                    headers={"Range": f"bytes={start}-{end}", "User-Agent": USER_AGENT},
                )
                chunk_t0 = time.perf_counter()
                with urllib.request.urlopen(req, timeout=30) as resp:
                    data = bytearray()
                    while len(data) < expected:
                        blk = resp.read(256 * 1024)
                        if not blk:
                            break
                        data.extend(blk)
                        if time.perf_counter() - chunk_t0 > 240:
                            raise TimeoutError(f"chunk {idx} exceeded 240s budget")
                if len(data) != expected:
                    raise RuntimeError(f"chunk {idx} short read {len(data)} != {expected}")
                with lock:
                    with part.open("r+b") as f:
                        f.seek(start)
                        f.write(data)
                    done_chunks.add(idx)
                    _save_state()
                return expected
            except Exception as exc:
                last_err = exc
                print(f"  retry {target.name} chunk {idx} ({attempt + 1}/25): {exc}", flush=True)
                time.sleep(min(2 * (attempt + 1), 15))
        raise RuntimeError(f"chunk {idx} failed after retries: {last_err}")

    pending = [i for i in range(num_chunks) if i not in done_chunks]
    if pending:
        with ThreadPoolExecutor(max_workers=workers) as pool:
            futures = {pool.submit(_fetch_chunk, i): i for i in pending}
            for fut in as_completed(futures):
                chunk_bytes = fut.result()
                bytes_done += chunk_bytes
                dt = max(time.perf_counter() - t_start, 1e-3)
                pct = 100.0 * bytes_done / total_size
                print(
                    f"  progress {target.name}: {bytes_done / 1e6:.1f}/{total_size / 1e6:.1f} MB "
                    f"({pct:.1f}%) @ {bytes_done / 1e6 / dt:.2f} MB/s",
                    flush=True,
                )

    if part.stat().st_size != total_size:
        raise RuntimeError(f"Final size mismatch: {part.stat().st_size} != {total_size}")
    if etag and len(etag) == 64 and all(c in "0123456789abcdef" for c in etag.lower()):
        digest = _sha256_file(part)
        if digest.lower() != etag.lower():
            raise RuntimeError(f"SHA256 mismatch for {target.name}: {digest} != {etag}")
    part.replace(target)
    if state_file.exists():
        state_file.unlink()


def main() -> int:
    parser = argparse.ArgumentParser(description="Download approved fun_camera_1.3B INT8 checkpoints.")
    parser.add_argument(
        "--ckpts-dir",
        type=Path,
        default=Path(os.environ.get("WANGP_ROOT", r"C:\ai-tools\WanGP")).expanduser() / "ckpts",
    )
    parser.add_argument("--small-only", action="store_true", help="Only fetch tokenizers + VAEs (~1 GB).")
    parser.add_argument("--workers", type=int, default=8)
    args = parser.parse_args()

    args.ckpts_dir.mkdir(parents=True, exist_ok=True)
    items = APPROVED_FILES[:10] if args.small_only else APPROVED_FILES
    hf_meta = _fetch_hf_sha256_map()

    t_all = time.perf_counter()
    total_bytes = 0
    for idx, (subfolder, filename) in enumerate(items, 1):
        rel = f"{subfolder}/{filename}" if subfolder else filename
        target = args.ckpts_dir / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        url = f"{BASE_RESOLVE}/{rel}"
        api_size, lfs_sha = hf_meta.get(rel, (0, None))
        final_url, size = _resolve_meta(url)
        size = size or api_size

        if target.is_file() and size > 0 and target.stat().st_size == size:
            total_bytes += size
            print(f"[{idx}/{len(items)}] SKIP verified {rel} ({size / 1e6:.2f} MB)", flush=True)
            continue

        part = target.with_suffix(target.suffix + ".part")
        if part.is_file() and size > 0 and part.stat().st_size == size and lfs_sha:
            if _sha256_file(part).lower() == lfs_sha.lower():
                part.replace(target)
                sc = target.with_suffix(target.suffix + ".chunks.json")
                if sc.exists():
                    sc.unlink()
                total_bytes += size
                print(f"[{idx}/{len(items)}] PROMOTED verified .part {rel} ({size / 1e6:.2f} MB)", flush=True)
                continue

        t0 = time.perf_counter()
        print(f"[{idx}/{len(items)}] DOWNLOAD {rel} ({size / 1e6:.2f} MB) ...", flush=True)
        if size <= CHUNK_SIZE:
            _download_single(final_url, target, size)
        else:
            _download_chunked(url, target, size, lfs_sha, args.workers)
        dt = max(time.perf_counter() - t0, 1e-3)
        sz = target.stat().st_size
        total_bytes += sz
        print(
            f"[{idx}/{len(items)}] DONE {rel}: {sz / 1e6:.2f} MB in {dt:.1f}s "
            f"({(sz / 1e6) / dt:.2f} MB/s)",
            flush=True,
        )

    dt_all = max(time.perf_counter() - t_all, 1e-3)
    print(
        f"ALL COMPLETE ({len(items)} files): {total_bytes / (1024**3):.2f} GiB total disk "
        f"in {dt_all:.1f}s",
        flush=True,
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
