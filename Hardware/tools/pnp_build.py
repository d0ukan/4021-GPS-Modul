"""Build Pick & Place outputs per variant (section 09, REL-03/05): <prefix>_PnP.csv / .txt / .xlsx (template).

Usage: python Hardware/tools/pnp_build.py <out_dir> <kicad pos.csv>
<kicad pos.csv> = kicad-cli pcb export pos --side front --format csv --units mm (same origin as the Gerbers).
Only parts that are fitted in the variant's <prefix>_BOM.csv are listed (DNP / user-supplied / board-only
footprints such as test pads, holes and the logo are left out). Rotation normalised to 0..360 degrees (KiCad).
"""
import csv, os, sys
from openpyxl import load_workbook

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bom_build import TPL, VARIANTS, CODE, REV, header, trim, nat_key, FIRST, expand, a4  # noqa: E402


def build(out_dir, pos_csv):
    pos = {r['Ref']: r for r in csv.DictReader(open(pos_csv, encoding='utf-8'))}
    for letter, vdesc, _ in VARIANTS:
        prefix = f'{CODE}-{letter}V-{REV}' if letter else f'{CODE}-{REV}'
        info = {}
        for r in csv.DictReader(open(os.path.join(out_dir, f'{prefix}_BOM.csv'), encoding='utf-8')):
            if r['DNP'].strip():
                continue
            for ref in expand(r['Designator'].replace(' ', ',')):
                info[ref] = (r['Description'], r['Footprint'])
        missing = sorted(set(info) - set(pos))
        assert not missing, f'fitted parts not on the board: {missing}'
        rows = []
        for ref in sorted(info, key=nat_key):
            p = pos[ref]
            assert p['Side'] == 'top'
            rot = float(p['Rot']) % 360
            rows.append([ref, info[ref][0], info[ref][1], f"{float(p['PosX']):.4f}", f"{float(p['PosY']):.4f}",
                         f'{rot:g}', 'Top'])
        with open(os.path.join(out_dir, f'{prefix}_PnP.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['Designator', 'Mid X', 'Mid Y', 'Layer', 'Rotation'])
            for r in rows:
                w.writerow([r[0], r[3], r[4], r[6], r[5]])
        with open(os.path.join(out_dir, f'{prefix}_PnP.txt'), 'w', newline='', encoding='utf-8') as f:
            f.write('Designator\tMid X\tMid Y\tLayer\tRotation\r\n')
            for r in rows:
                f.write('\t'.join([r[0], r[3], r[4], r[6], r[5]]) + '\r\n')
        wb = load_workbook(os.path.join(TPL, 'pnp.xlsx'))
        ws = wb.active
        header(ws, vdesc, 'G', build_qty=False)
        ws['D7'] = f'{prefix}-PNP'
        for i, r in enumerate(rows):
            vals = [i + 1, r[0], r[1], r[2], float(r[3]), float(r[4]), float(r[5]), r[6]]
            for j, v in enumerate(vals, 1):
                ws.cell(FIRST + i, j, v)
        t = trim(ws, len(rows))
        last = t - 1
        ws.auto_filter.ref = f'A9:H{last}'
        ws.cell(t, 1, 'Units mm, degrees (KiCad, CCW, top view); origin = Gerber origin. '
                      'Check JLC rotation offsets on the order preview. DNP / user-supplied parts not listed.')
        ws.print_area = f'A1:H{t}'
        a4(ws, one_page=True)
        wb.save(os.path.join(out_dir, f'{prefix}_PnP.xlsx'))
        print(prefix, 'PnP rows', len(rows))


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2])
