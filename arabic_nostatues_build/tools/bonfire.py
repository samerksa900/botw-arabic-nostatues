import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
import oead, os, shutil, rstb, rstb.util
U=_R+r"\games\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content\Actor"
BK=_R+r"\mods\arabic_nostatues_build\all_statues_backup\before_bonfire"
HIDE=["TwnObj_Village_SheikerFrogStatue_A_01","TwnObj_Village_SheikerGoddesStatuebib_A_01","FldObj_SecretBaseFrogStatue_A_01"]
MU,PU,LINK=3086518481,2366604039,723360088
calc=rstb.SizeCalculator()
fw=oead.Sarc(oead.yaz0.decompress(open(U+r"\Pack\FireWood.sbactorpack","rb").read()))
fw_ml=bytes(fw.get_file("Actor/ModelList/FireWood.bmodellist").data)
roots=[os.path.join(os.environ["APPDATA"],r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
       _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]
for root in roots:
    A=os.path.join(root,"Actor"); P=os.path.join(A,"Pack")
    if root==roots[0] and not os.path.exists(BK): shutil.copytree(A,BK)
    rp=os.path.join(root,r"System\Resource\ResourceSizeTable.product.srsizetable"); R=rstb.util.read_rstb(rp,be=True)
    def setsize(name,data,ext):
        need=calc.calculate_file_size_with_ext(data,True,ext)
        if need>R.get_size(name): R.set_size(name,need)
    def edit(n,src,fn):
        S=oead.Sarc(oead.yaz0.decompress(open(src,"rb").read())); W=oead.SarcWriter.from_sarc(S)
        ln="Actor/ActorLink/%s.bxml"%n; pio=oead.aamp.ParameterIO.from_binary(bytes(S.get_file(ln).data))
        fn(pio.objects[LINK],W); lb=pio.to_binary(); W.files[ln]=lb
        _,data=W.write(); open(os.path.join(P,n+".sbactorpack"),"wb").write(oead.yaz0.compress(data))
        setsize("Actor/ActorLink/%s.bxml"%n,lb,".bxml"); setsize("Actor/Pack/%s.bactorpack"%n,data,".bactorpack")
    done=[]
    # 1) statues that were swapped to a chair -> campfire logs
    for f in os.listdir(P):
        n=f[:-12]
        S=oead.Sarc(oead.yaz0.decompress(open(os.path.join(P,f),"rb").read()))
        o=oead.aamp.ParameterIO.from_binary(bytes(S.get_file("Actor/ActorLink/%s.bxml"%n).data)).objects[LINK]
        if str(o.params[MU].v)=="TwnObj_Village_HatenoChair_A_01":
            def fn(o,W):
                o.params[MU]=oead.aamp.Parameter(oead.FixedSafeString64("FireWood"))
                k="Actor/ModelList/TwnObj_Village_HatenoChair_A_01.bmodellist"
                if k in W.files: del W.files[k]
                W.files["Actor/ModelList/FireWood.bmodellist"]=fw_ml
            edit(n,os.path.join(P,f),fn); done.append(("fire",n))
    # 2) frog / bib statues -> no model, no collision
    for n in HIDE:
        def fn(o,W):
            o.params[MU]=oead.aamp.Parameter(oead.FixedSafeString64("None"))
            o.params[PU]=oead.aamp.Parameter(oead.FixedSafeString64("Dummy"))
        edit(n,U+r"\Pack\%s.sbactorpack"%n,fn); done.append(("hide",n))
    # ActorInfo
    aip=os.path.join(A,"ActorInfo.product.sbyml"); raw=oead.yaz0.decompress(open(aip,"rb").read()); B=oead.byml.from_binary(raw)
    for i,a in enumerate(B["Actors"]):
        n=str(a["name"])
        if ("fire",n) in done:
            a["bfres"]="Obj_FireWood"; a["mainModel"]="FireWood"
        if ("hide",n) in done:
            for k in ("bfres","mainModel"):
                if k in a: del a[k]
    big=raw[:2]==b"BY"
    open(aip,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=big,version=raw[3] if big else raw[2])))
    rstb.util.write_rstb(R,rp,be=True)
    print(root.split("\\")[-2], done)
