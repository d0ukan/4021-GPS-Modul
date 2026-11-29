H="E:/GIT-REPO/4021-GPS-Modul/Hardware"; R="E:/GIT-REPO/4021-GPS-Modul/Review/R01"; mkdir -p "$R"
SP="$(cd "$(dirname "$0")" && pwd)"
cd "$SP" && python build.py "$H" >/dev/null && cd "$H" && \
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch erc --severity-all -o erc.rpt 4021-R01.kicad_sch | tail -1 && grep "ERC messages" erc.rpt && \
"/c/Program Files/KiCad/10.0/bin/kicad-cli.exe" sch export pdf -o "$R/4021-R01_SCH-draft.pdf" 4021-R01.kicad_sch >/dev/null && \
python -c "
import pymupdf,sys
d=pymupdf.open(sys.argv[1])
for i,p in enumerate(d,1): p.get_pixmap(dpi=int(sys.argv[3])).save(sys.argv[2]+'/4021-R01_SCH-p%d.png'%i)
print('pages',len(d))" "$R/4021-R01_SCH-draft.pdf" "$R" ${1:-110}
