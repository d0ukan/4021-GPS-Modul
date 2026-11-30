"""Put the Excel-exported BOM / PnP PDF pages on A4 landscape (HW-041, MFG40-07).

Excel's ExportAsFixedFormat follows the default printer's paper (US Letter here) even when the XLSX page setup says
A4; the vector page is placed unchanged (proportions kept) on an A4 landscape page.
Usage: python pdf_a4.py <Manufacturing/R01>   (after Excel PDF export of *_BOM.xlsx / *_PnP.xlsx)
"""
import glob, os, sys
import pymupdf

for f in sorted(glob.glob(os.path.join(sys.argv[1], '*_BOM.pdf')) + glob.glob(os.path.join(sys.argv[1], '*_PnP.pdf'))):
    src = pymupdf.open(f)
    if all(round(p.rect.width) == 842 and round(p.rect.height) == 595 for p in src):
        continue
    out = pymupdf.open()
    for i in range(len(src)):
        pg = out.new_page(width=842, height=595)
        pg.show_pdf_page(pg.rect, src, i, keep_proportion=True)
    out.set_metadata(src.metadata)
    out.save(f + '.tmp', garbage=3, deflate=True)
    src.close()
    out.close()
    os.replace(f + '.tmp', f)
    print('A4', os.path.basename(f))
