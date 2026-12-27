# FM-1 SD Card Module

> **[Overview](#overview)** · **[Hardware](#hardware)** · **[Mechanical](#mechanical)** · **[Testing](#testing)** · **[Software](#software)** · **[Installation Guide](docs/INSTALLATION.md)** · **[Schematic PDF](docs/FM-1_SD_schematic.pdf)** · **[Interactive BOM](https://htmlpreview.github.io/?https://github.com/waynechen16/FM-1-MicroSD-Reader-Module/blob/main/docs/FM-1_SD_ibom.html)**

## Overview

A compact microSD card add-on board for the **M-VAVE FM-1** pocket FM synthesizer (JieLi AC791N / AC7911B). Mounted inside the FM-1 case and wired to six tap points on the mainboard, it shares the existing LCD SPI1 bus so the unit can run RAM apps and load firmware slots from a microSD card via [`m-bootloader`](https://github.com/jvitkauskas/m-bootloader) and [`m-apps`](https://github.com/jvitkauskas/m-apps).

The entire development workflow — **schematic, PCB layout, Blender 3D drawings, fabrication package, and documentation** — was completed with **Antigravity**, with design reviews conducted through **Claude** via **MCP**.

- **Revision:** 1.0 (2026.11; `R9` updated to `10 kΩ` in 2026.12)
- **Status:** **Hardware verified on M-VAVE FM-1** — 8 MHz SPI, ~15 MB read/write with 0 CRC errors, 400–600 KB/s USB Mass Storage, stock LCD, `m-bootloader` SD boot, and 3+ hours continuous `InfeKt-FM1` burn-in verified
- **ECAD Tool:** KiCad 10

> [!CAUTION]
> **Proceed at your own risk — advanced micro-soldering & permanent case modification required.**
>
> This is an unofficial DIY hardware modification and is **not affiliated with or supported by M-VAVE**. Opening the unit and performing this mod will **void your warranty** and carries real risk of **permanently damaging your FM-1**, including:
> - **Fine-pitch micro-soldering (`0.5 mm` pitch `J12` FPC connector & tiny `0402/0603` SMD pads):** Excessive heat, solder bridges, or lifted pads/traces can permanently disable the LCD or mainboard.
> - **Electrical & Li-Po battery hazards:** Always **disconnect USB and unplug the internal 3.7 V Li-Po battery** before soldering or cutting. Verify the `3.3 V` rail before wiring and check for shorts before re-applying power (mainboard revisions may vary).
> - **Irreversible enclosure cuts:** Snipping the top shell notch and trimming the bottom shell post are permanent mechanical modifications.
> - **Firmware / flash risk:** Installing a custom bootloader or flashing firmware slots carries bricking risk — always create a full flash backup first.
>
> All schematics, PCB files, Gerber packages, 3D diagrams, and instructions are provided **"as is" without warranty of any kind**. You assume full responsibility for any hardware damage, data loss, or injury resulting from attempting this modification.

![FM-1 SD Card Module 3D Render (Hero)](docs/images/pcb_3d_hero.png)

| microSD slot view | Top-down view |
|---|---|
| ![microSD slot 3D render](docs/images/pcb_3d_slot.png) | ![Top-down 3D render](docs/images/pcb_3d_top.png) |

---

## Hardware

### Circuit architecture

The microSD card borrows the LCD's SPI1 bus transparently without interfering with stock firmware:

| FM-1 signal | Used as | Implementation |
|---|---|---|
| `PC9` (LCD SCK) | SD CLK | `510 Ω` series resistor (`R2`) |
| `PC10` (LCD MOSI) | SD CMD / DI | `470 Ω` series resistor (`R3`) |
| `PC8` (LCD D/C) | SD DAT0 / DO (MISO) | `74LVC1G125` tri-state buffer (`U1`) + `220 Ω` (`R1`) |
| `PC7` (LCD `/CS`) | SD `/CS` (inverted) | `BSS138` inverter (`Q1`): LCD deselected = SD selected |

- `U1` drives the shared D/C line only while the SD card is selected, and tri-states (`Hi-Z`) whenever the LCD is active.
- `DAT1`, `DAT2`, `DO`, and `DI` use `47 kΩ` pull-ups (`R5–R8`); `SD /CS` uses a `10 kΩ` pull-up (`R9`) for faster rise time when releasing the bus; `R4` (`47 kΩ`) pulls `LCD /CS` low at reset so the module remains isolated on power-up.
- **Signal integrity:** Signals fan out on `B.Cu` under the socket beneath an unbroken `F.Cu` GND reference pour; `SCK` runs on its own row; `J4` places `GND` between `MOSI` and `SCK`; `C1/C2` sit directly at the card `VDD` pin.

### Board specifications

- **Dimensions:** `32.5 × 20.0 mm`, 2 layers, `1.6 mm` FR-4, single-sided SMD assembly (`0603` passives)
- **microSD socket:** **SOFNG TF-015** push-push (LCSC `C113206`), card opening facing the long edge
- **Wire interface (`J4`):** `6 × 2.54 mm` through-hole solder pads for flying leads (no header)

### Mainboard tap points & soldering

Hold the module component-side up with the microSD slot facing the top edge (`J4` runs top-to-bottom along the right edge). **Always match silkscreen labels:**

![FM-1 Front Mainboard Tap Points](docs/images/front_tap_points_annotated.jpg)

| `J4` pad (top → bottom) | Silkscreen | FM-1 mainboard tap point | MCU / LCD signal |
|---|---|---|---|
| 1 (square) | `CS` | **`J12` Pin 3** (white dot marks Pin 1) | `PC7` (LCD `/CS`) |
| 2 | `MOSI` | **`C106` upper pin** | `PC10` (LCD MOSI) |
| 3 | `GND` | **`U2` Pin 8** | GND |
| 4 | `SCK` | **`C105` lower pin** | `PC9` (LCD CLK) |
| 5 | `3V3` | **`U2` Pin 16** (**measure 3.3 V first**) | +3.3 V |
| 6 | `MISO` | **`C82` upper pin** | `PC8` (LCD D/C) |

**Practical soldering notes:**
1. **Measure 3.3 V first:** Power on the FM-1 and verify `U2 Pin 16` reads **~3.3 V** against `U2 Pin 8 (GND)` (if a board revision reads ~5 V, tap a 3.3 V point with continuity to MCU pin 28 `IOVDD`). Disconnect USB and battery before soldering, and double-check `3V3` / `GND` polarity before powering on (reversing power on `J4` can silently damage `U1` `74LVC1G125` and cause intermittent SD read errors).
2. **Tapping `J12 Pin 3` (`PC7`, the trickiest joint):** `J12` is a delicate `0.5 mm` pitch FPC connector — **be extremely careful not to overheat it**. If you prefer not to touch `J12` directly, **gently scraping the solder mask off an accessible section of the `PC7` trace (with microscope/magnification and immediate Kapton strain relief)** is also a viable alternative to avoid heating the FPC housing altogether. If soldering directly to `J12 Pin 3`: apply flux first, pre-tin the 30 AWG wire tip with `< 1 mm` of exposed copper, approach from the outer/bottom edge of the pad (away from the plastic housing) at ~300–320 °C, finish in `< 1 s`, and immediately tack the wire down with Kapton tape.
3. **Wire & strain relief:** Use **30 AWG single-core wire (`< 0.5 mm` OD)**, keep all six wires short (`~5–7 cm` total) and neatly taped flat with **Kapton tape** (never use hot glue on fine-pitch joints), and insulate the back of the SD module before closing the enclosure.

### Display sensitivity, SPI interference & `J12` cautions

Because the 240 × 240 ST7789 display shares the high-speed SPI1 bus (`SCK`, `MOSI`, `D/C`, `/CS`) and receives one-way writes from the MCU, **display signal integrity and `J12` mechanical health cannot be overlooked**:

- **Interference & wire length matter:** Long excess flying-wire loops (`15–20 cm`) or routing SPI wires directly over the **CPU and 24 MHz crystal** can inject ringing/crosstalk into the LCD bus — manifesting as **garbled partial UI blocks**, periodic screen resets, or **sudden blank screens (backlight still ON) requiring a reboot**. Keep all six wires (including `GND` as the return path) as short as practical (`~5–7 cm`) and routed away from the CPU and crystal.
- **Protect `J12` and the fragile LCD FPC ribbon:** Overheating `J12` softens its thermoplastic wall and weakens internal contact spring tension, causing screen flickering whenever the ribbon shifts slightly. Avoid repeatedly unplugging or bending the thin LCD FPC ribbon — the ribbon fatigues easily and is bonded to the LCD panel (matching replacement panels can be difficult to source). Avoiding heat on `J12` altogether (by tapping a scraped `PC7` trace instead) is worth considering if you are comfortable with trace micro-rework.
- **Keep `J12` spotless — and keep IPA away from the LCD:** Clean all flux residue between `J12` pins under magnification (**fresh flux** leaves an insulating oil film on FPC gold fingers, while **charred/carbonized flux** becomes semi-conductive across `0.5 mm` pins and triggers random screen corruption). Always **remove and move the LCD ribbon away** before using **sparingly dampened** IPA — liquid alcohol wicking down the ribbon into the LCD seam will seep into the backlight diffuser films and leave dark cloudy patches that take days to dry.
- **Do not use hot glue on solder joints or near `J12`:** Hot glue adds thickness that gets compressed when closing the enclosure, creeps slightly as the board warms up, and traps flux — use thin **Kapton tape** (`0.05 mm`) for strain relief instead.

### Fabrication & BOM

- **PCB Gerbers:** Upload [`fabrication/FM-1_SD_PCB_gerber.zip`](fabrication/FM-1_SD_PCB_gerber.zip) to JLCPCB (2 layers, `1.6 mm`, ENIG recommended, avoid white solder mask). Changing `R9` from `47 kΩ` to `10 kΩ` is BOM-only (same `0603` pad); existing Gerbers need no regeneration.
- **Schematic PDF:** [`docs/FM-1_SD_schematic.pdf`](docs/FM-1_SD_schematic.pdf)
- **Interactive HTML BOM (iBOM):** [**Open live in browser**](https://htmlpreview.github.io/?https://github.com/waynechen16/FM-1-MicroSD-Reader-Module/blob/main/docs/FM-1_SD_ibom.html) · [Download `docs/FM-1_SD_ibom.html`](docs/FM-1_SD_ibom.html) (click any row to highlight pads & check off hand-soldered parts; regenerate with `tools/kicad2ibom.py`).
- **BOM CSV:** [`fabrication/FM-1_SD_BOM.csv`](fabrication/FM-1_SD_BOM.csv)

<details>
<summary><strong>View full BOM table (10 line items) &amp; fabrication notes</strong></summary>

| Ref | Qty | Value | Package | Part | LCSC |
|---|---|---|---|---|---|
| `J3` | 1 | microSD socket, push-push | SMD | SOFNG TF-015 | `C113206` |
| `U1` | 1 | 74LVC1G125 | SOT-23-5 | UMW SN74LVC1G125DBVR | `C7394017` |
| `Q1` | 1 | BSS138 | SOT-23 | CJ BSS138 | `C78284` |
| `R4–R8` | 5 | 47 kΩ 1% | 0603 | UNI-ROYAL 0603WAF4702T5E | `C25819` |
| `R9` | 1 | 10 kΩ 1% | 0603 | UNI-ROYAL 0603WAF1002T5E | `C25804` |
| `R1` | 1 | 220 Ω 1% | 0603 | UNI-ROYAL 0603WAF2200T5E | `C22962` |
| `R3` | 1 | 470 Ω 1% | 0603 | UNI-ROYAL 0603WAF4700T5E | `C23179` |
| `R2` | 1 | 510 Ω 1% | 0603 | UNI-ROYAL 0603WAF5100T5E | `C23193` |
| `C1` | 1 | 10 µF 10 V X5R | 0603 | Samsung CL10A106KP8NNNC | `C19702` |
| `C2, C3` | 2 | 100 nF 50 V X7R | 0603 | YAGEO CC0603KRX7R9BB104 | `C14663` |

**Known fabrication notes:**
- `FM1_SD:TF015` footprint (adapted to match SOFNG TF-015 / EasyEDA `C113206`) is soldered and hardware-verified on Rev 1.0.
- The KiCad 3D STEP model for `J3` uses `TFP09-2-12B` (visual only). `TF-015` height is `2.0 mm`.
- Three small `F.SilkS` info lines are `0.5 mm` tall (below JLCPCB's `0.8 mm` rule; 3 known cosmetic DRC `text_height` warnings).

</details>

---

## Mechanical

Only minimal hand-tool case modifications are needed — no decorative bezel or CNC machining:

1. **Top shell cutout:** Directly below the white battery header (`电池`), snip a **15 mm wide × 3.5 mm high** front-edge notch using the two built-in vertical protruding inner ribs as natural left/right guides.
2. **Bottom shell trim:** On the single inner U-shaped alignment post immediately to the right of the center slotted snap-hook, trim **only the upper protruding section rising above the rim** flush with the rim height.
3. **Module mounting & slotted-hole routing:** Mount the SD module below the battery header with **1.0 mm double-sided foam tape** (for underside insulation and exact vertical alignment with the 3.5 mm notch), routing all six **30 AWG (`< 0.5 mm` OD)** wires from the front mainboard through the central **L-shaped RF / EMI Shield Can Slotted Hole** into `J4`.

![Back-side module mounting and 30 AWG slotted-hole wire routing](docs/images/mech_3_module_mounting.png)

👉 **Full step-by-step illustrated guide (all 7 Blender 3D close-ups & pre-closure checklist):** **[`docs/INSTALLATION.md`](docs/INSTALLATION.md)**

---

## Testing

### 1. Power-off short check (mandatory)

Before applying power, verify with a multimeter on `J4`:
- `3V3` ↔ `GND` must **not** short.
- `CS`, `MOSI`, `SCK`, `MISO` must **not** beep to `GND`.

### 2. Stock firmware sanity check (no firmware changes)

Because the module stays isolated whenever the LCD is active, stock firmware continues to work untouched:
1. Power on **without** a microSD card → confirm normal boot, audio, keys, and clean LCD display.
2. Insert a microSD card and power on → confirm normal boot, clean LCD, and no abnormal heat on `U1`, `Q1`, or the card.

### 3. Format the microSD card (FAT32 + MBR)

`m-bootloader` and `m-apps` (`kit/fat.c`) require **FAT32** on an **MBR (Master Boot Record)** partition table (Partition 1). **Do not use exFAT or GPT/GUID** (causes `CARD IS NOT FAT32`). A 4–32 GB SDHC card is easiest; 64 GB+ SDXC cards also work once explicitly formatted as MBR + FAT32.

On macOS (replace `diskX` after checking `diskutil list external`):

```bash
diskutil eraseDisk FAT32 FM1CARD MBRFormat /dev/diskX
```

Or in **Disk Utility**: View → *Show All Devices* → select the physical card → Erase → Format: **MS-DOS (FAT)**, Scheme: **Master Boot Record**.

### 4. Non-destructive hardware test from RAM (`usbdisk`)

Verify card detection, SPI clock speed, and CRC-checked read/write stability **without touching flash** using [`m-apps`](https://github.com/jvitkauskas/m-apps) and [`M-Flasher`](https://github.com/jvitkauskas/m-flasher) (`0.9.2+`):

```bash
cd m-apps
make run APP=usbdisk BOARD=fm1 \
  TOOLCHAIN=/path/to/toolchain \
  M_FLASHER="sudo /Applications/M-Flasher.app/Contents/MacOS/M-Flasher" \
  RUN_FLAGS="--timeout 180"
```

1. When the FM-1 enters the `usbdisk` screen showing card capacity, wait for the USB drive to mount (on macOS, unplugging and replugging USB-C for ~1 s triggers immediate re-enumeration if needed).
2. Copy test files onto the drive, then **Eject** on the host (or press **REC** on the FM-1) to dump the RAM log.

**Verified Rev 1.0 result:** Clean lock at **8 MHz SPI**, **~15 MB read/write with 0 CRC errors**, sustained **400–600 KB/s** USB Mass Storage throughput.

<details>
<summary><strong>View verified Rev 1.0 <code>usbdisk</code> terminal log</strong></summary>

Tested on an M-VAVE FM-1 with Rev 1.0 (`R9 = 10 kΩ`, `R1 = 220 Ω`, `R2 = 510 Ω`, `R3 = 470 Ω`) and a 32 GB microSDHC card:

```text
started by the ROM, LSB 48 MHz
card: trying 24000 kHz
card token failed: sector 0, 20 0
card: trying 12000 kHz
card token failed: sector 0, 20 0
card: trying 8000 kHz
card: 4 of 16 test sectors held data
card: 8000 kHz
card: 60661760 sectors, 29620 MiB
host connected
ejected: read 6518 KiB, wrote 8474 KiB, 0 errors
app_main returned 0
--- returned 0
```

</details>

---

## Software

Once hardware passes the `usbdisk` test, you can boot firmware slots and apps directly from the microSD card using the open-source FM-1 bootloader ecosystem:

1. **Back up your full flash first** using [`M-Flasher`](https://github.com/jvitkauskas/m-flasher) ([web flasher / docs](https://jvitkauskas.github.io/m-apps/flasher/)).
2. **Install [`m-bootloader`](https://github.com/jvitkauskas/m-bootloader)** (`v2.2+`, bundled in M-Flasher).
3. **Prepare the SD card:** Build or copy `/MBOOT/` (`MENU.BIN`, `LAUNCH.BIN`, `APPS/...`) from [`m-apps`](https://github.com/jvitkauskas/m-apps) to the root of your FAT32 card.
4. **Launch the SD boot menu:** Hold **PLAY** while switching on the FM-1. When the bootloader detects the hardware mod and a valid FAT32 card, **`SD CARD`** automatically appears at the top of the recovery menu — press **PLAY** to open the graphical `m-apps` launcher (`Hello`, `MIDI Player`, `MP3 Player`, `Slots`, `Tone`, `USBDISK`, `WIFI`, `UNBRICK`, etc.).

| 1. Hold `PLAY` at boot → `M-BOOTLOADER` (`> SD CARD`) | 2. `m-apps` launcher (`Hello`, `MIDI Player`, `MP3 Player`) |
|---|---|
| ![M-BOOTLOADER SD CARD menu](docs/images/sd_1_bootloader.jpg) | ![m-apps launcher page 1](docs/images/sd_2_mapps_1.jpg) |

| 3. `m-apps` launcher (`Slots` firmware switcher) | 4. `Slots` — swap firmware images directly from microSD |
|---|---|
| ![m-apps launcher Slots](docs/images/sd_3_mapps_slots.jpg) | ![Slots firmware list](docs/images/sd_4_slots_list.jpg) |

---

## Repository layout

```text
hardware/      KiCad 10 project (schematic, PCB, project libraries FM1_SD.*)
fabrication/   JLCPCB Gerber zip, Gerber + drill files, BOM CSV
docs/          Schematic PDF, interactive HTML BOM, 3D renders, INSTALLATION.md
tools/         kicad2ibom.py (regenerates docs/FM-1_SD_ibom.html without pcbnew)
reference/     Vendor footprints/STEP, socket drawings, reference images, links
```

Open `hardware/FM-1 SD card module.kicad_pro` in KiCad — all project libraries use `${KIPRJMOD}`, so no global library setup is required.

---

## Sources & Credits

This hardware module builds directly on the open-source M-VAVE FM-1 community ecosystem:

- **Original FM-1 SD-card mod concept & prototype wiring:** [r/MVaveFM1 — *Loading firmware from SD card*](https://www.reddit.com/r/MVaveFM1/comments/1xhiryu/loading_firmware_from_sd_card/) (shared LCD SPI1 bus architecture, mainboard tap points `U2 / J12-3 / C82 / C105 / C106`, and series resistor values).
- **Bootloader, apps, flasher & hardware specification** by **Julius Vitkauskas (`jvitkauskas`)** (MIT License):
  - [`m-bootloader`](https://github.com/jvitkauskas/m-bootloader) — open-source bootloader with native SD card menu support and [hardware/bus specification (`docs/SPEC.md` §11.5)](https://github.com/jvitkauskas/m-bootloader/blob/main/docs/SPEC.md).
  - [`m-apps`](https://github.com/jvitkauskas/m-apps) — RAM apps and SD launcher (`picker`, `usbdisk`, `slots`, `mp3`, `wifi`, `unbrick`).
  - [`M-Flasher`](https://github.com/jvitkauskas/m-flasher) ([web page](https://jvitkauskas.github.io/m-apps/flasher/)) — flash backup/restore, bootloader installation, and `run-ram` test runner.
  - [`m-card`](https://github.com/jvitkauskas/m-card) — companion FPC interposer microSD board design for the FM-1.
- **Additional community & tooling references:**
  - [The Firmware Hub — FM-1 Rescue Tools](https://thefirmwarehub.com/tools/rescue/)
  - [InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) — HTML assembly BOM generator invoked by `tools/kicad2ibom.py`.
  - Component datasheets and footprint/layout references are cataloged in [`reference/links.md`](reference/links.md).
