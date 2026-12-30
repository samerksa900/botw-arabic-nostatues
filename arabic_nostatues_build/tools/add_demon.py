import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
import oead, os, shutil, rstb, rstb.util
N = "TwnObj_DemonStatue_A_01"
bk = _R+r"\mods\arabic_nostatues_build\all_statues_backup\Actor"
BB = oead.byml.from_binary(oead.yaz0.decompress(open(bk + r"\ActorInfo.product.sbyml","rb").read()))
entry = [a for a in BB["Actors"] if a["name"] == N][0]
src = bk + "\Pack\\" + N + ".sbactorpack"
dsize = len(oead.yaz0.decompress(open(src,"rb").read()))
for root in [os.path.join(os.environ["APPDATA"], r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
             _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]:
    shutil.copy2(src, os.path.join(root, "Actor", "Pack"))
    aip = os.path.join(root, "Actor", "ActorInfo.product.sbyml")
    raw = oead.yaz0.decompress(open(aip,"rb").read())
    B = oead.byml.from_binary(raw); c = 0
    for i, a in enumerate(B["Actors"]):
        if a["name"] == N: B["Actors"][i] = entry; c += 1
    big = raw[:2] == b"BY"
    open(aip,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B, big_endian=big, version=raw[3] if big else raw[2])))
    rp = os.path.join(root, "System", "Resource", "ResourceSizeTable.product.srsizetable")
    t = rstb.util.read_rstb(rp, be=True)
    k = "Actor/Pack/" + N + ".bactorpack"
    old = t.get_size(k)
    need = rstb.SizeCalculator().calculate_file_size_with_ext(oead.yaz0.decompress(open(src,"rb").read()), True, ".bactorpack")
    if need > old: t.set_size(k, need); rstb.util.write_rstb(t, rp, be=True)
    print(root.split("\\")[-2], "actorinfo", c, "rstb", old, need)
