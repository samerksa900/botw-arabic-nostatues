import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Round 8 (2026-12-30): the statue that had to be shot at night (Obj_CursedStatue, H-6) is gone; its shrine opens by itself when the area loads.
# Usage: python tools/round8_open_cursed_statue.py PACK_DIR     (needs the DLC map, which is the one loaded when the DLC is installed)
# How: "flag CursedStatue_StatueBroken is off" -> the tag that sets that flag (no arrow, no cutscene). The game's own tags then create the shrine.
#      The quest flag CursedStatue_Finish is set by a tag too, because the skipped cutscene used to set it.
import oead, os, sys, rstb, rstb.util
G=os.environ.get("BOTW_GAMES",_R+r"\games")+r"\The Legend of Zelda Breath of the Wild [DLC] [0005000c101c9500]\content\0010"
REL=r"Map\MainField\H-6\H-6_Static.smubin"
raw=bytes(oead.yaz0.decompress(open(os.path.join(G,REL),"rb").read())); m=oead.byml.from_binary(raw); by={int(o["HashId"]):o for o in m["Objs"]}
STATUE,NIGHT,GATE,EVENT=0x81896504,0x3aa979bf,0xb676a546,0xcda06a64      # removed
NOTYET,SETTER,SPARE,DONE,DONE_FAR=0x226a557e,0xd74b6413,0xe182ec14,0xc669d2f5,0xd1519a90
name=lambda h:str(by[h]["UnitConfigName"]); flag=lambda h:str(by[h]["!Parameters"]["SaveFlag"])
assert [name(h) for h in(STATUE,NIGHT,GATE,EVENT,NOTYET,SETTER,SPARE,DONE,DONE_FAR)]==["Obj_CursedStatue","TimeControlTag","LinkTagAnd","EventTag","LinkTagNAnd","LinkTagAnd","LinkTagAnd","LinkTagAnd","LinkTagAnd"]
assert all(flag(h)=="CursedStatue_StatueBroken" for h in(NOTYET,SETTER,DONE,DONE_FAR))
by[NOTYET]["LinksToObj"][0]["DestUnitHashId"]=oead.U32(SETTER)
p=by[SPARE]["!Parameters"]; p["SaveFlag"]="CursedStatue_Finish"; del by[SPARE]["LinksToObj"]
l=by[DONE_FAR]["LinksToObj"]; l.append(oead.byml.Hash({"!Parameters":oead.byml.Hash({"NoAutoDemoMember":False}),"DefinitionName":"BasicSig","DestUnitHashId":oead.U32(SPARE)}))
gone={STATUE,NIGHT,GATE,EVENT}
d=by[DONE]["LinksToObj"]; by[DONE]["LinksToObj"]=oead.byml.Array([x for x in d if int(x["DestUnitHashId"]) not in gone])
m["Objs"]=oead.byml.Array([o for o in m["Objs"] if int(o["HashId"]) not in gone])
for o in m["Objs"]:
    for x in(o["LinksToObj"] if "LinksToObj" in o else []): assert int(x["DestUnitHashId"]) not in gone,(o["UnitConfigName"],)
out=oead.byml.to_binary(m,big_endian=True,version=raw[3]); f=os.path.join(sys.argv[1],"aoc","0010",REL); os.makedirs(os.path.dirname(f),exist_ok=True); open(f,"wb").write(oead.yaz0.compress(out))
rp=os.path.join(sys.argv[1],r"content\System\Resource\ResourceSizeTable.product.srsizetable"); R=rstb.util.read_rstb(rp,be=True); k="Aoc/0010/Map/MainField/H-6/H-6_Static.mubin"
need=rstb.SizeCalculator().calculate_file_size_with_ext(out,True,".mubin"); assert R.is_in_table(k)
print("H-6 written",len(raw),"->",len(out),"rstb",R.get_size(k),"need",need)
if need>R.get_size(k): R.set_size(k,need); rstb.util.write_rstb(R,rp,be=True)
