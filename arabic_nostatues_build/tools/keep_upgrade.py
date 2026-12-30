import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
import oead, os, shutil, sys
KEEP = {"TwnObj_GoddesStatue_A_01","TwnObj_GoddesStatue_A_02","TwnObj_GoddesStatue_A_10","TwnObj_SuperGoddesStatue_A_01","Npc_OasisGoddess"}
orig_ai = _R+r"\games\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content\Actor\ActorInfo.product.sbyml"
bk = _R+r"\mods\arabic_nostatues_build\all_statues_backup"
O = oead.byml.from_binary(oead.yaz0.decompress(open(orig_ai,"rb").read()))
OA = {a["name"]: a for a in O["Actors"]}
for root in [os.path.join(os.environ["APPDATA"], r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
             _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]:
    pk = os.path.join(root, "Actor", "Pack"); aip = os.path.join(root, "Actor", "ActorInfo.product.sbyml")
    if not os.path.isdir(bk + r"\Actor"):
        shutil.copytree(os.path.join(root, "Actor"), bk + r"\Actor")
    restored = []
    for f in os.listdir(pk):
        n = f[:-len(".sbactorpack")]
        if n not in KEEP:
            os.remove(os.path.join(pk, f)); restored.append(n)
    raw = oead.yaz0.decompress(open(aip,"rb").read())
    B = oead.byml.from_binary(raw)
    cnt = 0
    for i, a in enumerate(B["Actors"]):
        if a["name"] in restored:
            B["Actors"][i] = OA[a["name"]]; cnt += 1
    big = raw[:2] == b"BY"
    open(aip,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B, big_endian=big, version=raw[3] if big else raw[2])))
    print(root.split("\\")[-2], "restored packs", len(restored), "actorinfo entries", cnt, "kept", sorted(os.listdir(pk)))
