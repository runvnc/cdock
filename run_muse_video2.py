#!/usr/bin/env python3
"""Submit 10s 1:1 square cdock_riscv_previs.mp4 to fal.ai Muse Video 2 (v3: no voiceover, high photorealism)."""
import json
import sys
import time
from pathlib import Path
import requests

ENV_PATH = Path("/home/runvnc/terse/.env")
OUT_MP4 = Path("/home/runvnc/cdock/cdock_riscv_muse2_v3.mp4")
VIDEO_URL = "https://raw.githubusercontent.com/runvnc/cdock/main/cdock_riscv_previs.mp4"
ENDPOINT = "https://queue.fal.run/meta/muse-video-2/video-to-video"


def load_fal_key() -> str:
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if line.startswith("FAL_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("FAL_API_KEY not found in /home/runvnc/terse/.env")


PROMPT = (
    "Transform @Video1 into an ultra-photorealistic physical hardware product film shot on a 50mm cinema lens "
    "in a moody, real-world architectural design studio with subtle natural depth of field, fine film grain, "
    "and realistic physical lighting. "
    "STRICT GEOMETRY & DESK RULE: Preserve the exact compact desk (1100 mm wide dark matte tabletop with four dark steel legs "
    "and open empty legroom underneath) from @Video1—cDock is clamped directly onto the front edge of this real desk, "
    "with its split ergonomic keyboard tray suspended in mid-air BELOW the desk edge. "
    "Preserve the exact smooth ±40° left-then-right camera rotation and the unmistakable mechanical motion of the "
    "front-left CAD USB cartridge starting pulled far out and sliding smoothly ALL THE WAY INTO its front slot "
    "between 2 and 5 seconds until it clicks flush. "
    "MAXIMUM MATERIAL PHOTOREALISM & SCREEN LIGHTING: "
    "Render realistic satin-matte off-white molded polymer with subtle micro-grain, brushed anodized steel-blue trim, "
    "tactile matte cool-grey and steel-blue sculpted mechanical keycaps with sharp legends, a glossy deep-blue trackball, "
    "machined aluminum rotary dial, dark slatted stereo speaker grilles, a smooth continuous soft-touch grey-blue elbow rest pad, "
    "and a flush closed right USB-A dust flap. "
    "Crucially, render authentic physical light emission and bounce from all three screens onto the surrounding white shell: "
    "(1) Left curved 7.8-inch OLED (1920x1440): Displays an animated retro-futurist space-game ship control interface drawn "
    "STRICTLY in razor-sharp glowing cyan and teal 2D vector graphics and crisp 2D vector monospace font on a deep pitch-black "
    "background (vector radar scope, attitude pitch ladder, vertical shield/thrust/fuel bar graphs, orbital arcs, and vector telemetry), "
    "casting a soft realistic cyan-teal glow onto the white curved bezel and compute deck below it. "
    "(2) Center 8-inch Pepper's Ghost 3D hologram chamber (1920x1440 with twin brow IR head-tracking sensors above it): "
    "Render the spinning spacecraft from @Video1 STRICTLY as razor-sharp thin glowing cyan 3D vector wireframe lines floating "
    "optically inside a pure pitch-black glass chamber above the glowing ring—NO fog, NO haze, NO volumetric smoke—casting a "
    "subtle cyan optical sheen onto the inner chamber walls and white front deck. "
    "(3) Right recessed 7-inch vertical e-paper display (1680x1264): Recessed cleanly inside its steel-blue bezel with a subtle "
    "warm-white hidden LED strip tucked under the top inner lip softly washing warm light down across the matte off-white e-ink page. "
    "The page displays a crisp black-ink technical flight manual for the spacecraft ('ORBITAL SURVEY CRAFT // MK-IV') with a clean "
    "orthographic line-art diagram at the top and neat printed specification tables and paragraphs below. "
    "STEADY PERSISTENT CALLOUT LABELS (NO FAST FLASHING): "
    "Display clean, understated, razor-sharp minimalist technical callout labels with thin leader lines that fade in gently at the "
    "beginning and STAY CALMLY VISIBLE throughout the shot (do NOT flash them quickly on and off): "
    "'CURVED OLED · 1920×1440' pointing to the left display; "
    "'8\" HEAD-TRACKED PEPPER'S GHOST · 1920×1440' pointing to the center hologram & brow sensors; "
    "'7\" E-PAPER · 1680×1264' pointing to the right recessed display; "
    "'USB CARTRIDGES' pointing to the inserting CAD cartridge; and "
    "'SPLIT ERGO KEYBOARD · TRACKBALL · DIAL' pointing to the lower ergonomic deck. "
    "AUDIO: NO spoken voice, NO narration, NO talking. Only quiet realistic studio room ambience, a very faint low-key futuristic "
    "electronic hum, and a subtle, soft, crisp tactile mechanical click when the CAD cartridge seats flush into its slot."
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
        "aspect_ratio": "1:1",
    }
    print(f"Submitting 10s 1:1 v3 job to {ENDPOINT} ...", flush=True)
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
