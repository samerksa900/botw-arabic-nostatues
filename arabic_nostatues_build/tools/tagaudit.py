import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# compares every control tag's parameters with the original game text; usage: tagaudit.py PACK
import sys,oead,collections,struct
from msbt import Msbt
def L(p):
    o=oead.Sarc(open(p,"rb").read()); n=[f.name for f in o.get_files() if f.name.startswith("Message/")][0]
    return {f.name:Msbt(bytes(f.data)) for f in oead.Sarc(oead.yaz0.decompress(o.get_file(n).data)).get_files()}
def tags(r):
    i=0; out=[]
    while i+1<len(r):
        c=r[i:i+2]
        if c==b"\0\x0e":
            g,t,n=struct.unpack(">3H",r[i+2:i+8]); out.append((g,t,r[i+8:i+8+n].hex())); i+=8+n
        elif c==b"\0\x0f": i+=6
        else: i+=2
    return out
O=L(_R+r"\games\The Legend of Zelda Breath of the Wild [Update] [0005000e101c9500]\content\Pack\Bootup_EUen.pack"); N=L(sys.argv[1])
diff=collections.Counter(); ex={}; files=collections.Counter(); vals=collections.defaultdict(set)
for f in O:
    for ms in(O[f],):
        for r in ms.texts:
            for g,t,p in tags(r): vals[g,t].add(p)
for f in O:
    if f not in N: print("MISSING FILE",f,len(O[f].texts)); continue
    oi={v:k for k,v in O[f].labels.items()}; ni={v:k for k,v in N[f].labels.items()}
    ms=[l for l in oi if l not in ni]
    if ms: print("MISSING LABELS",f,len(ms),ms[:6])
    for l in oi:
        if l in ms: continue
        a=collections.Counter(tags(O[f].texts[oi[l]])); b=collections.Counter(tags(N[f].texts[ni[l]]))
        for (g,t,p),c in (b-a).items():
            k=(g,t,len(p)//2,"seen elsewhere" if p in vals[g,t] else "NEVER IN GAME"); diff[k]+=c; ex.setdefault(k,(f,l,p,[x for x in a if x[:2]==(g,t)][:3])); files[k[0],k[1],f]+=1
for k,c in sorted(diff.items()): print(k,c,ex[k])
if len(sys.argv)>2: print({k:v for k,v in files.items() if k[0]==1})
