"""HW-061: via-in-pad check (KiCad custom DRC rules cannot express "via inside a same-net SMD pad").

Lists every via whose centre lies inside an SMD pad of the same net. Allowed vias-in-pad are listed in ALLOWED
(U3.49 = ESP32-C3-MINI-1 EPAD thermal via, intended). Exit code 1 if any other via-in-pad is found.

usage (KiCad python):  python check_via_in_pad.py <board.kicad_pcb>
"""
import sys

import pcbnew

ALLOWED = {"U3.49"}


def main(path):
    b = pcbnew.LoadBoard(path)
    pads = [(f.GetReference(), p) for f in b.GetFootprints() for p in f.Pads() if p.GetDrillSizeX() == 0]
    found = []
    for v in b.GetTracks():
        if v.GetClass() != "PCB_VIA":
            continue
        for ref, p in pads:
            if p.GetNetCode() == v.GetNetCode() and p.HitTest(v.GetPosition()):
                found.append("%s.%s" % (ref, p.GetNumber()))
    bad = sorted(set(found) - ALLOWED)
    for k in sorted(set(found)):
        print("via-in-pad", k, "(allowed)" if k in ALLOWED else "")
    print("via-in-pad check:", "PASS" if not bad else "FAIL %s" % bad)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
