"""Build Bootup_EUen.pack = Arabic patch text + idol/prayer edits + No Statues statue lines (in Arabic)."""
import os, re, sys, struct, json
import oead
sys.path.insert(0, os.path.dirname(__file__))
from msbt import Msbt, plain
from shape import shape, unshape
from rules import RULES, FORBIDDEN, OVERRIDES

ARAB_PACK = sys.argv[1]
NOST_PACK = sys.argv[2]
OUT_PACK = sys.argv[3]
REPORT = sys.argv[4]

PF = "ﭐ-﷿ﹰ-ﻼ؀-ۿ"
PL = "ء-يٱ-ۓ"


def segs(raw):
    out, i, cur = [], 0, bytearray()
    while i + 1 < len(raw):
        c = struct.unpack(">H", raw[i:i + 2])[0]
        if c in (0x0E, 0x0F):
            if cur:
                out.append(("t", bytes(cur).decode("utf-16-be"))); cur = bytearray()
            n = 8 + struct.unpack(">H", raw[i + 6:i + 8])[0] if c == 0x0E else 6
            out.append(("g", raw[i:i + n])); i += n
            continue
        cur += raw[i:i + 2]; i += 2
    if cur:
        out.append(("t", bytes(cur).decode("utf-16-be")))
    return out


def join(sg):
    return b"".join(x.encode("utf-16-be") if k == "t" else x for k, x in sg)


SHAPED = [(re.compile(rf"(?<![{PF}]){re.escape(shape(o))}(?![{PF}])"), shape(n)) for o, n in RULES]
PLAIN = [(re.compile(rf"(?<![{PL}]){re.escape(o)}(?![{PL}])"), n) for o, n in RULES]
FORB = re.compile(rf"(?<![{PL}])(" + "|".join(map(re.escape, sorted(FORBIDDEN, key=len, reverse=True))) + rf")(?![{PL}])")


def clean(s):
    return re.sub(r"[ً-ٰٓ۫]", "", unshape(s))


def edit_text(s):
    t = s
    for p, n in SHAPED:
        t = p.sub(n, t)
    u = clean(t)
    if any(p.search(u) for p, _ in PLAIN):  # glyph variant (vowel marks etc.): reshape this run
        for p, n in PLAIN:
            u = p.sub(n, u)
        t = shape(u)
    return t


def build_override(template_raw, text):
    tags = [x for k, x in segs(template_raw) if k == "g"]
    parts = re.split(r"(\{\d+\.\d+\})", text)
    out, ti = [], 0
    for p in parts:
        m = re.fullmatch(r"\{(\d+)\.(\d+)\}", p)
        if m:
            tag = tags[ti]; ti += 1
            g, ty = struct.unpack(">HH", tag[2:6])
            assert (g, ty) == (int(m[1]), int(m[2])), (text, g, ty)
            out.append(("g", tag))
        elif p:
            out.append(("t", shape(p)))
    assert ti == len(tags), ("tag count", text)
    return join(out) + b"\x00\x00"


def load(pack):
    outer = oead.Sarc(open(pack, "rb").read())
    name = [f.name for f in outer.get_files() if f.name.startswith("Message/")][0]
    inner = oead.Sarc(oead.yaz0.decompress(outer.get_file(name).data))
    return outer, name, inner


a_outer, msg_name, a_inner = load(ARAB_PACK)
_, _, n_inner = load(NOST_PACK)
n_msbt = {f.name: Msbt(bytes(f.data)) for f in n_inner.get_files()}

writer = oead.SarcWriter.from_sarc(a_inner)
log, warn = [], []
for f in a_inner.get_files():
    data = bytes(f.data)
    m = Msbt(data)
    assert m.build() == data, f"msbt roundtrip mismatch {f.name}"
    changed = False
    for i, raw in enumerate(m.texts):
        key = f"{f.name}|{m.labels.get(i, i)}"
        if key in OVERRIDES:
            nm = n_msbt[f.name]
            tpl = nm.texts[i] if key.startswith("DemoMsg/Demo034") else raw
            new = build_override(tpl, OVERRIDES[key])
        else:
            sg = segs(raw)
            new = join([(k, edit_text(x)) if k == "t" else (k, x) for k, x in sg])
        if new != raw:
            m.texts[i] = new
            changed = True
            log.append((key, clean(plain(raw)), clean(plain(new))))
        left = FORB.findall(clean(plain(m.texts[i])))
        if left:
            warn.append((key, left, clean(plain(m.texts[i]))))
    if changed:
        writer.files[f.name] = m.build()

_, inner_bytes = writer.write()
outer_w = oead.SarcWriter.from_sarc(a_outer)
outer_w.files[msg_name] = oead.yaz0.compress(inner_bytes)
_, outer_bytes = outer_w.write()
open(OUT_PACK, "wb").write(outer_bytes)

with open(REPORT, "w", encoding="utf-8") as r:
    r.write(f"changed messages: {len(log)}\nmessage sarc decompressed size: {len(inner_bytes)}\n\n")
    for k, b, a in log:
        r.write(f"## {k}\n- {b}\n+ {a}\n\n")
    r.write("\n==== leftover words (check) ====\n")
    for k, l, t in warn:
        r.write(f"## {k} {l}\n{t}\n\n")
print("changed", len(log), "leftover", len(warn), "inner", len(inner_bytes))
json.dump({"inner_size": len(inner_bytes)}, open(OUT_PACK + ".json", "w"))
