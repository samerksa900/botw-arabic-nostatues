import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Adds a Rusty Broadsword stuck point-down in every bonfire (hidden upgrade/horned statue spot).
import oead, os, glob, zlib, random, rstb, rstb.util
GAMES=_R+r"\games"
UPD=GAMES+r"\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content"
DLC=GAMES+r"\The Legend of Zelda Breath of the Wild [DLC] [0005000c101c9500]\content\0010"
NEW="TwnObj_BonfireSword_A_01"; SWORD="Weapon_Lsword_020"; TPL="TwnObj_Village_SheikerChair_A_01"
STATUES={"TwnObj_GoddesStatue_A_01","TwnObj_GoddesStatue_A_02","TwnObj_GoddesStatue_A_10","TwnObj_SuperGoddesStatue_A_01","TwnObj_DemonStatue_A_01"}
GRIP_Y=1.05
SCALE=1.6
calc=rstb.SizeCalculator()
roots=[r"%s\Cemu\graphicPacks\BreathOfTheWild_Arabic_NoStatues" % os.environ["APPDATA"],
       _R+r"\mods\installer\payload\BreathOfTheWild_Arabic_NoStatues"]

# ---- actor pack
S=oead.Sarc(oead.yaz0.decompress(open(UPD+r"\Actor\Pack\%s.sbactorpack"%TPL,"rb").read()))
link=oead.aamp.ParameterIO.from_binary(bytes(S.get_file("Actor/ActorLink/%s.bxml"%TPL).data))
lt=link.objects["LinkTarget"]
lt.params["ModelUser"]=oead.aamp.Parameter(oead.FixedSafeString64(NEW))
lt.params["PhysicsUser"]=oead.aamp.Parameter(oead.FixedSafeString64("Dummy"))
lt.params["ActorNameJpn"]=oead.aamp.Parameter(oead.FixedSafeString64("BonfireSword"))
ml=oead.aamp.ParameterIO.from_binary(bytes(S.get_file("Actor/ModelList/%s.bmodellist"%TPL).data))
md=ml.lists["ModelData"].lists["ModelData_0"]
md.objects["Base"].params["Folder"]=oead.aamp.Parameter(oead.FixedSafeString64(SWORD))
md.lists["Unit"].objects["Unit_0"].params["UnitName"]=oead.aamp.Parameter(oead.FixedSafeString64(SWORD))
_v=oead.Vector3f(); _v.x=_v.y=_v.z=SCALE
ml.objects["ControllerInfo"].params["BaseScale"]=oead.aamp.Parameter(_v)
W=oead.SarcWriter(oead.Endianness.Big)
files={"Actor/ActorLink/%s.bxml"%NEW:link.to_binary(),"Actor/ModelList/%s.bmodellist"%NEW:ml.to_binary()}
for k,v in files.items(): W.files[k]=v
_,pack=W.write()

# ---- ActorInfo entry
def add_actorinfo(path):
    raw=oead.yaz0.decompress(open(path,"rb").read()); B=oead.byml.from_binary(raw)
    names=[str(a["name"]) for a in B["Actors"]]
    if NEW in names:
        for a in B["Actors"]:
            if str(a["name"])==NEW: a["mainModel"]=SWORD; a["bfres"]=SWORD
        big=raw[:2]==b"BY"; open(path,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=big,version=raw[3] if big else raw[2]))); return
    tpl=[a for a in B["Actors"] if str(a["name"])==TPL][0]
    e=oead.byml.Hash({k:v for k,v in tpl.items()})
    e["name"]=NEW; e["mainModel"]=SWORD; e["bfres"]=SWORD
    h=zlib.crc32(NEW.encode())
    hashes=[int(x) for x in B["Hashes"]]
    i=0
    while i<len(hashes) and hashes[i]<h: i+=1
    actors=list(B["Actors"]); actors.insert(i,e)
    hs=list(B["Hashes"]); hs.insert(i, oead.U32(h) if isinstance(B["Hashes"][0],oead.U32) else (h if h<2**31 else oead.U32(h)))
    B["Actors"]=oead.byml.Array(actors); B["Hashes"]=oead.byml.Array(hs)
    big=raw[:2]==b"BY"
    open(path,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=big,version=raw[3] if big else raw[2])))

# ---- statue actors: hide the fake logs
MU=3086518481
def hide_statue_models(g):
    for n in STATUES:
        p=g+r"\content\Actor\Pack\%s.sbactorpack"%n
        S2=oead.Sarc(oead.yaz0.decompress(open(p,"rb").read())); W2=oead.SarcWriter.from_sarc(S2)
        ln="Actor/ActorLink/%s.bxml"%n; pio=oead.aamp.ParameterIO.from_binary(bytes(S2.get_file(ln).data))
        pio.objects[723360088].params[MU]=oead.aamp.Parameter(oead.FixedSafeString64("None"))
        W2.files[ln]=pio.to_binary(); _,d2=W2.write(); open(p,"wb").write(oead.yaz0.compress(d2))
    ap=g+r"\content\Actor\ActorInfo.product.sbyml"; raw=oead.yaz0.decompress(open(ap,"rb").read()); B=oead.byml.from_binary(raw)
    for a in B["Actors"]:
        if str(a["name"]) in STATUES:
            for k in ("bfres","mainModel"):
                if k in a: del a[k]
    open(ap,"wb").write(oead.yaz0.compress(oead.byml.to_binary(B,big_endian=True,version=raw[3])))

# ---- statue placements and map edits
def unit_of(x,z):
    col="ABCDEFGHIJ"[int((x+5000)//1000)]; row=int((z+4000)//1000)+1; return "%s-%d"%(col,row)
places=[]
for f in glob.glob(glob.escape(DLC)+r"\Map\MainField\*\*.smubin"):
    B=oead.byml.from_binary(oead.yaz0.decompress(open(f,"rb").read()))
    for o in B["Objs"]:
        if str(o["UnitConfigName"]) in STATUES:
            r=o["Rotate"] if "Rotate" in o else 0.0
            yaw=float(r[1]) if isinstance(r,oead.byml.Array) else float(r)
            places.append((os.path.basename(os.path.dirname(f)),[float(v) for v in o["Translate"]],yaw))
print("statues",len(places))
used=set()
for f in glob.glob(glob.escape(DLC)+r"\Map\MainField\*\*.smubin"):
    for o in oead.byml.from_binary(oead.yaz0.decompress(open(f,"rb").read()))["Objs"]: used.add(int(o["HashId"]))
rnd=random.Random(20261218)
def newhash():
    while True:
        h=rnd.randrange(0x10000000,0x7fffffff)
        if h not in used: used.add(h); return h
add={}
for unit,t,yaw in places:
    o=oead.byml.Hash()
    o["HashId"]=oead.U32(newhash()); o["SRTHash"]=oead.S32(rnd.randrange(-2**31,2**31))
    o["Rotate"]=oead.byml.Array([oead.F32(1.5707964),oead.F32(yaw),oead.F32(0.0)])
    o["Translate"]=oead.byml.Array([oead.F32(t[0]),oead.F32(t[1]+GRIP_Y),oead.F32(t[2])])
    o["UnitConfigName"]=NEW
    add.setdefault(unit,[]).append(o)
    fw=oead.byml.Hash()
    prm=oead.byml.Hash(); prm["DropTable"]="Normal"; prm["InitBurnState"]=True; prm["IsDrop"]=False; prm["SharpWeaponJudgeType"]=oead.S32(0)
    fw["!Parameters"]=prm
    fw["HashId"]=oead.U32(newhash()); fw["SRTHash"]=oead.S32(rnd.randrange(-2**31,2**31))
    fw["Rotate"]=oead.F32(yaw)
    fw["Translate"]=oead.byml.Array([oead.F32(t[0]),oead.F32(t[1]),oead.F32(t[2])])
    fw["UnitConfigName"]="FireWood"
    fw["_bonfire"]=True
    add[unit].append(fw)
def patch_map(src,dst):
    raw=oead.yaz0.decompress(open(src,"rb").read()); B=oead.byml.from_binary(raw); unit=os.path.basename(os.path.dirname(src))
    mine={(round(float(o["Translate"][0]),2),round(float(o["Translate"][2]),2)) for o in add[unit]}
    objs=[o for o in B["Objs"] if str(o["UnitConfigName"])!=NEW and not (str(o["UnitConfigName"])=="FireWood" and (round(float(o["Translate"][0]),2),round(float(o["Translate"][2]),2)) in mine)]
    for o in add[unit]:
        if "_bonfire" in o: del o["_bonfire"]
    objs+=add[unit]
    objs.sort(key=lambda o:int(o["HashId"]))
    B["Objs"]=oead.byml.Array(objs)
    big=raw[:2]==b"BY"; out=oead.byml.to_binary(B,big_endian=big,version=raw[3] if big else raw[2])
    os.makedirs(os.path.dirname(dst),exist_ok=True); open(dst,"wb").write(oead.yaz0.compress(out)); return out

for g in roots:
    R=rstb.util.read_rstb(g+r"\content\System\Resource\ResourceSizeTable.product.srsizetable",be=True)
    def need(name,data,ext):
        n=calc.calculate_file_size_with_ext(data,True,ext)
        if n>R.get_size(name): R.set_size(name,n)
    open(g+r"\content\Actor\Pack\%s.sbactorpack"%NEW,"wb").write(oead.yaz0.compress(pack))
    need("Actor/Pack/%s.bactorpack"%NEW,pack,".bactorpack")
    for k,v in files.items(): need(k,v,os.path.splitext(k)[1])
    add_actorinfo(g+r"\content\Actor\ActorInfo.product.sbyml")
    hide_statue_models(g)
    for unit in add:
        u=UPD+r"\Map\MainField\%s\%s_Dynamic.smubin"%(unit,unit)
        if os.path.exists(u):
            out=patch_map(u, g+r"\content\Map\MainField\%s\%s_Dynamic.smubin"%(unit,unit)); need("Map/MainField/%s/%s_Dynamic.mubin"%(unit,unit),out,".mubin")
        a=DLC+r"\Map\MainField\%s\%s_Dynamic.smubin"%(unit,unit)
        if os.path.exists(a):
            out=patch_map(a, g+r"\aoc\0010\Map\MainField\%s\%s_Dynamic.smubin"%(unit,unit)); need("Aoc/0010/Map/MainField/%s/%s_Dynamic.mubin"%(unit,unit),out,".mubin")
    rstb.util.write_rstb(R,g+r"\content\System\Resource\ResourceSizeTable.product.srsizetable",be=True)
    print(g.split("\\")[-1], sorted(add))
