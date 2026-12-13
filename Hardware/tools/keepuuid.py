"""HW-073: keep the schematic UUIDs of an existing design so a regeneration does not break the schematic <-> board
link (board footprint path = /<sheet uuid>/<symbol uuid>). Reads the current Hardware/*.kicad_sch files; new parts
get a deterministic uuid5 from (file, reference) so repeated runs are stable."""
import os, re, uuid
from sexp import parse, find, find1, unq

NS = uuid.UUID("6f1c2a4e-4021-4a73-9b0e-000000000073")


def load(hw_dir, root_file):
    old = {"files": {}, "sheets": {}, "syms": {}}
    if not os.path.isdir(hw_dir):
        return old
    for fn in os.listdir(hw_dir):
        if not fn.endswith(".kicad_sch"):
            continue
        txt = open(os.path.join(hw_dir, fn), encoding="utf8").read()
        tree = parse(txt)
        old["files"][fn] = unq(find1(tree, "uuid")[1])
        refs = {}
        for s in find(tree, "symbol"):
            if find1(s, "lib_id") is None:
                continue
            ref = [unq(p[2]) for p in find(s, "property") if unq(p[1]) == "Reference"][0]
            if not ref.startswith("#"):
                refs[ref] = unq(find1(s, "uuid")[1])
        old["syms"][fn] = refs
        if fn == root_file:
            for sh in find(tree, "sheet"):
                sf = [unq(p[2]) for p in find(sh, "property") if unq(p[1]) == "Sheetfile"][0]
                old["sheets"][sf] = unq(find1(sh, "uuid")[1])
    return old


def apply_sheets(old, sheets):
    for sh in sheets:
        if sh.filename in old["files"]:
            sh.file_uuid = old["files"][sh.filename]
        if sh.filename in old["sheets"]:
            sh.uuid = old["sheets"][sh.filename]


def apply_comps(old, sheets):
    kept = new = 0
    for sh in sheets:
        refs = old["syms"].get(sh.filename, {})
        for c in sh.comps:
            if c.ref.startswith("#"):
                continue
            if c.ref in refs:
                c.uuid = refs[c.ref]
                kept += 1
            else:
                c.uuid = str(uuid.uuid5(NS, sh.filename + "/" + c.ref))
                new += 1
    return kept, new
