import sys,oead,re
sys.stdout.reconfigure(encoding="utf-8")
from msbt import Msbt
def L(p):
    o=oead.Sarc(open(p,"rb").read()); n=[f.name for f in o.get_files() if f.name.startswith("Message/")][0]
    return {f.name:Msbt(bytes(f.data)) for f in oead.Sarc(oead.yaz0.decompress(o.get_file(n).data)).get_files()}
a=L("hesham_out_bak_before_numbers/Bootup_EUen.pack"); b=L("hesham_out/Bootup_EUen.pack")
from collections import Counter
assert a.keys()==b.keys(); d=[]
def toks(r): return Counter(r[i:i+2] for i in range(0,len(r),2))
for k in a:
    assert a[k].labels==b[k].labels and len(a[k].texts)==len(b[k].texts)
    for i,(x,y) in enumerate(zip(a[k].texts,b[k].texts)):
        if x!=y:
            x2=x.rstrip(b"\0"); y2=y.rstrip(b"\0"); assert toks(x2)==toks(y2) or len(x2)%2,(k,a[k].labels.get(i),x,y); d.append((k,a[k].labels.get(i),x,y))
print("changed",len(d))
vis=lambda r: re.sub(r"\x0e.{3}","¤",r.decode("utf-16-be","replace"),flags=re.S)
import random; random.seed(3)
for k,l,x,y in random.sample(d,12): print(k,l,"\n  ",vis(x)[:110].replace("\n","/"),"\n  ",vis(y)[:110].replace("\n","/"))
