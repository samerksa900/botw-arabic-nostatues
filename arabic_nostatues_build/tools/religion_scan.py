import os as _os; _R = _os.environ.get("BOTW_ROOT") or _os.path.abspath("../..")   # folder that holds games/ and mods/
# root scan over a built pack: religion_scan.py PACK [ROOT_REGEX]  -> word counts, or full lines when a regex is given
import sys,re,collections,oead
sys.path.insert(0,_R+r"\mods\arabic_nostatues_build")
from msbt import Msbt; from shape import unshape
def load(p):
    o=oead.Sarc(open(p,"rb").read()); n=[f.name for f in o.get_files() if f.name.startswith("Message/")][0]
    return oead.Sarc(oead.yaz0.decompress(o.get_file(n).data))
def text(r):
    i=0; out=[]
    while i+1<len(r):
        c=int.from_bytes(r[i:i+2],"big")
        if c==14: out.append("" ); i+=8+int.from_bytes(r[i+6:i+8],"big"); continue
        if c==15: i+=6; continue
        if c==0: break
        out.append(chr(c)); i+=2
    return "".join(out)
AR=re.compile("[ﭐ-﷿ﹰ-ﻼ]+")
from shape import shape
def logical(t):
    lg=rv=0
    for w in AR.findall(t):
        if len(unshape(w))<2: continue
        lg+=shape(unshape(w))==w; rv+=shape(unshape(w[::-1]))==w[::-1]
    if rv>lg: t="\n".join(l[::-1] for l in t.split("\n"))
    return re.sub("[ً-ٰٟـ]","",unshape(t))
ROOT=re.compile(sys.argv[2] if len(sys.argv)>2 else
 "قدس|قداس|قدّيس|قديس|قرب[ا]ن|قراب[ي]ن|عباد|عبد|عبود|معابد|معبد|تعبد|أعبد|يعبد|إله|اله|آله|رب|رباه|صلا|صلو|صلي|صلّ|ركع|ركوع|سجد|سجود|دعاء|أدعي|دعوات|ابتهال|ابتهل|تضرع|صنم|أصنام|وثن|تمثال|تماثيل|كاهن|كهن|راهب|رهبان|ناسك|نساك|كنيس|مسجد|كاتدرا|محراب|مذبح|ضريح|مزار|حج|نذر|نذور|طقس|طقوس|مبارك|بركة|بركات|باركك|باركت|يبارك|تبارك|روحاني|أرواح|روح|جنة|جنات|جحيم|جهنم|شيطان|شياطين|إبليس|عفريت|ملاك|ملائك|خلق|خالق|خلود|بعث|قيامة|آخرة|نبي|نبوء|نبوي|وحي|معجز|سحر|ساحر|دين|ديان|إيمان|آمن|مؤمن|كفر|كافر|تقديم|غفر|مغفر|ذنب|خطيئ|توب|لعن|سماو|علو[ي]|أزلي|القدر|مشيئ|شاء|شكر|حمد|سبحان|نعمة|رحم|حاكمة|هيليا|خادم|شعائر|زاهد|متعبد|تقي|ورع|عقيد|مرشد|قسم|تكفير|فداء|تضحي|ضح[ى]")
if __name__=="__main__":
    W=collections.Counter(); 
    for f in load(sys.argv[1]).get_files():
        if "StaffRoll" in f.name: continue
        m=Msbt(bytes(f.data))
        for i,r in enumerate(m.texts):
            t=logical(text(r))
            if len(sys.argv)>2:
                if ROOT.search(t): print("%s|%s| %s"%(f.name,m.labels.get(i,i),t.replace("\n"," / ")))
            else:
                for w in re.findall("[ء-ي]+",t):
                    x=ROOT.search(w)
                    if x: W[x[0],w]+=1
    if len(sys.argv)<=2:
        g=collections.defaultdict(list)
        for (r,w),c in W.most_common(): g[r].append(f"{w}:{c}")
        for r in g: print(r,"=>"," ".join(g[r][:90]))
