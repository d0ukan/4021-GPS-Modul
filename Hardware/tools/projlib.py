import copy
from sexp import *
from schgen import f, eff, LIBS, PROJECT


def prop(name, val, x=0, y=0, hide=False, justify=None):
    return ["property", q(name), q(val), ["at", f(x), f(y), "0"], eff(justify=justify, hide=hide)]


def header_sym(name, pinnames, desc, fp, ref="J"):
    n = len(pinnames)
    top = 2.54
    bot = -2.54 * n
    body = ["symbol", q(name + "_0_1"),
            ["rectangle", ["start", "-7.62", f(top)], ["end", "2.54", f(bot)],
             ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]]
    pins_ = ["symbol", q(name + "_1_1")]
    for i, pn in enumerate(pinnames):
        y = -2.54 * i
        pins_.append(["pin", "passive", "line", ["at", "5.08", f(y), "180"], ["length", "2.54"],
                      ["name", q(pn), eff()], ["number", q(str(i + 1)), eff()]])
    s = ["symbol", q(name), ["pin_names", ["offset", "1.016"]], ["exclude_from_sim", "no"],
         ["in_bom", "yes"], ["on_board", "yes"],
         prop("Reference", ref, -7.62, 3.81, justify="left"),
         prop("Value", name, -7.62, bot - 1.27, justify="left top"),
         prop("Footprint", fp, 0, 0, True), prop("Datasheet", "", 0, 0, True),
         prop("Description", desc, 0, 0, True), body, pins_, ["embedded_fonts", "no"]]
    return s


def module_sym(name="Module_UserSupplied", dsc="User-supplied plug-in module (BOM-only, DNP for PCBA)", ref="M"):
    body = ["symbol", q(name + "_0_1"),
            ["rectangle", ["start", "-7.62", "2.54"], ["end", "7.62", "-2.54"],
             ["stroke", ["width", "0.254"], ["type", "dash"]], ["fill", ["type", "none"]]]]
    return ["symbol", q(name), ["exclude_from_sim", "no"], ["in_bom", "yes"], ["on_board", "no"],
            prop("Reference", ref, -7.62, 3.81, justify="left"),
            prop("Value", name, 0, 0),
            prop("Footprint", "", 0, 0, True), prop("Datasheet", "", 0, 0, True),
            prop("Description", dsc, 0, 0, True),
            body, ["embedded_fonts", "no"]]


def vin_sym(nm="VIN", dsc="Power symbol creates a global label with name \"VIN\" (protected 11-15 V input rail)", base="VCC"):
    s = copy.deepcopy(getsym("power", base))
    s[1] = q(nm)
    out = []
    for e in s:
        if isinstance(e, list) and e[0] == "property" and unq(e[1]) == "Value":
            e = copy.deepcopy(e)
            e[2] = q(nm)
        if isinstance(e, list) and e[0] == "property" and unq(e[1]) == "Description":
            e = copy.deepcopy(e)
            e[2] = q(dsc)
        if isinstance(e, list) and e[0] == "symbol":
            e = copy.deepcopy(e)
            e[1] = q(unq(e[1]).replace(base, nm, 1))
        out.append(e)
    return out


def renamed_sym(lib, base, nm, dsc, ds, extra=None):
    """Copy of a KiCad library symbol under a new name (same pins/graphics), with new Description/Datasheet and
    optional property overrides (extra = {property name: value}, e.g. Footprint / ki_fp_filters)."""
    s = copy.deepcopy(getsym(lib, base))
    s[1] = q(nm)
    out = []
    new = {"Value": nm, "Description": dsc, "Datasheet": ds}
    new.update(extra or {})
    for e in s:
        if isinstance(e, list) and e[0] == "property" and unq(e[1]) in new:
            e = copy.deepcopy(e)
            e[2] = q(new[unq(e[1])])
        if isinstance(e, list) and e[0] == "symbol":
            e = copy.deepcopy(e)
            e[1] = q(unq(e[1]).replace(base, nm, 1))
        out.append(e)
    return out


def ic_sym(name, pins_, desc, fp, ds, ref="U", w=12.7, top=22.86, bot=-22.86):
    """Rectangle IC symbol (R02, HW-045). pins_ = [(num, name, etype, x, y, angle, hidden)] in library mm (y up);
    stacked GND pins share one position (first visible power_in, rest hidden passive) like the KiCad RF_Module
    ESP32-*-MINI-1 symbols."""
    body = ["symbol", q(name + "_0_1"),
            ["rectangle", ["start", f(-w), f(top)], ["end", f(w), f(bot)],
             ["stroke", ["width", "0.254"], ["type", "default"]], ["fill", ["type", "background"]]]]
    pl = ["symbol", q(name + "_1_1")]
    for num, pn, et, x, y, a, hid in pins_:
        p = ["pin", et, "line", ["at", f(x), f(y), str(a)], ["length", "2.54"]]
        if hid:
            p.append(["hide", "yes"])
        p += [["name", q(pn), eff()], ["number", q(str(num)), eff()]]
        pl.append(p)
    return ["symbol", q(name), ["pin_names", ["offset", "1.016"]], ["exclude_from_sim", "no"],
            ["in_bom", "yes"], ["on_board", "yes"],
            prop("Reference", ref, -w, top + 1.27, justify="left"),
            prop("Value", name, w, top + 1.27, justify="right"),
            prop("Footprint", fp, 0, 0, True), prop("Datasheet", ds, 0, 0, True),
            prop("Description", desc, 0, 0, True), body, pl, ["embedded_fonts", "no"]]


def esp32c3_mini1():
    """ESP32-C3-MINI-1 per Espressif datasheet v2.2 Table 3-1 (53 pads). Pin placement chosen for this board:
    left = EN, strapping IO2, unused IO, USB D-/D+ (to the USB-C on the left of the sheet); right = UART/port-2
    GPIO5/6/7, U0TXD/U0RXD, strapping IO8/IO9."""
    L, R = -15.24, 15.24
    p = [(3, "3V3", "power_in", 0, 25.4, 270, False),
         (8, "EN", "input", L, 20.32, 0, False), (5, "IO2", "bidirectional", L, 15.24, 0, False),
         (12, "IO0", "bidirectional", L, 10.16, 0, False), (13, "IO1", "bidirectional", L, 7.62, 0, False),
         (6, "IO3", "bidirectional", L, 5.08, 0, False), (18, "IO4", "bidirectional", L, 2.54, 0, False),
         (16, "IO10", "bidirectional", L, 0, 0, False),
         (26, "IO18/USB_D-", "bidirectional", L, -5.08, 0, False),
         (27, "IO19/USB_D+", "bidirectional", L, -10.16, 0, False),
         (19, "IO5", "bidirectional", R, 20.32, 180, False), (20, "IO6", "bidirectional", R, 17.78, 180, False),
         (21, "IO7", "bidirectional", R, 15.24, 180, False),
         (31, "TXD0/IO21", "bidirectional", R, 10.16, 180, False),
         (30, "RXD0/IO20", "bidirectional", R, 7.62, 180, False),
         (22, "IO8", "bidirectional", R, 0, 180, False), (23, "IO9", "bidirectional", R, -5.08, 180, False)]
    gnd = [1, 2, 11, 14] + list(range(36, 54))
    for i, n in enumerate(gnd):
        p.append((n, "GND", "power_in" if i == 0 else "passive", 0, -25.4, 90, i > 0))
    nc = [4, 7, 9, 10, 15, 17, 24, 25, 28, 29, 32, 33, 34, 35]
    for i, n in enumerate(nc):    # hidden no-connect pins inside the body, each at its own spot
        p.append((n, "NC", "no_connect", -10.16 + 2.54 * (i % 7), -12.7 - 2.54 * (i // 7), 90, True))
    return ic_sym("ESP32-C3-MINI-1", p,
                  "ESP32-C3 Wi-Fi/BLE module, 4 MB flash, PCB antenna, 13.2x16.6 mm, 53 pads (Espressif DS v2.2)",
                  PROJECT + ":ESP32-C3-MINI-1",
                  "https://documentation.espressif.com/esp32-c3-mini-1_datasheet_en.pdf")


def atgm336h():
    """ZHONGKEWEI ATGM336H-5NR32 per user manual v1.0 (2020-07-30) section 2.4 pin table; u-blox MAX (LCC-18,
    10.1 x 9.7) footprint/pinout family. Pin 7 is NC on the ATGM336H and VCC_IO on u-blox MAX-M10S (alternate)."""
    L, R = -15.24, 15.24
    # HW-048 (HW047-S2-06): ATGM336H names - pin 7 reserved (NC), 16/17 = RXD1/TXD1 (u-blox MAX: VCC_IO, SDA/SCL)
    p = [(8, "VCC", "power_in", L, 12.7, 0, False), (6, "VBAT", "power_in", L, 10.16, 0, False),
         (7, "NC", "passive", L, 5.08, 0, False), (5, "ON/~{OFF}", "input", L, 0, 0, False),
         (9, "~{RESET}", "input", L, -2.54, 0, False), (3, "RXD", "input", L, -5.08, 0, False),
         (4, "1PPS", "output", L, -7.62, 0, False), (2, "TXD", "output", L, -10.16, 0, False),
         (14, "VCC_RF", "power_out", R, 12.7, 180, False), (13, "NC", "passive", R, 7.62, 180, False),
         (15, "RSV", "passive", R, 5.08, 180, False), (16, "RXD1", "passive", R, 2.54, 180, False),
         (17, "TXD1", "passive", R, 0, 180, False), (18, "RSV", "passive", R, -2.54, 180, False),
         (11, "RF_IN", "input", R, -10.16, 180, False),
         (1, "GND", "power_in", 0, -17.78, 90, False), (10, "GND", "passive", 0, -17.78, 90, True),
         (12, "GND", "passive", 0, -17.78, 90, True)]
    return ic_sym("ATGM336H-5N", p, "BDS/GPS/GLONASS GNSS module, UART NMEA 9600, active-antenna supply VCC_RF "
                  "with 50 mA short limit, LCC-18 10.1x9.7 mm (u-blox MAX footprint)", "RF_GPS:ublox_MAX",
                  "https://www.lcsc.com/datasheet/C5117921.pdf", w=12.7, top=15.24, bot=-15.24)


ESP_L = ["5V", "GND", "3V3", "IO4", "IO3", "IO2", "IO1", "IO0"]
ESP_R = ["IO5", "IO6", "IO7", "IO8", "IO9", "IO10", "IO20/RX", "IO21/TX"]
NEO = ["VCC", "RX", "TX", "GND"]


def build():
    syms = {
        "ESP32C3_SuperMini_5VRow": header_sym("ESP32C3_SuperMini_5VRow", ESP_L,
                                          "ESP32-C3 SuperMini socket, 5V/G/3.3/4..0 row = RIGHT row seen from component side with USB-C up (local shop A0755 listing photo)",
                                          PROJECT + ":ESP32-C3_SuperMini_Socket_5V-Row_Outline"),
        "ESP32C3_SuperMini_IORow": header_sym("ESP32C3_SuperMini_IORow", ESP_R,
                                          "ESP32-C3 SuperMini socket, 5..21 row = LEFT row seen from component side with USB-C up, 15.24 mm from the 5V row (per sources, confirm on received part)",
                                          PROJECT + ":ESP32-C3_SuperMini_Socket_IO-Row"),
        "GY-NEO6MV2_Socket": header_sym("GY-NEO6MV2_Socket", NEO,
                                        "GY-NEO6MV2 GPS module socket 1x4 2.54 mm (VCC RX TX GND)",
                                        PROJECT + ":GY-NEO6MV2_Socket_1x04_Outline_UNVERIFIED"),
        "Module_UserSupplied": module_sym(),
        "VIN": vin_sym(),
        # R03 (HW-073, REQ-21): local supply rails behind the removable isolation parts (R25 / FB1)
        "+3V3_ESP": vin_sym("+3V3_ESP", "Power symbol creates a global label with name \"+3V3_ESP\" (U3 ESP32-C3-MINI-1 "
                            "supply behind R25 0R, removable for a SuperMini)", "+3V3"),
        "+3V3_GNSS": vin_sym("+3V3_GNSS", "Power symbol creates a global label with name \"+3V3_GNSS\" (U6 ATGM336H "
                             "supply behind FB1, removable for a GY-NEO6MV2)", "+3V3"),
        "CHASSIS_GND": vin_sym("CHASSIS_GND", "Power symbol creates a global label with name \"CHASSIS_GND\" (J1 shell, M3 holes, perimeter ring)", "Earth_Protective"),
        "VIN_RAW": vin_sym("VIN_RAW", "Power symbol creates a global label with name \"VIN_RAW\" (DB15-2 switched 13.2 V, before fuse)"),
        # HW-027: LMR51420 = pin-compatible copy of the KiCad LMR51430 symbol (SLUSEF6C Table 6-1: 1 GND, 2 SW,
        # 3 VIN, 4 FB, 5 EN, 6 CB - identical to LMR51430 SLUSEF4A Table 6-1)
        "LMR51420": renamed_sym("Regulator_Switching", "LMR51430", "LMR51420",
                                "4.5-V to 36-V, 2-A synchronous buck converter, SOT-23-6 (DDC), 0.6 V FB",
                                "https://www.ti.com/lit/ds/symlink/lmr51420.pdf",
                                # HW-026 (HW029 S2-03): DDC = TSOT-23-6 (MO-193), not the stock SOT-23-6 default
                                {"Footprint": "Package_TO_SOT_SMD:TSOT-23-6", "ki_fp_filters": "TSOT?23*"}),
        "BOM_Item": module_sym("BOM_Item", "BOM-only item without footprint (hand-inserted part)", "FC"),
        # R02 (HW-045) assembled options
        "ESP32-C3-MINI-1": esp32c3_mini1(),
        "ATGM336H-5N": atgm336h(),
    }
    for k, v in syms.items():
        LIBS.add_local(k, v)
    return syms


def lib_file(syms):
    return dump(["kicad_symbol_lib", ["version", "20241209"], ["generator", q("kicad_symbol_editor")],
                 ["generator_version", q("10.0")]] + list(syms.values()))
