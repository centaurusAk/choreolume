#!/usr/bin/env python3
"""Verify isolated Experiment 3 video scrubbing precision across desktop, mobile, and fallback."""
from __future__ import annotations

import argparse
import hashlib
import http.server
import json
import socketserver
import threading
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

EXP3_DIR = Path(__file__).resolve().parents[1]
OUT_DIR = EXP3_DIR / "scrub-demo" / "evidence"


def wait_seek_settled(page, target_p: float) -> dict:
    page.evaluate("""(p) => new Promise((resolve) => {
        const video = document.querySelector('#clip');
        const targetT = p * video.duration;
        let done = false;
        const finish = () => {
            if (done) return;
            done = true;
            requestAnimationFrame(() => requestAnimationFrame(resolve));
        };
        if (Math.abs(video.currentTime - targetT) <= 0.008 && !video.seeking) {
            window.__exp03Scrub.setProgress(p);
            finish();
            return;
        }
        video.addEventListener('seeked', () => {
            if ('requestVideoFrameCallback' in video) {
                video.requestVideoFrameCallback(() => finish());
                setTimeout(finish, 120);
            } else {
                setTimeout(finish, 40);
            }
        }, { once: true });
        window.__exp03Scrub.setProgress(p);
        setTimeout(finish, 1500);
    })""", target_p)
    return page.evaluate("() => window.__exp03Scrub.state()")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip-rel", required=True, help="Clip path relative to scrub-demo/, e.g. ../outputs/wangp_local/clip.mp4")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    class QuietRangeHandler(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=str(EXP3_DIR), **kw)

        def log_message(self, fmt, *a):
            pass

        def end_headers(self):
            self.send_header("Accept-Ranges", "bytes")
            super().end_headers()

        def send_head(self):
            range_hdr = self.headers.get("Range")
            if not range_hdr or not range_hdr.startswith("bytes="):
                return super().send_head()
            path = Path(self.translate_path(self.path))
            if not path.is_file():
                return super().send_head()
            size = path.stat().st_size
            spec = range_hdr[6:].split(",")[0].strip()
            s_str, _, e_str = spec.partition("-")
            start = int(s_str) if s_str else 0
            end = int(e_str) if e_str else size - 1
            end = min(end, size - 1)
            if start < 0 or start > end or start >= size:
                self.send_error(416, "Requested Range Not Satisfiable")
                return None
            length = end - start + 1
            f = path.open("rb")
            f.seek(start)
            self.send_response(206)
            self.send_header("Content-type", self.guess_type(str(path)))
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.send_header("Content-Length", str(length))
            self.end_headers()
            self._range_remaining = length
            return f

        def copyfile(self, source, outputfile):
            remaining = getattr(self, "_range_remaining", None)
            if remaining is None:
                return super().copyfile(source, outputfile)
            try:
                while remaining > 0:
                    chunk = source.read(min(65536, remaining))
                    if not chunk:
                        break
                    outputfile.write(chunk)
                    remaining -= len(chunk)
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError):
                pass

    class ThreadedTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
        daemon_threads = True

    results = {"clip": args.clip_rel, "console_errors": [], "page_errors": [], "viewports": {}}
    with ThreadedTCPServer(("127.0.0.1", 0), QuietRangeHandler) as srv:
        port = srv.server_address[1]
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        url = f"http://127.0.0.1:{port}/scrub-demo/index.html?clip={args.clip_rel}"

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            for name, (w, h) in [("desktop", (1440, 900)), ("mobile", (390, 844))]:
                ctx = browser.new_context(viewport={"width": w, "height": h}, device_scale_factor=1)
                page = ctx.new_page()
                page.on("console", lambda m: results["console_errors"].append(m.text) if m.type == "error" else None)
                page.on("pageerror", lambda e: results["page_errors"].append(str(e)))
                page.goto(url, wait_until="networkidle")
                page.wait_for_function("() => window.__exp03Scrub && window.__exp03Scrub.isReady()", timeout=10000)

                fwd_states = {}
                for p in [0.0, 0.35, 0.70, 1.0]:
                    st = wait_seek_settled(page, p)
                    page.screenshot(path=str(OUT_DIR / f"{name}_fwd_{round(p*100):03d}.png"))
                    fwd_states[str(p)] = st

                rev_diff = {}
                for p in [0.70, 0.35, 0.0]:
                    st = wait_seek_settled(page, p)
                    rev_p = OUT_DIR / f"{name}_rev_{round(p*100):03d}.png"
                    fwd_p = OUT_DIR / f"{name}_fwd_{round(p*100):03d}.png"
                    page.screenshot(path=str(rev_p))
                    with Image.open(rev_p) as a, Image.open(fwd_p) as b:
                        delta = np.abs(np.asarray(a, dtype=np.int16) - np.asarray(b, dtype=np.int16))
                    rev_diff[str(p)] = {
                        "seek_error_s": round(abs(st["currentTime"] - p * st["duration"]), 4),
                        "mean_pixel_diff_0_255": round(float(delta.mean()), 4),
                    }

                overflow = page.evaluate("document.documentElement.scrollWidth - window.innerWidth")
                results["viewports"][name] = {
                    "dimensions": [w, h],
                    "overflow": overflow,
                    "video_dimensions": [fwd_states["0.0"]["videoWidth"], fwd_states["0.0"]["videoHeight"]],
                    "duration_s": round(fwd_states["0.0"]["duration"], 3),
                    "reverse_seek_parity": rev_diff,
                }
                ctx.close()

            # Reduced motion static fallback
            rm_page = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
            rm_page.goto(url, wait_until="networkidle")
            rm_page.wait_for_timeout(250)
            rm_page.screenshot(path=str(OUT_DIR / "reduced_fallback.png"))
            results["reduced_motion_track_height"] = rm_page.locator("#track").evaluate("e => e.offsetHeight")
            rm_page.close()
            browser.close()

        srv.shutdown()

    (OUT_DIR / "scrub_validation.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
    print(json.dumps(results, indent=2))
    assert not results["console_errors"] and not results["page_errors"]


if __name__ == "__main__":
    main()
