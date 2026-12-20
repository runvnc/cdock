#!/usr/bin/env python3
"""Composite crisp, 3D-camera-projected cassette-futurist HUD callout labels onto previs frames."""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FRAMES_DIR = Path("/home/runvnc/cdock/previs_frames")
FONT_PATH = "/usr/share/fonts/TTF/DejaVuSansMono-Bold.ttf"

# Clean non-overlapping label placements for 768x768 1:1 square frame:
# (label_text, box_center_xy, anchor_keys, align)
LABELS = [
    ("CURVED OLED · 1920x1440",                 (158, 118), ["oled"]),
    ("8\" HEAD-TRACKED PEPPER'S GHOST",         (384,  52), ["holo"]),
    ("7\" E-PAPER · 1680x1264",                 (618, 118), ["epaper"]),
    ("USB CARTRIDGES",                          (102, 392), ["cad", "debug"]),
    ("3D HAPTIC PEN",                           (670, 310), ["pen"]),
    ("SPLIT ERGO KEYBOARD",                     (148, 668), ["keyboard"]),
    ("TRACKPAD",                                (348, 722), ["trackpad"]),
    ("TRACKBALL",                               (535, 722), ["trackball"]),
    ("ROTARY DIAL",                             (678, 646), ["dial"]),
]


def draw_callout(draw: ImageDraw.ImageDraw, font, text: str, center_xy, targets):
    cx, cy = center_xy
    bbox = draw.textbbox((0, 0), text, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    pad_x, pad_y = 9, 5
    x0 = cx - tw / 2 - pad_x
    y0 = cy - th / 2 - pad_y
    x1 = cx + tw / 2 + pad_x
    y1 = cy + th / 2 + pad_y

    # Draw clean leader lines from nearest edge of pill to each 3D anchor dot
    for tx, ty in targets:
        # Clamp line start to box edge closest to target
        sx = max(x0, min(x1, tx))
        sy = max(y0, min(y1, ty))
        # Subtle dark halo behind line for legibility
        draw.line([(sx, sy), (tx, ty)], fill=(12, 18, 24, 190), width=4)
        draw.line([(sx, sy), (tx, ty)], fill=(58, 224, 226, 235), width=2)
        # Target dot with subtle ring
        r = 4.2
        draw.ellipse((tx - r - 1.5, ty - r - 1.5, tx + r + 1.5, ty + r + 1.5), fill=(12, 18, 24, 210))
        draw.ellipse((tx - r, ty - r, tx + r, ty + r), fill=(64, 240, 240, 255))

    # Crisp dark translucent cassette-futurist badge with teal border
    draw.rounded_rectangle([x0, y0, x1, y1], radius=4, fill=(16, 22, 29, 215), outline=(58, 200, 206, 230), width=2)
    draw.text((x0 + pad_x, y0 + pad_y - 1), text, font=font, fill=(242, 247, 250, 255))


def main():
    anchors_path = FRAMES_DIR / "anchors.json"
    anchors_map = json.loads(anchors_path.read_text())
    font = ImageFont.truetype(FONT_PATH, 14)

    count = 0
    for fname, pts in sorted(anchors_map.items()):
        img_path = FRAMES_DIR / fname
        if not img_path.exists():
            continue
        base = Image.open(img_path).convert("RGBA")
        overlay = Image.new("RGBA", base.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)

        for text, center_xy, keys in LABELS:
            targets = [pts[k] for k in keys if k in pts]
            draw_callout(draw, font, text, center_xy, targets)

        out = Image.alpha_composite(base, overlay).convert("RGB")
        out.save(img_path)
        count += 1

    print(f"Composited crisp 3D-tracked HUD callouts onto {count} frames.")


if __name__ == "__main__":
    main()
