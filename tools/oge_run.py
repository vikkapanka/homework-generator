import json, os, sys, re
os.environ["HW_OUT"]="/home/claude/work/outo"
import cropo, answers3
os.makedirs(cropo.OUT,exist_ok=True)
man=json.load(open("/home/claude/oge/manifest.json"))
keys=sys.argv[1:]
ip=cropo.OUT+"/info.json"
allinfo=json.load(open(ip)) if os.path.exists(ip) else {}
for e in man:
    if keys and e["key"] not in keys: continue
    pf="/home/claude/oge/"+e["p"]; af="/home/claude/oge/"+e["a"] if e["a"] else None
    if af: zad=answers3.is_zad(af)
    else:
        L=answers3.lines_of(pf); zad=sum(bool(re.match(r"\s*Задание\s+\d+\.",l)) for l in L)>sum(bool(re.match(r"\s*\d+\.\s",l)) for l in L)
    if e["title"] is None: e["title"]=answers3.title(af or pf)
    cropo.MARK=re.compile(r"^Задание\s+(\d+)\.") if zad else re.compile(r"^(\d+)а?\.(?:\s|$|(?=[^\d\s]))")
    info,ids=cropo.process(e["key"],None,pf,ctx=(e["key"].startswith("s") and not zad))
    A=answers3.parse(af) if af else {}
    miss=[i for i in ids if i not in A]; extra=[a for a in A if a not in ids]
    print(e["key"],e["title"],"zad" if zad else "num","found",len(ids),"answers",len(A),"no-ans",miss[:15],"extra",extra[:10])
    allinfo[e["key"]]={"title":e["title"],"n":e["n"],"label":e["label"],"zad":zad,"A":A,"info":info,"ids":ids}
    json.dump(allinfo,open(ip,"w"),ensure_ascii=False)
