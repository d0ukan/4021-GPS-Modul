import re, copy
BS = chr(92)
TOK = re.compile(r'\(|\)|"(?:[^"\\]|\\.)*"|[^\s()"]+')


def parse(s):
    st = [[]]
    for m in TOK.finditer(s):
        t = m.group(0)
        if t == '(':
            st.append([])
        elif t == ')':
            x = st.pop()
            st[-1].append(x)
        else:
            st[-1].append(t)
    return st[0][0]


def q(s):
    return '"' + s.replace(BS, BS + BS).replace('"', BS + '"').replace("\n", BS + "n") + '"'


def unq(t):
    if isinstance(t, str) and t.startswith('"'):
        return t[1:-1].replace(BS + '"', '"').replace(BS + BS, BS)
    return t


def dump(x, ind=0):
    if isinstance(x, str):
        return x
    if all(isinstance(e, str) for e in x) and len(x) < 10:
        return "(" + " ".join(x) + ")"
    out = "(" + x[0]
    for e in x[1:]:
        if isinstance(e, str):
            out += " " + e
        else:
            out += "\n" + "\t" * (ind + 1) + dump(e, ind + 1)
    return out + "\n" + "\t" * ind + ")"


def find(x, key):
    return [e for e in x if isinstance(e, list) and e and e[0] == key]


def find1(x, key):
    r = find(x, key)
    return r[0] if r else None


LIBDIR = "C:/Program Files/KiCad/10.0/share/kicad/symbols/"
_cache = {}


def libsyms(lib):
    if lib not in _cache:
        tree = parse(open(LIBDIR + lib + ".kicad_sym", encoding="utf8").read())
        _cache[lib] = {unq(e[1]): e for e in find(tree, "symbol")}
    return _cache[lib]


def getsym(lib, name):
    d = libsyms(lib)
    s = copy.deepcopy(d[name])
    ext = find1(s, "extends")
    if ext:
        parent = getsym(lib, unq(ext[1]))
        pname = unq(parent[1])
        cprops = {unq(p[1]): p for p in find(s, "property")}
        head = ["symbol", q(name)]
        subs = []
        tail = []
        for e in parent[2:]:
            if isinstance(e, list) and e[0] == "property" and unq(e[1]) in cprops:
                head.append(cprops.pop(unq(e[1])))
            elif isinstance(e, list) and e[0] == "symbol":
                sub = copy.deepcopy(e)
                sub[1] = q(unq(e[1]).replace(pname, name, 1))
                subs.append(sub)
            elif isinstance(e, list) and e[0] == "embedded_fonts":
                tail.append(e)
            else:
                head.append(e)
        head += list(cprops.values())
        s = head + subs + tail
    return s


def pins(sym):
    out = []
    for sub in find(sym, "symbol"):
        nm = unq(sub[1])
        unit = int(nm.split("_")[-2])
        for p in find(sub, "pin"):
            at = find1(p, "at")
            num = unq(find1(p, "number")[1])
            pn = unq(find1(p, "name")[1])
            out.append(dict(unit=unit, num=num, name=pn, x=float(at[1]), y=float(at[2]),
                            a=float(at[3]) if len(at) > 3 else 0, etype=p[1]))
    return out
