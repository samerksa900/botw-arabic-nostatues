import sys; sys.stdout.reconfigure(encoding="utf-8")
exec(open("tagaudit.py").read().split("O=L(")[0])
from msbt import plain
a=L("hesham_out_bak_before_kass_fix/Bootup_EUen.pack");b=L("hesham_out/Bootup_EUen.pack"); n=0
for f in b:
    for i,(x,y) in enumerate(zip(a[f].texts,b[f].texts)):
        if x!=y: n+=1; print(f,b[f].labels.get(i),"text same:",plain(x)==plain(y))
        if (b[f].labels.get(i) or "").endswith("HeroZoraRelief_103"): print("   tags",tags(y))
print("changed",n)
