import sys
from rstb import util

orig_p, arab_p, nost_p, out_p, msg_inner_size = sys.argv[1:6]
msg_inner_size = int(msg_inner_size)
orig, arab, nost = (util.read_rstb(p, be=True) for p in (orig_p, arab_p, nost_p))

changed = 0
for attr in ("crc32_map", "name_map"):
    o, a, n = getattr(orig, attr), getattr(arab, attr), getattr(nost, attr)
    for k, v in n.items():
        if o.get(k) != v:                      # No Statues changed/added this entry
            nv = max(a.get(k, 0), v)
            if a.get(k) != nv:
                a[k] = nv
                changed += 1

name = "Message/Msg_EUen.product.sarc"
need = ((msg_inner_size + 31) & ~31) + 0x200   # Wii U sarc resource overhead, with margin
cur = arab.get_size(name)
if cur < need:
    arab.set_size(name, need)
print(f"{name}: arabic {cur}, needed {need}, now {arab.get_size(name)}")
print("entries taken from NoStatues:", changed)
util.write_rstb(arab, out_p, be=True)
