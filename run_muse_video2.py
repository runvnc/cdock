#!/usr/bin/env python3
"""Submit 14s cdock_riscv_previs.mp4 (full desk + wireframe ship + CAD slide-in) to fal.ai Muse Video 2."""
import json
import sys
import time
from pathlib import Path
import requests

ENV_PATH = Path("/home/runvnc/terse/.env")
OUT_MP4 = Path("/home/runvnc/cdock/cdock_riscv_muse2_v2.mp4")
VIDEO_URL = "https://raw.githubusercontent.com/runvnc/cdock/main/cdock_riscv_previs.mp4"
ENDPOINT = "https://queue.fal.run/meta/muse-video-2/video-to-video"


def load_fal_key() -> str:
    for line in ENV_PATH.read_text().splitlines():
        line = line.strip()
        if line.startswith("FAL_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"').strip("'")
    raise RuntimeError("FAL_API_KEY not found in /home/runvnc/terse/.env")


PROMPT = (
    "Transform @Video1 into a photorealistic, tactile cassette-futurist hardware product showcase filmed "
    "in a clean dark architectural design studio with soft, crisp industrial-design lighting. "
    "CRITICAL GEOMETRY & DESK RULE: Keep the exact full-size studio desk, dark matte tabletop, four desk legs, "
    "and open empty legroom space beneath the desk from @Video1—cDock is clamped directly onto the front edge "
    "of this real desk, with its split ergonomic keyboard tray suspended cleanly in mid-air BELOW the desk surface "
    "(do NOT place cDock on top of another table). Keep the exact smooth left-and-right camera rotation and the "
    "exact animated motion of the front-left CAD USB cartridge sliding smoothly INTO its slot around 6 to 8 seconds "
    "(with a crisp mechanical click as it seats flush). "
    "Give the physical hardware realistic materials: matte micro-textured spacecraft-white molded chassis, "
    "anodized steel-blue trim, matte cool-grey and steel-blue sculpted mechanical keycaps with crisp legends, "
    "glossy deep-blue trackball, brushed rotary dial, dark slatted stereo speaker grilles, closed right USB-A dust flap, "
    "and crisp 3D-molded DEBUG and CAD cartridge labels and logos. "
    "RENDER DETAILED ACTIVE CONTENT ON ALL THREE DISPLAYS: "
    "(1) Left curved 7.8-inch OLED display (1920 by 1440): Render an animated retro-futurist space-game cockpit control "
    "screen drawn STRICTLY in razor-sharp glowing cyan and teal 2D vector graphics and crisp 2D vector monospace font on a "
    "deep pitch-black screen—including a circular vector radar scope with target blips, a central pitch-and-roll attitude ladder, "
    "left vertical vector bar graphs for SHIELD, THRUST, and REACTOR, orbital trajectory arcs, and sharp vector telemetry readouts "
    "('VEL 1240', 'ALT 480', 'SHD 98%'). Zero bitmap art, purely crisp 2D vector lines and vector font. "
    "(2) Center 8-inch Pepper's Ghost 3D hologram chamber (1920 by 1440 with twin brow IR head-tracking sensors above it): "
    "Render the spinning spacecraft from @Video1 STRICTLY as razor-sharp, ultra-crisp thin glowing cyan 3D vector wireframe lines "
    "floating optically inside a pure pitch-black glass chamber above the glowing ring—NO fog, NO haze, NO volumetric smoke, "
    "NO cloudy glow—pure crisp Vectrex/oscilloscope-style 3D vector wireframe lines that stay sharp as the ship rotates. "
    "(3) Right vertical 7-inch e-paper display (1680 by 1264): Render a crisp, high-contrast matte black-ink-on-warm-off-white "
    "technical flight manual page for the spacecraft, titled 'ORBITAL SURVEY CRAFT // MK-IV', with a clean black-ink orthographic "
    "line-art blueprint of the spacecraft at the top, a two-column technical specification table ('MASS 42.8T', 'THRUST 840 KN', "
    "'DELTA-V 6.4 KM/S', 'SENSORS IR/LIDAR'), and neat printed paragraphs below, looking authentically like non-glowing matte e-ink paper. "
    "VOICEOVER & TIMED POP-UP CALLOUT LABELS: "
    "Include a calm, crystal-clear, unhurried studio narrator voice speaking every word cleanly and distinctly, accompanied by subtle "
    "minimalist ambient synth tones and a crisp mechanical click when the CAD cartridge plugs in. "
    "As the narrator mentions each feature in turn, sleek minimalist white-and-teal cassette-futurist callout badges with thin leader "
    "lines smoothly pop up pointing to that exact component, stay legible for 2 seconds, then fade cleanly out: "
    "- From 0.0s to 2.5s, narrator says: 'Meet C-Dock: a modular desktop console clamped right to the edge of your desk.' "
    "Pop-up title at top: 'cDOCK // MODULAR DESKTOP CONSOLE'. "
    "- From 2.5s to 6.0s, narrator says: 'A curved nineteen-twenty by fourteen-forty vector OLED, an eight-inch head-tracked Pepper's Ghost 3D hologram, and a sixteen-eighty by twelve-sixty-four e-paper manual.' "
    "Pop-up labels appear in turn pointing to each screen: '7.8\" VECTOR OLED · 1920×1440', '8\" HEAD-TRACKED PEPPER'S GHOST · 1920×1440', and '7\" E-PAPER · 1680×1264'. "
    "- From 6.0s to 10.0s (as the front-left CAD cartridge slides smoothly into the console with a crisp click), narrator says: "
    "'Plug in USB cartridges, like this CAD module, plus top debug and flash slots, and built-in stereo speakers.' "
    "Pop-up labels appear in turn: 'PLUG-IN USB CARTRIDGES', 'DEBUG & FLASH BAYS', and 'STEREO SPEAKERS'. "
    "- From 10.0s to 14.0s, narrator says: 'Suspended cleanly below the desk: a split ergonomic keyboard, trackpad, trackball, rotary dial, and 3D haptic pen.' "
    "Pop-up labels appear in turn: 'SPLIT ERGO KEYBOARD', 'TRACKBALL & DIAL', and '3D HAPTIC PEN'."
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
        "duration": 14,
        "resolution": "720p",
        "aspect_ratio": "16:9",
    }
    print(f"Submitting 14s v2 job to {ENDPOINT} ...", flush=True)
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
