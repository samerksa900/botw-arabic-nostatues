import sys, os, oead
sys.path.insert(0, os.path.dirname(__file__))
from msbt import Msbt, plain

def all_text(pack):
    o = oead.Sarc(open(pack, "rb").read())
    n = [f.name for f in o.get_files() if f.name.startswith("Message/")][0]
    i = oead.Sarc(oead.yaz0.decompress(o.get_file(n).data))
    d = {}
    for f in i.get_files():
        m = Msbt(bytes(f.data))
        for k, raw in enumerate(m.texts):
            d[f"{f.name}|{m.labels.get(k, k)}"] = plain(raw)
    return d

old = all_text(sys.argv[1]); new = all_text(sys.argv[2])
print("messages", len(old), len(new), "same keys", old.keys() == new.keys())
glyphs = set("".join(old.values()))
newchars = set()
for k in new:
    if new[k] != old[k]:
        newchars |= set(new[k]) - glyphs
print("glyphs not in original font text:", sorted(newchars, key=ord), [hex(ord(c)) for c in newchars])
print("A button:", new["LayoutMsg/DoCommand_00.msbt|0051"])
print("statue:", new["DemoMsg/Demo034_0.msbt|talk07"])
