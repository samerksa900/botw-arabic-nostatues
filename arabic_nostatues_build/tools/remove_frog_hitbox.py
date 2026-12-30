import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Moves the baked collision of the 5 Kakariko frog statues (Korok apple puzzle) 60 m underground.
import oead, struct, os, rstb, rstb.util
SRC=_R+r"\games\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content\Physics\StaticCompound\MainField\G-6-1.shksc"
d=bytearray(oead.yaz0.decompress(open(SRC,"rb").read()))
FROGS=[55920,66736,83376,93360,91952]
for off in FROGS:
    x,y,z=struct.unpack(">fff",d[off:off+12])
    rot=struct.unpack(">ff",d[off+20:off+28])
    assert 1800<x<1812 and 218.5<y<219 and 985<z<1000 and abs(rot[0]-0.863)<0.01, (off,x,y,z,rot)
    d[off+4:off+8]=struct.pack(">f",y-60.0)
data=bytes(d)
for root in [os.path.join(os.environ["APPDATA"],r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
             _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]:
    out=os.path.join(root,r"Physics\StaticCompound\MainField"); os.makedirs(out,exist_ok=True)
    open(os.path.join(out,"G-6-1.shksc"),"wb").write(oead.yaz0.compress(data))
    rp=os.path.join(root,r"System\Resource\ResourceSizeTable.product.srsizetable"); R=rstb.util.read_rstb(rp,be=True)
    print(root.split("\\")[-2], "rstb", R.get_size("Physics/StaticCompound/MainField/G-6-1.hksc"), "data", len(data))
