import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
import oead, os, rstb, rstb.util
U=_R+r"\games\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content\Actor"
HIDE=["TwnObj_Village_SheikerPlate_A_01"]
MU,PU,LINK=3086518481,2366604039,723360088
calc=rstb.SizeCalculator()
for root in [os.path.join(os.environ["APPDATA"],r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
             _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]:
    A=os.path.join(root,"Actor"); P=os.path.join(A,"Pack")
    rp=os.path.join(root,r"System\Resource\ResourceSizeTable.product.srsizetable"); R=rstb.util.read_rstb(rp,be=True)
    def setsize(name,data,ext):
        need=calc.calculate_file_size_with_ext(data,True,ext)
        if need>R.get_size(name): R.set_size(name,need)
    for n in HIDE:
        S=oead.Sarc(oead.yaz0.decompress(open(U+r"\Pack\%s.sbactorpack"%n,"rb").read())); W=oead.SarcWriter.from_sarc(S)
        ln="Actor/ActorLink/%s.bxml"%n; pio=oead.aamp.ParameterIO.from_binary(bytes(S.get_file(ln).data))
        o=pio.objects[LINK]
        pass  # keep model
        o.params[PU]=oead.aamp.Parameter(oead.FixedSafeString64("Dummy"))
        lb=pio.to_binary(); W.files[ln]=lb; _,data=W.write()
        open(os.path.join(P,n+".sbactorpack"),"wb").write(oead.yaz0.compress(data))
        setsize(ln,lb,".bxml"); setsize("Actor/Pack/%s.bactorpack"%n,data,".bactorpack")
    aip=os.path.join(A,"ActorInfo.product.sbyml"); raw=oead.yaz0.decompress(open(aip,"rb").read()); B=oead.byml.from_binary(raw)
    for a in B["Actors"]:
        if str(a["name"]) in HIDE:
            for k in ():
                if k in a: del a[k]
    big=raw[:2]==b"BY"
    open(aip,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=big,version=raw[3] if big else raw[2])))
    rstb.util.write_rstb(R,rp,be=True)
    print("done", root.split("\\")[-2])
