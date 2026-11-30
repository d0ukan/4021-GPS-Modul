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
]

CONTENTS = [  # (page, sheet name, content)
    ("1", "Cover", "Logo, project name, code / revision / variant, designer, PCB 3D render (angled), revision history"),
    ("2", "Contents", "This sheet list, board description, general notes, assembly variants"),
    ("3", "TOP LEVEL", "Block diagram: one sheet symbol per block, interface nets, power flow, power tree"),
    ("4", "Power", "Fuse F1/FC1, reverse diode D1, TVS D2, LMR51420 1.1 MHz buck U1 -> +3V3, power LED D4"),
    ("5", "RS232 & Modules", "SP3232E U2 (2 ch), GPS socket J4, ESP32-C3 sockets J2/J3, data LEDs D5/D6"),
    ("6", "Connector & Test", "J1 DA-15 radio, J5 RS232 port 2, CHASSIS_GND + R6 bond, H1-H4, test pads, M1/M2"),
]


def cover(cv, tb, repo, here):
    g = cv.extra
    # logo box 40 x 25 mm at 5,5
    img, _ = mimage(os.path.join(here, "DOU-02-Logo.png"), X0 + 5 + 20, Y0 + 5 + 12.5, 40, 25)
    g.append(img)
    g.append(mtext(tb["title"], CX, Y0 + 45, 8, bold=True, h="center", v="center"))
    g.append(mtext("%s   Rev %s   Variant Full / A / B" % (tb["comments"][0], tb["rev"]), CX, Y0 + 57, 4,
                   h="center", v="center"))
    g.append(mtext("%s   |   %s" % (tb["comments"][2], tb["date"]), CX, Y0 + 65, 3, h="center", v="center"))
    # 3D render box 160 x 73 mm, centred, y 75..148 (HW-026: clear of the 10-row revision table)
    bx1, by1, bx2, by2 = CX - 80, Y0 + 75, CX + 80, Y0 + 148
    g.append(mrect(bx1, by1, bx2, by2))
    render = os.path.join(repo, "Review", "R01", "ASELGATE_4021-R01_PCB-3D-cover.png")
    img, (iw, ih) = mimage(render, CX, (by1 + by2) / 2, 156, 69)
    g.append(img)
    g.append(mtext("PCB 3D render, angled view\n(R01 layout, perspective)\nsource: Review/R01/\nASELGATE_4021-R01_PCB-3D-cover.png\n\n"
                   "Update after the PCB review PASS\nand on every revision (SCH-15).", bx2 + 3, by1, 1.27))
    # revision history table, bottom left (left of the 100 x 25 mm title block)
    cols = [X0 + 5, X0 + 15, X0 + 37, X0 + 52, X0 + 173]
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
        "ASELGATE_4021-R01 GPS Modul - AselGate APRS iGate carrier for the ASELSAN 4021 radio (DB15 option port).\n"
        "NEO-6M GPS NMEA -> radio RS232 RX; radio RS232 TX -> ESP32-C3 SuperMini (APRS iGate); RS232 port 2 on J5.\n"
        "\n"
        "GENERAL NOTES\n"
        "1. Hobby profile, cost first, JLCPCB PCBA, 2 layers, all parts top side.\n"
        "2. Fields: MPN, Manufacturer, LCSC, JLC_Type, Alt_MPN, Alt_LCSC, Alt_DropIn, Lifecycle, Stock, Checked, Datasheet.\n"
        "3. No programming header: ESP32-C3 programmed via its own USB-C (radio power off while USB in use).\n"
        "4. RF: module antennas only (GNSS patch, 2.4 GHz PCB antenna) - see PCB notes for keep-out.\n"
        "5. Net names (SCH-09): one name per net. Power rails are power symbols (VIN_RAW, VIN, +3V3, GND, CHASSIS_GND).\n"
        "   Inter-sheet signals use hierarchical ports, named on TOP LEVEL: RADIO_TX_232, RADIO_RX_232, RS232_TX2, RS232_RX2.\n"
        "6. No differential pairs on this board (SCH-13 not applicable).\n"
        "7. Unlabelled ground symbols = net GND.\n"
        "\n"
        "VARIANTS (same PCB, same PCBA BOM; modules user-supplied, DNP)\n"
        "Full  ASELGATE_4021-R01     : M1 ESP32-C3 + M2 NEO-6M fitted (GPS -> radio, radio -> iGate, RS232 port 2 on J5)\n"
        "A     ASELGATE_4021-AV-R01  : only M2 NEO-6M fitted (J2/J3 empty; port 2 idle at mark via R5)\n"
        "B     ASELGATE_4021-BV-R01  : only M1 ESP32-C3 fitted (J4 empty; R2 holds T1IN high; port 2 active)",
        X0 + 5, ty + rh * len(rows) + 8, 1.27))


# TOP LEVEL interface nets: (name, shape at the Connector & Test sheet, shape at the RS232 & Modules sheet, y grid)
LINKS = [("RADIO_RX_232", "input", "output", 60), ("RADIO_TX_232", "output", "input", 64),
         ("RS232_TX2", "input", "output", 68), ("RS232_RX2", "output", "input", 72)]


def top_level(s, cv, ct, pw, it, cn, root_uuid):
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
    extra.append(sheet_symbol(it, ITX, BY, 44, 40, root_uuid,
                              [(n, b, "L", y) for n, a, b, y in LINKS]))
    s.text("J1 DA-15 male (radio option port):\n pin 2 SW 13.2 V, 7 TX, 15 RX, 1 GND\nJ5 RS232 port 2 (TX, RX, GND)\n"
           "R6 0R GND-CHASSIS_GND bond, H1-H4\nTP1-TP3, TP5, TP6, TP8, TP9; M1/M2 BOM items", CNX + 1.5, BY + 2, 1.27)
    s.text("F1/FC1 500 mA fuse -> D1 SS34 -> VIN\nD2 SMAJ18A input TVS\nU1 LMR51420 1.1 MHz buck -> +3V3\n (<= 0.5 A; L1 3.3 uH, C3-C5 3x22 uF)\n"
           "D4 power LED", PWX + 1.5, BY + 2, 1.27)
    s.text("U2 SP3232E RS232 transceiver @ 3.3 V\n ch1: GPS TX -> radio RX,\n      radio TX -> ESP32 GPIO5\n"
           " ch2: ESP32 GPIO6/7 <-> J5 port 2\nJ4 GY-NEO6MV2 socket\nJ2/J3 ESP32-C3 SuperMini sockets\n"
           "D5 GPS / D6 RADIO data LEDs, TP4, TP7", ITX + 1.5, BY + 2, 1.27)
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
    nets = [("RADIO_TX_232", "J1-7 radio TX (RS232) -> U2 R1IN (ch1 RX), TP6"),
            ("RADIO_RX_232", "U2 T1OUT (ch1 TX) -> J1-15 radio RX (RS232), TP5"),
            ("RS232_TX2", "U2 T2OUT (ch2 TX) -> J5-1 port 2 TX out"),
            ("RS232_RX2", "J5-2 port 2 RX in -> U2 R2IN (ch2 RX)"),
            ("VIN_RAW", "power symbol: J1-2 SW 13.2 V -> F1/FC1 fuse"),
            ("VIN", "power symbol: after D1 -> U1 (VIN, EN), D2, C1/C15/C16/C2, TP1"),
            ("+3V3", "power symbol: U1 -> U2, J4, J2/J3, LEDs, TP2"),
            ("GND / CHASSIS_GND", "power symbols: common ground / J1 shell + H1-H4, bonded by R6 0R")]
    s.text("\n".join(n for n, d in nets), 12, 87, 1.27)
    s.text("\n".join(d for n, d in nets), 30, 87, 1.27)
    s.text(
        "POWER TREE (SCH-03)\n"
        "DB15-2 SW 13.2 V (11-15 V, radio limit 1 A) -> F1/FC1 500 mA -> D1 SS34 -> VIN (10.6-14.6 V), D2 SMAJ18A TVS\n"
        "VIN -> U1 LMR51420YDDCR (2 A rated, 1.1 MHz), L1 3.3 uH, Cout 3x22 uF -> +3V3 3.267 V nominal, ripple < 10 mVpp,\n"
        "       worst-case DC 3.166..3.404 V within REQ-02 +-5 %; internal 4 ms soft start, no sequencing needed\n"
        "+3V3 loads: ESP32-C3 SuperMini <= 350 mA peak (Wi-Fi TX), NEO-6M module ~50 mA (via module LDO),\n"
        "            SP3232E ~1 mA + RS232 loads 2 x ~1.5 mA (radio + port 2), LEDs 3 x 0.6 mA -> ~0.41 A peak, ~0.15 A avg\n"
        "Margin: regulator 2 A, L1 Isat 6 A vs ~1.0 A peak incl. ripple. Input ~0.19 A peak at 11 V (eta >= 80 %).",
        12, 104, 1.27)
    return extra
