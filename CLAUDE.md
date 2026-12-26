# CLAUDE.md — FM-1 MicroSD Reader Module

Context for Claude Code sessions working on this repo. Read README.md first for the circuit overview.
Owner: W. Chen (Wayne). Write replies in Traditional Chinese; keep technical terms, part numbers and proper nouns in English.

## What this is
A 32.5 × 20 mm, 2-layer microSD board that mods the M-VAVE FM-1 synth (JieLi AC7911B / AC791N).
It sits inside the FM-1 case and is hand-wired to the mainboard, sharing the LCD SPI1 bus:
PC9 SCK, PC10 MOSI, PC8 LCD D/C used as MISO, PC7 LCD /CS (inverted by Q1 to make SD /CS).

## Layout
- `hardware/` — KiCad 10 project. Libraries are project-local (`FM1_SD.*`) via `${KIPRJMOD}`.
- `fabrication/` — JLCPCB gerber zip, gerber + drill files, BOM. PCB only; assembly is hand-soldered.
- `docs/` — schematic PDF and PCB renders (regenerate after design changes).
- `reference/` — vendor files, socket drawings, reference images, `links.md`.
- `_archive/` — local-only, gitignored. Don't use or modify.

## Design decisions (settled — don't change without asking)
- Inverter: BSS138 (Q1), not a 74HC gate. MISO only gets a single 74LVC1G125 buffer (U1); no other buffers.
- Series resistors: R1 220 Ω (MISO), R2 510 Ω (SCK), R3 470 Ω (MOSI). Pull-ups: R5–R8 47 kΩ, R9 (SD /CS) 10 kΩ; R4 (LCD /CS pull-down) 47 kΩ.
- Socket: SOFNG TF-015 push-push (LCSC C113206), footprint `FM1_SD:TF015`. Card opening faces the long top edge (J3 at rot 270).
- J4: 6 plain THT solder pads, 2.54 mm, on the right short edge, no connector. Pin order:
  1 CS, 2 MOSI, 3 GND, 4 SCK, 5 3V3, 6 MISO (GND between MOSI and SCK on purpose).
- All parts on the top side, 0603 passives, all R/C in the same orientation and aligned in columns. No mounting holes.
- Signal integrity: SD signals fan out on B.Cu under the socket with a solid F.Cu GND pour above; SCK on its own row;
  C1/C2 right at card VDD; GND pours on both layers.

## Rules to keep
- Silkscreen (JLCPCB): text height ≥ 0.8 mm, stroke ≥ 0.15 mm, width 0.6 mm (narrow). Only the 3-line board-info block
  is intentionally 0.5 mm (3 known DRC text_height warnings). All silkscreen on the front; none on the back.
- After any copper change: refill zones, save, run DRC (target 0 errors), then re-export gerbers + drill and rebuild
  `fabrication/FM-1_SD_PCB_gerber.zip` (layers: F/B Cu, F/B Mask, F/B SilkS, Edge.Cuts, PTH + NPTH drill).
- Don't edit the .kicad_pcb while it is open in KiCad — KiCad will overwrite external edits on save.
- J4 wiring note in the schematic must list pad number + name (e.g. "J4-1 CS -> J12-3"), never a bare 1–6 list.

## Open items
- TF-015 pinout & footprint (`FM1_SD:TF015`) confirmed working on assembled Rev 1.0 hardware (8 MHz SPI, 0 CRC errors).
- 3D model is still the TFP09-2-12B STEP; replace with a TF-015 model if available.
- Considered: board-edge notch so J3 protrudes ~1.2 mm into the 1.5 mm case wall. Not done; needs case measurements.
- Your Cee push-push socket is not drop-in (locating posts offset ~0.45 mm); would need slotted holes.
- If PCBA is ever ordered: JLCPCB's TF-015 footprint origin differs — CPL for J3 must be X 109.053, Y −109.405, rot 180.

## Firmware side
SD boot needs a modified bootloader. M-Flasher (download mode via chip ROM) still works; back up the full flash first.
See `reference/links.md`.
