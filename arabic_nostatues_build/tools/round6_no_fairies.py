import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# Round 6 (2026-12-30): the four great fairies are never seen or heard; their fountains still upgrade armour.
# Round 7: the same for Malanya (HorseGod001); the fountain still brings lost horses back.
# Usage: python tools/round6_no_fairies.py PACK_DIR      (re-runnable; starts from the vanilla update files)
#  - models: every triangle index is set to 0 (nothing is drawn; skeleton, animations and file size stay the same, so no event can hang)
#  - voices: samples zeroed   - events: no appearing / leaving / upgrade scenes, straight to "what do you want to upgrade?"
import oead, os, sys, glob, struct, io, rstb, rstb.util, evfl
C=os.path.join(sys.argv[1],"content"); GAMES=os.environ.get("BOTW_GAMES",_R+r"\games")+r"\The Legend of Zelda Breath of the Wild "
UPD=GAMES+r"[Update] [0005000e101c9500]\content"; BASE=GAMES+r"[Game] [00050000101c9500]\content"
rp=C+r"\System\Resource\ResourceSizeTable.product.srsizetable"; R=rstb.util.read_rstb(rp,be=True); calc=rstb.SizeCalculator()
def setsize(n,data,ext):
    need=calc.calculate_file_size_with_ext(data,True,ext)
    if need>R.get_size(n): R.set_size(n,need)
def save(rel,data):
    p=os.path.join(C,rel); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,"wb").write(data)
u32=lambda d,o:struct.unpack_from(">I",d,o)[0]; s32=lambda d,o:struct.unpack_from(">i",d,o)[0]
# --- models
for k in ("Protection_000","Protection_001","Protection_002","Protection_003","Horse"):
    rel=r"Model\Npc_Fairy_%s.sbfres"%k; d=bytearray(oead.yaz0.decompress(open(os.path.join(UPD,rel),"rb").read()))
    shapes=[]; i=d.find(b"FSHP")
    while i>=0: shapes.append(i); i=d.find(b"FSHP",i+4)
    bufs={}
    for o in range(shapes[0],len(d)-28,4):          # LOD models: primitive 4 (triangles), index format 4 (u16) / 9 (u32), count, ..., offset of the index buffer
        if u32(d,o)==4 and u32(d,o+4) in(4,9) and 0<u32(d,o+8)<400000:
            b=o+20+s32(d,o+20)
            if 0<b<len(d)-24 and u32(d,b+4)==u32(d,o+8)*(2 if u32(d,o+4)==4 else 4): bufs[b+20+s32(d,b+20)]=u32(d,b+4)
    assert len(bufs)>=len(shapes),(rel,len(bufs),len(shapes))
    for a,n in bufs.items(): assert a+n<=len(d); d[a:a+n]=bytes(n)
    save(rel,oead.yaz0.compress(bytes(d))); print("model",k,"shapes",len(shapes),"index buffers cleared",len(bufs))
# --- voices
def mute(d,i):
    """zero the DATA block of the FWAV/FSTM at i"""
    for j in range(struct.unpack_from(">H",d,i+16)[0]):
        t,_,off,size=struct.unpack_from(">HHII",d,i+20+12*j)
        if d[i+off:i+off+4] in(b"DATA",b"PDAT"): d[i+off+32:i+off+size]=bytes(size-32); return 1
    raise SystemExit("no DATA block")
n=0
G=lambda root,*pats:[f for p in pats for f in glob.glob(glob.escape(root)+p)]
for f in G(UPD,r"\Voice\Common\NV_DressFairy*.bars",r"\Voice\Common\NV_HorseGod.bars",r"\Sound\Resource\Npc_DressFairy*.bars",r"\Sound\Resource\HorseGod001.bars"):
    d=bytearray(open(f,"rb").read()); L=len(d)
    for tag in(b"FWAV",b"FSTP"):      # FSTP = first second of a streamed clip
        i=d.find(tag)
        while i>=0:
            if d[i+4:i+6]==b"\xfe\xff": n+=mute(d,i)
            i=d.find(tag,i+4)
    assert len(d)==L; save(os.path.relpath(f,UPD),d)
for f in G(BASE,r"\Sound\Resource\Stream\Npc_Vo_DressFairy_*.bfstm",r"\Sound\Resource\Stream\Npc_Vo_HorseGod_*.bfstm",r"\Sound\Resource\Stream\HorseGod001_Act_*.bfstm"):
    d=bytearray(open(f,"rb").read()); L=len(d); n+=mute(d,0); assert len(d)==L; save(os.path.relpath(f,BASE),d)
print("voice clips silenced",n)
# --- events
def P(e): return e.data.params.data if getattr(e.data,"params",None) else {}
def act(e): return e.data.actor_action.v.v if hasattr(e.data,"actor_action") else None
def fairy(E):
    F=E.flowchart; ev=F.events; en={x.name:x for x in F.entry_points}
    one=lambda c:[e for e in ev if c(e)]
    fork=lambda asn:one(lambda e:hasattr(e.data,"forks") and any(P(x.v).get("ASName")==asn for x in e.data.forks))
    come,=fork("Act_ReAppearance"); leave,=fork("Act_Spring_Back")
    ask=come.data.join.v.data.nxt.v; end=leave.data.join.v.data.nxt.v
    cam,=one(lambda e:act(e)=="Demo_MovePosFlow" and abs(P(e)["Pattern1PosX"]-2.638916)<1e-4)
    a=b=0
    for e in ev:
        for r in([e.data.nxt] if hasattr(e.data,"nxt") else [])+(list(e.data.cases.values()) if hasattr(e.data,"cases") else []):
            if r.v is come: r.v=cam; a+=1
            elif r.v is leave: r.v=end; b+=1
    cam.data.nxt.v=ask; assert a==1 and b==1,(a,b)
    en[next(k for k in en if k.endswith("Talk_First"))].main_event.v=ask      # first visit: no speech, straight to the question
def d029(E):   # upgrade scene -> put the upgraded clothes on, show the item box
    F=E.flowchart; ev={e.name:e for e in F.events}; en={x.name:x for x in F.entry_points}
    assert ev["Event205"].data.entry_point_name=="BranchEquip" and ev["Event223"].data.entry_point_name=="ShopDressFairyGetDemo" and act(ev["Event195"])=="Demo_PlayerHideOff"
    en["Demo_029"].main_event.v=ev["Event241"]; ev["Event195"].data.nxt.v=ev["Event205"]; ev["Event205"].data.nxt.v=ev["Event243"]; ev["Event223"].data.nxt.v=None
def d028(E):   # first payment: the bud opens, fade in, done
    ev={e.name:e for e in E.flowchart.events}
    assert P(ev["Event148"])["FlagName"]=="GreatFairy5_Appear" and act(ev["Event184"])=="Demo_MovePosFlow" and act(ev["Event132"])=="Demo_FadeIn" and P(ev["Event133"])["BgmCtrlType"]=="Start" and P(ev["Event186"])["ASName"]=="DemoWait"
    ev["Event148"].data.cases[0].v=ev["Event184"]; ev["Event184"].data.params.data["Count"]=0.0
    ev["Event184"].data.nxt.v=ev["Event187"]; ev["Event132"].data.nxt.v=ev["Event186"]; ev["Event186"].data.nxt.v=ev["Event133"]
def is_(e,action,**kw): assert act(e)==action and all(P(e)[k]==v for k,v in kw.items()),(e.name,action,kw)
M="EventFlowMsg/HorseGod001:talk_"
def horse(E):  # Malanya: no appearing / leaving, no speeches
    F=E.flowchart; ev={e.name:e for e in F.events}; en={x.name:x for x in F.entry_points}; nx=lambda a,b:setattr(ev[a].data.nxt,"v",ev[b])
    is_(ev["Event174"],"Demo_ChkExistenceOfParticipant"); is_(ev["Event153"],"Demo_PlayASAdapt",ASName="DemoWait"); is_(ev["Event49"],"Demo_PlayerTurnAndLookToObject"); is_(ev["Event142"],"Demo_MovePosFlow")
    nx("Event174","Event153"); nx("Event49","Event142"); nx("Event142","Event76"); ev["Event142"].data.params.data["Count"]=0.0
    assert P(ev["Event76"])["FlagName"]=="GreatFairy5_HorseRLife" and P(ev["Event95"])["FlagName"]=="GreatFairy5_HorseRLife2nd"; is_(ev["Event97"],"Demo_FlagON",FlagName="GreatFairy5_HorseRLife2nd")
    ev["Event76"].data.cases[0].v=ev["Event2"]; ev["Event95"].data.cases[0].v=ev["Event97"]
    is_(ev["Event108"],"Demo_Talk",MessageId=M+"02_02"); is_(ev["Event30"],"Demo_Talk",MessageId=M+"11"); is_(ev["Event6"],"Demo_Talk",MessageId=M+"03_00")
    nx("Event119","Event108"); nx("Event6","Event68"); ev["Event6"].data.params.data["IsCloseMessageDialog"]=True
    for x in("Event60","Event61","Event62"): is_(ev[x],"Demo_EndHorseReception"); nx(x,"Event30")
    is_(ev["Event55"],"Demo_FlagOFF",FlagName="GreatFairy5_Appear"); en["FairyBackHome"].main_event.v=ev["Event55"]
def d030(E):   # horse comes back: only the light and the horse, no dance
    ev={e.name:e for e in E.flowchart.events}; nx=lambda a,b:setattr(ev[a].data.nxt,"v",ev[b])
    is_(ev["Event4"],"Demo_DeliverHorse"); is_(ev["Event38"],"Demo_XLinkEventCreate",ELinkKey="Demo_030_0_HorseRevival"); is_(ev["Event24"],"Demo_WaitFrame"); is_(ev["Event3"],"Demo_Talk",MessageId=M+"16_01",IsCloseMessageDialog=True)
    nx("Event4","Event38"); nx("Event50","Event24")
def d047(E):   # first time: fade in on the fountain, one line of text
    ev={e.name:e for e in E.flowchart.events}; nx=lambda a,b:setattr(ev[a].data.nxt,"v",ev[b])
    is_(ev["Event34"],"Demo_XLinkEventCreate",ELinkKey="FlowerOpen"); is_(ev["Event112"],"Demo_MovePosFlow"); is_(ev["Event61"],"Demo_FadeIn"); is_(ev["Event75"],"Demo_WaitFrame"); is_(ev["Event114"],"Demo_PlayASAdapt",ASName="DemoWait"); is_(ev["Event119"],"Demo_Talk",MessageId=M+"00_1"); is_(ev["Event45"],"Demo_Ctrl"); is_(ev["Event113"],"Demo_EventSetDiffuseAttenuate")
    nx("Event34","Event112"); nx("Event112","Event61"); ev["Event112"].data.params.data["Count"]=0.0; nx("Event61","Event75"); nx("Event75","Event114"); nx("Event119","Event45"); ev["Event119"].data.params.data["IsCloseMessageDialog"]=True; ev["Event113"].data.nxt.v=None
JOB={"EventFlow/Npc_DressFairy_0%d.bfevfl"%k:fairy for k in range(4)}; JOB["EventFlow/Demo029_0.bfevfl"]=d029; JOB["EventFlow/Demo028_0.bfevfl"]=d028; JOB["EventFlow/HorseGod001.bfevfl"]=horse; JOB["EventFlow/Demo030_0.bfevfl"]=d030; JOB["EventFlow/Demo047_0.bfevfl"]=d047
for f in sorted(glob.glob(glob.escape(UPD)+r"\Event\*.sbeventpack")):
    raw=bytes(oead.yaz0.decompress(open(f,"rb").read()))
    if not any(j.encode() in raw for j in JOB): continue
    nm=os.path.basename(f); cur=os.path.join(C,"Event",nm)
    S=oead.Sarc(bytes(oead.yaz0.decompress(open(cur if os.path.exists(cur) and not nm.startswith(("Npc_DressFairy","HorseGod","Demo0")) else f,"rb").read()))); W=oead.SarcWriter.from_sarc(S); did=[]
    for x in S.get_files():
        if x.name in JOB:
            E=evfl.EventFlow(); E.read(bytes(x.data)); JOB[x.name](E); o=io.BytesIO(); E.write(o); o=o.getvalue()
            W.files[x.name]=o; setsize(x.name,o,".bfevfl"); did.append(x.name[10:-7])
    if did:
        data=W.write()[1]; save("Event\\"+nm,oead.yaz0.compress(data)); setsize("Event/"+nm.replace(".sb",".b"),data,".beventpack"); print("events",nm,did)
rstb.util.write_rstb(R,rp,be=True)
