import sys,re
R=sys.argv[2]; P=sys.argv[1]; n=int(sys.argv[3]) if len(sys.argv)>3 else 60
sys.argv=["x",P,"x"]; sys.path.insert(0,"tools")
from religion_scan import *
seen=set()
for f in load(P).get_files():
    if "StaffRoll" in f.name: continue
    m=Msbt(bytes(f.data))
    for i,r in enumerate(m.texts):
        t=re.sub(" +"," ",logical(text(r)).replace("\n","/"))
        h=[t[max(0,x.start()-n):x.end()+n] for x in re.finditer(R,t)]
        h=[x for x in h if x not in seen]; seen.update(h)
        if h: print(f.name.split("/")[-1][:-5]+"|"+str(m.labels.get(i,i)),">>"," … ".join(h))
