# word-level diff of two packs (text only): diff_text.py OLD NEW
import sys,re,difflib
a,b=sys.argv[1:3]; sys.argv=["x",a,"x"]; sys.path.insert(0,"tools")
from religion_scan import *
def T(p):
    d={}
    for f in load(p).get_files():
        m=Msbt(bytes(f.data))
        for i,r in enumerate(m.texts): d[f.name.split("/")[-1][:-5]+"|"+str(m.labels.get(i,i))]=re.sub(" +"," ",logical(text(r)).replace("\n"," "))
    return d
A,B=T(a),T(b); seen=set(); n=0
for k in A:
    if A[k]==B[k]: continue
    n+=1; x,y=A[k].split(),B[k].split(); o=[]
    for t,i,j,p,q in difflib.SequenceMatcher(None,x,y,False).get_opcodes():
        if t!="equal": o.append(" ".join(y[max(0,p-4):p])+" ["+" ".join(x[i:j])+" => "+" ".join(y[p:q])+"] "+" ".join(y[q:q+4]))
    s=" ## ".join(z for z in o if z not in seen); seen.update(o)
    if s: print(k[:34],s)
print("changed",n)
