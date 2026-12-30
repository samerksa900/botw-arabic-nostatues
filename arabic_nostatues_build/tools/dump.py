import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# usage: dump.py FILE_REGEX TEXT_REGEX  -> prints file|label: text (after current rules)
import sys,re,glob,oead
sys.path.insert(0,_R+r"\mods\arabic_nostatues_build")
src=open(_R+r"\mods\arabic_nostatues_build\build_hesham.py",encoding="utf-8").read().lstrip("\ufeff")
src=src[:src.index("SHAPED_RULES")].replace("HESHAM_PACK, OLD_PACK, NOST_PACK, OUT_PACK, REPORT = sys.argv[1:6]","")
ns={"__file__":_R+r"\mods\arabic_nostatues_build\build_hesham.py"}; exec(src,ns)
from rules import RULES; from rules_hesham import HESHAM_RULES; from rules_round4 import ROUND4
R=[(ns["_pat"](o),ns["_repl"](n)) for o,n in HESHAM_RULES+RULES+ROUND4]
pk=glob.glob(_R+r"\mods\hesham_installer\payload\Arabic_Hesham\romfs\Pack\Bootup_*.pack")[0]
o=oead.Sarc(open(pk,"rb").read()); m=oead.Sarc(oead.yaz0.decompress(o.get_file([f.name for f in o.get_files() if f.name.startswith("Message/")][0]).data))
FR=re.compile(sys.argv[1]); TR=re.compile(sys.argv[2]) if len(sys.argv)>2 else None
out=open(sys.argv[3],"w",encoding="utf-8") if len(sys.argv)>3 else sys.stdout
for f in sorted(m.get_files(),key=lambda f:f.name):
    if not FR.search(f.name): continue
    for lab,raw in ns["le_labels"](bytes(f.data)).items():
        segs=[s[1] for s in ns["segs"](raw,"<") if s[0]=="t"]
        out2=[]
        for t in segs:
            for p,n in R: t=p.sub(n,t)
            out2.append(t)
        t="⟨⟩".join(out2)
        if TR and not TR.search(t): continue
        out.write(f.name+"|"+lab+": "+t.replace("\n","⏎")+"\n")
