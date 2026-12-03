# FM-1 SD Card Module

A small microSD card add-on board for the **M-VAVE FM-1** pocket FM synthesizer (JieLi AC791N / AC7911B).
It is mounted inside the FM-1 case and hand-wired to tap points on the FM-1 mainboard, sharing the
existing LCD SPI bus so the unit can load firmware from an SD card.

- Designer: W. Chen
- Revision: 1.0 (2026.11)
- Tool: KiCad 10

![PCB top](docs/images/pcb_top.png)

## How it works

The SD card borrows the LCD's SPI1 bus:

| FM-1 signal | Used as | Notes |
|---|---|---|
| PC9 (LCD SCK) | SD CLK | 510 Ω series resistor (R2) |
| PC10 (LCD MOSI) | SD CMD / DI | 470 Ω series resistor (R3) |
| PC8 (LCD D/C) | SD DAT0 / DO (MISO) | through 74LVC1G125 tri-state buffer (U1) + 220 Ω (R1) |
| PC7 (LCD /CS) | SD CS (inverted) | BSS138 inverter (Q1): LCD deselected = SD selected |

- U1 drives the shared D/C line only while the card is selected, and releases it otherwise.
- DAT1, DAT2, DO, DI and CS have 47 kΩ pull-ups (R5–R9); R4 pulls LCD /CS low by default.
- Signal integrity: signals fan out on B.Cu under the socket, with an unbroken F.Cu GND pour above them as the reference plane. SCK runs on its own row. J4 places GND between MOSI and SCK. The card decoupling caps (C1/C2) sit at the card VDD pin.

## Board

- 32.5 × 20 mm, 2 layers, 1.6 mm, all parts on the top side, 0603 passives
- microSD socket: **SOFNG TF-015** push-push (LCSC C113206); the card opening faces the long top edge
- J4: 6 × 2.54 mm through-hole solder pads for wires to the FM-1 (no connector)

## J4 wiring (match the silkscreen names)

| J4 pad | Silkscreen | Wire to FM-1 mainboard |
|---|---|---|
| 1 (square) | CS | J12-3 (PC7 LCD /CS) |
| 2 | MOSI | C106 outer pad (PC10 MOSI) |
| 3 | GND | U2 pin 8 (GND) |
| 4 | SCK | C105 outer pad (PC9 SCK) |
| 5 | 3V3 | U2 pin 16 (3V3, **measure first**) |
| 6 | MISO | C82 outer pad (PC8 LCD D/C) |

Keep wires short, 30 AWG. Before power-on, check that J4 3V3 and GND are not shorted.

## Repository layout

```
hardware/      KiCad project (schematic, PCB, project libraries FM1_SD.*)
fabrication/   JLCPCB Gerber zip, Gerber + drill files, BOM
docs/          Schematic PDF, PCB renders
reference/     Source material: vendor footprints/STEP, socket drawings, reference images, links
```

Open `hardware/FM-1 SD card module.kicad_pro` in KiCad. The project libraries are referenced via
`${KIPRJMOD}`, so no global library setup is needed.

## Fabrication

- PCB: upload `fabrication/FM-1_SD_PCB_gerber.zip` to JLCPCB (2 layers, 1.6 mm, ENIG recommended, avoid white solder mask).
- Assembly: hand-soldered; see `fabrication/FM-1_SD_BOM.csv`, or open `docs/FM-1_SD_ibom.html` (interactive BOM: click a row to see where the parts go, tick them off as you place them).
  Regenerate with `tools/kicad2ibom.py` (needs `pip install InteractiveHtmlBom jsonschema`; no KiCad/pcbnew required).

## BOM

| Ref | Qty | Value | Package | Part | LCSC |
|---|---|---|---|---|---|
| J3 | 1 | microSD socket, push-push | SMD | SOFNG TF-015 | C113206 |
| U1 | 1 | 74LVC1G125 | SOT-23-5 | UMW SN74LVC1G125DBVR | C7394017 |
| Q1 | 1 | BSS138 | SOT-23 | CJ BSS138 | C78284 |
| R4–R9 | 6 | 47 kΩ 1% | 0603 | UNI-ROYAL 0603WAF4702T5E | C25819 |
| R1 | 1 | 220 Ω 1% | 0603 | UNI-ROYAL 0603WAF2200T5E | C22962 |
| R3 | 1 | 470 Ω 1% | 0603 | UNI-ROYAL 0603WAF4700T5E | C23179 |
| R2 | 1 | 510 Ω 1% | 0603 | UNI-ROYAL 0603WAF5100T5E | C23193 |
| C1 | 1 | 10 µF 10 V X5R | 0603 | Samsung CL10A106KP8NNNC | C19702 |
| C2, C3 | 2 | 100 nF 50 V X7R | 0603 | YAGEO CC0603KRX7R9BB104 | C14663 |

## Known notes

- The PCB footprint `FM1_SD:TF015` was adapted from the TFP09-2-12B footprint to match the TF-015 land pattern (EasyEDA C113206). Confirm the TF-015 pinout (pin 1 = DAT2 … pin 9 = CD) against its datasheet before soldering.
- The 3D model in the project is still the TFP09-2-12B STEP (visual only).
- TF-015 is 2.0 mm tall; size the case slot for it.
- The three small board-info text lines are 0.5 mm high, below JLCPCB's 0.8 mm minimum (DRC warns; cosmetic only).
- Firmware side: SD boot requires a modified bootloader; see `reference/links.md`. Back up the full flash with M-Flasher first.

## Credits

Based on the SD-card firmware-loading prototype shared on r/MVaveFM1 (see `reference/links.md`).
