# cDock RISC-V 32 Variant (`cdock_riscv_v1`)

> **Alternative low-power, cartridge-first architecture** powered by a **Waveshare ESP32-P4-WIFI6-DEV-KIT** (dual-core 400 MHz RISC-V RV32IMAFC + AI extensions), paired with dedicated display/tracking coprocessors. This variant **does not replace** the x86/PC variant ([DESIGN.md](./DESIGN.md) / `cdock_helm_v15.sculta`) — both share the same ergonomic shell, optics, and input deck.

---

## 1. Core Compute & Bus Allocation (Freeing Up USB-A)

The Waveshare **ESP32-P4-WIFI6-DEV-KIT** exposes high-speed USB 2.0 OTG (`USB-A` host + `USB-C` OTG/UART/JTAG) alongside rich native peripherals (MIPI-DSI, MIPI-CSI, SPI, I2C, I2S, GPIO). Rather than burning scarce USB-A ports on built-in HID devices, **every integrated input device runs on native ESP32-P4 buses**:

| Subsystem | Interface on ESP32-P4 | Notes |
|---|---|---|
| **Split Ergo-Mech Keyboard (54-key)** | **I2C** (2× MCP23017 / TCA8418) or direct **GPIO matrix** | Zero USB overhead; QMK/ZMK-style matrix scanned natively on ESP32-P4 or over a 2-wire I2C bus shared by both halves. |
| **Right Trackball (PMW3360 / PAA5100)** | **SPI** | Direct optical sensor readout (4-wire SPI + motion interrupt pin). |
| **Center Touchpad (Cirque Pinnacle / Azoteq)** | **I2C** | Native multi-touch / gesture stream over I2C. |
| **Rotary Dial / Encoder** | **2× GPIO** (+ 1× GPIO push switch) | Hardware PCNT (pulse counter) peripheral on ESP32-P4. |
| **7.0" E-Paper (`DMAYE07001NNA`, 1680×1264)** | **SPI / I2C** | Direct native drive; ideal for persistent docs, terminal, or status sheets. |
| **Stereo Speakers (L/R Integrated)** | **I2S** → MAX98357A / TAS5805M amp | Drives left & right front-firing slotted acoustic grilles (`X = ±222 mm`). |
| **Curved 7.8" OLED + Pepper's Ghost HUD + IR Head/Pen Tracking** | **MIPI-DSI / Coprocessor** (Radxa Zero 3W or secondary ESP32-P4 / MIPI driver) | High-bandwidth display & IR tracking offloaded to the display/tracking boards, communicating with the primary ESP32-P4 over high-speed SPI/UART/Ethernet. |

Because **zero** internal HID devices consume USB, all external USB ports are reserved for the **4 front-accessible cartridge bays**.

---

## 2. Four-Slot Cartridge Architecture (No PCIe 5.0 / No M.2)

The top compute deck and front fascia are re-architected around **2× USB-C cartridge bays** (top deck) and **2× USB-A cartridge bays** (front fascia):

### Top Deck: 2× USB-C Cartridge Slots (`DEBUG` & `FLASH`)
- **Why full cartridge bays instead of bare chassis ports?** On the Waveshare ESP32-P4-WIFI6-DEV-KIT, the two USB-C ports have assigned roles (`UART/JTAG Debug` and `USB-OTG / Flash`). Keeping both inside standardized **60 × 22 mm vertical cartridge bays** means another drop-in RISC-V carrier board that repurposes those USB-C lanes (e.g., for high-speed storage, display, or custom peripherals) can use standard USB-C cartridges without changing the cDock shell.
- **Left Bay — `DEBUG` (Inserted in `cdock_riscv_v1`):**
  - Houses the **`DEBUG` Passthrough Cartridge**: a cassette-style cartridge featuring raised 3D **`DEBUG`** text and a geometric node emblem on its top spine, a teal status stripe, and a **standard recessed USB-C port on its front face** so a laptop or host workstation can plug straight in for live serial/JTAG debugging without opening the chassis.
- **Right Bay — `FLASH` (Open bay in `cdock_riscv_v1`):**
  - Molded `FLASH` bezel callout; accepts either a second passthrough cartridge (for laptop firmware flashing) or an active standalone flasher/programmer cartridge.

### Front Fascia: 2× USB-A Cartridge Slots
- Powered by the ESP32-P4 USB 2.0 Host controller (via an internal 2-port industrial USB 2.0 hub IC such as FE1.1s / USB2512B if both bays are active simultaneously alongside a single host root port).
- **Left Bay — `CAD` Cartridge (Inserted in `cdock_riscv_v1`):**
  - Cassette cartridge with front teal pull-latch, raised 3D **`CAD`** spine lettering, and a **3D hexagon/cube geometric emblem**. Represents plug-in software/tool/storage cartridges (e.g., offline CAD workspace, asset library, or hardware dongle).
- **Right Bay — Open USB-A Bay:**
  - Steel-blue trimmed slot ready for a second application, storage, or peripheral cartridge.

---

## 3. Integrated Stereo Speakers (Shared Across RISC-V & PC Variants)

Both `cdock_riscv_v1.sculta` and `cdock_helm_v15.sculta` now include **integrated left/right stereo speakers**:
- Positioned symmetrically at `X = ±222 mm` on the curved front deck flanks, angled toward the operator.
- Braun/Dieter Rams–inspired **6-slot horizontal acoustic grilles** (`36 × 22 mm`) backed by matte charcoal acoustic mesh behind the spacecraft-white shell.
- Powered by a compact Class-D stereo I2S/analog amplifier board mounted inside the front compute cavity.

---

## 4. CAD Files & Next Phase (Concept Previs Video)

- **RISC-V 32 CAD Model:** [cdock_riscv_v1.sculta](./cdock_riscv_v1.sculta) → `cdock_riscv_v1.glb` / `cdock_riscv_v1_iso.png`
- **PC Variant CAD Model (with Speakers):** [cdock_helm_v15.sculta](./cdock_helm_v15.sculta) → `cdock_helm_v15.glb` / `cdock_helm_v15_iso.png`
- **Upcoming Previs Pipeline (pending design sign-off):**
  1. Render a clean, label-free Sculta multi-angle turntable / motion previs of `cdock_riscv_v1` (with `DEBUG` and `CAD` cartridges).
  2. Feed the previs video into **Muse Video 2 on fal.ai** to produce a photorealistic cassette-futurist hardware concept video.
