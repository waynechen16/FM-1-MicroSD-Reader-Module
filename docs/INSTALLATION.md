# FM-1 SD Card Module — Enclosure Modification, Mounting & Wiring Guide

> [!WARNING]
> **DIY Mod — Proceed at Your Own Risk:** This installation involves fine-pitch (`0.5 mm`) micro-soldering and permanent cuts to the FM-1 enclosure. Always disconnect USB and unplug the internal 3.7 V Li-Po battery before starting. See the full disclaimer in [`README.md`](../README.md#overview).

This illustrated step-by-step guide covers the **mechanical enclosure modifications**, **1.0 mm foam-tape module mounting**, and **30 AWG slotted-hole wire routing** used to install the **FM-1 SD Card Module** cleanly inside the **M-VAVE FM-1** pocket synthesizer.

All 3D mechanical diagrams were rendered in Blender Cycles using the true-scale `FM-1 SD Card Module` (`32.5 × 20.0 mm`) 3D PCB model and accurate internal features of the FM-1 top and bottom shells.

---

## Tools & Materials

- **Flush cutters / small pliers:** Used to snip the top-shell front-edge notch and trim one protruding U-post inside the bottom shell (no decorative bezel or CNC machining required).
- **1.0 mm thick double-sided foam tape:** **1.0 mm thickness is recommended** — it simultaneously provides electrical insulation under the module and sets the exact Z-height so the microSD slot aligns naturally with the top-shell cutout.
- **6 × 30 AWG single-core hookup wire (`< 0.5 mm` OD):** Thin single-core wire passes easily through the mainboard's existing RF/EMI shield slotted hole and lies flat without getting pinched during reassembly.
- **Kapton / insulating tape:** Used to tack down the 30 AWG wire bundle flat against the mainboard (**do not use hot glue** on fine-pitch joints or near `J12`, as case pressure and thermal creep can stress pads and connectors).

---

## 1. Front Mainboard Tap Points & Slotted-Hole Routing

Solder the six **30 AWG (`< 0.5 mm` OD)** single-core wires to the front side of the FM-1 mainboard as marked below, then feed all six wires together through the existing **L-shaped RF / EMI Shield Can Slotted Hole** (located just left of the shield frame boundary) to the back side of the mainboard.

![FM-1 Front Mainboard Tap Points](images/front_tap_points_annotated.jpg)

| Module `J4` pad | Silkscreen | FM-1 front mainboard tap point | MCU / LCD signal |
|---|---|---|---|
| `J4-1` (square) | `CS` | **`J12` Pin 3** (white silkscreen dot marks Pin 1) | `PC7` (LCD `/CS`) |
| `J4-2` | `MOSI` | **`C106` upper pin** (non-GND side) | `PC10` (SPI MOSI) |
| `J4-3` | `GND` | **`U2` Pin 8** (bottom-right pin of `U2`) | System GND |
| `J4-4` | `SCK` | **`C105` lower pin** (non-GND side) | `PC9` (SPI SCK) |
| `J4-5` | `3V3` | **`U2` Pin 16** (top-left pin of `U2`, verify 3.3 V first) | +3.3 V supply |
| `J4-6` | `MISO` | **`C82` upper pin** (non-GND side) | `PC8` (LCD D/C) |

> **Routing & interference tip:** Passing the wire bundle through the existing interior PCB slot avoids wrapping wires around the outer board perimeter (preventing pinched wires when closing the case). Keep all six wires short (`~5–7 cm` total, including `GND`) and route them **away from the CPU and 24 MHz crystal** to prevent high-speed SPI interference on the display. Minimize bending/re-seating the fragile LCD FPC ribbon, and keep IPA away from the LCD seam when cleaning flux around `J12`.

---

## 2. Top Shell Modification (Front-Edge Cutout)

- **Built-in alignment landmark (no ruler needed):** With the bottom cover removed and the FM-1 mainboard back side facing you, look along the front inner wall of the top shell directly below the **white battery JST header (`电池`)**. There are **two vertical protruding inner ribs** (marked by the cyan arrows below).
- **Exact cutout width:** The clear span between those two protruding ribs matches the microSD socket width (**15 mm**).
- **How to cut:** **No bezel or trim frame is needed.** Use flush cutters / pliers to snip straight down along the inner edges of the two reference ribs, forming a clean **15 mm wide × 3.5 mm high** notch (highlighted in orange), then lightly deburr the edges.

| Top shell reference ribs & cutout location | Close-up of the 15 mm × 3.5 mm notch between ribs |
|---|---|
| ![Top shell front-edge cutout overview](images/mech_1_top_shell_notch.png) | ![Top shell reference ribs closeup](images/mech_1b_top_ribs_closeup.png) |

---

## 3. Bottom Shell Modification (Protruding U-Post Trim)

- Flip the bottom shell open (inside view showing the 6 screw bosses, round speaker with mounting ears on the right, and 3 rear audio/USB-C port saddles) and inspect the front mating edge (the edge that mates with the top-shell SD cutout):
  - Along this front edge sit **3 outer slotted snap-hooks** alternating with **4 inner U-shaped alignment posts** (plus 1 U-post on each short side wall).
- **Target post:** Locate the **U-shaped post immediately to the right of the center slotted snap-hook** (the 3rd inner U-post from the left, sitting upper-left of the round speaker).
- **Trim only the protruding upper section:** Using flush cutters, trim **only the upper U-shaped wall protruding above the shell rim** (highlighted in orange) flush with the rim height. Leave the lower base, all three outer snap-hooks, and every other U-post untouched.

| Bottom shell interior overview | Close-up of the trimmed protruding U-post section |
|---|---|
| ![Bottom shell trim overview](images/mech_2_bottom_shell_trim.png) | ![Bottom shell trim closeup](images/mech_2b_bottom_trim_closeup.png) |

---

## 4. Module Placement, 1.0 mm Foam Tape Mounting & Back-Side Wiring

### 4.1 Back-side wire routing to `J4`
1. Pull the six **30 AWG** wires emerging from the **central L-shaped RF / EMI Shield Can Slotted Hole** across the back of the FM-1 mainboard, routing cleanly around the white speaker header (`喇叭`).
2. Tack the bundle flat against the green PCB using Kapton or insulating tape.
3. Trim to length and solder each wire to its matching silkscreen pad on the left side of the SD module (`J4`, ordered from the front edge inward: `CS`, `MOSI`, `GND`, `SCK`, `3V3`, `MISO`).

### 4.2 Module positioning & 1.0 mm double-sided foam tape
1. **Position:** Mount the `FM-1 SD Card Module` on the flat back surface of the FM-1 mainboard **directly below the white battery header (`电池`)**, oriented with:
   - **`J3` (TF-015 microSD socket)** facing outward, centered squarely inside the **15 mm × 3.5 mm** top-shell notch between the two reference ribs.
   - **`J4` solder pads** on the left side.
   - **`C1` / `C2`** facing inward toward the battery header.
2. **1.0 mm double-sided foam tape:** Apply **1.0 mm thick double-sided foam tape** across the underside of the SD module PCB before pressing it onto the FM-1 mainboard. The 1.0 mm stack-up insulates the bottom of the module from mainboard vias/traces and elevates the TF-015 card slot to align cleanly with the 3.5 mm front notch for smooth push-push card insertion and ejection.

![Back-side assembly and 30 AWG wire routing](images/mech_3_module_mounting.png)

| Front-edge notch alignment & `J4` close-up | 1.0 mm foam tape vertical stack-up |
|---|---|
| ![Module alignment and J4 closeup](images/mech_4_mounting_closeup.png) | ![1.0 mm foam tape stack-up](images/mech_5_tape_stack.png) |

---

## 5. Pre-Closure Checklist

- [ ] Top shell front edge notched **15 mm wide × 3.5 mm high** cleanly between the two protruding reference ribs directly below the battery header.
- [ ] Bottom shell U-post immediately right of the center snap-hook has **only its protruding upper section** trimmed flush with the rim.
- [ ] SD module secured below the battery header with **1.0 mm double-sided foam tape**; microSD card inserts and ejects smoothly through the notch without rubbing.
- [ ] All 6 × 30 AWG (`< 0.5 mm` OD) wires are kept short (`~5–7 cm`), routed away from the CPU and 24 MHz crystal through the central **L-shaped RF / EMI Shield Can Slotted Hole**, and taped flat with **Kapton tape** (no hot glue).
- [ ] `J12` pins are completely free of charred or oily flux residue, and the LCD FPC ribbon is seated straight without excessive bending.
- [ ] Power-off multimeter continuity & polarity check passed: `3V3` ↔ `GND` is open and correct polarity is verified (`J4-5 = 3V3`, `J4-3 = GND`), and `CS`, `MOSI`, `SCK`, `MISO` are all open to `GND`.

---

Back to [README.md](../README.md) for [Hardware & BOM](../README.md#hardware), [Testing](../README.md#testing), and [Software (`m-bootloader` / `m-apps`)](../README.md#software).
