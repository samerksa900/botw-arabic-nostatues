import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Gerudo Town: anyone may enter in any clothes; the Vai outfit (Armor_053) can no longer be obtained.
# Rewires every "wearing GerudoCloth?" switch listed below so the "no" case goes where "yes" goes.
import oead, evfl, os, glob, rstb, rstb.util, zlib
from evfl.event import SwitchEvent
GAMES=_R+r"\games"
UPD=GAMES+r"\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content"
BASE=GAMES+r"\The Legend of Zelda Breath of the Wild [Game] [00050000101c9500]\content"
DLC=GAMES+r"\The Legend of Zelda Breath of the Wild [DLC] [0005000c101c9500]\content\0010"
roots=[r"%s\Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues" % os.environ["APPDATA"],
       _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues"]
E=lambda *n:["Event%d"%i for i in n]
REWIRE={"SignalFlowchart":E(51,104),                       # the "caught without the outfit" loop + quest finish
 "Npc_oasis010":E(31,53),"Npc_oasis024":E(15,29),"Npc_oasis023":E(77,97),   # gate guards
 "MagneticFld":E(57,79,110,136,157,229,252,275),            # NW gate guard
 "Gerudo_Ch_SnowBoots":E(24,119,229,230),"Gerudo_Ch_SnowMT":E(26,121),"Npc_OasisHylia_002":E(5)} # Bozai's boots quests need it
calc=rstb.SizeCalculator()
def edit(name,data):
    """returns new bfevfl bytes or None"""
    if name not in REWIRE and name not in("Npc_SmallOasis008","Drag_Hero"): return None
    e=evfl.EventFlow(); e.read(data); ev={x.name:x for x in e.flowchart.events}
    for n in REWIRE.get(name,[]):
        d=ev[n].data
        assert isinstance(d,SwitchEvent) and d.actor_query.v.v=="CheckEquipArmorSeriesType" and d.params.data["CheckType"]=="GerudoCloth",(name,n)
        d.cases[0].v=d.cases[1].v
    if name=="Npc_SmallOasis008":                           # Vilia: buying ends with "what a pity"
        for ep in e.flowchart.entry_points:
            if ep.name=="buy": ep.main_event.v=ev["Event161"]
    if name=="Drag_Hero":                                   # Vilia's first offer (600 rupees) is skipped
        d=ev["Event125"].data; d.cases[0].v=d.cases[1].v
    import io
    b=io.BytesIO(); e.write(b); return b.getvalue()
out={}
def do_pack(raw):
    S=oead.Sarc(raw); W=None; ch={}
    for f in S.get_files():
        if f.name.endswith(".bfevfl"):
            nd=edit(f.name.split("/")[-1][:-7],bytes(f.data))
            if nd: ch[f.name]=nd
    if not ch: return None,ch
    W=oead.SarcWriter.from_sarc(S)
    for k,v in ch.items(): W.files[k]=v
    return W.write()[1],ch
seen=set()
for D,rel,pre in((DLC,"aoc\\0010","Aoc/0010/"),(UPD,"content",""),(BASE,"content","")):
    for p in glob.glob(glob.escape(D)+r"\Event\*.sbeventpack"):
        n=os.path.basename(p)
        if (rel,n) in seen: continue
        seen.add((rel,n))
        raw=oead.yaz0.decompress(open(p,"rb").read())
        new,ch=do_pack(raw)
        if new: out[(rel,n)]=(new,ch,pre)
# event packs stored inside big packs?
for D in(UPD,BASE,DLC):
    for p in glob.glob(glob.escape(D)+r"\Pack\*.pack"):
        for f in oead.Sarc(open(p,"rb").read()).get_files():
            if "Event/" in f.name and f.name.endswith("sbeventpack"):
                if do_pack(bytes(oead.yaz0.decompress(bytes(f.data))))[0]: print("ALSO INSIDE",os.path.basename(p),f.name)
for k,v in out.items(): print(k,[x.split("/")[-1] for x in v[1]])

# mannequins of the outfit in the town shop: no model, no collision, no A-prompt, no AI
MAN=["Mannequin_007_Head","Mannequin_007_Upper","Mannequin_007_Lower"]
mu={}
for n in MAN:
    S=oead.Sarc(oead.yaz0.decompress(open(UPD+r"\Actor\Pack\%s.sbactorpack"%n,"rb").read()))
    ln="Actor/ActorLink/%s.bxml"%n; pio=oead.aamp.ParameterIO.from_binary(bytes(S.get_file(ln).data)); lt=pio.objects["LinkTarget"]
    before={k:str(lt.params[k].v) for k in("ModelUser","PhysicsUser","AttentionUser","AIProgramUser","ProfileUser")}
    for k,v in(("ModelUser","None"),("PhysicsUser","Dummy"),("AttentionUser","Dummy"),("AIProgramUser","Dummy"),("ASUser","Dummy"),("ProfileUser","MapConstPassive")):
        lt.params[k]=oead.aamp.Parameter(oead.FixedSafeString64(v))
    W=oead.SarcWriter.from_sarc(S); W.files[ln]=pio.to_binary(); mu[n]=(W.write()[1],ln,pio.to_binary()); print(n,before)

# the game keeps its own copy of SignalFlowchart inside TitleBG.pack: patch it in place (same file size)
tb=bytearray(open(UPD+r"\Pack\TitleBG.pack","rb").read()); TS=oead.Sarc(bytes(tb)); TN="Event/SignalFlowchart.sbeventpack"
old=bytes(TS.get_file(TN).data); nw=bytes(oead.yaz0.compress(out[("content","SignalFlowchart.sbeventpack")][0],level=9))
assert do_pack(bytes(oead.yaz0.decompress(old)))[0]==out[("content","SignalFlowchart.sbeventpack")][0]
at=tb.find(old); assert at>0 and tb.find(old,at+1)<0
print("TitleBG slot",len(old),"new",len(nw)); assert len(nw)<=len(old)
do=int.from_bytes(tb[12:16],"big"); node=tb.find((at-do).to_bytes(4,"big")+(at-do+len(old)).to_bytes(4,"big")); assert 0x20<node<do
tb[at:at+len(old)]=nw+b"\0"*(len(old)-len(nw)); tb[node+4:node+8]=(at-do+len(nw)).to_bytes(4,"big"); tb=bytes(tb)
assert bytes(oead.Sarc(tb).get_file(TN).data)==nw

if __name__=="__main__" and "--dry" not in __import__("sys").argv:
    for g in roots:
        rp=g+r"\content\System\Resource\ResourceSizeTable.product.srsizetable"
        R=rstb.util.read_rstb(rp,be=True)
        def need(name,data,ext):
            n=calc.calculate_file_size_with_ext(data,True,ext)
            if n and n>R.get_size(name): R.set_size(name,n)
        for (rel,n),(new,ch,pre) in out.items():
            d=g+"\\"+rel+"\\Event"; os.makedirs(d,exist_ok=True)
            open(d+"\\"+n,"wb").write(oead.yaz0.compress(new))
            need(pre+"Event/%s.beventpack"%n[:-12],new,".beventpack")
            for k,v in ch.items():
                need(k,v,".bfevfl"); R.set_size(k,max(R.get_size(k),((len(v)+31)&~31)+0x500))
        open(g+r"\content\Pack\TitleBG.pack","wb").write(tb)
        for n,(new,ln,b) in mu.items():
            open(g+r"\content\Actor\Pack\%s.sbactorpack"%n,"wb").write(oead.yaz0.compress(new)); need("Actor/Pack/%s.bactorpack"%n,new,".bactorpack"); need(ln,b,".bxml")
        ap=g+r"\content\Actor\ActorInfo.product.sbyml"; raw=oead.yaz0.decompress(open(ap,"rb").read()); B=oead.byml.from_binary(raw)
        for a in B["Actors"]:
            if str(a["name"]) in MAN:
                for k in("bfres","mainModel"):
                    if k in a: del a[k]
                a["profile"]="MapConstPassive"
        open(ap,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=True,version=raw[3])))
        rstb.util.write_rstb(R,rp,be=True); print("written",g)
