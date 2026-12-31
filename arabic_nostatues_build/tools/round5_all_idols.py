import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Round 5 (2026-12-30): hide every statue + ALL of its collision, and skip Zelda's memory at the Spring of Power (Demo135_0).
# Usage: python tools/round5_all_idols.py PACK_DIR     (re-runnable; always starts from the vanilla update files)
import oead, os, sys, glob, struct, io, re, subprocess, collections, rstb, rstb.util, evfl
PACK=sys.argv[1]; C=os.path.join(PACK,"content")
GAMES=os.environ.get("BOTW_GAMES",_R+r"\games")+r"\The Legend of Zelda Breath of the Wild "
UPD=GAMES+r"[Update] [0005000e101c9500]\content"; BASE=GAMES+r"[Game] [00050000101c9500]\content"; DLC=GAMES+r"[DLC] [0005000c101c9500]\content\0010"
UP=["TwnObj_GoddesStatue_A_01","TwnObj_GoddesStatue_A_02","TwnObj_GoddesStatue_A_10","TwnObj_SuperGoddesStatue_A_01","TwnObj_DemonStatue_A_01"]  # upgrade spots: still usable
KEEP={"Obj_CursedStatue","FldObj_RuinStatueKnightSword_B_01"}   # shrine quest target (must be shot with an arrow); a lone sword that a quest wants photographed
raw=oead.yaz0.decompress(open(C+r"\Actor\ActorInfo.product.sbyml","rb").read()); B=oead.byml.from_binary(raw)
names=[str(a["name"]) for a in B["Actors"]]
HIDE=[n for n in names if re.search(r"Statue|HorseMonument|TravelersGuardianDeity|Magnetic_Fld_01|RitoGoddesCorolla",n) and not n.startswith("NPC") and n not in KEEP and n not in UP]
rp=C+r"\System\Resource\ResourceSizeTable.product.srsizetable"; R=rstb.util.read_rstb(rp,be=True); calc=rstb.SizeCalculator()
def setsize(n,data,ext):
    need=calc.calculate_file_size_with_ext(data,True,ext)
    if need>R.get_size(n): R.set_size(n,need)
def params(**k): return k
S64=lambda s:oead.aamp.Parameter(oead.FixedSafeString64(s))
for n in HIDE+UP:
    src=C+r"\Actor\Pack\%s.sbactorpack"%n if n in UP else UPD+r"\Actor\Pack\%s.sbactorpack"%n
    S=oead.Sarc(oead.yaz0.decompress(open(src,"rb").read())); ln="Actor/ActorLink/%s.bxml"%n
    pio=oead.aamp.ParameterIO.from_binary(bytes(S.get_file(ln).data)); p=pio.objects["LinkTarget"].params
    p["ModelUser"]=S64("None"); p["PhysicsUser"]=S64("Dummy")
    W=oead.SarcWriter.from_sarc(S); lb=pio.to_binary(); W.files[ln]=lb; data=W.write()[1]
    open(C+r"\Actor\Pack\%s.sbactorpack"%n,"wb").write(oead.yaz0.compress(data))
    setsize(ln,lb,".bxml"); setsize("Actor/Pack/%s.bactorpack"%n,data,".bactorpack")
hs=set(HIDE+UP)
for a in B["Actors"]:
    if str(a["name"]) in hs:
        for k in("bfres","mainModel"):
            if k in a: del a[k]
open(C+r"\Actor\ActorInfo.product.sbyml","wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=raw[:2]==b"BY",version=raw[3] if raw[:2]==b"BY" else raw[2])))
print("hidden actors",len(HIDE),"+ upgrade spots",len(UP))
# baked collision: every instance carries (userData -> ShapeInfo -> ActorInfo -> map HashId), so only the statues' own shapes move
want={}; seen=set()
for f in glob.glob(glob.escape(DLC)+r"\Map\MainField\*\*.smubin"):
    for o in oead.byml.from_binary(oead.yaz0.decompress(open(f,"rb").read())).get("Objs",[]):
        if str(o["UnitConfigName"]) in hs: want[int(o["HashId"])]=(str(o["UnitConfigName"]),[float(v) for v in o["Translate"]])
FROGS={("G-6-1.shksc",o) for o in(55920,66736,83376,93360,91952)}   # placed by clustering, not in the map files
out=C+r"\Physics\StaticCompound\MainField"; os.makedirs(out,exist_ok=True); moved=0
for f in sorted(glob.glob(glob.escape(UPD)+r"\Physics\StaticCompound\MainField\*.shksc")):
    nm=os.path.basename(f); d=bytearray(oead.yaz0.decompress(open(f,"rb").read())); q=d.find(b"\x57\xe0\xe0\x57",1); s=0x160
    na,=struct.unpack_from(">I",d,s+8); ns,=struct.unpack_from(">I",d,s+20); A=s+32; Bs=A+16*na
    H=[struct.unpack_from(">I",d,A+16*i)[0] for i in range(na)]
    if not any(h in want for h in H) and nm!="G-6-1.shksc": continue
    ui={i:want[H[struct.unpack_from(">i",d,Bs+12*i)[0]]] for i in range(ns) if H[struct.unpack_from(">i",d,Bs+12*i)[0]] in want}
    n=0
    for i in range(q,len(d)-64,16):
        hit=(nm,i) in FROGS
        if not hit:
            u,=struct.unpack_from(">I",d,i+60)
            if u in ui:
                v=struct.unpack_from(">11f",d,i)
                hit=all(abs(x-y)<.05 for x,y in zip(v,ui[u][1])) and abs(sum(x*x for x in v[4:8])-1)<.01
                if hit: seen.add((ui[u][0],)+tuple(ui[u][1]))
        if hit: struct.pack_into(">f",d,i+4,struct.unpack_from(">f",d,i+4)[0]-300); n+=1   # 300 m down (the heroines are 100 m tall)
    if n: open(os.path.join(out,nm),"wb").write(oead.yaz0.compress(bytes(d))); moved+=n
A_={(k,)+tuple(t) for k,t in want.values()}
print("statues placed",len(A_),"collision removed",len(seen),"shapes",moved)
print("  no baked collision:",collections.Counter(x[0] for x in A_-seen))
# the memory: talk entry goes straight to "mark as seen + count it"
S=oead.Sarc(oead.yaz0.decompress(open(UPD+r"\Event\RememberTag.sbeventpack","rb").read())); fn="EventFlow/RememberTag.bfevfl"
E=evfl.EventFlow(); E.read(bytes(S.get_file(fn).data)); ev={e.name:e for e in E.flowchart.events}
assert ev["Event41"].data.params.data["FlagName"]=="IsPlayed_Demo135_0"
for e in E.flowchart.entry_points:
    if e.name=="Talk_Demo135_0": e.main_event.v=ev["Event41"]
b=io.BytesIO(); E.write(b); b=b.getvalue(); W=oead.SarcWriter.from_sarc(S); W.files[fn]=b; data=W.write()[1]
os.makedirs(C+r"\Event",exist_ok=True); open(C+r"\Event\RememberTag.sbeventpack","wb").write(oead.yaz0.compress(data))
setsize(fn,b,".bfevfl"); setsize("Event/RememberTag.beventpack",data,".beventpack")
# Bozai wanted a photo of the eighth heroine's statue (now hidden): he accepts without one, and the photo screen is skipped
for pk in("Gerudo_Ch_SnowMT","Gerudo_Ch_SnowBoots"):
    pp=C+r"\Event\%s.sbeventpack"%pk; S=oead.Sarc(oead.yaz0.decompress(open(pp,"rb").read())); fn="EventFlow/Gerudo_Ch_SnowMT.bfevfl"
    if not S.get_file(fn): print("  no",fn,"in",pk); continue
    E=evfl.EventFlow(); E.read(bytes(S.get_file(fn).data)); ev={e.name:e for e in E.flowchart.events}
    d=ev["Event24"].data; assert d.params.data["ActorName"]=="FldObj_RuinStatueKnight_SnowMT_01"
    d.cases[0].v=ev["Event12"]; ev["Event15"].data.nxt.v=ev["Event87"]
    b=io.BytesIO(); E.write(b); b=b.getvalue(); W=oead.SarcWriter.from_sarc(S); W.files[fn]=b; data=W.write()[1]
    open(pp,"wb").write(oead.yaz0.compress(data)); setsize(fn,b,".bfevfl"); setsize("Event/%s.beventpack"%pk,data,".beventpack"); print("  quest patched in",pk)
# replay from the album: one second of black
os.makedirs(C+r"\Movie",exist_ok=True)
subprocess.run(["ffmpeg","-v","error","-y","-f","lavfi","-i","color=black:s=1280x720:r=30:d=1","-c:v","libx264","-profile:v","high","-level","4.0","-pix_fmt","yuv420p","-bf","2","-threads","2","-video_track_timescale","15360",C+r"\Movie\Demo135_0.mp4"],check=True)
rstb.util.write_rstb(R,rp,be=True)
