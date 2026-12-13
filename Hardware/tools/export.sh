#!/usr/bin/env bash
# Regenerate the ASELGATE_4021 schematic, run ERC, export PDF/PNG, netlists and BOM drafts (default variant
# Full-assembled (R03, HW-073) + every KiCad design variant) to Review/<rev>. HW-048: project files are revision-neutral
# (ASELGATE_4021.*); output names use the projectctl prefix (ASELGATE_4021-<rev>).
# Usage: bash export.sh [png_dpi] [rev]          (rev default R03)
# HW-073: build.py keeps the existing schematic UUIDs (keepuuid.py) and merges the .kicad_pro (board section kept),
# so the schematic <-> board link survives a regeneration; pcb_build.py is needed only for layout changes.
# footprints.py / logo_tools.py are NOT run here (they rewrite every footprint UUID); run them only after a
# footprint change.
SP="$(cd "$(dirname "$0")" && pwd)"
H="$(cd "$SP/.." && pwd)"; REPO="$(cd "$H/.." && pwd)"; REV="${2:-R03}"; R="$REPO/Review/$REV"; mkdir -p "$R"
P="ASELGATE_4021"; O="ASELGATE_4021-$REV"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
VARIANTS="FULL_MOD ESP_ASM GPS_ASM GPSONLY_MOD GPSONLY_ASM"
F='Reference,Value,Footprint,${QUANTITY},${DNP},MPN,Manufacturer,LCSC,JLC_Type,Alt_MPN,Alt_LCSC,Alt_DropIn,Lifecycle,Stock,Checked,Datasheet,Notes'
L='Reference,Value,Footprint,Qty,DNP,MPN,Manufacturer,LCSC,JLC_Type,Alt_MPN,Alt_LCSC,Alt_DropIn,Lifecycle,Stock,Checked,Datasheet,Notes'
cd "$SP" && python build.py "$H" >/dev/null && cd "$H" && \
"$K" sch erc --severity-all -o erc.rpt "$P.kicad_sch" >/dev/null && grep "ERC messages" erc.rpt && \
"$K" sch export pdf -o "$R/${O}_SCH.pdf" "$P.kicad_sch" >/dev/null && \
"$K" sch export netlist -o "$R/${O}_netlist.net" "$P.kicad_sch" >/dev/null && \
"$K" sch export bom --fields "$F" --labels "$L" --group-by 'Value,Footprint,MPN,${DNP}' \
  -o "$R/${O}_BOM-draft.csv" "$P.kicad_sch" >/dev/null && \
for v in $VARIANTS; do
  "$K" sch export bom --variant "$v" --fields "$F" --labels "$L" --group-by 'Value,Footprint,MPN,${DNP}' \
    -o "$R/${O}_BOM-draft_${v}.csv" "$P.kicad_sch" >/dev/null || exit 1
  "$K" sch export netlist --variant "$v" -o "$R/${O}_netlist_${v}.net" "$P.kicad_sch" >/dev/null || exit 1
done && \
python "$SP/pdf_pages.py" "$R/${O}_SCH.pdf" "$R/${O}_SCH-draft.pdf" "$R/${O}_SCH-p%d.png" ${1:-110}
