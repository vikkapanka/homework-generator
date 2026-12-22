import json,glob,re,collections
ok=re.compile(r"^[\wА-Яа-яЁё ,.\-–−|]+$")
def build(part,prefix):
    tasks={}
    for f in sorted(glob.glob(f"/home/claude/work/{part}/*.json")):
        d=json.load(open(f))
        for p in d["problems"]:
            t=tasks.setdefault(p["K"],{"n":p["K"],"topics":[],"auto":True,"problems":[]})
            tp=re.sub(r"\s+"," ",p["topic"]).strip() or f"Задание {p['K']}"
            if tp not in t["topics"]: t["topics"].append(tp)
            q={"id":f"{prefix}{d['fi']}.{p['k']}","n":p["k"],"t":t["topics"].index(tp),"w":p["w"],"h":p["h"],"img":p["img"]}
            a=p["a"]
            if a and len(a)<=40 and ok.match(a): q["a"]=[["1",a]]
            else: q["a"]=[]; q["m"]=1
            t["problems"].append(q)
    out=[]
    for k in sorted(tasks):
        t=tasks[k]; t["title"]=t["topics"][0] if len(t["topics"])==1 else ""
        out.append(t)
    return out
s=open("/home/claude/site/bank/bank.js",encoding="utf-8").read()
B=json.loads(s[len("window.BANK="):].rstrip(";\n"))
ti=build("pp_ie","ei"); tf=build("pp_fo","op")
B["ege"]["subjects"]["inf"]={"label":"Информатика","tasks":ti}
B["oge"]["subjects"]["phys"]={"label":"Физика","tasks":tf}
open("/home/claude/site/bank/bank.js","w",encoding="utf-8").write("window.BANK="+json.dumps(B,ensure_ascii=False,separators=(",",":"))+";")
for nm,ts in (("ЕГЭ информатика",ti),("ОГЭ физика",tf)):
    print(nm,sum(len(t["problems"]) for t in ts),"manual",sum(1 for t in ts for p in t["problems"] if p.get("m")),[(t["n"],len(t["topics"])) for t in ts][:30])
