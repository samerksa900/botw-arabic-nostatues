import sys,collections
a,b=sys.argv[1:3]; sys.argv=["x",a,"x"]; sys.path.insert(0,"tools")
from religion_scan import *
def T(p): return {(f.name,i):logical(text(r)) for f in load(p).get_files() for i,r in enumerate(Msbt(bytes(f.data)).texts)}
A,B=T(a),T(b); mx=collections.Counter()
for (f,i),t in A.items(): mx[f.split("/")[0]]=max(mx[f.split("/")[0]],max(map(len,t.split("\n"))))
L=sorted(len(l) for (f,i),t in A.items() if f.startswith("EventFlow") for l in t.split("\n")); print("dialogue 99%:",L[int(len(L)*.99)],"99.9%:",L[int(len(L)*.999)],dict(mx))
for k in B:
    if A[k]!=B[k]:
        for x,y in zip(A[k].split("\n"),B[k].split("\n")):
            if len(y)>len(x) and len(y)>(40 if "Flow" in k[0] or "Demo" in k[0] else 48): print(k[0].split("/")[-1],len(x),"->",len(y),y)
