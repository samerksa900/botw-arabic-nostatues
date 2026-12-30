import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
import oead, evfl, io, os, shutil
roots=[os.path.join(os.environ["APPDATA"],r"Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues\content"),
       _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues\content"]
bk=_R+r"\mods\arabic_nostatues_build\all_statues_backup\Demo034_0.before_camera.sbeventpack"
for root in roots:
    p=os.path.join(root,"Event","Demo034_0.sbeventpack")
    if not os.path.exists(bk): shutil.copy2(p,bk)
    S=oead.Sarc(oead.yaz0.decompress(open(p,"rb").read()))
    raw=bytes(S.get_file("EventFlow/Demo034_0.bfevfl").data)
    ef=evfl.EventFlow(); ef.read(raw); n=0
    for e in ef.flowchart.events:
        d=e.data
        if isinstance(d,evfl.ActionEvent) and d.actor.v.identifier.name=="GameRomCamera" and d.actor_action.v.v=="Demo_MovePosFlow":
            P=d.params.data
            if abs(P["Pattern1PosY"]-1.1)<1e-3 and abs(P["Pattern1AtY"]-0.6)<1e-3:
                P["Pattern1PosY"]=1.7; P["Pattern1AtY"]=1.25; n+=1
    buf=io.BytesIO(); ef.write(buf); new=buf.getvalue()
    W=oead.SarcWriter.from_sarc(S); W.files["EventFlow/Demo034_0.bfevfl"]=new
    _,data=W.write()
    open(p,"wb").write(oead.yaz0.compress(data))
    print(root.split("\\")[-2], "events", n, "bfevfl", len(raw), "->", len(new), "pack", len(data))
