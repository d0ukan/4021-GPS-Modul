"""Build BOM and Supplier BOM (XLSX main + CSV copy) per variant from the
hardware-for-anything templates (section 09, REL-05, v1.64).

Usage: python Hardware/tools/bom_build.py <out_dir> [prices.json]
Source data: Review/R01/ASELGATE_4021-R01_BOM-draft.csv (Designer BOM export)
plus the part table below (descriptions, packages). Prices/stock from an
optional JLC price JSON (LCSC -> {stock, prices:[[break, usd],...]}).
"""
import csv, json, re, sys, os
from copy import copy
from openpyxl import load_workbook
from openpyxl.drawing.image import Image
from openpyxl.styles import PatternFill, Font

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, 'Review', 'R01', 'ASELGATE_4021-R01_BOM-draft.csv')
TPL = os.path.join(ROOT, 'Manufacturing', 'templates')
LOGO = os.path.join(ROOT, 'Hardware', 'tools', 'DOU-02-Logo.png')
BUILD_QTY = 5
DATE = '2026-11-30'
NAME = 'GPS Modul - AselGate APRS iGate'
CODE = 'ASELGATE_4021'
REV = 'R01'
USER = 'TA2DOU - Dogu'
SIGN = 'TA2DOU - by Dogu'

# Description TYPE_SUBTYPE_VALUE_RATINGS_PACKAGE and package per first reference
DESC = {
    'C1': ('CAP_ALU_100uF_35V_20%_6.3x7.7', 'SMD 6.3x7.7'),
    'C2': ('CAP_CER_100nF_50V_X7R_10%_0603', '0603'),
    'C3': ('CAP_CER_22uF_25V_X5R_20%_0805', '0805'),
    'C11': ('CAP_CER_10uF_25V_X5R_10%_0805', '0805'),
    'C15': ('CAP_CER_10uF_50V_X5R_10%_1206', '1206'),
    'D1': ('DIODE_SCHOTTKY_40V_3A_SMA', 'SMA'),
    'D2': ('DIODE_TVS_18V_400W_UNI_SMA', 'SMA'),
    'D4': ('LED_RED_20mA_0603', '0603'),
    'F1': ('FUSEHOLDER_5x20mm_6.3A_250V_THT', 'THT P22.3'),
    'FC1': ('FUSE_GLASS_500mA_250V_FAST_5x20mm', '5x20mm'),
    'J1': ('CONN_DSUB_DA-15_MALE_RA_THT', 'THT'),
    'J2': ('CONN_SOCKET_1x8_2.54mm_H8.5_THT', 'THT'),
    'J4': ('CONN_SOCKET_1x4_2.54mm_H8.5_THT', 'THT'),
    'J5': ('CONN_HEADER_1x3_2.54mm_THT', 'THT'),
    'L1': ('IND_PWR_3.3uH_20%_6A_MOLDED_5.4x5.2', 'SMD 5.4x5.2'),
    'M1': ('MODULE_MCU_ESP32-C3_SUPERMINI', 'header 2x8'),
    'M2': ('MODULE_GPS_NEO-6M_GY-NEO6MV2', 'header 1x4'),
    'R1': ('RES_TF_2k2_1%_0.1W_0603', '0603'),
    'R2': ('RES_TF_10k_1%_0.1W_0603', '0603'),
    'R6': ('RES_TF_0R_JUMPER_0.1W_0603', '0603'),
    'R7': ('RES_TF_120k_1%_0.1W_0603', '0603'),
    'R8': ('RES_TF_27k_1%_0.1W_0603', '0603'),
    'U1': ('IC_BUCK_SYNC_ADJ_2A_36V_SOT-23-6', 'SOT-23-6'),
    'U2': ('IC_RS232_TRANSCEIVER_2CH_3V3_TSSOP-16', 'TSSOP-16'),
}
VARIANTS = [('', 'Full (GPS + iGate)', set()), ('A', 'A (GPS only)', {'M1'}), ('B', 'B (iGate only)', {'M2'})]
MODULE_NOTE = {
    'M1': 'USER-SUPPLIED, hand-fitted on J2/J3 after PCBA',
    'M2': 'USER-SUPPLIED, hand-fitted on J4 after PCBA',
}
# Supplier text for user-supplied parts (DFM-16: shop + country), identical in CSV / XLSX / PDF (HW-041, MFG40-05)
SUPPLIER = {
    'M1': ('USER-SUPPLIED \u2013 local shop, T\u00fcrkiye, product code A0755', 'A0755'),
    'M2': ('USER-SUPPLIED \u2013 Robotistan, T\u00fcrkiye, product 12028', '12028'),
}
# MPN spelling as on the LCSC listing where the schematic field differs (HW-041, MFG40-06; schematic field to follow
# on the next schematic change)
MPN_FIX = {'C49257': '2.54-1*3PPin'}
# Notes: one or two short lines (section 09 v1.65); reasoning lives in Project-README / REVIEW_LOG
SHORT_NOTE = {
    'C1': 'VIN bulk',
    'C2': 'C2 U1 VIN HF, C17 U1 CBOOT, rest decoupling',
    'C3': 'U1 output, 3 in parallel',
    'C15': 'U1 VIN input ceramic',
    'D1': 'Reverse-polarity series diode',
    'D2': 'Input TVS',
    'D4': 'Status LEDs: D4 PWR, D5 GPS, D6 RADIO',
    'F1': 'Holds FC1. No alternate (none verified drop-in)',
    'FC1': 'Hand-inserted into F1 (not placed by JLC)',
    'J1': 'Radio option port. No alternate (none verified drop-in)',
    'J2': 'ESP32-C3 SuperMini sockets',
    'J4': 'GY-NEO6MV2 socket',
    'J5': 'RS232 port 2 (TX, RX, GND)',
    'L1': 'U1 inductor, Isat 6 A',
    'R2': 'T1IN / T2IN pull-ups',
    'R6': 'GND to CHASSIS_GND bond, removable',
    'R7': 'U1 FB divider top',
    'R8': 'U1 FB divider bottom',
    'U1': 'Vout set to 3.27 V by R7/R8. Alt. LMR51430: use Isat >= 7 A inductor',
}


def jlc_comment(p):
    """Comment column: value for R/C, MPN for everything else (grouped LEDs/sockets have per-ref labels)."""
    return p['value'] if p['first'][0] in 'RC' else p['pn1']


def nat_key(ref):
    m = re.match(r'([A-Z]+)(\d+)', ref)
    return (m.group(1), int(m.group(2))) if m else (ref, 0)


def expand(s):
    out = []
    for p in s.split(','):
        p = p.strip()
        m = re.match(r'([A-Z]+)(\d+)-([A-Z]*)(\d+)$', p)
        out += [f'{m.group(1)}{i}' for i in range(int(m.group(2)), int(m.group(4)) + 1)] if m else [p]
    return out


def alt_of(r):
    if not r['Alt_DropIn'].startswith('drop-in ('):
        return None
    m = re.match(r'\s*(.+?)\s*\((.+?)\)\s*$', r['Alt_MPN'])
    if not m:
        return None
    mf = re.sub(r'\s+FK.*$', '', m.group(2).split(',')[0].strip())
    mf = {'TI': 'Texas Instruments'}.get(mf, mf)
    return mf, m.group(1)


def load_parts(prices):
    rows = list(csv.DictReader(open(SRC, encoding='utf-8')))
    parts = {}
    for r in rows:
        refs = expand(r['Reference'])
        key = (r['Manufacturer'], r['MPN'], bool(r['DNP'].strip()))
        p = parts.setdefault(key, {'refs': [], 'row': r})
        p['refs'] += refs
    out = []
    for (mf, mpn, dnp), p in parts.items():
        refs = sorted(p['refs'], key=nat_key)
        r = p['row']
        first = refs[0]
        dkey = next(k for k in DESC if k in refs)
        lc = r['LCSC'].strip()
        pr = prices.get(lc) if prices else None
        unit = stock = None
        if pr:
            q = len(refs) * BUILD_QTY
            unit = [u for b, u in pr['prices'] if b <= q][-1]
            stock = pr['stock']
        note = SHORT_NOTE.get(first, '')
        if first in MODULE_NOTE:
            note = MODULE_NOTE[first]
        out.append({
            'refs': refs, 'desc': DESC[dkey][0], 'pkg': DESC[dkey][1], 'qty': len(refs),
            'mf1': mf, 'pn1': MPN_FIX.get(lc, mpn), 'alt': alt_of(r), 'life': r['Lifecycle'] if r['Lifecycle'] != '-' else '',
            'stock': stock, 'unit': unit, 'lcsc': lc,
            'link': f'LCSC {lc}' if lc.startswith('C') else SUPPLIER[first][0],
            'url': f'https://www.lcsc.com/product-detail/{lc}.html' if lc.startswith('C') else None,
            'checked': r['Checked'], 'dnp': dnp, 'note': note.strip(), 'first': first,
            'value': r['Value'],
        })
    out.sort(key=lambda x: (x['dnp'], nat_key(x['first'])))
    return out


def header(ws, variant_desc, v, build_qty=True):
    """Fill the v1.65 template identity block; v = value column of the right block ('L' BOM, 'G' supplier)."""
    ws['D2'], ws['D3'], ws['D4'], ws['D5'], ws['D6'] = NAME, CODE, REV, variant_desc, DATE
    ws[f'{v}2'], ws[f'{v}3'], ws[f'{v}4'] = USER, USER, SIGN
    ws[f'{v}5'] = None
    if build_qty:
        ws[f'{v}6'] = BUILD_QTY
    img = Image(LOGO)
    ratio = img.width / img.height
    # fit the logo into the merged A1:B7 box (column width in chars ~7 px each, 8 px margin)
    box_w = sum((ws.column_dimensions[c].width or 8.43) * 7 for c in 'AB') - 8
    img.height = min(70, int(box_w / ratio))
    img.width = int(img.height * ratio)
    if len(str(NAME)) * 1.05 > sum((ws.column_dimensions[c].width or 8.43) for c in 'DE') and ws['D2'].coordinate in ws.merged_cells:
        # long project name in a narrow merged cell (pnp.xlsx): shrink to fit instead of a clipped 2-line wrap
        from openpyxl.styles import Alignment
        al = copy(ws['D2'].alignment)
        ws['D2'].alignment = Alignment(horizontal=al.horizontal, vertical=al.vertical, wrap_text=False, shrink_to_fit=True)
    ws['A1'] = None
    ws.add_image(img, 'A2')


FIRST, TPL_LAST = 10, 209


def a4(ws, one_page=False):
    """A4 landscape, identity header (rows 1-9) repeated on every printed page; page setup only, no restyle."""
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.page_setup.orientation = 'landscape'
    ws.print_title_rows = '1:9'
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 1 if one_page else 0


def trim(ws, n):
    """Delete unused template rows so the totals row sits under the last part; return the totals row."""
    start = FIRST + n
    cnt = TPL_LAST - start + 1
    if cnt > 0:
        ws.delete_rows(start, cnt)
    return start


def build(out_dir, prices):
    parts = load_parts(prices)
    os.makedirs(out_dir, exist_ok=True)
    grey = PatternFill('solid', start_color='D9D9D9')
    for letter, vdesc, notfit in VARIANTS:
        prefix = f'{CODE}-{letter}V-{REV}' if letter else f'{CODE}-{REV}'
        rows = []
        for p in parts:
            dnp = p['dnp'] or (p['first'] in notfit)
            note = p['note']
            if p['first'] in notfit:
                note = f'Not fitted in variant {letter}. ' + note
            rows.append((p, dnp, note))
        # ---- main BOM: fill the template, never restyle ----
        wb = load_workbook(os.path.join(TPL, 'bom.xlsx'))
        ws = wb.active
        header(ws, vdesc, 'L')
        ws['D7'] = f'{prefix}-BOM'
        ws['L7'] = 'USD'
        for i, (p, dnp, note) in enumerate(rows):
            r = FIRST + i
            alt = p['alt'] or ('N/A', 'N/A')
            vals = [i + 1, ', '.join(p['refs']), p['desc'], p['pkg'], p['qty'], p['mf1'], p['pn1'], alt[0], alt[1],
                    p['life'] or 'n/a', p['stock'], p['unit'], None, p['link'], p['checked'], 'Yes' if dnp else '',
                    note, p['lcsc']]
            for j, v in enumerate(vals, 1):
                if j == 13:
                    continue
                ws.cell(r, j, v)
            if p['url']:
                ws.cell(r, 14).hyperlink = p['url']
            if dnp:
                for j in range(1, 19):
                    ws.cell(r, j).fill = grey
                ws.cell(r, 13).value = None
        t = trim(ws, len(rows))
        last = t - 1
        ws.cell(t, 2, f'=COUNTA(B{FIRST}:B{last})&" lines"')
        ws.cell(t, 5, f'=SUM(E{FIRST}:E{last})')
        ws.cell(t, 12, '="Cost per "&L6&" boards"')
        ws.cell(t, 13, f'=SUM(M{FIRST}:M{last})')
        ws.auto_filter.ref = f'A9:R{last}'
        ws.print_area = f'A1:R{t + 1}'
        ws.cell(t + 1, 1, f'Prices: JLCPCB parts API {DATE}, price break for {BUILD_QTY} boards; excl. PCB, '
                          'assembly and extended-part fees, shipping, VAT. FC1 and the user-supplied modules M1/M2 (DNP) are '
                          'excluded from the cost. Grey = DNP.')
        a4(ws, one_page=True)
        wb.save(os.path.join(out_dir, f'{prefix}_BOM.xlsx'))
        with open(os.path.join(out_dir, f'{prefix}_BOM.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            # column names exactly as Manufacturing/templates/bom.csv (section 09)
            w.writerow(['Designator', 'Qty', 'Comment', 'Description', 'Footprint', 'MPN', 'Manufacturer',
                        'Alternate MPN', 'Alternate Manufacturer', 'LCSC Part #', 'Supplier', 'Supplier PN',
                        'Lifecycle', 'Stock', 'Checked', 'DNP', 'Notes'])
            for p, dnp, note in rows:
                alt = p['alt'] or ('', '')
                sup = ('LCSC', p['lcsc']) if p['lcsc'].startswith('C') else SUPPLIER[p['first']]
                w.writerow([' '.join(p['refs']), p['qty'], jlc_comment(p), p['desc'], p['pkg'], p['pn1'], p['mf1'],
                            alt[1], alt[0], p['lcsc'], sup[0], sup[1], p['life'],
                            p['stock'] if p['stock'] is not None else '', p['checked'], 'Yes' if dnp else '', note])
        # ---- supplier BOM: JLC-placed parts only ----
        wb = load_workbook(os.path.join(TPL, 'bom-supplier.xlsx'))
        ws = wb.active
        header(ws, vdesc, 'G')
        ws['D7'] = f'{prefix}-BOM-S'
        fitted = [p for p, dnp, _ in rows if not dnp]
        for i, p in enumerate(fitted):
            alt = p['alt'] or ('N/A', 'N/A')
            for j, v in enumerate([i + 1, ', '.join(p['refs']), p['mf1'], p['pn1'], p['qty'], alt[0], alt[1]], 1):
                ws.cell(FIRST + i, j, v)
        t = trim(ws, len(fitted))
        last = t - 1
        ws.cell(t, 2, f'=COUNTA(B{FIRST}:B{last})&" lines"')
        ws.cell(t, 5, f'=SUM(E{FIRST}:E{last})')
        ws.auto_filter.ref = f'A9:G{last}'
        ws.print_area = f'A1:G{t}'
        a4(ws, one_page=True)
        wb.save(os.path.join(out_dir, f'{prefix}_BOM_Supplier.xlsx'))
        with open(os.path.join(out_dir, f'{prefix}_BOM_Supplier.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['#', 'Designator', 'Manufacturer#1', 'Manufacturer#1 PN', 'Qty', 'Manufacturer#2', 'Manufacturer#2 PN'])
            for i, p in enumerate(fitted):
                alt = p['alt'] or ('N/A', 'N/A')
                w.writerow([i + 1, ', '.join(p['refs']), p['mf1'], p['pn1'], p['qty'], alt[0], alt[1]])
        # ---- JLCPCB BOM (section 09): fitted LCSC parts placed by JLC only ----
        with open(os.path.join(out_dir, f'{prefix}_BOM_JLC.csv'), 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['Comment', 'Designator', 'Footprint', 'LCSC Part #'])
            for p in fitted:
                if p['lcsc'].startswith('C'):
                    w.writerow([jlc_comment(p), ','.join(p['refs']), p['pkg'], p['lcsc']])
        print(prefix, 'BOM lines', len(rows), 'supplier lines', len(fitted), 'parts', sum(p['qty'] for p in fitted))


if __name__ == '__main__':
    prices = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else None
    build(sys.argv[1], prices)
