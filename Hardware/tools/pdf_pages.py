"""Put the schematic PDF pages in page-number order and render one PNG per sheet (HW-021, SCH-15).

KiCad plots the root sheet (TOP LEVEL, page 3) first and then its sub-sheets. The title blocks already carry the
right numbers (Cover 1/6, Contents 2/6, TOP LEVEL 3/6, ...), so the pages are sorted by the "Sheet: n/m" field;
bookmarks are re-pointed to the moved pages.
Usage: python pdf_pages.py <SCH.pdf> <SCH-draft.pdf copy> <png pattern with %d> [dpi]
"""
import re, shutil, sys
import pymupdf

src, draft, png, dpi = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 110
doc = pymupdf.open(src)
num = []
for i, page in enumerate(doc):
    m = re.search(r"Sheet: (\d+)/(\d+)", page.get_text())
    assert m, "no 'Sheet: n/m' on PDF page %d" % (i + 1)
    num.append(int(m.group(1)))
assert sorted(num) == list(range(1, len(doc) + 1)), num
order = sorted(range(len(doc)), key=lambda i: num[i])
toc = doc.get_toc(simple=False)
new_of_old = {old + 1: new + 1 for new, old in enumerate(order)}
out = pymupdf.open()
out.insert_pdf(doc, links=True)  # copy, then reorder in place
out.select(order)
out.set_toc([[lvl, title, new_of_old.get(pg, pg)] for lvl, title, pg, *_ in toc])
out.set_metadata(doc.metadata)
tmp = src + ".tmp"
out.save(tmp, garbage=3, deflate=True)
out.close(); doc.close()
shutil.move(tmp, src)
shutil.copyfile(src, draft)
doc = pymupdf.open(src)
for i, page in enumerate(doc, 1):
    page.get_pixmap(dpi=dpi).save(png % i)
print("pages", len(doc), "order (KiCad page no. per PDF page):", [num[i] for i in order])
