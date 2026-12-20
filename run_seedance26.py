#!/usr/bin/env python3
"""Submit 10s 1:1 square cdock_riscv_previs.mp4 to fal.ai bytedance/seedance-2.6/reference-to-video at 1080p."""
import json
import sys
import time
from pathlib import Path
import requests

ENV_PATH = Path("/home/runvnc/terse/.env")
OUT_MP4 = Path("/home/runvnc/cdock/cdock_riscv_seedance26_1080p.mp4")
VIDEO_URL = "https://raw.githubusercontent.com/runvnc/cdock/main/cdock_riscv_previs.mp4"
ENDPOINT = "https://queue.fal.run/bytedance/seedance-2.6/reference-to-video"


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
    "STRICT GEOMETRY & DESK FIDELITY: Preserve EVERY SINGLE physical component and exact layout of @Video1 without "
    "adding, removing, or morphing any parts: "
    "- The compact dark matte desk (with four dark steel legs and open legroom underneath) has cDock clamped directly "
    "onto its front edge, with the split ergonomic keyboard tray suspended in mid-air BELOW the desk. "
    "- Preserve the exact smooth ±40° left-then-right camera rotation and the unmistakable mechanical motion of the "
    "front-left CAD USB cartridge starting pulled far out and sliding smoothly ALL THE WAY INTO its front slot "
    "between 2 and 5 seconds until it seats flush. "
    "- CRITICAL TRACKPAD RULE: The center area between the left and right keyboard halves is a COMPLETELY FLAT "
    "rectangular dark-blue glass TRACKPAD—do NOT put any circular dial, knob, or wheel on or near the trackpad! "
    "The glossy deep-blue TRACKBALL and the machined ROTARY DIAL sit strictly on the FAR RIGHT ergonomic wing. "
    "- CRITICAL 3D HAPTIC PEN RULE: Preserve the exact sleek horizontal 3D HAPTIC PEN resting in the horizontal "
    "magnetic trough on the center-right top compute deck—a slim tapered satin-silver/white stylus with a pointed "
    "steel-blue nib on the left, a glowing teal collar ring, and three small angled IR tracking fins at its rear right end "
    "(it is a precision 3D CAD stylus pen, NOT a vape pen). "
    "MATERIALS & PHYSICAL SCREEN LIGHTING: "
    "Satin-matte off-white molded chassis with micro-grain, brushed anodized steel-blue trim, matte cool-grey and "
    "steel-blue sculpted mechanical keycaps with crisp legends, dark slatted stereo speaker grilles, smooth continuous "
    "soft-touch grey-blue elbow rest pad, and flush closed right USB-A dust flap. "
    "(1) Left curved 7.8-inch OLED (1920x1440): Displays an animated retro-futurist space-game ship control interface "
    "drawn STRICTLY in razor-sharp glowing cyan and teal 2D vector graphics and crisp 2D vector monospace font on a deep "
    "pitch-black screen (vector radar ring, attitude pitch ladder, vertical shield/thrust/fuel bar graphs, orbital arcs), "
    "casting realistic soft cyan-teal bounce light onto the white bezel and compute deck below. "
    "(2) Center 8-inch Pepper's Ghost 3D hologram chamber (1920x1440 with twin brow IR head-tracking cameras above it): "
    "Render the spinning spacecraft from @Video1 STRICTLY as razor-sharp thin glowing cyan 3D vector wireframe lines "
    "floating optically inside a pure pitch-black glass chamber above the glowing ring—NO fog, NO haze, NO smoke—casting "
    "a subtle cyan glow onto the white front deck. "
    "(3) Right recessed 7-inch vertical e-paper display (1680x1264): Recessed inside its steel-blue bezel with a subtle "
    "warm-white hidden LED strip tucked under the top inner lip softly illuminating the matte off-white e-ink page, "
    "which shows a crisp black-ink spacecraft technical manual ('ORBITAL SURVEY CRAFT // MK-IV') with an orthographic "
    "line-art blueprint at the top and neat printed specification tables below. "
    "STEADY PERSISTENT SEPARATE CALLOUT LABELS (NO FAST FLASHING): "
    "Display clean, understated, razor-sharp minimalist technical callout labels with thin leader lines that fade in "
    "gently at the start and STAY CALMLY VISIBLE throughout the shot, labeling EVERY component SEPARATELY: "
    "'CURVED OLED · 1920×1440' (left screen); "
    "'8\" HEAD-TRACKED PEPPER'S GHOST · 1920×1440' (center hologram); "
    "'7\" E-PAPER · 1680×1264' (right recessed screen); "
    "'3D HAPTIC PEN' (pointing clearly to the docked horizontal stylus with rear fins on the center-right deck); "
    "'USB CARTRIDGES' (pointing to the inserting CAD cartridge); "
    "'SPLIT ERGO KEYBOARD' (pointing to the left/right tented key halves); "
    "'TRACKPAD' (pointing separately to the flat rectangular center glass touchpad); "
    "'TRACKBALL' (pointing separately to the blue sphere on the far right wing); and "
    "'ROTARY DIAL' (pointing separately to the round knob directly behind the trackball on the far right wing). "
    "AUDIO: NO spoken voice, NO narration, NO talking. Only quiet studio ambience, a very faint low-key electronic hum, "
    "and a subtle, soft tactile mechanical click when the CAD cartridge seats flush into its slot."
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
        "aspect_ratio": "1:1",
        "resolution": "1080p",
        "duration": "10",
        "generate_audio": True,
    }
    print(f"Submitting 10s 1:1 1080p Seedance 2.6 job to {ENDPOINT} ...", flush=True)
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
