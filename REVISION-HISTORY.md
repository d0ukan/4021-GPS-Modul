# Revision history

At every revision change (REL-01/02), the Manager asks the user "what changed, and why?" and adds it here as bullet points. Write the new revision at the top. Variants are not revisions; they are kept in the "Variants" table of `Project-README.md`.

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
