#!/usr/bin/env bash
# Regenerate ASELGATE_4021-R01 schematic, run ERC, export PDF/PNG and BOM draft to Review/R01.
# Usage: bash export.sh [png_dpi]
# After build.py ALWAYS re-run pcb_build.py (KiCad python): build.py rewrites the .kicad_pro board section.
SP="$(cd "$(dirname "$0")" && pwd)"
H="$(cd "$SP/.." && pwd)"; REPO="$(cd "$H/.." && pwd)"; R="$REPO/Review/R01"; mkdir -p "$R"
P="ASELGATE_4021-R01"; K="/c/Program Files/KiCad/10.0/bin/kicad-cli.exe"
cd "$SP" && python build.py "$H" >/dev/null && python footprints.py "$H/$P.pretty" >/dev/null && python logo_tools.py "$REPO" "$H" "$P" >/dev/null && cd "$H" && \
"$K" sch erc --severity-all -o erc.rpt "$P.kicad_sch" >/dev/null && grep "ERC messages" erc.rpt && \
"$K" sch export pdf -o "$R/${P}_SCH.pdf" "$P.kicad_sch" >/dev/null && \
"$K" sch export bom --fields 'Reference,Value,Footprint,${QUANTITY},${DNP},MPN,Manufacturer,LCSC,JLC_Type,Alt_MPN,Alt_LCSC,Alt_DropIn,Lifecycle,Stock,Checked,Datasheet,Notes' \
  --labels 'Reference,Value,Footprint,Qty,DNP,MPN,Manufacturer,LCSC,JLC_Type,Alt_MPN,Alt_LCSC,Alt_DropIn,Lifecycle,Stock,Checked,Datasheet,Notes' \
  --group-by 'Value,Footprint,MPN,${DNP}' -o "$R/${P}_BOM-draft.csv" "$P.kicad_sch" >/dev/null && \
python "$SP/pdf_pages.py" "$R/${P}_SCH.pdf" "$R/${P}_SCH-draft.pdf" "$R/${P}_SCH-p%d.png" ${1:-110}
