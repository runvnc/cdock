# cdock — Concept & Design Document

**Working Name:** `cdock`  
**Category:** Modular Desktop I/O Console / Control Deck (Tethered Cyberdeck)  
**Aesthetic:** Spacey, retro / cassette-futurism (*Alien* / Syd Mead monolithic spacecraft helm — matte spacecraft white with steel blue & teal accents, continuous sculpted surfaces, gradual planar shifts, zero vertical sides or flat horizontal top)

---

## 1. Core Concept

`cdock` is a desktop computer I/O console that integrates or docks:
- **Ergonomic split mechanical keyboard halves**
- **Touchpad** (optional / central or thumb-reachable)
- **Mini monitor** (high-refresh LCD/OLED for active HUD, terminal, or secondary window)
- **E-paper display** (low-glare persistent info: notes, docs, status, calendar, reference)
- **Modular 3-tier cartridge bay system** (cassette-futurist expansion slots for PCIe 5.0, M.2, and hot-swap USB4 modules)

Can function either as a **docking chassis** for user-supplied peripherals or a **turnkey console** shipping with built-in modules.

---

## 2. Modular Cartridge System (3 Port Sizes / Types)

`cdock` incorporates cassette/cartridge-style expansion bays in three distinct sizes and electrical classes, matching each interface to its physical and signal-integrity strengths:

### 1. Full-Size Cartridge — **PCIe 5.0 (Vertical Direct-Mount)** *(Board-dependent: Mini-ITX / Micro-ATX)*
- **Orientation:** Inserts **vertically straight down** directly into motherboard PCIe 5.0 slots.
- **Why direct vertical:** Avoids risers, extra connector hops, and expensive retimers—respecting PCIe 5.0's tight 16 GHz insertion-loss budget (~36 dB total).
- **Use cases:** High-bandwidth expansion (GPU, AI accelerator, high-speed capture/NIC, multi-NVMe carrier).
- **Mechanical notes:** Rigid vertical guide rails to prevent skewed insertion on PCIe edge connectors; powered-off swap (like a retro console cartridge); active airflow or metal shell for Gen5 thermals.

### 2. Compact Cartridges — **2× Direct M.2** *(Smaller Form Factor)*
- **Count:** **2 bays**.
- **Footprint:** Smaller than the full PCIe cartridge, tailored around `22 mm` wide M.2 modules (`2230 / 2242 / 2280`).
- **Interface:** **Direct M.2** (raw PCIe 4.0 x4 lanes, powered-off swap).
- **Use cases:** Swappable NVMe SSDs, Wi-Fi/radio modules, AI/NPU M.2 accelerators, or M.2-to-OCuLink/eGPU adapters.
- **Mechanical notes:** Compact cassette shell with integrated heatspreader/fins and guided insertion rail.

### 3. Hot-Swap Peripheral Cartridges — **2× Fast USB4** *(Guided Shell + Cam-Lever Latch)*
- **Count:** **2 bays**.
- **Bandwidth & capabilities:** USB4 v1 (**40 Gbps**, ~32 Gbps PCIe) or USB4 v2 / Thunderbolt 5 (**80 Gbps** symmetric / **120 Gbps** asymmetric, **64 Gbps** PCIe 4.0 x4), full **hot-plugging**, DisplayPort tunneling, and USB-PD power.
- **Mechanical design (Guided Floating USB-C + Cam-Lever Sled):**
  - Wide, chunky **8-track-inspired cartridge shell** (~100 mm wide class) with long guide rails and tapered alignment pins that engage *before* electrical contact.
  - Standard internal **USB-C connector** (10,000+ mating cycles, off-the-shelf USB4 controller compatibility) mounted on a **±0.5 mm floating/compliant mount** (silicone grommets or light springs) so the chassis rails take 100% of the mechanical load.
  - Front **cam-lever / server drive-caddy latch** (or push-push mechanism) pulls the cartridge the final 6–8 mm straight home with a tactile *thunk-click*.

---

## 3. Display Architecture

Both display options preserve **extra dock/bezel depth** around each screen to emulate a **shallow retro CRT** feel while hiding driver boards and cabling. The **preferred direction (`v6` Monolithic Helm)** integrates all three displays and the rear cartridge spine into a single continuous white lofted fuselage:

- **Left — 1.5× Flush Gently-Curved CRT Small OLED (`~174 × 104 mm`):** Slim steel-blue CRT bezel right on the rear-set display hood with subtle convex CRT curvature and minimal dead space.
- **Center — 1.5× Ceiling-Mounted Pepper's Ghost 3D Parallax Hologram Bay (`~150 × 110 mm` window):**
  - **Ceiling OLED emitter:** Mounted recessed in the **top ceiling** of the bay pointing downward (so the user's natural seated downward gaze never sees the source screen directly, avoiding the "teleprompter" look).
  - **Beam-splitter optics:** Thin (`1–2 mm`) **first-surface 50/50 or 30/70 anti-reflective beam-splitter glass** angled ~40° (top-forward / bottom-back, naturally blocking overhead room glare), with glass edges hidden inside dark grooves.
  - **Pitch-black flocked cavity + physical emitter ring:** Matte-black flocked/velvet interior with a subtle physical emitter ring behind the glass so the glowing hologram floats directly over it.
  - **Head-tracking & pen-tracking stereo bar:** Dual compact sensors in the curved brow track both eye/head position and the 3D haptic stylus.
- **Right — 1.5× Vertically Oriented Portrait CRT E-Paper Display (`~116 × 174 mm`):** Portrait-oriented persistent display for docs, code, and notes with a slim steel-blue CRT bezel and subtle faceplate curvature.

### 3-Finger Haptic "Space Capsule" Controller (`haptic_capsule`) & Front-Panel Dock
- **Purpose:** Precision 6-DOF spatial manipulation of the central Pepper's Ghost 3D hologram display with crisp tactile feedback (detents, snaps, boundaries).
- **Form factor (`~34 mm wide × 28 mm tall`, `~20–25 g`):**
  - **Lower grip waist:** 3 gentle concave finger dimples (120° apart) with steel-blue tactile pads for a natural thumb + index + middle tripod pinch.
  - **Raised upper optical crown:** Flared dome sitting clear of fingertips, carrying an **asymmetric constellation of 5 passive IR retro-reflective dots** so `cdock`'s brow cameras keep an unobstructed 60–120 FPS lock without finger occlusion.
  - **Sensor fusion:** Onboard **6-axis IMU** (200–500 Hz low-latency orientation/twist via Seeed XIAO nRF52840 Sense) fused with `cdock` brow camera optical pose (zero-drift absolute XYZ).
  - **Haptics & power:** **10 mm LRA + TI DRV2605L** coupled directly into the grip waist + `100–150 mAh` LiPo.
- **Front-panel magnetic storage & charging cradle (`cdock_helm_v8`):** Recessed circular magnetic bay centered on `cdock`'s sloped front instrument panel (directly below the hologram bay, between the two USB4 cartridge slots) with flush pogo-pin charging contacts—pinch straight off to use, snap back in to store & recharge.

### Alternative: Slimmed-Down 3D Haptic Stylus (`haptic_pen_slim` & `cdock_helm_v10`)
- **Form factor (`~110 mm long × 14.5 mm max belly dia`):** Slimmed down as much as possible while still housing a slim cylindrical LiPo, BLE/IMU flex board, and 8 mm LRA—with tapered steel-blue nib, 3-finger grip scallops, thumb pressure button, and gold pogo-pin charging contacts.
- **3-Axis Asymmetric IR Orientation Appendage:** Low-profile swept dorsal fin + asymmetric left/right lateral winglets on the rear tail carrying **6 non-coplanar passive IR tracking dots** behind the user's hand—eliminating roll ambiguity so `cdock`'s brow cameras resolve full 6-DOF pose.
- **Front compute-deck magnetic cradle (`cdock_helm_v10`):** Horizontal magnetic trough centered right on the sloped front motherboard/compute deck for effortless grab-and-dock storage and charging.

*(Alternative explored in `cdock_articulated`: jointed/articulated top-mounted display stalks for independent screen positioning.)*

---

## 4. Overall Blockout Dimensions (`v10` Full-Scale Ergonomic Study)

| Zone | Width (X) | Depth (Y) | Height / Drop (Z) | Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Continuous Lofted Hull** | `~576 mm` | `~390 mm` total | `270 mm` peak / `-101 mm` belly | All-white monolithic shell; rear-set tight CRT hood + front desktop compute deck; 1:1 verified with seated human mannequin |
| **Front Compute / Motherboard Deck** | `~560 mm` | `Y = 0..140 mm` | `0..66 mm` above desk | Houses `170 × 170 mm` Mini-ITX motherboard / CPUs underneath; hosts 2× front USB4 slots + slim 3D haptic pen cradle |
| **Rear-Set Tight CRT Display Hood** | `~560 mm` | `Y = 136..256 mm` | `66..270 mm` above desk | Moved back for ideal ~500 mm viewing distance & reduced dead space; houses 1.5× OLED, 1.5× Pepper's Ghost, and 1.5× vertical e-paper |
| **Dropped Ergo Deck** | `~484 mm` alcove | tucked **partly under desk** | `~90 mm` below desk surface | Real-scale PC QWERTY split ergo halves (`18 mm` pitch, `+15°` inner tenting), center glass touchpad, plus **right-side 34 mm trackball + 26 mm rotary dial above it** |

---

## 5. Ergonomic Architecture: Hidden Interior-Bottom Desk Clamp

To drop the ergonomic keyboard deck ~90 mm below desk height **with zero visible clamp hardware from any normal viewing angle** (front, top, or side):

1. **Counter-Lever Upper Hull:** The monolithic upper hull rests ~165 mm back onto the desktop, lined with a flush **silicone/TPU anti-slip friction pad** on the top of the desk slot. Downward wrist/typing load on the dropped front deck is resisted primarily by the desk top itself.
2. **Embedded Steel C-Ribs (Zero Plastic Creep):** Two internal `4 mm` bent steel/aluminum C-brackets slide into sealed pockets inside the 3D-printed waterfall bridge, carrying the cantilever torque rigidly so the PETG/ASA shell never sags or creeps.
3. **Interior-Bottom Captive Leadscrew / Cam-Wedge Jaw (100% Concealed):**
   - Completely enclosed inside the **swept white underbelly below the desk slot** (`Z = -26..-80`), two wide **TPU-padded aluminum/steel sliding clamp jaws** ride vertically on internal guide pins.
   - Accessible only from **two flush finger-recessed ports on the very bottom underside** of the console, two **captive M8 knurled thumbwheels (or hex-drive leadscrews / flush cam-levers)** drive the internal jaws **straight UP** against the underside of the desk (`18–40 mm` desk thickness range).
   - Because the curved white underbelly wraps all the way around the mechanism, even from the side elevation it reads as one clean, unbroken spacecraft fuselage.

### 3D-Printing & Structural Notes
- **Target desk thickness:** `18–40 mm` (covers standard IKEA, wood, and standing desks) with TPU/silicone top & bottom grip pads.
- **Materials:** PETG, ABS, or ASA (avoid standard PLA for load-bearing clamp/structural parts due to creep under constant clamping load).
- **Print orientation:** Split the hull into interlocking printable sections with internal alignment dowels and bolt bosses; print structural waterfall ribs flat on their side so layer lines follow the bend.

---

## 6. Component Footprints & Reference Dimensions

### Motherboard Form Factors (Reference)
- **Standard Mini-ITX:** `170 × 170 mm` (`6.7 × 6.7 in`) — typically 1× full PCIe 5.0 x16 slot + 1–2× M.2.
- **Minisforum T5 Max (reference check):** Custom Mini-ITX (~`170 × 170 mm` class inside a `228 × 225 × 96 mm` chassis), 2× M.2 2280 PCIe 4.0 x4 + USB4 (40 Gbps), **no physical PCIe x16 slot**.
- **Micro-ATX:** `244 × 244 mm` (`9.6 × 9.6 in`) — multiple vertical PCIe slots if more than one full-size PCIe 5.0 cartridge bay is desired.

### Split Ergonomic Keyboard Halves (per half)
- **Key pitch:** `19.05 × 19.05 mm` (MX) or `18 × 17 mm` (Kailh Choc).
- **Compact (34–52 keys, e.g., Corne, Sweep, Voyager):** `125–145 × 90–105 mm`
- **Mid-size (54–60 keys, e.g., Lily58, Sofle, Iris):** `135–155 × 105–120 mm`
- **Large (68–76 keys, e.g., ErgoDox, Moonlander):** `165–185 × 135–155 mm`
- **Target bay sweet spot:** `~155 × 120 mm` per half with swappable insert plates/magnetic mounts to support `10°–20°` splay and optional `5°–15°` tenting.

### Cassette / Cartridge & Interface Reference Widths
- **8-Track Cartridge (Stereo 8):** `~100 mm` wide × `~133 mm` deep × `~20 mm` thick (`3.9 × 5.25 × 0.8 in`)
- **PCIe Edge Connector Widths:**
  - `x1`: ~18.5 mm (slot ~25 mm)
  - `x4`: ~32.5 mm (slot ~39 mm)
  - `x8`: ~49.5 mm (slot ~56 mm)
  - `x16`: ~82 mm (slot ~89 mm)
- **M.2 (NGFF) Width:** `22 mm` standard (spec also supports `12 / 16 / 30 mm`; connector ~22 mm wide)

---

## 7. Open Design Questions

- [ ] **Built-in vs. bring-your-own:** Should v1 target a specific split keyboard (e.g., Corne/Sofle) or universal magnetic trays?
- [ ] **Display sizes:** Target sizes for the small OLED(s), e-paper panel(s), and Pepper's Ghost HUD bay?
- [ ] **Motherboard choice:** Standard Mini-ITX (`170 × 170 mm`, 1× PCIe 5.0 slot), Micro-ATX (`244 × 244 mm`, multi-PCIe), or a Strix Halo / custom Mini-ITX board (trading the vertical PCIe slot for compact unified memory/iGPU)?
- [ ] **Drop distance:** Fixed drop (e.g., 50 mm) or adjustable height rails on the waterfall front?
