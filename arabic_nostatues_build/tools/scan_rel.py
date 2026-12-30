import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
import sys,re,glob,collections,oead
sys.path.insert(0,_R+r"\mods\arabic_nostatues_build")
src=open(_R+r"\mods\arabic_nostatues_build\build_hesham.py",encoding="utf-8").read().lstrip("\ufeff")
src=src[:src.index("SHAPED_RULES")].replace("HESHAM_PACK, OLD_PACK, NOST_PACK, OUT_PACK, REPORT = sys.argv[1:6]","")
ns={"__file__":_R+r"\mods\arabic_nostatues_build\build_hesham.py"}; exec(src.replace("from rules import","from rules import"),ns)
from rules import RULES; from rules_hesham import HESHAM_RULES
R=[(ns["_pat"](o),ns["_repl"](n)) for o,n in HESHAM_RULES+RULES]
pk=glob.glob(_R+r"\mods\hesham_installer\payload\Arabic_Hesham\romfs\Pack\Bootup_*.pack")[0]
outer=oead.Sarc(open(pk,"rb").read()); name=[f.name for f in outer.get_files() if f.name.startswith("Message/")][0]
ms=oead.Sarc(oead.yaz0.decompress(outer.get_file(name).data))
PL="ء-يٱ-ۓ"
words=sys.argv[1].split("|")
W=re.compile(rf"(?<![{PL}])[{PL}]*(?:"+"|".join(words)+rf")[{PL}]*")
cnt=collections.Counter(); ctx=collections.defaultdict(list)
for f in ms.get_files():
    for lab,raw in ns["le_labels"](bytes(f.data)).items():
        t="".join(s[1] for s in ns["segs"](raw,"<") if s[0]=="t")
        for p,n in R: t=p.sub(n,t)
        t=re.sub(r"[ً-ٰٓ]","",t)
        for m in W.finditer(t):
            w=m.group(0); cnt[w]+=1
            if len(ctx[w])<int(sys.argv[2] if len(sys.argv)>2 else 2): ctx[w].append(f.name+"|"+lab+": "+t[max(0,m.start()-50):m.end()+50].replace("\n"," "))
for w,c in cnt.most_common():
    for x in ctx[w]: print(c,w,"##",x)
