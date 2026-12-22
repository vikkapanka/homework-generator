import json,glob,re,sys
sys.path.insert(0,"/home/claude/work")
import phys_run
FIX={"Эйештейна":"Эйнштейна","сопративление":"сопротивление","Клайперона":"Клапейрона","супер позиции":"суперпозиции","Внутренная":"Внутренняя","Воздухоплавание Условие плавания тел":"Воздухоплавание. Условие плавания тел"}
def topic_name(f):
    n=f[:-4]
    for a,b in FIX.items(): n=n.replace(a,b)
    n=n.strip(); return n[0].upper()+n[1:]
ok=re.compile(r"^[\d,.\-–−% ]+(?:\s+или\s+[\d,.\-–−% ]+)*$")
def good(a): return a is not None and len(a)<=30 and bool(ok.match(a)) and not re.search(r"решени",a)
tasks=[]; manual=0; total=0
for sec in phys_run.SEC:
    topics=[];probs=[]
    for f in sorted(glob.glob("phys/*.json")+glob.glob("phys2/*.json")):
        d=json.load(open(f))
        if d["sec"]!=sec: continue
        _,ans=phys_run.parse(d.get("path") or f"{phys_run.ROOT}/{d['sec']}/{d['file']}")
        tn=topic_name(d["file"]); topics.append(tn); ti=len(topics)-1
        for p in d["problems"]:
            a=ans.get(p["k"]); q={"id":f"ep{d['idx']}.{p['k']}","n":p["k"],"t":ti,"w":p["w"],"h":p["h"],"img":p["img"],"ln":p["ln"]}
            if good(a): q["a"]=[["1",a]]
            else: q["a"]=[]; q["m"]=1; manual+=1
            probs.append(q); total+=1
    tasks.append({"n":len(tasks)+1,"label":sec,"title":"","topics":topics,"auto":True,"problems":probs})
s=open("/home/claude/site/bank/bank.js",encoding="utf-8").read()
B=json.loads(s[len("window.BANK="):].rstrip(";\n"))
B["ege"]["subjects"]["phys"]={"label":"Физика","tasks":tasks}
open("/home/claude/site/bank/bank.js","w",encoding="utf-8").write("window.BANK="+json.dumps(B,ensure_ascii=False,separators=(",",":"))+";")
print(total,"manual",manual,[(t["label"],len(t["problems"]),len(t["topics"])) for t in tasks])
lines=sorted({p["ln"] for t in tasks for p in t["problems"]}); print(lines)
