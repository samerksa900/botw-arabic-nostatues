import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Moves baked StaticCompound collision 60 m underground for: hidden upgrade/horned statues + the 5 Kakariko frog statues.
import oead, struct, os, glob, math, rstb.util
GAMES=_R+r"\games"
UPD=GAMES+r"\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content"
DLC=GAMES+r"\The Legend of Zelda Breath of the Wild [DLC] [0005000c101c9500]\content\0010"
NAMES={"TwnObj_GoddesStatue_A_01","TwnObj_GoddesStatue_A_02","TwnObj_GoddesStatue_A_10","TwnObj_SuperGoddesStatue_A_01","TwnObj_DemonStatue_A_01"}
targets=[]  # (x,y,z)
for f in glob.glob(glob.escape(DLC)+r"\Map\MainField\*\*.smubin"):
    B=oead.byml.from_binary(oead.yaz0.decompress(open(f,"rb").read()))
    for o in B.get("Objs",[]):
        if str(o["UnitConfigName"]) in NAMES:
            targets.append(tuple(float(x) for x in o["Translate"]))
print("statue placements", len(targets))
FROGS={("G-6-1.shksc",o) for o in (55920,66736,83376,93360,91952)}
roots=[os.path.join(os.environ["APPDATA"],r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
       _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]
found=set()
for f in sorted(glob.glob(glob.escape(UPD)+r"\Physics\StaticCompound\MainField\*.shksc")):
    name=os.path.basename(f); d=bytearray(oead.yaz0.decompress(open(f,"rb").read())); hits=[]
    for i in range(0,len(d)-64,16):
        x,y,z=struct.unpack(">fff",d[i:i+12])
        if (name,i) in FROGS: hits.append(i); continue
        for t in targets:
            if abs(x-t[0])<0.05 and abs(y-t[1])<0.05 and abs(z-t[2])<0.05:
                sc=struct.unpack(">fff",d[i+32:i+44]); q=struct.unpack(">4f",d[i+16:i+32])
                if all(0.3<s<5 for s in sc) and abs(sum(v*v for v in q)-1)<0.01:
                    hits.append(i); found.add(t)
                break
    if not hits: continue
    for i in hits:
        y=struct.unpack(">f",d[i+4:i+8])[0]; d[i+4:i+8]=struct.pack(">f",y-60.0)
    data=oead.yaz0.compress(bytes(d))
    for root in roots:
        out=os.path.join(root,r"Physics\StaticCompound\MainField"); os.makedirs(out,exist_ok=True)
        open(os.path.join(out,name),"wb").write(data)
    print(name, len(hits))
print("statues with baked collision:", len(found), "of", len(targets))
for t in targets:
    if t not in found: print("  no baked collision:", [round(v,1) for v in t])
