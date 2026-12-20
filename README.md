# cdock

A modular, cassette-futurist desktop I/O console / control deck combining:
- **Continuous monolithic spacecraft-white hull** (all-white + steel blue & teal accents, no flat vertical sides or horizontal top)
- **Hidden interior-bottom desk-edge clamp** dropping an integrated split ergonomic mechanical keyboard + central touchpad ~90 mm below desk height (tucked partly under the desk overhang)
- **3-tier modular cartridge system:** 2× hot-swap USB4 (guided floating USB-C + cam-lever latch), 2× compact Direct M.2, and 1× vertical direct-mount PCIe 5.0
- **Triple display array:** Flush gently-curved shallow-CRT OLED (left), ceiling-mounted Pepper's Ghost 3D parallax hologram chamber with brow head-tracking (center), and flush gently-curved shallow-CRT e-paper display (right)

![cdock v14 isometric render with column-staggered Sofle/Lily58 QWERTY keyboard](cdock_helm_v14_iso.png)

## Design Document & BOM
- [DESIGN.md](DESIGN.md) — Full architecture, dimensions, optical layout, clamping mechanism, haptic controllers, and open design questions.
- [BOM.md](BOM.md) — Preliminary Bill of Materials and cost breakdown (displays, electronics, inputs, and hybrid SLA/Nylon/steel enclosure).

## CAD Models (`Sculta`)
Models are written in [Sculta-Pipe](https://github.com/wrong-nebula/sculta) (`.sculta`) and exported to `.glb` + 4-view / isometric `.png` renders:
- **`cdock_helm_v14.sculta`** — Latest full-scale build: authentic column-staggered Sofle/Lily58 split ergonomic QWERTY layout + fanned 1.5u thumb arcs with all 54 keycap legends, curved edge-wrapping elbow pad, typing-pose human mannequin, and hovering 3D component callouts
- **`cdock_helm_v13.sculta`** — Earlier ortholinear-grid keycap legend build
- **`cdock_helm_v12.sculta`** — Earlier annotated build with curved CRT OLED and hovering 3D labels
- **`cdock_helm_v11.sculta`** — Clean unlabeled ergonomic refinement (deeper tucked-under keyboard, front-deck cartridges, right-side 3D pen forearm rest)
- **`cdock_helm_v10.sculta` + `haptic_pen_slim.sculta`** — First 1:1 full-scale ergonomic study with seated human mannequin, rear-set 1.5× displays, front Mini-ITX compute deck, real-scale QWERTY + trackball/dial, and slimmed-down 3D haptic stylus
- **`cdock_helm_v9.sculta` + `haptic_pen.sculta`** — Earlier front-panel horizontal dock + fat 3D haptic stylus with 3-axis IR fins
- **`cdock_helm_v8.sculta` + `haptic_capsule.sculta`** — Circular front-panel magnetic dock + mini 3-finger space-capsule haptic controller with 5-dot IR crown
- **`cdock_helm_v7.sculta`** — Smooth lofted monolith with flush gently-curved CRTs, individual 3-color sculpted keycaps, integrated flowing keyboard/trackpad deck, and hidden interior-bottom clamp
- **`cdock_helm_v5.sculta` / `v6.sculta`** — Earlier lofted helm iterations
- **`cdock_alien_v4.sculta`** — First continuous swept white monolith
- **`cdock_integrated.sculta` / `v2` / `v3`** — Earlier retro-beige integrated console hood studies
- **`cdock_articulated.sculta`** — Alternative jointed/articulated top-mounted display dock study
- **`usb4_cartridge_test.sculta`** — 8-track-sized USB4 cartridge smoke test

### Re-rendering a model
```bash
npx -y sculta-3d eval --strict --scene --out cdock_helm_v7.glb --render cdock_helm_v7.png --size 1024 cdock_helm_v7.sculta
```

### Local Gallery & Interactive 3D Viewer
```bash
python3 viewer.py
# Open http://localhost:8765/ (or your LAN IP) for renders, formatted Markdown, and interactive 3D GLB viewing
```
