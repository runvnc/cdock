# cdock — Estimated Bill of Materials (BOM)

*Preliminary cost estimate for a single prototype build (`v14` architecture). Prices are approximate USD and exclude an optional onboard Mini-ITX / host PC motherboard.*

---

## 1. Displays & Optics

| Qty | Item | Est. Unit | Est. Total | Notes |
| :---: | :--- | :---: | :---: | :--- |
| 2 | **Wisecoco 7.8" Flexible AMOLED** (`1920×1440`, bendable, w/ MIPI-HDMI driver board) | `$325` | **`$650`** | 1× curved left CRT display + 1× center ceiling Pepper's Ghost emitter |
| 1 | **Waveshare E-Ink Display** *(exact model TBD)* | `$75` | **`$75`** | Right vertical portrait e-paper bay |
| 1 | **Pepper's Ghost Beam-Splitter** *(1–2 mm AR-coated glass or thin acrylic)* | `$15–$35` | **`$15–$35`** | First-surface 50/50 or 30/70 recommended to prevent double-ghosting |
| 2 | **Compact Stereo / IR Tracking Camera Modules** | `$12–$25` | **`$25–$50`** | Brow head-tracking + 3D pen IR pose tracking |

**Subtotal (Displays & Optics):** **`$765 – $810`**

---

## 2. Compute & Microcontrollers *(I/O & Embedded Control)*

| Qty | Item | Est. Unit | Est. Total | Notes |
| :---: | :--- | :---: | :---: | :--- |
| 1 | **Radxa Zero 3W** | `$36` | **`$36`** | Embedded companion SBC (e-paper / HUD / tracking / control) |
| 1 | **ESP32-PA** *(external PA/antenna variant, est.)* | `$8–$15` | **`$8–$15`** | Wireless / BLE / peripheral bridge |

**Subtotal (Embedded Compute):** **`$44 – $51`**  
*(Note: Main host Mini-ITX / Strix Halo board or external desktop/laptop host is counted separately.)*

---

## 3. Ergonomic Inputs *(Keyboards, Trackball, Dial, Touchpad, 3D Pen)*

*Housings, switch plates, trackball cup/ring, rotary knob, and 3D pen shell are all **3D printed** as part of the enclosure.*

| Qty | Item | Est. Total | Notes |
| :---: | :--- | :---: | :--- |
| 1 | **Split Ergo Mech Keyboard Internals** *(Sofle/Lily58 PCBs, 54× switches, hot-swap sockets/diodes, optional bought keycaps)* | **`$55 – $95`** | Plates & mounds 3D printed; keycaps can also be SLA-printed to save ~$30 |
| 1 | **Trackball Internals** *(34 mm trackball, 3× ceramic bearings, PMW3360/3389 optical sensor)* | **`$30 – $45`** | Socket & retaining ring 3D printed |
| 1 | **Rotary Dial Encoder** *(EC11 or optical rotary encoder)* | **`$5 – $10`** | Knob & collar 3D printed |
| 1 | **Center Touchpad Module** *(e.g. Azoteq TPS65 / Cirque / laptop I2C/USB trackpad)* | **`$15 – $30`** | Flush-mounted into white center bridge |
| 1 | **Slim 3D Haptic Pen Internals** *(XIAO nRF52840 Sense, 8 mm LRA + DRV2605L, slim LiPo, pogo pins, IR retro-reflective dots)* | **`$45 – $55`** | 14.5 mm stylus shell & IR tail-fins 3D printed |

**Subtotal (Ergonomic Inputs):** **`$150 – $235`**

---

## 4. Audio, Cartridges & Internal Interconnects

| Qty | Item | Est. Total | Notes |
| :---: | :--- | :---: | :--- |
| 2 | **Compact Full-Range Speakers + Mini Class-D Amp** *(e.g. MAX98357A / PAM8403)* | **`$15 – $30`** | Integrated behind front acoustic grille/ports |
| 1 set | **Cartridge Rails, Connectors & Hardware** *(2× USB4 floating USB-C adapters/latches, 2× M.2 risers/extenders, dowel pins, magnets)* | **`$60 – $120`** | Cartridge shells 3D printed |
| 1 set | **Internal USB Hub, Power Distribution & Cabling** | **`$25 – $45`** | Short ribbon/FPC/USB-C internal routing |

**Subtotal (Audio & Interconnects):** **`$100 – $195`**

---

## 5. Hybrid 3D-Printed Enclosure, Clamps & Finishing

*Based on hollowed `~3.5–4.7 L` outer white SLA shells split into 5–6 nestable pieces + structural Nylon/steel internals.*

| Item | JLC3DP + DIY Finish | PCBWay + DIY Finish | PCBWay + Factory Paint |
| :--- | :---: | :---: | :---: |
| **Hollowed White SLA Outer Shells + Trim** | `$220 – $420` | `$350 – $750` | `$350 – $750` |
| **Internal MJF/SLS PA12 Nylon Clamp Jaws & Mounts** | `$35 – $70` | `$35 – $70` | `$35 – $70` |
| **2× Laser-Cut Steel/Aluminum Waterfall C-Ribs** | `$35 – $70` | `$35 – $70` | `$35 – $70` |
| **Hardware** *(M8 leadscrews, brass inserts, screws, silicone desk pads)* | `$25 – $40` | `$25 – $40` | `$25 – $40` |
| **UV-Resistant Matte White Finish** | `$25 – $35` *(DIY clear coat)* | `$25 – $35` *(DIY clear coat)* | `$150 – $250` *(factory paint)* |
| **International Courier Shipping** *(dim-weight)* | `$80 – $160` | `$90 – $180` | `$90 – $180` |
| **Enclosure Subtotal** | **`$420 – $795`** | **`$560 – $1,145`** | **`$700 – $1,360`** |

---

## Grand Total Estimate *(Complete Prototype, Excl. Host PC)*

| Build Tier | Electronics & Optics | Enclosure & Hardware | **Estimated Grand Total** |
| :--- | :---: | :---: | :---: |
| **Value Build** *(JLC3DP SLA + DIY UV coat)* | `$1,059 – $1,291` | `$420 – $795` | **`~$1,480 – $2,085`** |
| **PCBWay + DIY UV Coat** | `$1,059 – $1,291` | `$560 – $1,145` | **`~$1,620 – $2,435`** |
| **PCBWay + Factory Pro Paint** | `$1,059 – $1,291` | `$700 – $1,360` | **`~$1,760 – $2,650`** |

*(Biggest single cost driver is the pair of 7.8" flexible AMOLEDs at `$650`—swapping the hidden ceiling Pepper's Ghost emitter to a rigid 5.5"–6" AMOLED like the ~$90 Waveshare 5.5" HDMI AMOLED would immediately save `~$235` while keeping the left display flexible/curved!)*
