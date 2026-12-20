#!/usr/bin/env python3
"""Submit cdock_riscv_previs.mp4 to fal.ai meta/muse-video-2/video-to-video."""
import json
import os
import sys
import time
from pathlib import Path
import requests

ENV_PATH = Path("/home/runvnc/terse/.env")
OUT_MP4 = Path("/home/runvnc/cdock/cdock_riscv_muse2.mp4")
VIDEO_URL = "https://raw.githubusercontent.com/runvnc/cdock/main/cdock_riscv_previs.mp4"
ENDPOINT = "https://queue.fal.run/meta/muse-video-2/video-to-video"


def load_fal_key() -> str:
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if line.startswith("FAL_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("FAL_API_KEY not found in /home/runvnc/terse/.env")


PROMPT = (
    "Transform @Video1 into a photorealistic, tactile cassette-futurist hardware product demo film "
    "shot in a clean dark architectural design studio with soft, crisp industrial-design lighting, "
    "keeping the exact hardware geometry, matte spacecraft-white continuous molded shell, steel-blue and "
    "teal accents, desk-edge clamp silhouette, and the exact smooth left-and-right rotating camera move of @Video1. "
    "Give the physical hardware realistic materials: matte micro-textured molded off-white chassis, "
    "anodized steel-blue trim, matte cool-grey and steel-blue sculpted mechanical keycaps with crisp legends, "
    "a glossy steel-blue trackball, brushed rotary dial, dark slatted stereo speaker grilles, a closed right "
    "USB-A cartridge dust flap, and crisp 3D-molded DEBUG and CAD cartridge labels and logos. "
    "Render active content on all three displays: "
    "(1) On the left curved OLED screen, show an animated retro-futurist space-game ship control screen drawn "
    "STRICTLY in crisp glowing cyan and teal 2D vector graphics and sharp 2D vector monospace font—clean vector "
    "radar rings, orbital trajectory arcs, thruster bars, attitude horizon lines, and vector telemetry readouts. "
    "(2) Inside the center 8-inch Pepper's Ghost glass chamber, render the spinning spacecraft from @Video1 as a "
    "luminous, razor-sharp glowing cyan 3D vector wireframe hologram floating optically in mid-air above the glowing base ring. "
    "(3) On the right vertical e-paper screen, show a crisp high-contrast matte black-on-off-white technical manual page "
    "about the spaceship, with a neat orthographic line-art spacecraft diagram at the top and clean printed specification text below. "
    "Include a calm, clear, warm industrial-design narrator voiceover with subtle soft ambient synth tones and quiet tactile UI clicks. "
    "As the narrator mentions each feature in turn, sleek minimalist white-and-teal cassette-futurist callout labels with thin leader lines "
    "smoothly pop up pointing to each component and then fade out cleanly: "
    "At 0-2s, narrator says: 'Meet cDock, a modular RISC-V desktop control deck.' Pop-up title: 'cDOCK // RISC-V 32'. "
    "At 2-5s, narrator says: 'A curved vector OLED, an eight-inch Pepper's Ghost 3D hologram, and a vertical e-paper manual.' "
    "Pop-up labels appear in turn: 'CURVED VECTOR OLED', '8-INCH PEPPER'S GHOST HUD', and 'E-PAPER MANUAL'. "
    "At 5-7.5s, narrator says: 'Plug-in USB-C debug and flash cartridges, front USB-A CAD cartridges, and stereo speakers.' "
    "Pop-up labels appear in turn: 'USB-C DEBUG / FLASH', 'USB-A CAD CARTRIDGE', and 'STEREO SPEAKERS'. "
    "At 7.5-10s, narrator says: 'Below the desk: a split ergonomic keyboard, trackball, dial, and 3D haptic pen.' "
    "Pop-up labels appear in turn: 'SPLIT ERGO KEYBOARD', 'TRACKBALL + DIAL', and '3D HAPTIC PEN'."
)


def main():
    key = load_fal_key()
    headers = {
        "Authorization": f"Key {key}",
        "Content-Type": "application/json",
    }
    payload = {
        "prompt": PROMPT,
        "video_urls": [VIDEO_URL],
        "duration": 10,
        "resolution": "720p",
        "aspect_ratio": "16:9",
    }
    print(f"Submitting to {ENDPOINT} ...", flush=True)
    r = requests.post(ENDPOINT, headers=headers, json=payload, timeout=60)
    if r.status_code >= 400:
        print(f"ERROR {r.status_code}: {r.text}", flush=True)
        sys.exit(1)
    data = r.json()
    print("Queued:", json.dumps(data, indent=2), flush=True)

    status_url = data["status_url"]
    response_url = data["response_url"]

    seen_logs = 0
    while True:
        time.sleep(5)
        sr = requests.get(f"{status_url}?logs=1", headers=headers, timeout=30)
        if sr.status_code >= 400:
            print(f"Status poll error {sr.status_code}: {sr.text}", flush=True)
            continue
        sdata = sr.json()
        status = sdata.get("status")
        logs = sdata.get("logs") or []
        for entry in logs[seen_logs:]:
            msg = entry.get("message") if isinstance(entry, dict) else str(entry)
            print(f"[LOG] {msg}", flush=True)
        seen_logs = len(logs)
        print(f"[STATUS] {status}", flush=True)
        if status == "COMPLETED":
            break
        if status in ("FAILED", "CANCELLED"):
            print("Job failed:", json.dumps(sdata, indent=2), flush=True)
            sys.exit(1)

    rr = requests.get(response_url, headers=headers, timeout=60)
    if rr.status_code >= 400:
        print(f"Result fetch error {rr.status_code}: {rr.text}", flush=True)
        sys.exit(1)
    res = rr.json()
    print("Result JSON:", json.dumps(res, indent=2), flush=True)

    # Extract video URL from response
    out_url = None
    if isinstance(res.get("video"), dict):
        out_url = res["video"].get("url")
    elif isinstance(res.get("videos"), list) and res["videos"]:
        out_url = res["videos"][0].get("url")
    elif isinstance(res.get("output"), dict) and isinstance(res["output"].get("video"), dict):
        out_url = res["output"]["video"].get("url")

    if not out_url:
        print("Could not locate output video URL in response!", flush=True)
        sys.exit(1)

    print(f"Downloading {out_url} -> {OUT_MP4} ...", flush=True)
    with requests.get(out_url, stream=True, timeout=180) as vr:
        vr.raise_for_status()
        with open(OUT_MP4, "wb") as f:
            for chunk in vr.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)

    size_mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"SAVED {OUT_MP4} ({size_mb:.2f} MB)", flush=True)


if __name__ == "__main__":
    main()
