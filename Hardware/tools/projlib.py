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
    }
    for k, v in syms.items():
        LIBS.add_local(k, v)
    return syms


def lib_file(syms):
    return dump(["kicad_symbol_lib", ["version", "20241209"], ["generator", q("kicad_symbol_editor")],
                 ["generator_version", q("10.0")]] + list(syms.values()))
