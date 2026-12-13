"""Cover, Contents and TOP LEVEL sheets for ASELGATE_4021-R01 (HW-021, template v1.64, SCH-14/SCH-15).

Positions follow Hardware-Library/sheet-templates/README.md "Cover, Contents and TOP LEVEL": A4 landscape, drawing
area 277 x 190 mm inside the 10 mm border (origin X0, Y0 below). Free graphics are in mm; wires, labels and sheet
symbols on TOP LEVEL are in 1.27 mm grid units like the block sheets.
"""
import os
from schgen import sheet_symbol, mtext, mline, mrect, mimage

X0, Y0, AW, AH = 10.0, 10.0, 277.0, 190.0      # drawing area inside the border
CX = X0 + AW / 2                               # horizontal centre of the drawing area

REV_HISTORY = [  # (rev, date, task, change) - newest last
    ("R01", "2026-11-30", "HW-001", "First schematic, G0 REQ-1"),
    ("R01", "2026-11-30", "user", "D2 input TVS fitted; U1 alternate TI LM2596SX-3.3"),
    ("R01", "2026-11-30", "HW-004", "G0 REQ-2 rework: REQ-11 port 2 (J5, R5), L1 100uH + C3/C4 ripple fix, C15, C13/C14, FC1, F1"),
    ("R01", "2026-11-30", "HW-007", "G0.5 PCB-1: code ASELGATE_4021, CHASSIS_GND (J1 SH, H1-H4) + R6 0R bond, title block + logo"),
    ("R01", "2026-11-30", "HW-010", "J1/F1/J2-J4 footprints from drawings, F1 -> EATS BLX-A, v1.57 title block"),
    ("R01", "2026-11-30", "HW-021", "v1.64 sheet order: Cover, Contents, TOP LEVEL (hier. ports), PCB 3D render; no electrical change"),
    ("R01", "2026-11-30", "HW-025", "LAY-06 test groups: GND probe pads TP8 (UART) and TP9 (radio) added on GND"),
    ("R01", "2026-11-30", "HW-027", "G0 REQ-3: buck U1 LMR51420 1.1 MHz (L1 3.3uH, C3-C5 22uF, C16, C17, R7/R8); D3 removed"),
    ("R01", "2026-11-30", "HW-026", "PCB shrink re-layout, buck routed; note 7 C11/C13, U1 alt text, U1 lib fp TSOT-23-6"),
    ("R02", "2026-11-30", "HW-045", "Assembled options: ESP32-C3-MINI-1 + USB-C/LDO (p.7, p.4), ATGM336H + u.FL (p.8); variants"),
    ("R02", "2026-11-30", "HW-048", "REQ-16 GPS via ESP32 (GPIO4/3/10, R20 bypass), review fixes, project ASELGATE_4021"),
    ("R02", "2026-12-01", "HW-052", "REQ-17 OLED (p.9): J8 socket + M2 holes, M4, I2C GPIO0/1, R23/R24, C28/C29; M3/W1"),
    ("R02", "2026-12-09", "HW-068", "R20/R21 value 0R (DNP by variant/DNP flags); cover: table fit, R02 3D render"),
    ("R03", "2026-12-13", "HW-073", "REQ-18 OLED removed (p.9); REQ-19 default Full-assembled; REQ-21 R25-R33, FB1 isolation"),
    ("R03", "2026-12-13", "HW-074", "REQ-20: sockets J2/J3/J4 fitted (JLC) in the default Full-assembled variant"),
    ("R03", "2026-12-13", "HW-079", "PCB 84.75 x 64.00 mm routed (OLED area removed); cover: R03 3D render"),
    ("R03", "2026-12-13", "HW-080", "yAT\u00d6LYE (REQ-22) in the schematic title blocks and on the cover"),
    ("R03", "2026-12-13", "HW-083", "PCB silk only: R13 / R14 / D7 refs, REMOVE FOR MODULE labels; copper unchanged"),
    ("R03", "2026-12-14", "HW-086", "REQ-23 F1 = 1206 PTC 0.5 A (FC1 / 5x20 holder removed); REQ-25 TP4-TP9, TP12 removed"),
    ("R03", "2026-12-14", "HW-087", "PCB 84.75 x 57.10 mm routed (REQ-24 shrink, F1 PTC, TP / LED rows); cover: R03 3D render"),
]

CONTENTS = [  # (page, sheet name, content)
    ("1", "Cover", "Logo, project name, code / revision / variant, designer, PCB 3D render (angled), revision history"),
    ("2", "Contents", "This sheet list, board description, general notes, assembly variants"),
    ("3", "TOP LEVEL", "Block diagram: one sheet symbol per block, interface nets, power flow, power tree"),
    ("4", "Power", "F1 PTC, D1, TVS D2, LMR51420 buck U1 -> +3V3, LED D4; USB D7/D8 + LDO U5"),
    ("5", "RS232 & Modules", "SP3232E U2 (2 ch), GPS socket J4, SuperMini J2/J3, LEDs D5/D6, R20 GPS bypass"),
    ("6", "Connector & Test", "J1 DA-15 radio, J5 RS232 port 2, CHASSIS_GND + R6 bond, H1-H4, test pads, M1/M2"),
    ("7", "ESP32 (assembled)", "U3 ESP32-C3-MINI-1, USB-C J6 + ESD U4, SW1/SW2; R03: R25-R31 isolation"),
    ("8", "GNSS (assembled)", "U6 ATGM336H-5N, antenna bias R19/L2, pi match, u.FL J7, M3/W1; R03: FB1, R32/R33 isolation"),
]


def cover(cv, tb, repo, here):
    g = cv.extra
    # logo box 40 x 25 mm at 5,5
    img, _ = mimage(os.path.join(here, "DOU-02-Logo.png"), X0 + 5 + 20, Y0 + 5 + 12.5, 40, 25)
    g.append(img)
    g.append(mtext(tb["title"], CX, Y0 + 45, 8, bold=True, h="center", v="center"))
    g.append(mtext("%s   Rev %s   Variant Full-assembled (+ 5 PCBA variants, p.2)" % (tb["comments"][0], tb["rev"]), CX, Y0 + 57, 4,
                   h="center", v="center"))
    g.append(mtext("%s   |   %s   |   %s" % (tb["comments"][2], tb["company"], tb["date"]), CX, Y0 + 65, 3, h="center", v="center"))
    g.append(mtext("R03: ESP32-C3-MINI-1 + USB-C and ATGM336H-5N + u.FL assembled; module footprints kept, "
                   "removable isolation parts per block (REQ-21)", CX, Y0 + 71, 2.2, h="center", v="center"))
    # 3D render box 160 x 60 mm, centred, y 85..145 (HW-068: 3 mm clear of the 13-row + header revision table)
    bx1, by1, bx2, by2 = CX - 80, Y0 + 75, CX + 80, Y0 + 112.5   # HW-073 / HW-079 / HW-083 / HW-086 / HW-087: -4 / -3.5 / -7 / -4.5 / -3.5 mm for table rows 15 / 16 / 17-18 / 19 / 20 (1 mm clear of the table)
    g.append(mrect(bx1, by1, bx2, by2))
    render = os.path.join(repo, "Review", "R03", "ASELGATE_4021-R03_PCB-3D-cover.png")       # HW-079
    img, (iw, ih) = mimage(render, CX, (by1 + by2) / 2, 156, by2 - by1 - 4)
    g.append(img)
    g.append(mtext("PCB 3D render, angled view\n(R03 layout, Full-assembled\nvariant, perspective)\nsource: Review/R03/\nASELGATE_4021-R03_PCB-3D-cover.png\n\n"
                   "Update after the PCB review PASS\nand on every revision (SCH-15).", bx2 + 3, by1, 1.27))
    # revision history table, bottom left. HW-068: right edge x 174 = 3 mm left of the KiCad default title block
    # (110 x 34 mm, left x 177, top y 166) and 13 mm left of hfa-title-block.kicad_wks (100 x 25 mm, x 187, y 175)
    cols = [X0 + 5, X0 + 13, X0 + 30, X0 + 43, X0 + 164]
    rh = 3.5
    ty = Y0 + AH - 3 - rh * (len(REV_HISTORY) + 1)
    rows = [("Rev", "Date", "Task", "Revision history - change")] + REV_HISTORY
    for r in range(len(rows) + 1):
        g.append(mline([(cols[0], ty + r * rh), (cols[-1], ty + r * rh)]))
    for c in cols:
        g.append(mline([(c, ty), (c, ty + rh * len(rows))]))
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            g.append(mtext(cell, cols[c] + 1, ty + r * rh + rh / 2, 1.27, bold=(r == 0), v="center"))
    return iw, ih


def contents(ct):
    g = ct.extra
    g.append(mtext("CONTENTS", X0 + 5, Y0 + 6, 2.5, bold=True))
    cols = [X0 + 5, X0 + 23, X0 + 73, X0 + AW - 5]
    rh, ty = 6.0, Y0 + 13
    rows = [("Sheet", "Sheet name", "Content")] + CONTENTS
    for r in range(len(rows) + 1):
        g.append(mline([(cols[0], ty + r * rh), (cols[-1], ty + r * rh)]))
    for c in cols:
        g.append(mline([(c, ty), (c, ty + rh * len(rows))]))
    for r, row in enumerate(rows):
        for c, cell in enumerate(row):
            g.append(mtext(cell, cols[c] + 1.5, ty + r * rh + rh / 2, 2.5, bold=(r == 0), v="center"))
    g.append(mtext(
        "BOARD\n"
        "ASELGATE_4021-R03 GPS Modul - AselGate APRS iGate carrier for the ASELSAN 4021 radio (DB15 option port).\n"
        "REQ-16: GPS NMEA -> ESP32-C3 GPIO4; ESP32 GPIO3 -> radio RS232 RX; radio RS232 TX -> ESP32 GPIO5 (APRS iGate);\n"
        "ESP32 GPIO10 -> GPS RX; RS232 port 2 on J5. R03 default: ESP32-C3-MINI-1 U3 + USB-C (p.7) and ATGM336H-5N U6 +\n"
        "u.FL (p.8) assembled; SuperMini (J2/J3) / GY-NEO6MV2 (J4) sockets fitted too (REQ-20). Without ESP32: R20 bypass.\n"
        "\n"
        "GENERAL NOTES\n"
        "1. Hobby profile, cost first, JLCPCB PCBA, 2 layers, all parts top side.\n"
        "2. Fields: MPN, Manufacturer, LCSC, JLC_Type, Alt_MPN, Alt_LCSC, Alt_DropIn, Lifecycle, Stock, Checked, Datasheet.\n"
        "3. Programming: assembled U3 via J6 USB-C (native USB, BOOT/RESET; USB and radio may be connected together,\n"
        "   OR-ed supply on p.4); a hand-fitted SuperMini via its own USB-C (radio power off while its USB is in use).\n"
        "4. RF: module antennas (GNSS patch, 2.4 GHz PCB antennas) + assembled GNSS 50 ohm line to u.FL J7 (RF-B).\n"
        "5. Net names (SCH-09): one name per net. Power rails are power symbols (VIN_RAW, VIN, +3V3, GND, CHASSIS_GND;\n"
        "   R03 local rails +3V3_ESP behind R25 and +3V3_GNSS behind FB1). Inter-sheet signals use hierarchical ports,\n"
        "   named on TOP LEVEL: RADIO_TX_232, RADIO_RX_232, RS232_TX2, RS232_RX2; ESP_RX, ESP_TX2, ESP_RX2, ESP_TX, GPS_TX,\n"
        "   GPS_RX keep RS232 & Modules sheet names (ports to p.7 / p.8). U3_IOx / U6_TXD / U6_RXD = local (isolated) side.\n"
        "6. One differential pair: USB_D+/- -> USB_ESD_D+/- -> ESP_D+/-, USB 2.0 FS, 90 ohm nominal, net class USB (p.7);\n"
        "   RF: GNSS_ANT / GNSS_RF_IN net class RF, 50 ohm GCPW (p.8).\n"
        "7. Unlabelled ground symbols = net GND.\n"
        "8. REMOVE FOR MODULE (REQ-21): U3 block R25-R31 (before plugging a SuperMini), U6 block FB1 R32 R33 (before\n"
        "   plugging a GY-NEO6MV2). Then the assembled part is unpowered and off every shared net.\n"
        "   Caution: a plugged SuperMini powered from its own USB is a second 3V3 source; U5 LDO (J6 USB-C) still feeds +3V3.\n"
        "\n"
        "PCBA VARIANTS (KiCad 10 design variants; default = Full-assembled = release target, REQ-19)\n"
        "Full-assembled (default): U3 + U6 blocks incl. isolation parts + sockets J2/J3/J4 assembled (REQ-20)\n"
        "FULL_MOD : sockets J2/J3/J4 fitted, user plugs M1 SuperMini / M2 GY-NEO6MV2; p.7/p.8 parts + D7/D8/C21/U5/C22 DNP\n"
        "ESP_ASM : U3 block + USB-C + LDO assembled, J2/J3 DNP; GPS module on the J4 socket (U6 block DNP)\n"
        "GPS_ASM : U6 block + u.FL assembled, J2/J3 fitted, J4 DNP; ESP32 SuperMini on the J2/J3 sockets (U3 block DNP)\n"
        "GPSONLY_MOD : GY-NEO6MV2 on J4, no ESP32 (J2/J3 DNP), R20 GPS -> radio bypass FITTED\n"
        "GPSONLY_ASM : U6 block assembled, no ESP32, J4 DNP, R20 FITTED. R20 is DNP in all variants with an ESP32.\n"
        "C25/C26 (RF pi shunts) and R21 (MAX-M10S VCC_IO) DNP in every variant. Never fit both options of one function.",
        X0 + 5, ty + rh * len(rows) + 8, 1.27))


# TOP LEVEL interface nets: (name, shape at the Connector & Test sheet, shape at the RS232 & Modules sheet, y grid)
LINKS = [("RADIO_RX_232", "input", "output", 60), ("RADIO_TX_232", "output", "input", 64),
         ("RS232_TX2", "input", "output", 68), ("RS232_RX2", "output", "input", 72)]


def top_level(s, cv, ct, pw, it, cn, root_uuid, es=None, gn=None):
    U = 1.27
    s.text("TOP LEVEL - BLOCK DIAGRAM (one sheet symbol per functional sheet)", 12, 15, 2, True)
    s.text("Solid wires = interface nets through sheet pins (hierarchical ports); the net name is the global label "
           "on the link.\nDashed arrows = power flow; rails connect through global power symbols on each sheet "
           "(SCH-10), not through ports.\nCover and Contents (top right) are documentation sheets without ports "
           "(pages 1 and 2).", 12, 19, 1.27)
    extra = [sheet_symbol(cv, 172, 14, 14, 5, root_uuid), sheet_symbol(ct, 190, 14, 14, 5, root_uuid)]
    # functional blocks, power flowing left to right: Connector & Test -> Power -> RS232 & Modules
    CNX, PWX, ITX, BY = 24, 92, 160, 36
    extra.append(sheet_symbol(cn, CNX, BY, 40, 40, root_uuid,
                              [(n, a, "R", y) for n, a, b, y in LINKS]))
    extra.append(sheet_symbol(pw, PWX, BY, 40, 20, root_uuid))
    # (name, shape on RS232 & Modules, shape on ESP32 (assembled), y on RS232 & Modules, y on ESP32 (assembled))
    R2L = [("ESP_RX", "output", "input", 46, 86), ("ESP_TX2", "input", "output", 48, 88),
           ("ESP_RX2", "output", "input", 50, 90), ("ESP_TX", "input", "output", 52, 92)]
    # REQ-16 (HW-048): GPS nets reach the RS232 & Modules sheet (J4, J2/J3), ESP32 (assembled) and GNSS (assembled)
    G3 = [("GPS_TX", "input", "input", "output", 56, 94, 110, 216), ("GPS_RX", "output", "output", "input", 58, 96, 112, 219)]
    # R03 (HW-073, REQ-18): OLED sheet and the I2C_SDA / I2C_SCL ports removed
    extra.append(sheet_symbol(it, ITX, BY, 44, 42, root_uuid,
                              [(n, b, "L", y) for n, a, b, y in LINKS] +
                              [(n, a, "R", y) for n, a, b, y, y2 in R2L] + [(n, a, "R", y) for n, a, b, c, y, ye, yg, x in G3]))
    # R02 (HW-045) assembled options: ports to the existing RS232 & Modules nets (names kept there, no root label)
    extra.append(sheet_symbol(es, ITX, 82, 44, 18, root_uuid,
                              [(n, b, "R", y2) for n, a, b, y, y2 in R2L] +
                              [(n, b, "R", ye) for n, a, b, c, y, ye, yg, x in G3]))
    extra.append(sheet_symbol(gn, ITX, 106, 44, 12, root_uuid, [(n, c, "R", yg) for n, a, b, c, y, ye, yg, x in G3]))
    for (n, a, b, y, y2), x in zip(R2L, (207, 209, 211, 213)):
        s.wire((ITX + 44, y), (x, y), (x, y2), (ITX + 44, y2))
    for n, a, b, c, y, ye, yg, x in G3:
        s.wire((ITX + 44, y), (x, y), (x, yg), (ITX + 44, yg))
        s.wire((ITX + 44, ye), (x, ye))
    s.text("U3 ESP32-C3-MINI-1, J6 USB-C + U4 ESD,\nSW1 RESET / SW2 BOOT, straps R9-R12,\nTP10/TP11 (USB LDO U5: Power)\nremovable: R25 3V3, R26-R31 signals",
           ITX + 1.5, 84, 1.27)
    s.text("U6 ATGM336H-5N, R19/L2 antenna bias,\nR18/C25/C26 pi, J7 u.FL, R21/R22\nremovable: FB1 VCC, R32/R33 TXD/RXD", ITX + 1.5, 108, 1.27)
    s.text("J1 DA-15 male (radio option port):\n pin 2 SW 13.2 V, 7 TX, 15 RX, 1 GND\nJ5 RS232 port 2 (TX, RX, GND)\n"
           "R6 0R GND-CHASSIS_GND bond, H1-H4\nTP1-TP3 (VIN, 3V3, GND); M1/M2 BOM items", CNX + 1.5, BY + 2, 1.27)
    s.text("F1 0.5 A PTC fuse -> D1 SS34 -> VIN\nD2 SMAJ18A input TVS\nU1 LMR51420 1.1 MHz buck -> +3V3\n (<= 0.5 A; L1 3.3 uH, C3-C5 3x22 uF)\n"
           "D4 power LED", PWX + 1.5, BY + 2, 1.27)
    s.text("U2 SP3232E RS232 transceiver @ 3.3 V\n ch1: ESP32 GPIO3 -> radio RX (GPS via\n      ESP32 GPIO4), radio TX -> GPIO5\n"
           " ch2: ESP32 GPIO6/7 <-> J5 port 2\nJ4 GY-NEO6MV2 socket\nJ2/J3 ESP32-C3 SuperMini sockets\n"
           "D5 GPS / D6 RADIO data LEDs", ITX + 1.5, BY + 2, 1.27)
    # signal links with the net name as a global label on a short stub (keeps the existing global net names)
    for n, a, b, y in LINKS:
        s.wire((CNX + 40, y), (ITX, y))
        s.wire((140, y), (140, y - 2))
        s.glabel(n, 140, y - 2, 0, "passive")
    # power flow arrows (graphics only)
    for x1, x2, name in ((CNX + 40, PWX, "VIN_RAW"), (PWX + 40, ITX, "+3V3")):
        y = 42 * U
        s.extra.append(mline([(x1 * U + 1, y), (x2 * U - 0.5, y)], dash=True))
        s.extra.append(mline([(x2 * U - 2.5, y - 1.2), (x2 * U - 0.5, y), (x2 * U - 2.5, y + 1.2)]))
        s.extra.append(mtext(name + " (power)", (x1 + x2) / 2 * U, y - 1, 1.27, h="center", v="bottom"))
    s.text("+3V3 and VIN also reach the test pads TP2 / TP1 on Connector & Test; GND is common to all sheets.",
           24, 79.5, 1.27)
    s.text("INTERFACE NETS (SCH-09: one name per net)", 12, 85, 1.27)
    nets = [("RADIO_TX_232", "J1-7 radio TX (RS232) -> U2 R1IN (ch1 RX)"),
            ("RADIO_RX_232", "U2 T1OUT (ch1 TX) -> J1-15 radio RX (RS232)"),
            ("RS232_TX2", "U2 T2OUT (ch2 TX) -> J5-1 port 2 TX out"),
            ("RS232_RX2", "J5-2 port 2 RX in -> U2 R2IN (ch2 RX)"),
            ("VIN_RAW", "power symbol: J1-2 SW 13.2 V -> F1 PTC fuse"),
            ("VIN", "power symbol: after D1 -> U1 (VIN, EN), D2, C1/C15/C16/C2, TP1"),
            ("+3V3", "power symbol: U1 (+ U5 USB LDO) -> U2, J4, J2/J3, R25 -> +3V3_ESP (U3), FB1 -> +3V3_GNSS (U6), LEDs, TP2"),
            ("VBUS", "power symbol (R02): J6 USB-C -> U4, D7 -> U5 LDO (assembled ESP32 option)"),
            ("ESP_RX/TX2/RX2", "U2 R1OUT / T2IN / R2OUT <-> SuperMini J3 or U3 GPIO5/6/7 via R28-R30 (one fitted)"),
            ("ESP_TX", "ESP32 GPIO3 (J2 IO3 / U3 via R26) -> U2 T1IN (ch1 TX), R2 pull-up (REQ-16)"),
            ("GPS_TX", "J4 pin 3 or U6 TXD via R32 -> ESP32 GPIO4 (J2 IO4 / U3 via R27), D5; R20 (DNP) -> T1IN"),
            ("GPS_RX", "ESP32 GPIO10 (J3 IO10 / U3 via R31) -> J4 pin 2 or U6 RXD via R33 (R22 pull-up on U6 side)"),
            ("GND / CHASSIS_GND", "power symbols: common ground / J1 shell + H1-H4, bonded by R6 0R")]
    s.text("\n".join(n for n, d in nets), 12, 87, 1.27)
    s.text("\n".join(d for n, d in nets), 30, 87, 1.27)
    s.text(
        "POWER TREE (SCH-03)\n"
        "DB15-2 SW 13.2 V (11-15 V, radio limit 1 A) -> F1 PTC 0.5 A -> D1 SS34 -> VIN (10.45-14.65 V), D2 SMAJ18A TVS\n"
        "VIN -> U1 LMR51420YDDCR (2 A rated, 1.1 MHz), L1 3.3 uH, Cout 3x22 uF -> +3V3 3.267 V nominal, ripple < 10 mVpp,\n"
        "       worst-case DC 3.166..3.404 V within REQ-02 +-5 %; internal 4 ms soft start, no sequencing needed\n"
        "+3V3 loads: ESP32-C3 (SuperMini or U3 MINI-1) <= 350 mA peak (Wi-Fi TX), GPS: NEO-6M module ~50 mA or U6\n"
        "            ATGM336H < 26 mA + active antenna <= 50 mA (limit; typ 10-20 mA), VCC 3.3 V +-10 %; SP3232E ~1 mA +\n"
        "            RS232 loads 2 x ~1.5 mA, LEDs 3 x 0.6 mA -> ~0.43 A peak, ~0.18 A avg (one ESP32 + one GPS)\n"
        "Margin: regulator 2 A, L1 Isat 6 A vs ~1.0 A peak incl. ripple. Input ~0.2 A peak at 11 V (eta >= 80 %).\n"
        "R02 USB: J6 VBUS 5 V (D8 TVS) -> D7 SS34 -> U5 AP2112K-3.3 (600 mA, ~0.3 A continuous thermal) -> +3V3,\n"
        "         source-only OR with U1 (Power notes 11-17).",
        12, 112, 1.27)
    return extra
