# FM-1 SD Card Module

A small microSD card add-on board for the **M-VAVE FM-1** pocket FM synthesizer (JieLi AC791N / AC7911B).
It is mounted inside the FM-1 case and hand-wired to tap points on the FM-1 mainboard, sharing the
existing LCD SPI bus so the unit can run apps and load firmware slots from a microSD card via
[`m-bootloader`](https://github.com/jvitkauskas/m-bootloader) and [`m-apps`](https://github.com/jvitkauskas/m-apps).

- **Designer:** W. Chen
- **Revision:** 1.0 (2026.11, R9 updated to 10 kΩ in 2026.12)
- **Status:** **Hardware verified on M-VAVE FM-1** (8 MHz SPI, 15 MB read/write with 0 CRC errors, 400–600 KB/s USB disk, stock LCD & `m-bootloader` SD boot verified)
- **Tool:** KiCad 10

![FM-1 SD Card Module 3D Render (Hero)](docs/images/pcb_3d_hero.png)

| microSD slot view | Top-down view |
|---|---|
| ![microSD slot 3D render](docs/images/pcb_3d_slot.png) | ![Top-down 3D render](docs/images/pcb_3d_top.png) |

## How it works

The SD card borrows the LCD's SPI1 bus:

| FM-1 signal | Used as | Notes |
|---|---|---|
| PC9 (LCD SCK) | SD CLK | 510 Ω series resistor (R2) |
| PC10 (LCD MOSI) | SD CMD / DI | 470 Ω series resistor (R3) |
| PC8 (LCD D/C) | SD DAT0 / DO (MISO) | through 74LVC1G125 tri-state buffer (U1) + 220 Ω (R1) |
| PC7 (LCD /CS) | SD CS (inverted) | BSS138 inverter (Q1): LCD deselected = SD selected |

- U1 drives the shared D/C line only while the card is selected, and releases it (Hi-Z) while the LCD is active.
- DAT1, DAT2, DO and DI have 47 kΩ pull-ups (R5–R8), SD /CS has a 10 kΩ pull-up (R9) for faster rise time when releasing the bus, and R4 (47 kΩ) pulls LCD /CS low by default so the module stays isolated at power-on reset.
- Signal integrity: signals fan out on B.Cu under the socket, with an unbroken F.Cu GND pour above them as the reference plane. SCK runs on its own row. J4 places GND between MOSI and SCK. The card decoupling caps (C1/C2) sit right at the card VDD pin.

## Board

- 32.5 × 20 mm, 2 layers, 1.6 mm, all parts on the top side, 0603 passives
- microSD socket: **SOFNG TF-015** push-push (LCSC `C113206`); the card opening faces the long top edge
- J4: 6 × 2.54 mm through-hole solder pads for wires to the FM-1 (no connector)

## Wiring guide (J4 to FM-1 mainboard)

Hold the module component-side up with the microSD slot facing the top edge. The six `J4` pads run top-to-bottom along the right edge. **Always match the silkscreen labels, not a bare list order:**

![FM-1 Front Mainboard Tap Points](docs/images/front_tap_points_annotated.jpg)

| J4 pad (top → bottom) | Silkscreen | FM-1 mainboard tap point | MCU / LCD signal | Continuity check |
|---|---|---|---|---|
| 1 (square) | `CS` | **J12-3** (3rd pin from right) | PC7 (LCD `/CS`) | Beeps to J12 pin 3, open to GND |
| 2 | `MOSI` | **C106** upper pin (outer pad) | PC10 (LCD MOSI) | Beeps to J12 pin 5, open to GND |
| 3 | `GND` | **U2 pin 8** | GND | Beeps to mainboard GND |
| 4 | `SCK` | **C105** lower pin (outer pad) | PC9 (LCD CLK) | Beeps to J12 pin 4, open to GND |
| 5 | `3V3` | **U2 pin 16** (**measure first**) | +3.3 V | Must read **~3.3 V** powered on |
| 6 | `MISO` | **C82** upper pin (outer pad) | PC8 (LCD D/C) | Beeps to J12 pin 2, open to GND |

### Practical soldering notes

1. **Measure 3.3 V first:** With the FM-1 powered on, measure `U2 pin 16` against `U2 pin 8 (GND)`. It must read **~3.3 V**. If your board revision reads ~5 V there, tap 3.3 V from another point that has continuity to main MCU pin 28 (`IOVDD`). Power off and disconnect USB/battery before soldering.
2. **Identify J12 Pin 1:** `J12` is a 10-pin 0.5 mm pitch FPC connector. Look for the **solid white silkscreen dot** next to the Pin 1 end (opposite the `R73` 68 Ω backlight resistor / `C2` end). Confirm with a multimeter in continuity mode:
   - `J12-1` ↔ GND
   - `J12-2` ↔ `C82` outer pad
   - `J12-3` ↔ `PC7` (LCD `/CS`, tap target — sits right between Pin 2 and Pin 4)
   - `J12-4` ↔ `C105` outer pad
   - `J12-5` ↔ `C106` outer pad
3. **Verify "outer pad" on `C82`, `C105`, `C106`:** Each filter capacitor has one pad tied to GND and one pad on the LCD signal line. Always beep-test both ends before soldering — solder to the side that does **not** beep to GND and **does** beep to `J12-2 / 4 / 5`.
4. **Alternative tap for `J12-3`:** Because `J12` is 0.5 mm pitch, you may prefer tracing `J12-3` with a multimeter to an accessible via or open copper trace (gently scraping solder mask) instead of soldering directly to the FPC leg.
5. **Wire & strain relief:** Keep wires as short as possible (30 AWG or thin magnet wire for the first ~1 cm from delicate pads). Immediately tack wires down with **Kapton tape** to prevent lifting SMD pads, and insulate the back of the SD module before closing the enclosure.
6. **Power-off short check (mandatory):** Before applying power, check continuity on `J4`:
   - `3V3` ↔ `GND` must **not** short.
   - `CS`, `MOSI`, `SCK`, `MISO` must **not** beep to `GND`.

## Enclosure modification & mechanical mounting

See the full illustrated step-by-step guide in **[`docs/INSTALLATION.md`](docs/INSTALLATION.md)** for 3D mechanical diagrams covering:

1. **Top shell cutout:** Snip a **15 mm × 3.5 mm** front-edge notch (no bezel) using the two built-in protruding ribs directly below the battery header (`电池`) as left/right guides.
2. **Bottom shell trim:** Trim only the upper protruding section rising above the rim on the single inner U-post immediately right of the center snap-hook.
3. **Module mounting & wire routing:** Mount the module below the battery header using **1.0 mm double-sided foam tape** (for insulation and exact slot height alignment), routing all six **30 AWG (`< 0.5 mm` OD)** single-core wires through the central **L-shaped RF / EMI Shield Can Slotted Hole**.

![Back-side module mounting and 30 AWG slotted-hole wire routing](docs/images/mech_3_module_mounting.png)

## Testing & verification

### 1. Stock firmware sanity check (no firmware changes)

Because `R4` pulls `LCD /CS` low during reset and `U1` tri-states `MISO` whenever the LCD is selected, the mod is completely transparent to stock firmware:

1. Power on **without** an SD card → confirm normal boot, audio, keys, and clean LCD display.
2. Insert an SD card and power on → confirm normal boot, clean LCD display, and no abnormal heat on `U1`, `Q1`, or the card.

### 2. Format the microSD card (FAT32 + MBR)

`m-bootloader` and `m-apps`'s FAT32 driver (`kit/fat.c`) require **FAT32** on an **MBR (Master Boot Record)** partition table (Partition 1). **Do not use exFAT or GPT/GUID** (which causes `CARD IS NOT FAT32`). A 4–32 GB SDHC card is the easiest choice; 64 GB+ SDXC cards also work once explicitly formatted as MBR + FAT32.

On macOS (Terminal — replace `diskX` after checking `diskutil list external`):

```bash
diskutil eraseDisk FAT32 FM1CARD MBRFormat /dev/diskX
```

Or in **Disk Utility**: View → *Show All Devices* → select the physical SD card device → Erase → Format: **MS-DOS (FAT)**, Scheme: **Master Boot Record**.

### 3. Non-destructive hardware test from RAM (`usbdisk`, no flash writes)

You can verify card detection, SPI clock speed, and CRC-checked read/write stability **without modifying flash** by running `usbdisk.app` directly from RAM via [M-Flasher](https://github.com/jvitkauskas/m-flasher) (`0.9.2+`):

1. Clone and build [`m-apps`](https://github.com/jvitkauskas/m-apps) (needs the `pi32v2-llvm` toolchain).
2. Insert the formatted microSD card, connect FM-1 over USB-C, and run:

```bash
cd m-apps
make run APP=usbdisk BOARD=fm1 \
  TOOLCHAIN=/path/to/toolchain \
  M_FLASHER="sudo /Applications/M-Flasher.app/Contents/MacOS/M-Flasher" \
  RUN_FLAGS="--timeout 180"
```

3. When the FM-1 enters the `usbdisk` screen showing your card capacity, wait for the drive to mount on the computer (on macOS, unplugging and replugging USB-C for ~1 s triggers immediate re-enumeration if it does not appear automatically).
4. Copy test files onto the drive, then **Eject** the disk on the computer (or press **REC** on the FM-1). `make run` will automatically read the RAM log and print the probed SPI speed and error count.

#### Verified Rev 1.0 test log

Tested on an M-VAVE FM-1 with this Rev 1.0 board (`R9 = 10 kΩ`, `R1 = 220 Ω`, `R2 = 510 Ω`, `R3 = 470 Ω`) and a 32 GB microSDHC card:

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

- **Result:** Clean lock at **8 MHz SPI**, **~15 MB total read/write with 0 CRC errors**, sustained **400–600 KB/s** USB Mass Storage throughput.

### 4. SD card boot menu (`m-bootloader`)

1. **Back up your full flash first** using M-Flasher.
2. Install [`m-bootloader`](https://github.com/jvitkauskas/m-bootloader) (v2.2+, bundled in M-Flasher).
3. Build or copy `/MBOOT/` (`MENU.BIN`, `LAUNCH.BIN`, `APPS/...`) from `m-apps` to the root of the FAT32 card.
4. Hold **PLAY** while switching on the FM-1. When the bootloader detects the mod and a valid FAT32 card, **`SD CARD`** automatically appears at the top of the recovery menu — press **PLAY** to launch the graphical app picker (`SLOTS`, `USBDISK`, `MP3`, `WIFI`, `UNBRICK`, etc.).

## Repository layout

```text
hardware/      KiCad 10 project (schematic, PCB, project libraries FM1_SD.*)
fabrication/   JLCPCB Gerber zip, Gerber + drill files, BOM CSV
docs/          Schematic PDF, interactive HTML BOM, 3D PCB renders, and mechanical installation guide (INSTALLATION.md)
tools/         kicad2ibom.py (regenerates docs/FM-1_SD_ibom.html without pcbnew)
reference/     Source material: vendor footprints/STEP, socket drawings, reference images, links
```

Open `hardware/FM-1 SD card module.kicad_pro` in KiCad. The project libraries are referenced via
`${KIPRJMOD}`, so no global library setup is needed.

## Fabrication

- **PCB:** Upload `fabrication/FM-1_SD_PCB_gerber.zip` to JLCPCB (2 layers, 1.6 mm, ENIG recommended, avoid white solder mask). Changing `R9` from 47 kΩ to 10 kΩ is a BOM-only change (same 0603 footprint); the existing Gerbers require no regeneration.
- **Assembly:** Hand-soldered; see `fabrication/FM-1_SD_BOM.csv`, or open [`docs/FM-1_SD_ibom.html`](docs/FM-1_SD_ibom.html) in a browser (interactive BOM: click a row to highlight pads and check off placed parts).
  Regenerate with `tools/kicad2ibom.py` (needs `pip install InteractiveHtmlBom jsonschema`; no KiCad/pcbnew required).

## BOM

| Ref | Qty | Value | Package | Part | LCSC |
|---|---|---|---|---|---|
| J3 | 1 | microSD socket, push-push | SMD | SOFNG TF-015 | C113206 |
| U1 | 1 | 74LVC1G125 | SOT-23-5 | UMW SN74LVC1G125DBVR | C7394017 |
| Q1 | 1 | BSS138 | SOT-23 | CJ BSS138 | C78284 |
| R4–R8 | 5 | 47 kΩ 1% | 0603 | UNI-ROYAL 0603WAF4702T5E | C25819 |
| R9 | 1 | 10 kΩ 1% | 0603 | UNI-ROYAL 0603WAF1002T5E | C25804 |
| R1 | 1 | 220 Ω 1% | 0603 | UNI-ROYAL 0603WAF2200T5E | C22962 |
| R3 | 1 | 470 Ω 1% | 0603 | UNI-ROYAL 0603WAF4700T5E | C23179 |
| R2 | 1 | 510 Ω 1% | 0603 | UNI-ROYAL 0603WAF5100T5E | C23193 |
| C1 | 1 | 10 µF 10 V X5R | 0603 | Samsung CL10A106KP8NNNC | C19702 |
| C2, C3 | 2 | 100 nF 50 V X7R | 0603 | YAGEO CC0603KRX7R9BB104 | C14663 |

## Known notes

- **TF-015 footprint verified:** `FM1_SD:TF015` (adapted from TFP09-2-12B to match the SOFNG TF-015 / EasyEDA `C113206` land pattern) has been soldered and verified working on Rev 1.0 hardware.
- The 3D model in the project is still the TFP09-2-12B STEP (visual only).
- TF-015 is 2.0 mm tall; size any case slot accordingly.
- The three small board-info text lines on `F.SilkS` are 0.5 mm high, below JLCPCB's 0.8 mm minimum (3 known DRC `text_height` warnings; cosmetic only).

## Sources & Credits

This hardware module builds directly on the open-source M-VAVE FM-1 community ecosystem:

- **Original FM-1 SD-card mod concept & prototype wiring:** [r/MVaveFM1 — *Loading firmware from SD card*](https://www.reddit.com/r/MVaveFM1/comments/1xhiryu/loading_firmware_from_sd_card/) (shared LCD SPI1 bus architecture, mainboard tap points `U2 / J12-3 / C82 / C105 / C106`, and series resistor values).
- **Bootloader, apps, flasher & hardware specification** by **Julius Vitkauskas (`jvitkauskas`)** (MIT License):
  - [`m-bootloader`](https://github.com/jvitkauskas/m-bootloader) — open-source bootloader with native SD card menu support and [hardware/bus specification (`docs/SPEC.md` §11.5)](https://github.com/jvitkauskas/m-bootloader/blob/main/docs/SPEC.md).
  - [`m-apps`](https://github.com/jvitkauskas/m-apps) — RAM apps and SD launcher (`picker`, `usbdisk`, `slots`, `mp3`, `wifi`, `unbrick`) used for testing and daily use.
  - [`M-Flasher`](https://github.com/jvitkauskas/m-flasher) ([web page](https://jvitkauskas.github.io/m-apps/flasher/)) — flash backup/restore, bootloader installation, and `run-ram` test runner.
  - [`m-card`](https://github.com/jvitkauskas/m-card) — companion FPC interposer microSD board design for the FM-1.
- **Additional community & tooling references:**
  - [The Firmware Hub — FM-1 Rescue Tools](https://thefirmwarehub.com/tools/rescue/)
  - [InteractiveHtmlBom](https://github.com/openscopeproject/InteractiveHtmlBom) — HTML assembly BOM generator invoked by `tools/kicad2ibom.py`.
  - Component datasheets and footprint/layout references are cataloged in [`reference/links.md`](reference/links.md).
