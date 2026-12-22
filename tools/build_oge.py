import json, os, re, sys
from PIL import Image
import answers3
D=json.load(open("/home/claude/work/outo/info.json"))
SITE="/home/claude/site"; BK=SITE+"/bank/oge_math"
part="/home/claude/work/subj_oge_math.json"
tasks=json.load(open(part)) if os.path.exists(part) else []
done={t["key"] for t in tasks}
for key,e in D.items():
    if key in done: continue
    os.makedirs(f"{BK}/{key}",exist_ok=True)
    topics=[];probs=[]; ctx=None
    if "_ctx" in e["info"]:
        im=Image.open(e["info"]["_ctx"]["file"]); im.save(f"{BK}/{key}/ctx.webp","WEBP",quality=88,method=2)
        ctx={"img":f"bank/oge_math/{key}/ctx.webp","w":round(im.width/2.4)}
    for pid in sorted([i for i in e["info"] if i!="_ctx"],key=int):
        i=e["info"][pid]
        t=i["topic"]; t=re.sub(r"^[IVX]+\)\s*","",t).strip() if t else ("Расширенная версия (блок 2)" if int(pid)>=1000 else e["title"])
        if t not in topics: topics.append(t)
        im=Image.open(i["file"]); fn=f"{int(pid):04d}.webp"
        im.save(f"{BK}/{key}/{fn}","WEBP",quality=88,method=2)
        ans=e["A"].get(pid)
        p={"id":f"o{key}.{int(pid)}","n":int(pid)%1000,"t":topics.index(t),"w":round(im.width/2.4),"h":round(im.height/2.4),"img":f"bank/oge_math/{key}/{fn}"}
        if ans: p["a"]=[[k,ans[k]] for k in sorted(ans,key=answers3.keyf)]
        else: p["a"]=[]; p["m"]=1
        probs.append(p)
    t={"key":key,"n":e["n"],"label":e["label"],"title":e["title"],"topics":topics,"auto":True,"problems":probs}
    if ctx: t["ctx"]=ctx
    tasks.append(t)
    json.dump(tasks,open(part,"w"),ensure_ascii=False)
    print("done",key,len(probs),"manual",sum(1 for p in probs if p.get("m")))
