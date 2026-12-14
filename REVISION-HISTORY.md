# Revision history

At every revision change (REL-01/02), the Manager asks the user "what changed, and why?" and adds it here as bullet points. Write the new revision at the top. Variants are not revisions; they are kept in the "Variants" table of `Project-README.md`.

## ASELGATE_4021-R03 — 2026-12-14 (released)

**Approved by:** TA2DOU - Dogu (G1 2026-12-14)

**Changes**
- OLED removed (REQ-18): J8, M2 holes, I2C pull-ups and nets gone; ESP32 GPIO0/GPIO1 unused.
- Default / release variant is Full-assembled (REQ-19/20): ESP32-C3-MINI-1 and ATGM336H assembled, SuperMini and GY-NEO6MV2 sockets also fitted by JLC.
- Removable isolation per block (REQ-21): R25-R31 (ESP32), FB1 ferrite + R32/R33 (GPS); remove them to use a plug-in module.
- "yATÖLYE" on the silkscreen and in the schematic title blocks (REQ-22).
- 5x20 glass fuse holder replaced by a 1206 resettable PTC, 0.5 A hold / 1 A trip / 30 V (REQ-23).
- Board shrunk to 84.75 x 57.10 mm (was 84.75 x 75.50), LEDs moved to the bottom-left edge (REQ-24); test pads reduced to VIN/3V3/GND/TX0/RX0 (REQ-25).
- USB-C shell moved to CHASSIS_GND, chassis ring continuous under the USB-C with open mask; R6 stays the only GND-chassis bond.
- GPS antenna (Taoglas AA.162.301111) and pigtail (Taoglas CAB.011) added to the BOM as user-supplied lines.
- PnP: through-hole connectors J1-J5 placed at the pad-pattern centre.

**Reason**
- Fully assembled board as the default, smaller board, simpler resettable input protection; modules still usable.

**Affected boards / files**
- Hardware/ (schematic, PCB, footprints, tools), Manufacturing/R03, Project-README REQ-18..25.

**Known errors of the previous revision (errata)**
- R02 not built/tested; R02 PnP placed through-hole parts at pin 1 (fixed in R03 outputs).

## ASELGATE_4021-R02 — 2026-11-30 (in design)

**Approved by:** TA2DOU - Dogu (start of R02 without waiting for R01 tests)

**Changes**
- Optional assembled (JLC SMD) alternatives next to the plug-in modules, one or the other fitted per variant (other DNP):
  - ESP32: ESP32-C3-MINI-1-N4 (C2838502) as alternative to the ESP32-C3 SuperMini sockets; native USB-C with ESD, BOOT/RESET buttons; USB 5 V may also power the board (safe OR-ing with the radio supply).
  - GPS: ATGM336H-5N (C5117921, LCC-18; L76K / MAX-M10S as footprint alternates to verify) as alternative to the GY-NEO6MV2 socket; u.FL connector with active-antenna supply (current-limited/short-protected); passive antennas also usable; no backup supply.
- Preferred placement: assembled parts inside the module outlines / between the header rows (footprint overlap, never both fitted), if clearances allow; otherwise beside, board grows only as needed.
- Release outputs for the "Full module" variant (both plug-in modules); other variants supported by the board, outputs later on request.

**Reason**
- Let the user choose plug-in modules or a fully assembled board on one PCB; remove dependence on local module stock.

**Affected boards / files**
- Hardware/ (schematic, PCB, footprints), BOM/PnP, Project-README REQ-12..

**Known errors of the previous revision (errata)**
- None found yet (R01 not built/tested).

<!--
## <prefix> — YYYY-MM-DD

**Approved by:** <name>

**Changes**
- ...

**Reason**
- ...

**Affected boards / files**
- ...

**Known errors of the previous revision (errata)**
- ...
-->
